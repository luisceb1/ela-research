#!/usr/bin/env python3
"""Index which scripts in ``scripts/`` are pinned by hash somewhere in the repository.

Purpose: before any refactoring, know which scripts a recorded result or a code
check depends on byte-for-byte. The index is evidence of *references*, not a
refactoring permission and not a statement that a script is correct.

For each file in ``scripts/`` the current SHA-256 and git blob SHA-1 are looked up
as literal 64-hex / 40-hex tokens in every other text file of the repository:

* ``pinned_in_code``  - the hash literal appears in code or CI (scripts/, tests/,
  infrastructure/, .github/). Such a literal is usually compared at run time, but this
  tool does NOT verify that; it only reports that the literal exists.
* ``recorded_in``     - the hash appears only in reports/research/other documentation
  (a run receipt naming the exact bytes that produced a result).
* ``freeze_class``    - ``code-pinned`` > ``recorded`` > ``unreferenced``.

Limits: only the *current* bytes are matched. A report that recorded an older version
of a script does not match, so it cannot be detected here (git history is squashed).
``unreferenced`` therefore means "no reference to the current bytes", not "safe to edit".

Standard library only. ``--check`` exits 1 if the committed index is stale.
"""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_REL = Path('research/catalog/SCRIPT_FREEZE_INDEX.tsv')
FAMILIES_REL = Path('research/catalog/script_families.tsv')
SKIP_DIRS = {'.git', '__pycache__', 'node_modules'}
CODE_DIRS = ('scripts', 'tests', 'infrastructure', '.github')
MAX_BYTES = 8 * 1024 * 1024
HEX64 = re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{64}(?![0-9a-fA-F])')
HEX40 = re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])')
COLUMNS = ['script', 'lines', 'sha256', 'git_blob', 'freeze_class', 'pinned_in_code',
           'recorded_in', 'has_named_test', 'family']
UNASSIGNED = 'UNASSIGNED'


def git_blob(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def iter_text_files(root):
    for p in sorted(root.rglob('*')):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        try:
            if p.stat().st_size > MAX_BYTES:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if b'\0' in data[:4096]:
            continue
        yield p.relative_to(root).as_posix(), data


def load_families(root=ROOT):
    """Read the hand-maintained script -> family map (two-column TSV with header)."""
    path = root / FAMILIES_REL
    if not path.exists():
        return {}
    fams = {}
    for line in path.read_text(encoding='utf-8').splitlines()[1:]:
        if line.strip():
            script, family = line.split('\t')
            fams[script] = family
    return fams


def family_problems(rows, families):
    """Scripts without a family and family rows naming a script that does not exist."""
    present = {r['script'] for r in rows}
    return (sorted(r['script'] for r in rows if r['family'] == UNASSIGNED),
            sorted(set(families) - present))


def build_rows(root=ROOT):
    families = load_families(root)
    scripts = {}
    for p in sorted((root / 'scripts').iterdir()):
        if p.is_file() and p.suffix in {'.py', '.R'}:
            data = p.read_bytes()
            scripts[p.relative_to(root).as_posix()] = {
                'sha': hashlib.sha256(data).hexdigest(), 'blob': git_blob(data),
                'lines': data.count(b'\n') + (1 if data and not data.endswith(b'\n') else 0)}
    by_hash = {}
    for rel, d in scripts.items():
        by_hash.setdefault(d['sha'], set()).add(rel)
        by_hash.setdefault(d['blob'], set()).add(rel)
    hits = {rel: {'code': set(), 'docs': set()} for rel in scripts}
    for rel, data in iter_text_files(root):
        if rel == OUT_REL.as_posix():
            continue
        text = data.decode('utf-8', errors='ignore')
        tokens = set(HEX64.findall(text)) | set(HEX40.findall(text))
        for tok in tokens & by_hash.keys():
            for target in by_hash[tok]:
                if rel == target:
                    continue
                kind = 'code' if rel.split('/', 1)[0] in CODE_DIRS else 'docs'
                hits[target][kind].add(rel)
    tests = [p.name for p in (root / 'tests').glob('*.py')] if (root / 'tests').is_dir() else []
    rows = []
    for rel, d in scripts.items():
        stem = Path(rel).stem
        named = any(re.search(r'(^|_)' + re.escape(stem) + r'(_|\.|$)', t) for t in tests)
        code, docs = sorted(hits[rel]['code']), sorted(hits[rel]['docs'])
        cls = 'code-pinned' if code else 'recorded' if docs else 'unreferenced'
        rows.append({'script': rel, 'lines': str(d['lines']), 'sha256': d['sha'],
                     'git_blob': d['blob'], 'freeze_class': cls,
                     'pinned_in_code': ';'.join(code), 'recorded_in': ';'.join(docs),
                     'has_named_test': 'yes' if named else 'no',
                     'family': families.get(rel, UNASSIGNED)})
    return rows


def render(rows):
    out = ['\t'.join(COLUMNS)]
    out += ['\t'.join(r[c] for c in COLUMNS) for r in rows]
    return '\n'.join(out) + '\n'


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true', help='fail if the committed index is stale')
    args = ap.parse_args(argv)
    rows = build_rows(root)
    missing, orphan = family_problems(rows, load_families(root))
    if missing or orphan:
        print('script_families.tsv is incomplete; add a family row for:', missing,
              '| remove rows for missing scripts:', orphan)
        return 1
    text = render(rows)
    target = root / OUT_REL
    if args.check:
        if not target.exists() or target.read_text(encoding='utf-8') != text:
            print('script freeze index is stale; run scripts/build_script_freeze_index.py')
            return 1
        print('script freeze index up to date')
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8')
    counts = {}
    for line in text.splitlines()[1:]:
        k = line.split('\t')[4]
        counts[k] = counts.get(k, 0) + 1
    print('wrote', len(text.splitlines()) - 1, 'scripts', counts)
    return 0


if __name__ == '__main__':
    sys.exit(main())
