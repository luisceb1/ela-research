from concurrent.futures import ThreadPoolExecutor
import worker, ranges, tempfile, os, hashlib, gzip, threading
from pathlib import Path
from unittest.mock import patch
gate=threading.Barrier(2,timeout=10)
rows=[]
data={}
for n in range(3):
 k='sim'+str(n)
 names=[k+'_'+str(i)+'.fastq.gz' for i in (1,2)]
 for name in names:data[name]=gzip.compress(name.encode())
 rows.append(dict(run_accession=k,fastq_ftp=';'.join('ftp.sra.ebi.ac.uk/vol1/fastq/'+f for f in names),fastq_bytes=';'.join(str(len(data[f])) for f in names),fastq_md5=';'.join(hashlib.md5(data[f]).hexdigest() for f in names)))
def fake(url,name,size,md,report):
 gate.wait()
 payload=data[url.split('/')[-1]]
 assert len(payload)==int(size) and hashlib.md5(payload).hexdigest()==md
 Path(name).write_bytes(payload)
with tempfile.TemporaryDirectory() as d,patch.object(ranges,'fetch',side_effect=fake),ThreadPoolExecutor(max_workers=2) as pool:
 os.chdir(d)
 jobs=worker.schedule(pool,rows)
 for k,parts in jobs.items():
  for i,future in enumerate(parts,1):
   name,start,end=future.result()
   assert end>=start and gzip.decompress(Path(name).read_bytes()).decode()==k+'_'+str(i)+'.fastq.gz'
print('Three paired transfers tested')
