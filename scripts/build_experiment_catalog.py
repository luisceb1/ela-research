#!/usr/bin/env python3
"""Build a draft catalogue of everything under reports/ (read-only, stdlib-only).

Objective columns (dates, hashes, file counts, evidence files, state citations)
are computed. The status column is NEVER inferred: it comes only from
research/catalog/status_overrides.tsv, each row carrying a quoted basis;
everything else is 'unclassified'. Nothing under reports/ is moved or edited.
Files written by the daily watcher (literature digests, geo-inventory.md) are not
experiments and are excluded, so the daily bot commits never make the catalogue stale.
The primary file of a directory is REPORT.md, else FINAL_REPORT.md, else the first
top-level .md file; it is empty if there is none (nested files are never used).

Usage: build_experiment_catalog.py [--check]   (--check fails if outputs are stale)
"""
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = re.compile(r'^(\d{4}-\d{2}-\d{2}-pubmed\.md|geo-inventory\.md)$')
STATUSES = {'current', 'reproduced', 'discarded', 'pending', 'superseded', 'archived', 'unclassified', 'n/a'}
REPRODUCED_SCOPES = ('technical-same-host', 'technical-independent-host', 'numerical-recomputation')
COLUMNS = ['entry', 'kind', 'date', 'title', 'n_files', 'primary_file', 'primary_sha256',
           'tree_sha256', 'has_tests_file', 'has_validation_file', 'cited_in_state', 'status',
           'status_source', 'status_basis']
PRIMARY = ['REPORT.md', 'FINAL_REPORT.md']
REQUIRED = ('entry', 'status', 'basis')


def named(rel, word):
    """True if the file name carries `word` as a whole token (tests.txt, x-validation.json)."""
    return re.search(rf'(^|[-_.]){word}([-_.]|$)', rel.rsplit('/', 1)[-1].lower()) is not None


def sha(path):
    h = hashlib.sha256()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def files_of(entry):
    return [entry] if entry.is_file() else sorted(p for p in entry.rglob('*') if p.is_file())


def title_of(path):
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return ''


def date_of(name):
    m = re.search(r'(20\d{2})-?(\d{2})-?(\d{2})', name)
    return f'{m.group(1)}-{m.group(2)}-{m.group(3)}' if m else ''


def load_overrides(path):
    out = {}
    if path.exists():
        with path.open(encoding='utf-8', newline='') as fh:
            reader = csv.DictReader(fh, delimiter='\t')
            for row in reader:
                where = f'{path.name} line {reader.line_num}'
                for col in REQUIRED:
                    if not (row.get(col) or '').strip():
                        raise ValueError(f'{where}: missing {col}')
                if row['entry'] in out:
                    raise ValueError(f"{where}: duplicate entry {row['entry']}")
                if row['status'] not in STATUSES:
                    raise ValueError(f"{where}: invalid status {row['status']!r} for {row['entry']}")
                if row['status'] == 'reproduced' and not any(
                        f'scope: {s}' in row['basis'] for s in REPRODUCED_SCOPES):
                    raise ValueError(f"{where}: reproduced without 'scope: <scope>' in basis: "
                                     f"{row['entry']} (see research/catalog/REPRODUCED_CRITERION.md)")
                out[row['entry']] = row
    return out


