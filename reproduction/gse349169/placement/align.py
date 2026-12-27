"""Recount prior positives and create temporary paired FASTA inputs for HISAT2."""
from pathlib import Path
import csv
import hashlib
import os
import subprocess as sp
from collections import Counter, defaultdict

TMP=Path("scratch")
OUT=Path("placement/output")
KEYS=('AL','AR','AB')


def load(p):
    with open(p) as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write(p,rows):
    with open(OUT/p,'w',newline='') as f:
        t=csv.DictWriter(f, fieldnames=rows[0],delimiter='\t',lineterminator='\n')
        t.writeheader()
        t.writerows(rows)


def rc(x):
    return x.translate(str.maketrans('ACGT','TGCA'))[::-1]


def recover():
    sig={r[0]:r[1][-16:]+r[2][:16] for r in (v.split() for v in Path('junctions.tsv').read_text().splitlines()) if r[0] in KEYS}
    prior=load('inputs/junctions.tsv')+load('inputs/interior.tsv')
    old={r['run']:r['sha256_of_block_ledger'] for r in load('inputs/ledger.tsv')}
    records={}
    evidence=[]
    for d in load('design.tsv'):
        if d['arm']!='TARDBP':continue
        run=d['run_accession']
        assert hashlib.sha256((TMP/(run+'.sha256')).read_bytes()).hexdigest()==old[run]
        cells=defaultdict(set)
        for line in (TMP/(run+'.matches')).read_text().splitlines():
            key,i,g,anchor,side=line.split()
            assert key==run
            if int(anchor)>=16 and g in KEYS:
                cells[i].add(g)
        pairs=dict(line.split() for line in (TMP/(run+'.reads')).read_text().splitlines())
        assert set(pairs)==set(cells)
        counts=Counter()
        for i,s in pairs.items():
            n=int(d['read_count'])
            part='first' if int(i)<=1000000 else 'last' if int(i)>n-1000000 else 'interior'
            assert len(s)==202 and set(s)<=set('ACGTN')
            e={g for g,v in sig.items() if any(v in x or rc(v) in x for x in [s[:101],s[101:]])}
            assert e==cells[i] and ('AB' not in e or len(e)==1)
            for k in e:counts[part,k]+=1
            if len(e)==2:counts[part,'both']+=1
            records['p%04d'%len(records)]=dict(line=d['line'],arm='canonical' if 'AB' in e else 'candidate',
                seq=s,events=e,run=run,part=part)
        rows=[r for r in prior if r['run']==run and int(r['anchor'])==16]
        assert len(rows)==3
        for r in rows:
            for k in KEYS+('both',):assert int(r[k])==counts[r['part'],k]
        evidence.append(dict(run=run,line=d['line'],**{k:sum(int(t[k]) for t in rows) for k in (*KEYS,'both')}))
    assert Counter(r['arm'] for r in records.values())=={'candidate':30,'canonical':468}
    assert len(evidence)==16
    write('recovery.tsv',evidence)
    return records


def run():
    data=recover()
    for i in [0,1]:
        with open(TMP/f'R{i+1}.fa','w') as f:
            for key,r in data.items():print('>'+key,r['seq'][101*i:101*(i+1)],sep='\n',file=f)
    idx=os.environ.get('IDX','grch38/genome')
    hisat=os.environ.get('HISAT','hisat2')
    ss=TMP/'hint.tsv'
    # HISAT2 splice site coordinates are the 0-based flanking exon bases.
    with ss.open('w') as f:
        for r in load('events.tsv'):
            if r['name'] in KEYS:print('16',int(r['start'])-2,int(r['end']),'-',file=f,sep='\t')
    for mode,options in [('blind',[]),('hinted',['--known-splicesite-infile',str(ss)])]:
        args=[hisat,'-x',idx,'-p','2','--seed','0','--no-temp-splicesite','--no-mixed',
              '--no-discordant','--reorder','-k','10','-f','-1',str(TMP/'R1.fa'),'-2',str(TMP/'R2.fa'),
              '-S',str(TMP/(mode+'.sam'))]+options
        sp.run(args,check=True)
    print('All 498 pairs recovered and aligned or explicitly unaligned.')


if __name__=='__main__':run()
