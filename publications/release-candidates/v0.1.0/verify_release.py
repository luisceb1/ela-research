#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify the exact curated ELA evidence payload against its SHA-256 manifest."""
import hashlib
import pathlib
import sys
import zipfile

EXPECTED = {"EVIDENCE.md", "ELA_Evidence_v0.1.0.pdf", "manifest.json", "zenodo-metadata.json", "LICENSE_SCOPE.md", "MIT.txt", "verify_release.py", "SHA256SUMS"}

def verify(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != EXPECTED:
            raise ValueError("unexpected, missing, or repeated archive member")
        sums = {}
        for line in z.read("SHA256SUMS").decode("utf-8").splitlines():
            digest, name = line.split("  ", 1)
            if name in sums or name == "SHA256SUMS" or name not in EXPECTED:
                raise ValueError("unexpected checksum entry")
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("invalid digest")
            sums[name] = digest
        if set(sums) != EXPECTED - {"SHA256SUMS"}:
            raise ValueError("incomplete checksum manifest")
        for name, digest in sums.items():
            if hashlib.sha256(z.read(name)).hexdigest() != digest:
                raise ValueError(f"SHA-256 mismatch: {name}")
        print(f"Verified {len(sums)} payload files; exact allowlist matched.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python verify_release.py ARCHIVE.zip")
    try:
        verify(pathlib.Path(sys.argv[1]))
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        sys.exit(f"FAIL: {exc}")
