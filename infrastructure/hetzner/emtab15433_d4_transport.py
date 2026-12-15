"""Longer bounded Range recovery (eight attempts); also retries curl 56. Caller verifies MD5."""
from emtab15433_range_core import headers,validate_response,make_download  # noqa: F401 (re-exported)

download=make_download(delays=(60,120,240,360,480,600,600),retry_codes=(6,7,18,28,56))
