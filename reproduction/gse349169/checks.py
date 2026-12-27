"""Reconcile the published numerical claims with full-run aggregate outputs."""
from analyse import load
import math

samples=load('results/samples.tsv')
def select(arm,segment='full',anchor=16):
    return [t for t in samples if (t['arm'],t['segment'],int(t['anchor']))==(arm,segment,anchor)]

def counts(arm,segment='full'):
    t=select(arm,segment)
    assert len(t)==4
    return tuple(sum(int(row[k]) for row in t) for k in ['pairs','AL','AR','both','distinct'])

assert counts('TARDBP')==(269156493,20,15,5,30)
assert counts('Scramble')==(259728404,0,0,0,0)
for name,n in [('FUS',274253517),('SFPQ',267206424),('Untreated',278595018)]:
    assert counts(name)==(n,0,0,0,0)
    assert sum(int(t['adequate']) for t in select(name))==3
assert counts('TARDBP','interior')==(237156493,17,14,4,27)
assert counts('Scramble','interior')==(227728404,0,0,0,0)
assert [int(t['AB']) for t in select('TARDBP')]==[137,99,122,110]
assert [int(t['AB']) for t in select('Scramble')]==[131,126,110,136]
assert [int(t['both']) for t in select('TARDBP')]==[1,2,0,2]
assert [int(t['distinct']) for t in select('TARDBP')]==[11,4,11,4]
assert sum(int(t['SYNE_adequate']) for t in select('TARDBP'))<4
assert all(float(t['ST_fraction'])>float(c['ST_fraction']) for t,c in zip(select('TARDBP'),select('Scramble')))
primary={(t['segment'],int(t['anchor']),int(t['drop_both'])):t for t in load('results/contrasts.tsv') if t['arm']=='TARDBP' and t['control']=='Scramble'}
assert primary['full',16,0]['eligible']=='3' and primary['full',16,0]['delta']==''
assert primary['interior',16,0]['eligible']=='1' and primary['interior',12,0]['eligible']=='3'
assert primary['full',12,0]['decision']=='passes' and primary['full',12,1]['decision']=='not_met'
assert math.isclose(float(primary['full',12,0]['delta']),0.0392388451444,abs_tol=1e-10)
literal=load('results/literal.tsv')
assert len(literal)==4 and all(t['primary_AB']==t['literal_AB'] for t in literal)
assert sum(int(t['pairs']) for t in literal)==67949154
assert sum(int(t['literal_AB']) for t in literal)==99
review=load('results/pair_check.tsv')
assert sum(int(t['exact_cover']) for t in review)==5
assert sum(int(t['distinct_sequences']) for t in review)==4
assert sum(int(t['interior']) for t in review)==4
assert load('results/pair_summary.tsv')==[dict(pairs='5',distinct_sequences='4',largest_cluster='2',cross_line_clusters='0')]
print('Primary outcomes and follow-up checks agree.')
