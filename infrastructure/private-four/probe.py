import os,csv,subprocess,json,time,tempfile,hashlib
from pathlib import Path
import package
os.chdir(Path(__file__).parent)
os.umask(0o077)
key=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ.pop('RECIPIENT')))
package.prepare(os.environ.pop('PRIVATE_MANIFEST'))
row=next(csv.DictReader(open('pilot.csv')))
out=Path('output')
out.mkdir()
results=[]
def checkpoint():
 (out/'probe.json').write_text(json.dumps(results))
 package.save(out,key)
 Path('sealed.bin').replace('checkpoint.bin')
checkpoint()
for proto in ('https','ftp'):
 for i,url in enumerate(row['fastq_ftp'].split(';')):
  for offset in (0,1048576):
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'data'
    args=['curl','-fsS','--connect-timeout','6','--max-time','15','--range',f'{offset}-{offset+1048575}','--max-filesize','1048576','-o',str(p),'-w','%{response_code} %{speed_download} %{size_download}',proto+'://'+url]
    r=subprocess.run(args,capture_output=True,timeout=22)
    b=p.read_bytes() if p.exists() else b''
    results.append([proto,i,offset,r.returncode,r.stdout.decode(),r.stderr.decode()[-150:],b[:2].hex() if not offset else '',hashlib.sha256(b).hexdigest()[:10]])
    checkpoint()
    if r.returncode or len(b)!=1048576:break
