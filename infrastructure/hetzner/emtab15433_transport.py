"""Bounded transport-only retries; never retry a checksum or size mismatch."""
import subprocess
import time
from pathlib import Path

def download(url, destination, size, runner=subprocess.run, sleeper=time.sleep):
    dest=Path(destination)
    if dest.exists():
        raise FileExistsError(dest)
    for attempt in range(1,4):
        result=runner(["curl","--fail","--location","--silent","--show-error",
                       "--connect-timeout","20","--max-time","2400",
                       "--max-filesize",str(size),"--output",str(dest),url],check=False)
        if result.returncode==0:
            return
        if result.returncode not in (6,7) or attempt==3:
            raise subprocess.CalledProcessError(result.returncode,"curl")
        if dest.exists():
            if dest.stat().st_size:
                raise RuntimeError("Connection failure after nonempty transfer; no retry")
            dest.unlink()
        print(f"ENA connection establishment failure {result.returncode}; attempt {attempt}/3",flush=True)
        sleeper(10*attempt)
