"""Retrieve only the preselected Humphrey TPM archive member."""
import json
from pathlib import Path

from stmn2_papa_fetch_common import fetch_member

OUT = Path(__file__).resolve().parents[1] / 'reports/stmn2-papa-tpm-reproduction-20261101'

if __name__ == '__main__':
    entry = json.loads((OUT / 'execution_plan.json').read_text())['tpm_member']
    fetch_member(entry, OUT, 'sources/tpm.tsv', 'TPM cache exists; verify its receipt and reuse it')
