"""Shared bounded HTTPS Range recovery; each variant fixes its own retry policy.

The response parsing and resume logic are common to the E-MTAB-15433 range
transports. A variant supplies only its wait schedule and retried curl codes.
The caller verifies MD5.
"""
import re
import shutil
import subprocess
import time
from pathlib import Path

def headers(path):
    raw=path.read_text(encoding="iso-8859-1")
    blocks=[b for b in re.split(r"\r?\n\r?\n",raw) if b.startswith("HTTP/")]
    if not blocks: raise ValueError("Missing HTTP response")
    lines=blocks[-1].splitlines()
    status=int(lines[0].split()[1])
    fields={}
    for line in lines[1:]:
        if ":" in line:
            k,v=line.split(":",1)
            k=k.lower()
            if k in fields and k in ("content-range","content-length","content-encoding"): raise ValueError("Duplicate response field")
            fields[k]=v.strip()
    return status,fields

def validate_response(header_path,offset,size,n):
    status,h=headers(header_path)
    if h.get("content-encoding","identity").lower()!="identity":
        raise ValueError("Unexpected content encoding")
    if status==206:
        m=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",h.get("content-range",""))
        if not m or tuple(map(int,m.groups()))!=(offset,size-1,size):
            raise ValueError("Range response mismatch")
    elif status==200 and offset==0:
        if "content-range" in h: raise ValueError("Unexpected range")
    else:
        raise ValueError("Server did not honor requested range")
    if int(h.get("content-length","-1"))!=size-offset or not 0<=n<=size-offset:
        raise ValueError("Response length mismatch")

def make_download(delays,retry_codes):
    """Return download(); attempts = len(delays)+1, waits follow the schedule."""
    attempts=len(delays)+1
    retry_codes=frozenset(retry_codes)
    def download(url,destination,size,runner=subprocess.run,sleeper=time.sleep):
        dest=Path(destination); part=dest.with_name(dest.name+".segment"); head=dest.with_name(dest.name+".headers")
        if size<=0 or any(p.exists() for p in (dest,part,head)):
            raise ValueError("Invalid fresh transfer")
        for attempt in range(1,attempts+1):
            offset=dest.stat().st_size if dest.exists() else 0
            if not 0<=offset<size: raise ValueError("Invalid resume offset")
            args=["curl","--fail","--location","--silent","--show-error","--connect-timeout","20",
                  "--max-time","2400","--max-filesize",str(size-offset),"--header","Accept-Encoding: identity",
                  "--dump-header",str(head),"--output",str(part)]
            if offset: args += ["--range",f"{offset}-"]
            result=runner(args+[url],check=False)
            n=part.stat().st_size if part.exists() else 0
            if result.returncode not in (0,*retry_codes):
                raise subprocess.CalledProcessError(result.returncode,"curl")
            if n or result.returncode==0:
                validate_response(head,offset,size,n)
                if result.returncode==0 and n!=size-offset:
                    raise ValueError("Successful response is truncated")
                if n:
                    if offset==0: part.replace(dest)
                    else:
                        with part.open("rb") as src,dest.open("ab") as out:
                            shutil.copyfileobj(src,out,1024*1024)
            elif result.returncode in retry_codes:
                pass
            for p in (part,head):
                if p.exists(): p.unlink()
            received=dest.stat().st_size if dest.exists() else 0
            if result.returncode==0 and received==size:
                return
            if received>=size: raise ValueError("Unsuccessful transfer at full length")
            if attempt==attempts: raise subprocess.CalledProcessError(result.returncode,"curl")
            print(f"ENA transfer retry {attempt}/{attempts}: curl {result.returncode}; retained {received}/{size} bytes",flush=True)
            sleeper(delays[attempt-1])
    return download
