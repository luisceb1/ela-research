"""Cross-check every sample, paired contrast and omission using a separate calculation."""
import csv
from collections import Counter
from fractions import Fraction
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean
import sys


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter='\t'))


def close(x,y):
    assert (x=='' if y is None else isclose(float(x), float(y), rel_tol=5e-10, abs_tol=1e-12)), (x,y)


def permutations(row, x, y, sign):
    values=[]
    for mask in range(16):
        switched=[(a,b) if mask & (1<<j) else (b,a) for j,(a,b) in enumerate(zip(x,y))]
        values.append(sum(a-b for a,b in switched))
    assert int(row['perm_dir'])==sum(sign*v>=sign*values[0] for v in values)
    assert int(row['perm_two'])==sum(abs(v)>=abs(values[0]) for v in values)


pilot='--pilot' in sys.argv
design=load('design.tsv')
links={r['run_accession']:(r['line'],r['arm']) for r in design}
lines=sorted(set(l for l,a in links.values()))
assert len(lines)==4 and len(links)==80 and set(Counter(links.values()).values())=={4}
counts=load('inputs/junctions.tsv')
if not pilot:
    counts+=load('inputs/interior.tsv')
    logs=load('inputs/ledger.tsv')
    assert len(logs)==80 and {r['run'] for r in logs}==set(links)
    assert all(len(bytes.fromhex(r['sha256_of_block_ledger']))==32 for r in logs)
rows=load('results/samples.tsv')
cols='AL AR AB both S0 SB A B B2 D pairs'.split()
samples={}
for r in rows:
    seg,w,l,a=[r[k] for k in ['segment','anchor','line','arm']]
    key=(seg,w,l,a)
    assert key not in samples
    parts={'boundary':['first','last'],'full':['first','interior','last']}.get(seg,[seg])
    rr=[v for v in counts if links[v['run']]==(l,a) and v['part'] in parts and v['anchor']==w]
    assert len(rr)==len(parts)*4
    t={k:sum(int(v[k]) for v in rr) for k in cols}
    samples[key]=t
    for k in cols:
        assert int(r[k])==t[k]
    E=t['AL']+t['AR']
    assert int(r['distinct'])==E-t['both']
    assert int(r['SYNE_adequate'])==(min(t['A'],t['B']+t['B2'],t['D'])>0)
    assert int(r['adequate'])==(t['AB']>=100 and t['SB']>=30)
    assert int(r['bilateral'])==(int(r['adequate']) and min(t['AL'],t['AR'])>=2)
    close(r['VF'],Fraction(E,E+2*t['AB']) if E+t['AB'] else None)
    close(r['ST_fraction'],Fraction(t['S0'],t['S0']+t['SB']))

amounts=dict(boundary=160_000_000,first=80_000_000,last=80_000_000)
if not pilot:
    amounts.update(interior=1_188_939_856,full=1_348_939_856)
for (seg,n),w in product(amounts.items(),['12','16']):
    selected=[r for r in rows if r['anchor']==w and r['segment']==seg]
    assert len(selected)==20 and sum(int(r['pairs']) for r in selected)==n
assert len(samples)==len(amounts)*40

contrasts=load('results/contrasts.tsv')
assert len(contrasts)==len(amounts)*28
for r in contrasts:
    seg,w,a,c=[r[k] for k in ['segment','anchor','arm','control']]
    drop=int(r['drop_both'])
    ctrl,arm=[[samples[seg,w,l,label] for l in lines] for label in [c,a]]
    ok=sum(min(u['AB'],v['AB'])>=100 and min(u['SB'],v['SB'])>=30 for u,v in zip(ctrl,arm))
    rises=sum(u['S0']*v['SB'] < v['S0']*u['SB'] for u,v in zip(ctrl,arm))
    assert int(r['STMN2_up'])==rises and int(r['eligible'])==ok
    bilateral=[v['AB']>=100 and v['SB']>=30 and v['AL']-drop*v['both']>=2 and v['AR']-drop*v['both']>=2 for v in arm]
    assert int(r['treated_bilateral'])==sum(bilateral)
    primary=(a,c)==('TARDBP','Scramble')
    if ok<4 or (primary and rises<4):
        assert r['decision']==('coverage' if ok<4 else 'control_failed')
        assert not any(r[k] for k in ['delta','bilateral_up','perm_dir','perm_two']+['omit_'+l for l in lines])
        continue
    def vf(t):
        m=Fraction(t['AL']+t['AR'],2)-drop*t['both']
        return m/(m+t['AB'])
    x,y=[[vf(t) for t in group] for group in [ctrl,arm]]
    close(r['delta'],mean(y)-mean(x))
    permutations(r,x,y,1)
    up=sum(b and j>i for b,i,j in zip(bilateral,x,y))
    assert int(r['bilateral_up'])==up
    kept=[]
    for i,line in enumerate(lines):
        kept.append(mean(y[:i]+y[i+1:])-mean(x[:i]+x[i+1:]))
        close(r['omit_'+line],kept[-1])
    decision='passes' if min(kept)>0 and up>=3 and mean(y)>mean(x) else 'not_met'
    assert r['decision']==(decision if primary else 'descriptive')

ex=load('inputs/expression.tsv')
effects=load('results/expression.tsv')
assert len(effects)==147
for r in effects:
    col=r['gene']+'_'+r['method']
    sign=1 if r['gene']=='RP5' else -1
    def hits(l,a):
        return sum(int(v[col]) for v in ex if links[v['run']]==(l,a) and r['segment'] in ('both',v['part']))
    x,y=[[hits(l,a) for l in lines] for a in [r['control'],r['arm']]]
    assert int(r['hits_control'])==sum(x) and int(r['hits_arm'])==sum(y)
    assert int(r['same_direction'])==sum(sign*(v-u)>0 for u,v in zip(x,y))
    close(r['ratio'],Fraction(sum(y),sum(x)))
    permutations(r,x,y,sign)
    for i,l in enumerate(lines):
        close(r['omit_'+l],Fraction(sum(y)-y[i],sum(x)-x[i]))

matrix=load('inputs/matrix.tsv')
for r in load('inputs/matrix_effects.tsv'):
    g=r['gene']
    ctrl,arm=[[u for u in matrix if u['arm']==label] for label in ['Scramble',r['arm']]]
    for field,d in [('R','MR'),('CPM','total')]:
        u,v=[mean(float(t[g])/float(t[d]) for t in group) for group in [ctrl,arm]]
        close(r[field],v/u)
print('Verified',len(rows),'samples across filters,',len(contrasts),'junction contrasts,',len(effects),'expression contrasts.')