def build(root=ROOT):
    reports = root / 'reports'
    state = (root / 'research/STATE.md')
    state_text = state.read_text(encoding='utf-8') if state.exists() else ''
    overrides = load_overrides(root / 'research/catalog/status_overrides.tsv')
    rows = []
    for entry in sorted(reports.iterdir(), key=lambda p: p.name):
        if EXCLUDED.match(entry.name):
            continue
        files = files_of(entry)
        rels = [p.relative_to(entry).as_posix() if entry.is_dir() else entry.name for p in files]
        tree = hashlib.sha256()
        for rel, p in zip(rels, files):
            tree.update(rel.encode() + b'\0' + sha(p).encode() + b'\n')
        primary = None
        if entry.is_file():
            primary = entry if entry.suffix == '.md' else None
        else:
            for name in PRIMARY:
                if (entry / name).is_file():
                    primary = entry / name
                    break
            else:
                mds = sorted(p for p in entry.iterdir() if p.is_file() and p.suffix == '.md')
                primary = mds[0] if mds else None
        kind = 'directory' if entry.is_dir() else 'file'
        row = {
            'entry': entry.name, 'kind': kind, 'date': date_of(entry.name),
            'title': title_of(primary) if primary else '', 'n_files': len(files),
            'primary_file': primary.relative_to(entry.parent).as_posix() if primary else '',
            'primary_sha256': sha(primary) if primary else '', 'tree_sha256': tree.hexdigest(),
            'has_tests_file': any(named(r, 'tests?') for r in rels),
            'has_validation_file': any(named(r, 'validation') for r in rels),
            'cited_in_state': f'reports/{entry.name}' in state_text or f'{entry.name}/' in state_text,
        }
        if entry.name in overrides:
            o = overrides[entry.name]
            row.update(status=o['status'], status_source=o.get('source') or 'manual:status_overrides.tsv',
                       status_basis=o['basis'])
        else:
            row.update(status='unclassified', status_source='', status_basis='')
        rows.append(row)
    missing = set(overrides) - {r['entry'] for r in rows}
    if missing:
        raise ValueError(f'overrides name non-existent entries: {sorted(missing)}')
    return rows


def render_tsv(rows):
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLUMNS, delimiter='\t', lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k: (str(r[k]).lower() if isinstance(r[k], bool) else r[k]) for k in COLUMNS})
    return buf.getvalue()


def render_summary(rows):
    c = Counter(r['status'] for r in rows)
    dirs = [r for r in rows if r['kind'] == 'directory']
    lines = ['# Experiment catalogue — DRAFT', '',
             'Generated by `scripts/build_experiment_catalog.py`; do not edit by hand. '
             'Status is manual-only (`status_overrides.tsv`); it is never inferred. '
             'Draft: not reviewed, not a validation of any finding. '
             'Status `reproduced` is defined in [REPRODUCED_CRITERION.md](REPRODUCED_CRITERION.md).', '',
             '> **Limitation:** git history is squashed (starts 2026-12-04); commits cited in reports '
             'cannot be resolved here, so `reproduced` rows rest on plan files and recorded hashes, not on '
             'verified commit order. See [REPRODUCED_CRITERION.md](REPRODUCED_CRITERION.md#verification-limit).', '',
             f'- entries under `reports/`: {len(rows)} ({len(dirs)} directories)',
             f'- files covered: {sum(r["n_files"] for r in rows)}',
             f'- cited in `research/STATE.md`: {sum(r["cited_in_state"] for r in rows)}',
             f'- directories without a markdown report: {sum(1 for r in dirs if not r["primary_file"])}',
             '', '| status | entries |', '|---|---:|']
    lines += [f'| {k} | {v} |' for k, v in sorted(c.items())]
    def kind(r):
        for k in ('family-rule', 'family-review'):
            if r['status_source'].startswith(k):
                return k
        return 'individual' if r['status_source'] else 'none'
    src = Counter(kind(r) for r in rows)
    lines += ['', 'Classification source: ' + ', '.join(f'{k}={v}' for k, v in sorted(src.items())),
              '(`family-rule` = title and opening paragraph only; `family-review` = plus correction trail and citations; see '
              '[STATUS_VOCABULARY.md](STATUS_VOCABULARY.md).)']
    gap = [r['entry'] for r in dirs if r['cited_in_state'] and r['status'] == 'unclassified']
    lines += ['', f'Cited in STATE but still unclassified: {len(gap)}']
    lines += [f'- `{e}`' for e in gap]
    return '\n'.join(lines) + '\n'


def main(argv, root=ROOT):
    rows = build(root)
    out = root / 'research/catalog'
    outputs = {out / 'EXPERIMENT_CATALOG.tsv': render_tsv(rows), out / 'README.md': render_summary(rows)}
    if '--check' in argv:
        stale = [p.name for p, t in outputs.items() if not p.exists() or p.read_text(encoding='utf-8') != t]
        if stale:
            print('stale:', ', '.join(stale)); return 1
        print('catalogue up to date'); return 0
    for p, t in outputs.items():
        p.write_text(t, encoding='utf-8')
    print(f'wrote {len(rows)} entries')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
