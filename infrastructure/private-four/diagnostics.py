"""Public-safe status extracted from the private worker log.

Only a fixed vocabulary survives: stage names, exception class names, curl exit
codes and byte counts for the anonymous mate files. URLs, accessions, paths and
any other text are dropped, so the result can be printed in a public workflow log.
"""
import re

SAFE = re.compile(
    r"STAGE [a-z]{1,12}( [0-9]{1,3}/[0-9]{1,3})?"
    r"|CANARY (https|ftp) range [0-9]{1,12}"
    r"|FAILURE [A-Za-z]{1,40}( rc=-?[0-9]{1,3})?"
    r"|Download mate[12]\.gz [0-9]{1,2} (https|ftp) from [0-9]{1,12}"
    r"|CONTROLLER [A-Za-z]{1,40}"
)


def safe_lines(text, limit=60):
    """Return the last `limit` lines that match the whitelist exactly."""
    if isinstance(text, bytes):
        text = text.decode("utf-8", "replace")
    return [line.strip() for line in text.splitlines() if SAFE.fullmatch(line.strip())][-limit:]
