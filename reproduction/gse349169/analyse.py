"""Reproduce the contrasts offline from aggregate SRA counts. Python 3.11+."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean
import csv
import hashlib
import sys

from aggregate import RUNS, KEYS

LINES = ['CTRL1', 'CTRL3', 'CTRL4', 'CTRL5']
ARMS = ['Scramble', 'TARDBP', 'FUS', 'SFPQ', 'Untreated']
DESIGN = {r['run_accession']:r for r in RUNS}
GROUPS = {(r['line'],r['arm']):r['library_name'] for r in RUNS}
PAIRS = [(a,'Scramble') for a in ARMS[1:]] + [('TARDBP',a) for a in ARMS[2:]]
assert set(GROUPS)==set(product(LINES,ARMS)) and len(set(GROUPS.values()))==20
assert set(Counter((r['line'],r['arm']) for r in RUNS).values())=={4}


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f,delimiter='\t'))


def write(name,rows):
    with open(Path('results')/(name+'.tsv'),'w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=rows[0].keys(),delimiter='\t',lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:format(v,'.12g') if isinstance(v,float) else v for k,v in row.items()})


def perm(d,sign=1):
    obs=sum(d)
    vals=[sum(i*j for i,j in zip(d,s)) for s in product([-1,1],repeat=4)]
    return dict(perm_dir=sum(sign*x>=sign*obs-1e-12 for x in vals),
                perm_two=sum(abs(x)>=abs(obs)-1e-12 for x in vals))


def validate():
    for line in Path('fixed.sha256').read_text().splitlines():
        h,p=line.split()
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    rows=load('PRJNA1537506.tsv')
    assert len(rows)==80 and {r['run_accession'] for r in rows}==set(DESIGN)
    for r in rows:
        d=DESIGN[r['run_accession']]
        assert d['library_name']==r['library_name'] and r['sample_title'].startswith(d['arm']+' ')
        assert d['line'] in r['sample_title'] and r['library_layout']=='PAIRED'
        assert d['read_count']==r['read_count'] and int(r['base_count'])==202*int(r['read_count'])


def expression():
    data=load('inputs/expression.tsv')
    assert len(data)==160 and {(v['run'],v['part']) for v in data}==set(product(DESIGN,['first','last']))
    out=[]
    for col in list(data[0])[2:]:
        gene,mode=col.split('_',1)
        sign=1 if gene=='RP5' else -1
        for part in ['both','first','last']:
            counts=Counter()
            for r in data:
                l=DESIGN[r['run']]
                if part=='both' or part==r['part']:
                    counts[l['line'],l['arm']]+=int(r[col])
            for a,c in PAIRS:
                x,y=[[counts[l,k] for l in LINES] for k in [c,a]]
                assert min(x+y)>0 if gene=='BEAN1' else all(i+j>0 for i,j in zip(x,y))
                changes=[b-u for u,b in zip(x,y)]
                omit=[(sum(y)-b)/(sum(x)-u) for u,b in zip(x,y)]
                out.append(dict(gene=gene,method=mode,segment=part,arm=a,control=c,
                    hits_control=sum(x),hits_arm=sum(y),ratio=sum(y)/sum(x),
                    same_direction=sum(sign*i>0 for i in changes),
                    **perm(changes,sign),**{'omit_'+k:v for k,v in zip(LINES,omit)}))
    write('expression',out)


def validate_counts(rows,parts):
    assert len(rows)==80*2*len(parts)
    assert {(r['run'],r['part'],int(r['anchor'])) for r in rows}==set(product(DESIGN,parts,[12,16]))
    table={}
    for r in rows:
        key=(r['run'],r['part'],int(r['anchor']))
        n=int(DESIGN[r['run']]['read_count'])
        assert int(r['pairs'])==(n-2_000_000 if r['part']=='interior' else 1_000_000)
        t={k:int(r[k]) for k in KEYS+['pairs','both']}
        assert min(t.values())>=0 and t['both']<=min(t['AL'],t['AR'])
        table[key]=t
    for run,p in product(DESIGN,parts):
        assert all(table[run,p,16][k]<=table[run,p,12][k] for k in KEYS+['both'])


def tally(rows,segment,w):
    groups=defaultdict(Counter)
    allowed={'boundary':{'first','last'},'full':{'first','last','interior'}}.get(segment,{segment})
    for r in rows:
        if int(r['anchor'])!=w or r['part'] not in allowed:
            continue
        d=DESIGN[r['run']]
        groups[d['line'],d['arm']].update({k:int(r[k]) for k in KEYS+['pairs','both']})
    assert set(groups)==set(GROUPS)
    return groups


def fraction(t,drop=False):
    edges=t['AL']+t['AR']-(2*t['both'] if drop else 0)
    den=edges+2*t['AB']
    return edges/den if den else None


def response(t):
    return t['S0']/(t['S0']+t['SB'])


def adequate(t):
    return t['AB']>=100 and t['SB']>=30


def bilateral(t,drop=False):
    return adequate(t) and min(t['AL'],t['AR'])-(t['both'] if drop else 0)>=2


def compare(g,segment,w,a,c,drop):
    xs,ys=[[g[l,label] for l in LINES] for label in [c,a]]
    response_up=sum(response(y)>response(x) for x,y in zip(xs,ys))
    ok=[adequate(x) and adequate(y) for x,y in zip(xs,ys)]
    ans=dict(segment=segment,anchor=w,drop_both=int(drop),arm=a,control=c,
             STMN2_up=response_up,eligible=sum(ok),treated_bilateral=sum(bilateral(t,drop) for t in ys),
             bilateral_up=None,delta=None,perm_dir=None,perm_two=None,
             **{'omit_'+l:None for l in LINES},decision='coverage')
    if not all(ok):
        return ans
    if a=='TARDBP' and c=='Scramble' and response_up!=4:
        ans['decision']='control_failed'
        return ans
    d=[fraction(y,drop)-fraction(x,drop) for x,y in zip(xs,ys)]
    omits=[mean(d[:i]+d[i+1:]) for i in range(4)]
    up=sum(bilateral(y,drop) and diff>0 for y,diff in zip(ys,d))
    ans.update(bilateral_up=up,delta=mean(d),**perm(d),**{'omit_'+l:v for l,v in zip(LINES,omits)})
    if a=='TARDBP' and c=='Scramble':
        ans['decision']='passes' if min(omits)>0 and mean(d)>0 and up>=3 else 'not_met'
    else:
        ans['decision']='descriptive'
    return ans


def main(pilot):
    validate()
    Path('results').mkdir(exist_ok=True)
    expression()
    data=load('inputs/junctions.tsv')
    validate_counts(data,['first','last'])
    segments=['boundary','first','last']
    if not pilot:
        interior=load('inputs/interior.tsv')
        validate_counts(interior,['interior'])
        data+=interior
        segments+=['interior','full']
    control=[]
    samples=[]
    contrasts=[]
    for segment,w in product(segments,[16,12]):
        g=tally(data,segment,w)
        for l in LINES:
            x,y=[response(g[l,a]) for a in ARMS[:2]]
            control.append(dict(segment=segment,anchor=w,line=l,Scramble=x,TARDBP=y,increased=int(y>x)))
        for (l,a),t in sorted(g.items()):
            samples.append(dict(segment=segment,anchor=w,line=l,arm=a,GSM=GROUPS[l,a],**t,
                distinct=t['AL']+t['AR']-t['both'],adequate=int(adequate(t)),
                bilateral=int(bilateral(t)),VF=fraction(t),ST_fraction=response(t),
                SYNE_adequate=int(t['A']>0 and t['B']+t['B2']>0 and t['D']>0)))
        for a,c in PAIRS:
            for drop in (False,True):
                contrasts.append(compare(g,segment,w,a,c,drop))
    write('control',control)
    write('samples',samples)
    write('contrasts',contrasts)
    for segment in segments:
        summary=[t for t in samples if t['segment']==segment and t['anchor']==16]
        print(segment, sum(r['pairs'] for r in summary), 'pairs')


if __name__=='__main__':
    main('--pilot' in sys.argv)
