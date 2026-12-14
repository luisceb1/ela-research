"""Atomic JSON writing (temp file + os.replace), as repeated in several scripts."""
import json
import os
from pathlib import Path


def write_json_atomic(path, obj, indent=2):
    """Write ``obj`` as JSON with a trailing newline; never leaves a partial file."""
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)
