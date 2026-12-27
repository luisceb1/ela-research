import os,csv,pathlib,subprocess,struct,re,concurrent.futures as cf,hashlib,time,random
from pathlib import Path
V=os.environ.get('VDB','vdb-dump');S=1_000_000;T=Path('cache');T.mkdir(exist_ok=True);O=Path('out');O.mkdir(exist_ok=True)
subprocess.run(['sha256sum','--quiet','-c','fixed.sha256','protocol.sha256'],check=True)
order=['TARDBP','Scramble','FUS','SFPQ','Untreated']
runs=[(r['run_accession'],'PRJNA1537506',r['line'],r['arm'],int(r['read_count']),101) for r in csv.DictReader(open('design.tsv'),delimiter='\t')]
runs.sort(key=lambda r:(order.index(r[3])//2,r[2],r[0]));assert len(runs)==80
def get(r):
 run,proj,t,arm,n,w=r
 dest=O/(run+'.matches')
 if dest.exists():return
 url='https://sra-pub-run-odp.s3.amazonaws.com/sra/'+run+'/'+run
 path=T/(run+'.sra');fd=os.open(path,os.O_RDWR|os.O_CREAT,0o600)
 def part(z):
  a,k=z
  if a and (O/(run+'.sha256')).exists():
   for l in (O/(run+'.sha256')).read_text().splitlines():
    _,p,b,h=l.split()
    if int(p)==a and int(b)==k and hashlib.sha256(os.pread(fd,k,a)).hexdigest()==h:return l+'\n'
  header=T/(run+'.'+str(a)+'.hdr')
  for i in range(7):
   p=subprocess.run(['curl','-fsSL','--max-time','90','--connect-timeout','18','--range',f'{a}-{a+k-1}','--max-filesize',str(k),'-D',str(header),url],capture_output=True)
   if p.returncode==0 and len(p.stdout)==k and 'content-range: bytes '+str(a)+'-'+str(a+k-1)+'/' in header.read_text().lower():break
   if i>=2:print(run,a,p.stderr[-85:],flush=True)
   time.sleep(min(2**i,20)+random.random())
  else:raise ValueError(run,a)
  assert os.pwrite(fd,p.stdout,a)==k;header.unlink()
  return f'{run}\t{a}\t{k}\t{hashlib.sha256(p.stdout).hexdigest()}\n'
 init=part((0,16777216));b=os.pread(fd,1048576,0)
 assert b.startswith(b'NCBI.sra')
 offset=struct.unpack_from('<Q',b,16)[0]
 m=re.findall(rb'\x04\x00READ.{1,55}?\x04\x00data.{12}\x02(.{16})',b[:offset],re.S)
 assert len(m)==1,(run,m)
 pos,l=struct.unpack('<QQ',m[0]);pos+=offset
 os.ftruncate(fd,pos+l)
 K=16*1024**2;d=int(os.environ.get("BLOCKS","5"))*K;assert d*2<l
 with cf.ThreadPoolExecutor(int(os.environ.get('CHUNKS','6'))) as pool:
  lines=list(pool.map(part,[(a,K) for base in (pos,pos+l-d) for a in range(base,base+d,K)]))
 os.close(fd)
 (O/(run+'.sha256')).write_text(init+''.join(lines))
 with open(path,'rb') as f:
  for line in [init]+lines:
   _,a,k,h=line.split();f.seek(int(a));assert hashlib.sha256(f.read(int(k))).hexdigest()==h
 q=T/(run+'.tmp')
 with open(q,'w') as f:
  for spot in [1,S,n-S+1,n]:
   test=subprocess.run([V,'-T','SEQUENCE','-C','READ','-R',str(spot),'-f','tab',str(path)],capture_output=True,check=True)
   assert len(test.stdout.strip())==2*w,(run,test.stderr[:200])
  for start in [1,n-S+1]:
   v=subprocess.Popen([V,'-T','SEQUENCE','-C','READ','-R',f'{start}-{start+S-1}','-f','tab',str(path)],stdout=subprocess.PIPE)
   y=subprocess.Popen(['./paired',run,str(w),str(S),str(start)],stdin=v.stdout,stdout=f);v.stdout.close()
   assert y.wait()==0 and v.wait()==0,run
 q.rename(dest);path.unlink();print(time.strftime('%T'),run,'OK',flush=True)
if __name__=='__main__':
 with open(O/'raw_design.tsv','w') as f:
  print('run','study','title','case','n','length',sep='\t',file=f)
  for r in runs:print(*r,sep='\t',file=f)
 with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','3'))) as pool:
  jobs=[pool.submit(get,r) for r in runs]
  for j in cf.as_completed(jobs):
   if j.exception():print('failed',repr(j.exception()),flush=True)
 assert all((O/(r[0]+'.matches')).exists() for r in runs)
