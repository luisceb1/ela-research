import os,csv,json,hashlib,time,sys,subprocess,traceback
from pathlib import Path

def md5(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'md5').hexdigest()

def acquire(row):
 import archive
 k=row['run_accession']
 url=f'https://sra-pub-run-odp.s3.amazonaws.com/sra/{k}/{k}'
 import re
 headers=subprocess.check_output(['curl','-fsSI','--retry','5','--max-time','30',url]).decode()
 size=int(re.search(r'(?im)^content-length: *(\d+)',headers).group(1))
 if not 0<size<3000000000:raise ValueError('size')
 path=Path(k+'.sra')
 step=32*1024**2
 with path.open('wb') as f:
  for start in range(0,size,step):
   f.write(archive.fetch(f'https://sra-pub-run-odp.s3.amazonaws.com/sra/{k}/{k}',start,min(start+step,size)-1,size))
 expected=md5(path)
 if path.stat().st_size!=size or hashlib.sha256(f'{k}:{size}:{expected}'.encode()).hexdigest() not in archive.PINS:raise ValueError('archive integrity')
 return expected

def split(stream,outputs,pairs):
 n=bases=0
 read=stream.readline
 while True:
  h=read()
  if not h:break
  for i,out in enumerate(outputs):
   if i:h=read()
   seq,plus,quality=read(),read(),read()
   if h[:1]!=b'@' or plus[:1]!=b'+' or len(seq)!=101 or len(quality)!=101 or not quality.endswith(b'\n'):raise ValueError(('invalid FASTQ',n,i))
   ident=h.split(None,1)[0].removesuffix(b'/1').removesuffix(b'/2')
   if not i:first=ident
   elif ident!=first:raise ValueError(('pair mismatch',n))
   bases+=len(seq)-1
   if out:out.write(h+seq+plus+quality)
  n+=1
 if n!=pairs or bases!=pairs*200:raise ValueError(('counts',n,bases,pairs))
 return n,bases

def convert(row,save=False):
 import contextlib
 k=row['run_accession']
 start=time.monotonic()
 with contextlib.ExitStack() as stack:
  outputs=[stack.enter_context(open(f'mate{i}.fq','wb',buffering=1048576)) if save else None for i in [1,2]]
  cmd=['fastq-dump','--split-spot','--skip-technical','--defline-seq','@$ac.$si/$ri','-Z','./'+k+'.sra']
  with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=1048576) as p:
   try:n,b=split(p.stdout,outputs,int(row['read_count']))
   except BaseException:
    p.kill()
    raise
   if p.wait()!=0:raise ValueError('fastq-dump failed')
 return dict(pairs=n,bases=b,seconds=round(time.monotonic()-start,2))

def main():
 import package
 os.chdir(Path(__file__).resolve().parent)
 os.umask(0o077)
 out=Path('output')
 out.mkdir(exist_ok=True)
 key=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT']))
 try:
  if sys.argv[1]=='download':
   raw=os.environ.pop('PRIVATE_MANIFEST')
   canonical='\n'.join(' '.join(line.split()) for line in raw.strip().splitlines())
   if hashlib.sha256(canonical.encode()).hexdigest()!='7224d0e27766ceed9e0e91b71f733631edf1986f8e9a9abee6aff40b62f0661f':raise ValueError('wrong manifest')
   package.prepare(raw)
   rows=list(csv.DictReader(open('pilot.csv')))
   from concurrent.futures import ThreadPoolExecutor
   import archive
   with ThreadPoolExecutor(max_workers=4) as pool:
    hashes=dict(zip([r['run_accession'] for r in rows],pool.map(acquire,rows)))
   Path('verified.json').write_text(json.dumps(hashes))
  else:
   row=next(csv.DictReader(open('pilot.csv')))
   result=convert(row)
   result['tool']=subprocess.check_output(['dpkg-query','-W','sra-toolkit'],text=True)
   (out/'conversion.json').write_text(json.dumps(result))
 except Exception:
  (out/'stage-error.txt').write_text(traceback.format_exc())
  raise
 finally:
  package.save(out,key)
  Path('sealed.bin').replace('checkpoint.bin')
if __name__=='__main__':main()
