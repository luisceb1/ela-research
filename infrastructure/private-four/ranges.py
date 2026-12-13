"""Resumable HTTPS transfers for public ENA files. Verify the archive before use."""
import hashlib,os,re,subprocess,time
from pathlib import Path

def fetch(url, dest, size, expected, report, block=8*1024*1024, stop=None):
    dest=Path(dest)
    size=int(size)
    if not url.startswith('https://ftp.sra.ebi.ac.uk/vol1/fastq/') or size<=0:
        raise ValueError('invalid source')
    part=Path(str(dest)+'.partial')
    chunk=Path(str(dest)+'.chunk')
    headers=Path(str(dest)+'.headers')
    part.touch()
    offset=part.stat().st_size
    if offset>size:
        raise ValueError('partial exceeds expected size')
    limit=min(stop,size) if stop else size
    while offset<limit:
        end=min(offset+block,limit)-1
        length=end-offset+1
        for attempt in range(10):
            try:
                status=subprocess.run(['curl','-fsS','--connect-timeout','20','--max-time','240',
                    '--max-filesize',str(length),'--range',f'{offset}-{end}','-D',str(headers),
                    '-o',str(chunk),'-w','%{response_code}',url],capture_output=True,check=True,timeout=250)
                ranges=re.findall(r'(?im)^content-range:[ \t]*([^\r\n]+)',headers.read_text(encoding='latin1'))
                if status.stdout!=b'206' or ranges!=[f'bytes {offset}-{end}/{size}'] or chunk.stat().st_size!=length:
                    raise ValueError('unexpected byte range')
                data=chunk.read_bytes()
                break
            except (subprocess.SubprocessError,ValueError,OSError) as exc:
                report(offset,size,attempt+1,getattr(exc,'returncode',type(exc).__name__))
                if attempt==9:raise
                time.sleep(min(30,2**attempt))
            finally:
                chunk.unlink(missing_ok=True)
                headers.unlink(missing_ok=True)
        with part.open('ab') as stream:
            stream.write(data)
        offset=end+1
        report(offset,size,attempt+1,'received')
    if offset<size:return
    h=hashlib.md5()
    with part.open('rb') as stream:
        for buf in iter(lambda:stream.read(2**20),b''):h.update(buf)
    if part.stat().st_size!=size or h.hexdigest()!=expected:
        part.unlink()
        report(offset,size,0,'integrity failure')
        raise ValueError('integrity failure')
    os.replace(part,dest)
    report(offset,size,0,'verified')
