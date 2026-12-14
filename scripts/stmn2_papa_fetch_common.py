"""Bounded single-member range fetch shared by fetch_stmn2_papa_ppau/_tpm.

Behaviour (receipt fields, refusal of a full-ZIP response, error text, exit status) is
pinned by tests/test_stmn2_papa_fetch_characterization.py.
"""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

from fetch_gse296714_zip_metadata import extract_member, URL, TOTAL


def fetch_member(entry, out, cache_relative, cache_exists_message):
    """Fetch one archive member by range, verify it, cache it and write ``retrieval.json``."""
    start = entry['offset']
    end = start + 30 + 65535 + 65535 + entry['compressed'] - 1
    expected_range = f'bytes {start}-{end}/{TOTAL}'
    receipt = {'url': URL, 'member': entry['name'], 'range': f'bytes={start}-{end}',
               'at_utc': datetime.now(timezone.utc).isoformat(), 'full_zip_downloaded': False}
    cache = out / cache_relative
    cache.parent.mkdir(parents=True, exist_ok=True)
    if cache.exists():
        raise SystemExit(cache_exists_message)
    try:
        request = urllib.request.Request(URL, headers={'Range': receipt['range']})
        with urllib.request.urlopen(request, timeout=25) as response:
            receipt.update(status=response.status, content_range=response.headers.get('Content-Range'))
            if response.status != 206 or receipt['content_range'] != expected_range:
                raise ValueError('Range mismatch; full ZIP refused')
            block = response.read(end - start + 2)
        if len(block) != end - start + 1:
            raise ValueError('Range length mismatch')
        data = extract_member(block, entry, max_uncompressed=10_000_000)
        cache.write_bytes(data)
        receipt.update(saved=True, transferred_bytes=len(block), member_bytes=len(data),
                       range_sha256=hashlib.sha256(block).hexdigest(),
                       member_sha256=hashlib.sha256(data).hexdigest(), crc_verified=True)
    except Exception as exc:
        receipt.update(saved=False, error=f'{type(exc).__name__}: {exc}')
    (out / 'retrieval.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))
    if not receipt.get('saved'):
        raise SystemExit(1)
