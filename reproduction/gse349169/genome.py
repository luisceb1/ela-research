from pathlib import Path
import subprocess as sp,concurrent.futures as cf,hashlib
url='https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz'
size=983659424;k=16*1024**2
def part(i):
 f=Path('cache')/('genome'+str(i))
 n=min(size-i,k)
 if f.exists() and f.stat().st_size==n:return f
 sp.run(['curl','-fsSL','--retry','4','--max-time','160','--range',f'{i}-{i+n-1}','--max-filesize',str(n),url,'-o',str(f)],check=True)
 assert f.stat().st_size==n
 return f
Path('cache').mkdir(exist_ok=True)
with cf.ThreadPoolExecutor(5) as pool,open('hg38.fa.gz','wb') as out:
 for f in pool.map(part,range(0,size,k)):out.write(f.read_bytes())
with open('hg38.fa.gz','rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='c1dd87068c254eb53d944f71e51d1311964fce8de24d6fc0effc9c61c01527d4'
print('hg38 OK')
