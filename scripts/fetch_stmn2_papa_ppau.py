"""Fetch only the PPAU member already identified in the audited ZIP index."""
import json
from pathlib import Path

from stmn2_papa_fetch_common import fetch_member

BASE = Path(__file__).resolve().parents[1]
AUDIT = BASE / 'reports/gse296714-design-20261101'
OUT = BASE / 'reports/stmn2-papa-reproduction-20261101'

if __name__ == '__main__':
    plan = json.loads((OUT / 'execution_plan.json').read_text())
    entry, = [e for e in json.loads((AUDIT / 'archive_members.json').read_text()) if e['name'] == plan['ppau_member']]
    fetch_member(entry, OUT, 'sources/ppau.tsv', 'PPAU cache already exists; verify the receipt and reuse it')
