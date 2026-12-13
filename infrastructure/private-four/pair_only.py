import os,csv,hashlib,time,sys,json,threading,traceback,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import package,ranges
os.chdir(Path(__file__).resolve().parent)
os.umask(0o077)
out=Path('output')
out.mkdir(exist_ok=True)
lock=threading.Lock()
recipient=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ.pop('RECIPIENT')))
def log(*args):
    with lock:
        with (out/'transfer.jsonl').open('a') as f:
            print(json.dumps([time.time(),*args]),file=f)
        package.save(out,recipient)
        Path('sealed.bin').replace('checkpoint.bin')
def transfer(i):
    dest='mate%d.gz'%(i+1)
    url,size,md=[row[x].split(';')[i] for x in ('fastq_ftp','fastq_bytes','fastq_md5')]
    limit=int(size)*percent//100 if percent else 1048576
    try:
        ranges.fetch('https://'+url,dest,size,md,lambda *a:log(i,*a),stop=limit)
        if percent==100:
            subprocess.run(['gzip','-t',dest],check=True,timeout=600)
            log(i,'gzip OK',Path(dest).stat().st_size,md)
    except Exception:
        log(i,traceback.format_exc())
        raise
percent=int(sys.argv[1])
log('start',percent)
if percent==0:Path('deadline').write_text(str(time.time()+325*60))
import signal
signal.alarm(max(1,int(float(Path('deadline').read_text())-time.time())))
if percent==0:
    raw=os.environ.pop('PRIVATE_MANIFEST')
    canonical='\n'.join(' '.join(line.split()) for line in raw.strip().splitlines())
    if hashlib.sha256(canonical.encode()).hexdigest()!='7224d0e27766ceed9e0e91b71f733631edf1986f8e9a9abee6aff40b62f0661f':
        raise ValueError('Snapshot mismatch')
    package.prepare(raw)
with open('pilot.csv') as f:row=next(csv.DictReader(f))
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(transfer,[0,1]))
log('completed',percent)
