"""Download the HISAT2 GRCh38 genome-only index and check its digest."""
import concurrent.futures as cf
import hashlib
import os
import subprocess as sp
import time

url='https://genome-idx.s3.amazonaws.com/hisat/grch38_genome.tar.gz'
size=4210306865
block=16777216

def get(i):
    n=min(size-i,block)
    for j in range(8):
        result=sp.run(['curl','-fsSL','--max-time','120','--range',f'{i}-{i+n-1}',
                       '--max-filesize',str(n),'-D','-',url],capture_output=True)
        span=f'content-range: bytes {i}-{i+n-1}/{size}'.encode()
        if result.returncode==0 and span in result.stdout[:-n].lower():
            assert os.pwrite(out.fileno(),result.stdout[-n:],i)==n
            return
        time.sleep(min(2**j,15))
    raise RuntimeError(i)

with open('index.tar.gz','wb') as out, cf.ThreadPoolExecutor(12) as pool:
    list(pool.map(get,range(0,size,block)))
with open('index.tar.gz','rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='1bbb761c9e1b33eda3f6daf087dec08689b1df48efc4964581f9a3d39b863188'
print('Index OK')
