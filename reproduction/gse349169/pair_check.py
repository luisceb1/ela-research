"""Post hoc internal sequence comparison of primary double-edge pairs. No raw sequences or ordinals are exported."""
import concurrent.futures as cf
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
from collections import defaultdict, Counter

from aggregate import RUNS, segment, write

V=os.environ.get('VDB','vdb-dump')
K=16*1024**2
ref=json.loads(Path('ref/chr16_70271810.json').read_text())
assert ref['chrom']=='chr16' and ref['genome']=='hg38'
def genomic(a,b):
    return ref['dna'][a-1-ref['start']:b-ref['start']].upper()
left=genomic(70271889,70271972)
middle=genomic(70272796,70272882)
right=genomic(70276486,70276631)
assert (len(left),len(middle),len(right))==(84,87,146)
target=left+middle+right


def fetch(run,a,n):
    url='https://sra-pub-run-odp.s3.amazonaws.com/sra/'+run+'/'+run
    import time
    for attempt in range(8):
        result=subprocess.run(['curl','-fsSL','--max-time','120','--range',f'{a}-{a+n-1}',
            '--max-filesize',str(n),'-D','-',url],capture_output=True)
        if result.returncode==0 and len(result.stdout)>n:
            hdr=result.stdout[:-n].lower()
            if f'content-range: bytes {a}-{a+n-1}/'.encode() in hdr:
                return result.stdout[-n:]
        time.sleep(min(2**attempt,15))
    raise RuntimeError(f'Cannot verify byte range of {run}')


def check_run(run,total,spots):
    ledger=[line.split() for line in Path('scratch',run+'.sha256').read_text().splitlines()]
    old={int(a):h for r,a,n,h in ledger}
    header=fetch(run,0,K)
    assert hashlib.sha256(header).hexdigest()==old[0]
    base=struct.unpack_from('<Q',header,16)[0]
    cols={}
    for m in re.finditer(rb'[^A-Z_][\x00]([A-Z_]{2,18}).{0,55}?\x04\x00data.{12}\x02(.{16})',header[:base],re.S):
        pos,length=struct.unpack('<QQ',m[2])
        cols[m[1].decode()]=(pos+base,length)
    blocks=set()
    for col in ('READ','ORIGINAL_QUALITY'):
        start,length=cols[col]
        for spot in spots:
            block=int(length*(spot-1)/total/K)
            for i in range(max(0,block-2),block+3):
                if i*K<length:
                    blocks.add((start+i*K,min(K,length-i*K),col))
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/(run+'.sra')
        with path.open('wb') as f,cf.ThreadPoolExecutor(5) as pool:
            f.truncate(max(a+n for a,n in cols.values()))
            f.seek(0)
            f.write(header)
            for (a,n,col),b in zip(sorted(blocks),pool.map(lambda t:fetch(run,*t[:2]),sorted(blocks))):
                if col=='READ':
                    assert hashlib.sha256(b).hexdigest()==old[a]
                f.seek(a)
                f.write(b)
        for spot in spots:
            def read(name):
                return subprocess.check_output([V,'-T','SEQUENCE','-C',name,'-R',str(spot),'-f','tab',str(path)]).decode().strip()
            s=read('READ')
            q=list(map(int,re.findall('[0-9]+',read('QUALITY'))))
            assert len(s)==len(q)==202
            yield spot,s,q


def fit(t,x):
    return min((sum(a!=b for a,b in zip(u,t[j:j+101])),j,st)
               for st,u in [('+',x),('-',x.translate(str.maketrans('ACGT','TGCA'))[::-1])]
               for j in range(len(t)-100))


def main():
    obs=[]
    for d in RUNS:
        if d['arm'] not in ['Scramble','TARDBP']:
            continue
        run=d['run_accession']
        n=int(d['read_count'])
        hits=defaultdict(set)
        for line in Path('scratch',run+'.matches').read_text().splitlines():
            key,spot,event,v,mate=line.split()
            assert key==run
            if int(v)>=16 and event in ('AL','AR'):
                hits[event].add(int(spot))
        spots=sorted(hits['AL'] & hits['AR'])
        if not spots:
            continue
        for spot,s,q in check_run(run,n,spots):
            fits=[fit(target,s[i:i+101]) for i in (0,101)]
            (a,u,t),(b,v,w)=fits
            overlap=max(0,101-abs(v-u))
            covers=min(u,v)<=84 and max(u,v)+101>=171 and overlap>0
            exact=a+b==0 and covers and t=='+' and w=='-'
            obs.append((d['line'],d['arm'],segment(spot,n),s,a+b,int(exact),overlap,min(q)))
            print(d['line'],segment(spot,n),'exact',exact,'overlap',overlap,'minQ',min(q),flush=True)
    byseq=Counter(o[3] for o in obs)
    groups=defaultdict(list)
    for o in obs:
        groups[o[:2]].append(o)
    rows=[]
    for (line,arm),l in sorted(groups.items()):
        rows.append([line,arm,len(l),sum(t[2]=='interior' for t in l),sum(t[5] for t in l),
                     len({t[3] for t in l}),sum(byseq[t[3]]>1 for t in l),min(t[7] for t in l)])
    write('results/pair_check.tsv','line arm pairs interior exact_cover distinct_sequences pairs_with_repeat_any_line min_Q',rows)
    write('results/pair_summary.tsv','pairs distinct_sequences largest_cluster cross_line_clusters',[[len(obs),len(byseq),max(byseq.values()),sum(len({r[0] for r in obs if r[3]==s})>1 for s in byseq)]])
    print('Pairs',len(obs),'distinct paired strings',len(byseq),'multiplicities',sorted(byseq.values()))


if __name__=='__main__':
    main()
