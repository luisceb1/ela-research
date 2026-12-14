import subprocess
import time
from pathlib import Path


def fetch(url, start, end, total):
    import threading

    header = "headers-" + str(threading.get_ident())
    for attempt in range(6):
        try:
            r = subprocess.run(
                [
                    "curl",
                    "-fsS",
                    "--connect-timeout",
                    "12",
                    "--max-time",
                    "120",
                    "--range",
                    f"{start}-{end}",
                    "--max-filesize",
                    str(end - start + 1),
                    "-D",
                    header,
                    url,
                ],
                capture_output=True,
                check=True,
                timeout=130,
            )
            if (
                len(r.stdout) == end - start + 1
                and f"content-range: bytes {start}-{end}/{total}"
                in Path(header).read_text().lower().splitlines()
            ):
                return r.stdout
        except subprocess.SubprocessError:
            pass
        time.sleep(2**attempt)
    raise RuntimeError("range unavailable")
