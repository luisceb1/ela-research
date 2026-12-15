"""Shared hash and JSON helpers for NEW scripts (stdlib only).

Why this module exists
----------------------
About 25 scripts each define their own ``sha``/``sha256`` helper and several
define their own atomic JSON writer. New code should import from here instead of
adding another variant.

What this module deliberately does NOT do
-----------------------------------------
Existing scripts are NOT migrated. 143 of them are cited by SHA-256 / git blob
hash in reports (see ``research/catalog/SCRIPT_FREEZE_INDEX.md``); editing them
would break the byte-level link between a report and the code that produced it.
Do not refactor a script into this module unless it is classed ``unreferenced``
in that index, and even then keep its outputs byte-identical.

Output conventions match the existing ones:
* ``write_json_atomic`` mirrors ``scripts/process_supervisor_v2.py:atomic_json``
  (indent=2, trailing newline, fsync file, ``os.replace``, fsync directory).
* ``canonical_json_bytes`` is the repo's canonical form
  ``json.dumps(obj, sort_keys=True, separators=(',', ':'))`` encoded as UTF-8.

Import from a script in ``scripts/`` with ``from ela_common import ...`` (the
bare-name style described in ``docs/TEST_IMPORT_CONVENTIONS.md``).
"""
import hashlib
import json
import os
import tempfile
from pathlib import Path

CHUNK = 1024 * 1024


def sha256_bytes(data):
    """Return the hex SHA-256 of ``data`` (bytes-like)."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path, chunk=CHUNK):
    """Return the hex SHA-256 of a file, read in chunks (constant memory)."""
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def read_json(path, max_bytes=None):
    """Load a JSON file. If ``max_bytes`` is given, refuse larger files.

    The cap is checked while reading (at most ``max_bytes + 1`` bytes), so an
    oversized file is never fully loaded. Raises ``ValueError`` when exceeded.
    """
    with Path(path).open('rb') as f:
        data = f.read() if max_bytes is None else f.read(max_bytes + 1)
    if max_bytes is not None and len(data) > max_bytes:
        raise ValueError('JSON file exceeds cap of %d bytes: %s' % (max_bytes, path))
    return json.loads(data)


def canonical_json_bytes(obj):
    """Deterministic UTF-8 JSON: sorted keys, no whitespace."""
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode('utf-8')


def canonical_sha256(obj):
    """SHA-256 of ``canonical_json_bytes(obj)``."""
    return sha256_bytes(canonical_json_bytes(obj))


def write_json_atomic(path, data, indent=2):
    """Write ``data`` as JSON atomically and durably.

    Writes a temporary file in the destination directory, fsyncs it, replaces
    the target with ``os.replace`` and fsyncs the directory. A failure leaves
    any previous file intact and removes the temporary file. Output ends with a
    newline. Key order is preserved (no ``sort_keys``) to match existing receipts.
    """
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix='.tmp-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(data, f, indent=indent)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        directory = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
