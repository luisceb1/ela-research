"""SHA-256 helpers with the same results as the per-script ``sha256`` copies."""
import hashlib
from pathlib import Path

CHUNK = 1 << 20


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path, chunk=CHUNK):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()
