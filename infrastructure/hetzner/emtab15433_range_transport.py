"""Short bounded Range recovery (three attempts, 10 s steps). Caller verifies MD5."""
from emtab15433_range_core import headers,validate_response,make_download  # noqa: F401 (re-exported)

download=make_download(delays=(10,20),retry_codes=(6,7,18,28))
