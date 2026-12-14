"""Characterization tests for fetch_stmn2_papa_ppau.py / fetch_stmn2_papa_tpm.py.

The scripts are copied with their siblings into a temp tree, urlopen is faked (no network), and
stdout, exit status, receipt file and cache bytes are compared with goldens generated from the
scripts BEFORE refactoring (UPDATE_GOLDEN=1 regenerates). Synthetic archive member only.
"""
import contextlib
import io
import json
import os
import re
import runpy
import shutil
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
GOLDEN = Path(__file__).resolve().parent / "golden"
TOTAL = 831190727
PAYLOAD = b"gene\tvalue\nSTMN2\t0.5\n" * 20
CASES = {
    "fetch_stmn2_papa_ppau": dict(
        out="reports/stmn2-papa-reproduction-20261101", cache="sources/ppau.tsv",
        plan=lambda e: {"ppau_member": e["name"]}),
    "fetch_stmn2_papa_tpm": dict(
        out="reports/stmn2-papa-tpm-reproduction-20261101", cache="sources/tpm.tsv",
        plan=lambda e: {"tpm_member": e}),
}


def make_entry():
    name = "data/member.tsv"
    comp = zlib.compressobj(wbits=-15)
    payload = comp.compress(PAYLOAD) + comp.flush()
    entry = dict(name=name, offset=1000, compressed=len(payload), uncompressed=len(PAYLOAD),
                 method=8, crc=zlib.crc32(PAYLOAD))
    nb = name.encode()
    header = struct.pack("<4s5H3L2H", b"PK\x03\x04", 20, 0, 8, 0, 0, entry["crc"],
                         len(payload), len(PAYLOAD), len(nb), 0)
    return entry, header + nb + payload


class FakeResponse:
    def __init__(self, status, headers, body):
        self.status, self.headers, self._body = status, headers, body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        return self._body if n < 0 else self._body[:n]


def run_case(script, case):
    spec = CASES[script]
    entry, member = make_entry()
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        shutil.copytree(SCRIPTS, root / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        out = root / spec["out"]
        audit = root / "reports/gse296714-design-20261101"
        out.mkdir(parents=True)
        audit.mkdir(parents=True)
        (out / "execution_plan.json").write_text(json.dumps(spec["plan"](entry)))
        (audit / "archive_members.json").write_text(json.dumps([entry]))
        if case == "cache_exists":
            (out / "sources").mkdir()
            (out / spec["cache"]).write_bytes(b"old")

        def fake_urlopen(request, timeout=None):
            rng = request.headers["Range"]
            start, end = map(int, re.fullmatch(r"bytes=(\d+)-(\d+)", rng).groups())
            body = (member + b"\0" * (end - start + 1))[: end - start + 1]
            total = TOTAL + (1 if case == "range_mismatch" else 0)
            return FakeResponse(206, {"Content-Range": f"bytes {start}-{end}/{total}"}, body)

        stdout, status = io.StringIO(), None
        sys.path.insert(0, str(root / "scripts"))
        for m in [m for m in sys.modules if m.startswith(("fetch_gse296714", "stmn2_papa"))]:
            del sys.modules[m]
        try:
            with mock.patch("urllib.request.urlopen", fake_urlopen), \
                    contextlib.redirect_stdout(stdout):
                try:
                    runpy.run_path(str(root / "scripts" / f"{script}.py"), run_name="__main__")
                except SystemExit as exc:
                    status = exc.code
        finally:
            sys.path.remove(str(root / "scripts"))
        norm = lambda s: re.sub(r'"at_utc": "[^"]*"', '"at_utc": "T"', s)
        receipt = out / "retrieval.json"
        cache = out / spec["cache"]
        return {"exit": status, "stdout": norm(stdout.getvalue()),
                "receipt": norm(receipt.read_text()) if receipt.exists() else None,
                "cache": cache.read_bytes().hex() if cache.exists() else None}


class FetchCharacterization(unittest.TestCase):
    def check(self, script, case):
        result = run_case(script, case)
        golden = GOLDEN / f"{script}__{case}.json"
        if os.environ.get("UPDATE_GOLDEN"):
            golden.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        self.assertEqual(result, json.loads(golden.read_text()))


def _add(script, case):
    setattr(FetchCharacterization, f"test_{script}_{case}",
            lambda self: self.check(script, case))


for _s in CASES:
    for _c in ("success", "range_mismatch", "cache_exists"):
        _add(_s, _c)

if __name__ == "__main__":
    unittest.main()
