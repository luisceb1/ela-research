"""Post hoc check of the near-threshold canonical count by literal string search."""
from aggregate import RUNS, write
from pair_check import fetch, genomic, V
import hashlib
import concurrent.futures as cf
import subprocess
import tempfile
from pathlib import Path


def check(d):
    run=d['run_accession']
    ledger=[line.split() for line in Path('scratch',run+'.sha256').read_text().splitlines()]
    direct=genomic(70271957,70271972)+genomic(70276486,70276501)
    reverse=direct.translate(str.maketrans('ACGT','TGCA'))[::-1]
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/(run+'.sra')
        def block(row):
            key,a,n,h=row
            assert key==run
            b=fetch(run,int(a),int(n))
            assert hashlib.sha256(b).hexdigest()==h
            return int(a),b
        with path.open('wb') as f,cf.ThreadPoolExecutor(4) as pool:
            for a,b in pool.map(block,ledger):
                f.seek(a)
                f.write(b)
        n=int(d['read_count'])
        proc=subprocess.Popen([V,'-T','SEQUENCE','-C','READ','-R',f'1-{n}','-f','tab',str(path)],stdout=subprocess.PIPE)
        out=subprocess.check_output(['./literal',direct,reverse],stdin=proc.stdout).decode().splitlines()
        proc.stdout.close()
        assert proc.wait()==0 and out[-1]==f'total {n}'
        old=[]
        for line in Path('scratch',run+'.matches').read_text().splitlines():
            key,i,event,anchor,mate=line.split()
            if event=='AB' and int(anchor)>=16:
                old.append(i)
        assert old==out[:-1]
        print(run,n,len(old),'exact match',flush=True)
        return [run,n,len(old),len(out)-1]


if __name__=='__main__':
    runs=[r for r in RUNS if r['line']=='CTRL3' and r['arm']=='TARDBP']
    assert len(runs)==4
    with cf.ThreadPoolExecutor(2) as pool:
        rows=list(pool.map(check,runs))
    write('results/literal.tsv','run pairs primary_AB literal_AB',rows)
