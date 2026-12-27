"""Offline cross-checks against the parent data and manuscript numbers."""
from align import OUT,load
from bean import compare

def read(name):
    return load(OUT/(name+'.tsv'))

def ints(r,*keys):
    return tuple(int(r[k]) for k in keys)

def check():
    prior={r['line']:r for r in load('results/samples.tsv') if
           (r['segment'],r['anchor'],r['arm'])==('full','16','TARDBP')}
    runs=read('recovery')
    assert {r['run'] for r in runs}=={r['run_accession'] for r in load('design.tsv') if r['arm']=='TARDBP'}
    assert len(runs)==16 and len(prior)==4
    for line,p in prior.items():
        subset=[r for r in runs if r['line']==line]
        assert len(subset)==4
        for key in ('AL','AR','AB','both'):
            assert sum(int(r[key]) for r in subset)==int(p[key])
    assert [l for l,r in prior.items() if int(r['AB'])<100]==['CTRL3']
    rows=read('placements')
    assert len(rows)==20
    for r in rows+read('unclipped'):
        n,passed,unique,ends=ints(r,'n','passed','distinct_passed','endpoints')
        assert n>=passed>=max(unique,ends) and passed==int(r['anchored_16'])
        if r['arm']=='candidate':
            for suffix,target in [('passed',passed),('distinct',unique),('ends',ends)]:
                a,b,c=ints(r,'AL_'+suffix,'AR_'+suffix,'both_'+suffix)
                assert a+b-c==target and min(a,b)>=2
        else:assert int(r['AB_passed'])==passed
        if r['line']!='all' and r['mode']=='blind':
            assert n==int(prior[r['line']]['AB' if r['arm']=='canonical' else 'distinct'])
    for arm,values in [('candidate',(30,27,26,28)),('canonical',(468,438,388,421))]:
        a,b=[next(r for r in rows if (r['mode'],r['line'],r['arm'])==(m,'all',arm))
             for m in ['blind','hinted']]
        assert (*ints(a,'n','passed','distinct_passed'),int(b['passed']))==values
        for i,k in enumerate(['blind','hinted']):
            assert sum(int(t['pairs']) for t in read('transitions') if t['arm']==arm and t[k]=='1')==values[1+2*i]
        if arm=='candidate':
            assert ints(a,'both_passed','both_distinct','tied','clipped')==(5,4,1,5)
            assert sum(int(t['both_distinct'])>0 for t in rows if t['mode']=='blind' and t['line']!='all')==3
    assert ints(read('unclipped')[-1],'n','distinct_passed','both_distinct')==(22,21,4)
    assert all(int(r['across_lines'])==0 for r in read('repeats') if r['arm']=='candidate')
    assert read('repeat')[0]['name']=='AluJo'
    assert [int(r['hg38_hits']) for r in read('flanks') if r['signature'].endswith('_joined')]==[0,0,0]
    assert read('bean')==[{k:str(v) for k,v in row.items()} for row in compare()]
    assert all(r['down']==r['n'] for r in read('bean') if r['arm']=='SFPQ' and r['reference']!='FUS')
    print('OK: recovery, placements, sequence collapse, unclipped pairs, repeats and BEAN1.')

if __name__=='__main__':check()
