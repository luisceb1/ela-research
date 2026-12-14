"""Pure helpers for NEW scripts. Existing scripts keep their own copies on purpose.

Frozen scripts embed or are referenced by their exact bytes; do not edit them to
use this package. Import with ``from common.hashing import sha256_bytes`` when
``scripts/`` is on ``sys.path`` (the repository convention).
"""
