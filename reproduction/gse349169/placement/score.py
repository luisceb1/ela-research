"""Audit alignment coordinates, alternative scores and exact paired sequence repeats."""
from collections import Counter, defaultdict
import re
from align import recover,load,write,TMP,KEYS

EVENTS={(int(r['start']),int(r['end'])):r['name'] for r in load('events.tsv') if r['name'] in KEYS}


def parse_cigar(start,cigar):
    ops=re.findall(r'(\d+)([MIDNSHP=X])',cigar)
    assert ''.join(n+op for n,op in ops)==cigar
    events=set()
    aligned=set()
    pos=start
    for i,(size,op) in enumerate(ops):
        n=int(size)
        if op=='N' and (pos,pos+n-1) in EVENTS:
            g=EVENTS[pos,pos+n-1]
            events.add(g)
            if i and i+1<len(ops) and all(ops[k][1] in 'M=X' and int(ops[k][0])>=16 for k in [i-1,i+1]):
                aligned.add(g)
        if op in 'MDN=X':pos+=n
    return pos-1,events,aligned


def pair_info(rows,record):
    assert len(rows)==2
    rows=sorted(rows,key=lambda t:not int(t[1])&64)
    flags=[int(t[1]) for t in rows]
    assert flags[0]&64 and flags[1]&128
    assert (flags[0]&256)==(flags[1]&256)
    primary=not flags[0]&256
    ok=all(f&2 and not f&12 for f in flags)
    if not ok:
        return dict(primary=primary,proper=False,score=-1000000,locus=False,edges=False,
                    anchored=False,minq=0,ends=None,clipped=False)
    assert all(int(rows[i][7])==int(rows[1-i][3]) for i in [0,1])
    score=0
    events=set()
    anchored=set()
    ends=[]
    for t,f in zip(rows,flags):
        tags={z.split(':',2)[0]:z.split(':',2)[2] for z in t[11:]}
        score+=int(tags['AS'])
        start=int(t[3])
        end,ee,aa=parse_cigar(start,t[5])
        if t[2] in ('16','chr16'):
            events.update(ee)
            anchored.update(aa)
        ends.append((t[2],'-' if f&16 else '+',end if f&16 else start))
    return dict(primary=primary,proper=True,score=score,locus=all(t[2] in ('16','chr16') for t in rows),
                edges=record['events']<=events,anchored=record['events']<=anchored,
                minq=min(0 if t[4]=='255' else int(t[4]) for t in rows),ends=tuple(ends),
                clipped=any('S' in t[5] for t in rows))


def assess(rows,record):
    assert len(rows)>=2 and len(rows)%2==0
    pairs=[pair_info(rows[i:i+2],record) for i in range(0,len(rows),2)]
    p,=[t for t in pairs if t['primary']]
    alternatives=[t for t in pairs if not t['primary'] and t['proper']]
    tie=any(t['score']>=p['score'] for t in alternatives)
    passed=p['proper'] and p['locus'] and p['edges'] and not tie and 20<=p['minq']<255
    return dict(**record,**p,other=bool(alternatives),tie=tie,passed=passed)


def summarize(mode,arm,line,rows):
    passing=[r for r in rows if r['passed']]
    dedup={r['seq']:r for r in passing}
    groups=defaultdict(set)
    for r in passing:groups[r['ends']].add(r['seq'])
    x=dict(mode=mode,arm=arm,line=line,n=len(rows),sequences=len(set(r['seq'] for r in rows)),
           proper=sum(r['proper'] for r in rows),expected=sum(r['edges'] for r in rows),
           alternate=sum(r['other'] for r in rows),tied=sum(r['tie'] for r in rows),
           low_mapq=sum(r['minq']<20 for r in rows if r['proper']),
           passed=len(passing),anchored_16=sum(r['anchored'] for r in passing),
           clipped=sum(r['clipped'] for r in passing),distinct_passed=len(dedup),endpoints=len(groups),
           endpoints_multi_sequence=sum(len(g)>1 for g in groups.values()))
    for k in [*KEYS,'both']:
        def select(r):return len(r['events'])==2 if k=='both' else k in r['events']
        x[k+'_passed']=sum(select(r) for r in passing)
        x[k+'_distinct']=sum(select(r) for r in dedup.values())
        x[k+'_ends']=len(set(r['ends'] for r in passing if select(r)))
    return x


def collect(mode,records):
    sam=defaultdict(list)
    with (TMP/(mode+'.sam')).open() as f:
        for line in f:
            if line.startswith('@'):continue
            row=line.rstrip().split('\t')
            assert not int(row[1])&2048
            sam[row[0]].append(row)
    assert set(sam)==set(records)
    return {k:assess(sam[k],r) for k,r in records.items()}


def main():
    data=recover()
    summary=[]
    repeats=[]
    models={}
    lines=['CTRL1','CTRL3','CTRL4','CTRL5','all']
    for mode in ('blind','hinted'):
        model=collect(mode,data)
        models[mode]=model
        for arm in ['canonical','candidate']:
            subset=[r for r in model.values() if r['arm']==arm]
            for line in lines:
                rows=[r for r in subset if line in ('all',r['line'])]
                summary.append(summarize(mode,arm,line,rows))
            for metric in ('seq','ends'):
                clusters=defaultdict(list)
                for r in subset:
                    if r['passed']:clusters[r[metric]].append(r)
                repeated=[v for v in clusters.values() if len(v)>1]
                repeats.append(dict(mode=mode,arm=arm,key=metric,groups=len(clusters),
                        repeated_groups=len(repeated),records_in_repeats=sum(map(len,repeated)),
                        across_lines=sum(len({r['line'] for r in c})>1 for c in repeated),
                        across_runs=sum(len({r['run'] for r in c})>1 for c in repeated)))
    untrimmed=[]
    for line in lines:
        rows=[r for r in models['blind'].values() if r['arm']=='candidate'
              and line in ('all',r['line']) and r['passed'] and not r['clipped']]
        untrimmed.append(summarize('blind_unclipped','candidate',line,rows))
    write('unclipped.tsv',untrimmed)
    write('placements.tsv',summary)
    write('repeats.tsv',repeats)
    trans=[]
    for arm in ['canonical','candidate']:
        keys=[k for k,r in data.items() if r['arm']==arm]
        counts=Counter((int(models['blind'][k]['passed']),int(models['hinted'][k]['passed'])) for k in keys)
        for i,j in [(1,1),(1,0),(0,1),(0,0)]:
            trans.append(dict(arm=arm,blind=i,hinted=j,pairs=counts[i,j]))
    write('transitions.tsv',trans)


if __name__=='__main__':main()
