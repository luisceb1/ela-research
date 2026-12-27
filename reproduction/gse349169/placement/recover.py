import os,csv,pathlib,subprocess,struct,re,concurrent.futures as cf,hashlib,time,random
from pathlib import Path
V=os.environ.get('VDB','vdb-dump');S=1_000_000;T=Path('cache');T.mkdir(exist_ok=True);O=Path('scratch');O.mkdir(exist_ok=True)
subprocess.run(['sha256sum','--quiet','-c','fixed.sha256'],check=True)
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
 K=16*1024**2
 spans=[(a,min(K,pos+l-a)) for a in range(pos,pos+l,K)]
 with cf.ThreadPoolExecutor(int(os.environ.get('CHUNKS','4'))) as pool:
  lines=list(pool.map(part,spans))
 os.close(fd)
 (O/(run+'.sha256')).write_text(init+''.join(lines))
 with open(path,'rb') as f:
  for line in [init]+lines:
   _,a,k,h=line.split();f.seek(int(a));assert hashlib.sha256(f.read(int(k))).hexdigest()==h
  assert sum(int(x.split()[2]) for x in lines)==l
  for line in (Path('baseline')/(run+'.sha256')).read_text().splitlines():
   _,a,k,h=line.split();f.seek(int(a));assert hashlib.sha256(f.read(int(k))).hexdigest()==h
 q=T/(run+'.tmp')
 with open(q,'w') as f:
  v=subprocess.Popen([V,'-T','SEQUENCE','-C','READ','-R',f'1-{n}','-f','tab',str(path)],stdout=subprocess.PIPE)
  y=subprocess.Popen(['./paired',run,str(w),str(n),'1'],stdin=v.stdout,stdout=f);v.stdout.close()
  assert y.wait()==0 and v.wait()==0,run
 ledger={d['run']:d['sha256_of_block_ledger'] for d in csv.DictReader(open('inputs/ledger.tsv'),delimiter='\t')}
 assert hashlib.sha256((O/(run+'.sha256')).read_bytes()).hexdigest()==ledger[run]
 ids=sorted({int(z[1]) for z in (line.split() for line in q.read_text().splitlines()) if z[2] in ('AL','AR','AB') and int(z[3])>=16})
 assert ids
 reads=subprocess.check_output([V,'-T','SEQUENCE','-C','READ','-R',','.join(map(str,ids)),'-f','tab',str(path)]).decode().splitlines()
 assert len(ids)==len(reads) and all(len(s)==202 for s in reads)
 with open(O/(run+'.reads'),'w') as f:
  for i,s in zip(ids,reads):print(i,s,file=f)
 q.rename(dest);path.unlink();print(time.strftime('%T'),run,'OK',flush=True)
runs=[r for r in runs if r[3]=='TARDBP']
assert len(runs)==16
if __name__=='__main__':
 with open(O/'raw_design.tsv','w') as f:
  print('run','study','title','case','n','length',sep='\t',file=f)
  for r in runs:print(*r,sep='\t',file=f)
 with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','3'))) as pool:
  jobs=[pool.submit(get,r) for r in runs]
  for j in cf.as_completed(jobs):
   if j.exception():print('failed',repr(j.exception()),flush=True)
 assert all((O/(r[0]+'.matches')).exists() for r in runs)
