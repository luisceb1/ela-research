"""Bounded HTTPS Range recovery with exact source-size checks; caller verifies MD5."""
from emtab15433_range_core import headers,validate_response,make_download  # noqa: F401 (re-exported)

download=make_download(delays=(15,45,90,120),retry_codes=(6,7,18,28))
