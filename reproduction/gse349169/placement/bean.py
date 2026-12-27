"""Exploratory matched BEAN1 comparisons. Sources and filters follow PILOT.md."""
from align import load,write
from collections import Counter

def compare():
    design=load('design.tsv')
    runs={r['run_accession']:(r['line'],r['arm']) for r in design}
    assert len(runs)==80 and set(Counter(runs.values()).values())=={4}
    matrix={(r['line'],r['arm']):float(r['BEAN1_mr']) for r in load('inputs/matrix.tsv')}
    assert set(matrix)==set(runs.values())
    lines=sorted({x for x,y in matrix})
    assert len(lines)==4
    counts=Counter()
    seen=set()
    for r in load('inputs/expression.tsv'):
        k=(r['run'],r['part'])
        assert k not in seen and k[1] in ('first','last')
        seen.add(k)
        counts[runs[r['run']]]+=int(r['BEAN1_v50'])
    assert len(seen)==160
    contrasts=[]
    for arm,ref in [('SFPQ','Scramble'),('SFPQ','Untreated'),('SFPQ','TARDBP'),
                    ('TARDBP','Scramble'),('TARDBP','Untreated'),('SFPQ','FUS')]:
        for label,metric in [('v50',counts),('matrix_mr',matrix)]:
            for omit in ['none']+lines:
                keep=[x for x in lines if x!=omit]
                a,b=[sum(metric[x,c] for x in keep) for c in (arm,ref)]
                contrasts.append(dict(arm=arm,reference=ref,measure=label,omitted=omit,n=len(keep),
                    down=sum(metric[x,arm]<metric[x,ref] for x in keep),
                    numerator=f'{a:.10g}',denominator=f'{b:.10g}',change_pct=f'{100*(a/b-1):.4f}'))
    return contrasts

if __name__=='__main__':write('bean.tsv',compare())
