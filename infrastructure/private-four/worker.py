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
 print('Download',p,round(time.monotonic()),flush=True)
 for attempt in range(3):
  try:
   run('curl','-fsSL','--connect-timeout','20','--max-time','1200','-C','-',url,'-o',p,timeout=1230)
   break
  except subprocess.CalledProcessError as e:
   if attempt==2:raise
   if e.returncode in (33,36):Path(p).unlink(missing_ok=True)
   time.sleep(5)
 if (size and os.stat(p).st_size!=int(size)) or digest(p,alg)!=md:raise ValueError('checksum '+str(p))
def main():
 start=time.monotonic()
 assert shutil.disk_usage('.').free>120*10**9
 rows=list(csv.DictReader(open('pilot.csv')))
 assert len(rows)==4 and len(set(r['run_accession'] for r in rows))==4
 download('https://raw.githubusercontent.com/alexdobin/STAR/2.7.11b/bin/Linux_x86_64_static/STAR','STAR','36e94b899a56b0ea5de5d65e722f55bc552b6713bd2d1e83a5c2abbd06c9881a',alg='sha256')
 os.chmod('STAR',0o700)
 download('https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz','hg38.fa.gz','1c9dcaddfa41027f17cd8f7a82c7293b')
 run('gzip','-d','hg38.fa.gz')
 Path('index').mkdir()
 print('Indexing',flush=True)
 run('./STAR','--runMode','genomeGenerate','--runThreadN',14,'--genomeDir','index','--genomeFastaFiles','hg38.fa','--limitGenomeGenerateRAM',56000000000,timeout=7200)
 print('Index ready',round(time.monotonic()-start),flush=True)
 for r in rows:
  k=r['run_accession'];begin=time.monotonic()
  files=['mate1.gz','mate2.gz']
  for i,p in enumerate(files):
   url,size,md=[r[x].split(';')[i] for x in ('fastq_ftp','fastq_bytes','fastq_md5')]
   assert url.startswith('ftp.sra.ebi.ac.uk/vol1/fastq/') and url.endswith(k+'_'+str(i+1)+'.fastq.gz')
   download('https://'+url,p,md,size)
  ready=time.monotonic()
  print('Aligning',flush=True)
  run('./STAR','--runThreadN',14,'--genomeDir','index','--readFilesIn',*files,'--readFilesCommand','zcat','--outSAMtype','None','--outSJfilterReads','All','--outFileNamePrefix','align.')
  info=Path('align.Log.final.out').read_text()
  n=int(next(s.split('|')[1] for s in info.splitlines() if 'Number of input reads' in s))
  if n!=int(float(r['read_count'])):raise ValueError('input count mismatch')
  data={}
  tmp=Path(k+'.part');tmp.mkdir()
  with open('align.SJ.out.tab','rb') as src,gzip.open(tmp/'SJ.out.tab.gz','wb') as dst:shutil.copyfileobj(src,dst)
  (tmp/'Log.final.out').write_text(info)
  (tmp/'summary.json').write_text(json.dumps(dict(run=k,pairs=n,download_s=ready-begin,alignment_s=time.monotonic()-ready,index_s=begin-start if r==rows[0] else None,targets=data,sha256=digest(tmp/'SJ.out.tab.gz')),indent=2))
  tmp.rename(k)
  for p in files:os.remove(p)
  print('Verified',flush=True)
if __name__=='__main__':main()
