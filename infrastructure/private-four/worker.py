import os,subprocess,csv,hashlib,time,json,shutil,gzip
from pathlib import Path
def run(*a,timeout=3600):
 subprocess.run(list(map(str,a)),check=True,timeout=timeout)
def digest(path,alg='sha256'):
 h=hashlib.new(alg)
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def download(url,p,md,size=None,alg='md5'):
 dest=Path(p)
 tmp=Path(p+'.partial')
 sources=[url]
 if url.startswith('https://ftp.sra.ebi.ac.uk/vol1/fastq/'):
  sources.append(url.replace('https://','ftp://',1))
 for attempt in range(5):
  source=sources[attempt%len(sources)]
  print('Download',p,attempt+1,source.split(':')[0],flush=True)
  tmp.unlink(missing_ok=True)
  try:
   run('curl','-fsSL','--proto','=https,ftp','--connect-timeout','20','--max-time','1200',
       '--speed-limit','10000','--speed-time','60',source,'-o',tmp,timeout=1220)
   actual=tmp.stat().st_size
   if size and actual!=int(size):raise ValueError(('bytes',actual,size))
   found=digest(tmp,alg)
   if found!=md:raise ValueError(('digest',found,md))
   tmp.replace(dest)
   return
  except (subprocess.SubprocessError,ValueError,OSError) as exc:
   print('Rejected',str(exc),flush=True)
   tmp.unlink(missing_ok=True)
   if attempt==4:raise
   time.sleep(5*2**attempt)

def pair(row,staged=False,report=None):
 for i,p in enumerate(['mate1.gz','mate2.gz']):
  url,size,md=[row[x].split(';')[i] for x in ('fastq_ftp','fastq_bytes','fastq_md5')]
  assert url.startswith('ftp.sra.ebi.ac.uk/vol1/fastq/') and url.endswith(row['run_accession']+'_'+str(i+1)+'.fastq.gz')
  if staged:
   if not Path(p).is_file():raise ValueError('Missing staged file '+p)
   if Path(p).stat().st_size!=int(size):raise ValueError('Staged size mismatch '+p)
   if digest(p,'md5')!=md:raise ValueError('Staged MD5 mismatch '+p)
   continue
  import ranges
  def progress(*args):
   print(p,*args,flush=True)
   if report:report(p,*args)
  ranges.fetch('https://'+url,p,size,md,progress)

def prefetch(row,i):
 import ranges
 started=time.monotonic()
 name=row['run_accession']+'_'+str(i+1)+'.gz'
 url,size,md=[row[x].split(';')[i] for x in ('fastq_ftp','fastq_bytes','fastq_md5')]
 assert url.endswith('/'+name.replace('.gz','.fastq.gz'))
 ranges.fetch('https://'+url,name,size,md,lambda *a:print(name,*a,flush=True))
 run('gzip','-t',name,timeout=600)
 return name,started,time.monotonic()

def schedule(pool,rows):
 return {r['run_accession']:[pool.submit(prefetch,r,i) for i in (0,1)] for r in rows}

def main():
 start=time.monotonic()
 assert shutil.disk_usage('.').free>120*10**9
 rows=list(csv.DictReader(open('pilot.csv')))
 assert len(rows)==18 and len(set(r['run_accession'] for r in rows))==18
 import sra_stage
 hashes=json.loads(Path('verified.json').read_text())
 def prepare(row):
  k=row['run_accession']
  while not Path(k+'.sra').is_file():time.sleep(5)
  if sra_stage.md5(k+'.sra')!=hashes[k]:raise ValueError('SRA transfer verification failed')
  return sra_stage.convert(row,True,k+'_')
 from concurrent.futures import ThreadPoolExecutor
 pool=ThreadPoolExecutor(max_workers=1)
 first=pool.submit(prepare,rows[0])
 index_start=time.monotonic()
 download('https://raw.githubusercontent.com/alexdobin/STAR/2.7.11b/bin/Linux_x86_64_static/STAR','STAR','36e94b899a56b0ea5de5d65e722f55bc552b6713bd2d1e83a5c2abbd06c9881a',alg='sha256')
 os.chmod('STAR',0o700)
 download('https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz','hg38.fa.gz','1c9dcaddfa41027f17cd8f7a82c7293b')
 run('gzip','-d','hg38.fa.gz')
 Path('index').mkdir()
 print('Indexing',flush=True)
 run('./STAR','--runMode','genomeGenerate','--runThreadN',14,'--genomeDir','index','--genomeFastaFiles','hg38.fa','--limitGenomeGenerateRAM',56000000000,timeout=7200)
 print('Index ready',round(time.monotonic()-start),flush=True)
 for i,r in enumerate(rows):
  k=r['run_accession'];begin=time.monotonic()
  files=[k+'_mate1.fq',k+'_mate2.fq']
  conversion=first.result()
  if i+1<len(rows):first=pool.submit(prepare,rows[i+1])
  elapsed=None
  ready=time.monotonic()
  print('Aligning',flush=True)
  run('./STAR','--runThreadN',14,'--genomeDir','index','--readFilesIn',*files,'--outSAMtype','None','--outSJfilterReads','All','--outFileNamePrefix','align.')
  info=Path('align.Log.final.out').read_text()
  n=int(next(s.split('|')[1] for s in info.splitlines() if 'Number of input reads' in s))
  if n!=int(float(r['read_count'])):raise ValueError('input count mismatch')
  data={}
  tmp=Path(k+'.part');tmp.mkdir()
  with open('align.SJ.out.tab','rb') as src,gzip.open(tmp/'SJ.out.tab.gz','wb') as dst:shutil.copyfileobj(src,dst)
  (tmp/'Log.final.out').write_text(info)
  (tmp/'summary.json').write_text(json.dumps(dict(run=k,pairs=n,conversion=conversion,download_s=elapsed,wait_s=ready-begin,alignment_s=time.monotonic()-ready,index_s=begin-index_start if r==rows[0] else None,targets=data,sha256=digest(tmp/'SJ.out.tab.gz')),indent=2))
  tmp.rename(k)
  for p in files:os.remove(p)
  print('Verified',flush=True)
if __name__=='__main__':main()



