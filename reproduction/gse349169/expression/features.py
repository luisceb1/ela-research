import re,gzip,collections,sys
genes={'ENSG00000166546':'BEAN1','ENSG00000284707':'RP5','ENSG00000070669':'ASNS'}
out=open('out/models.tsv','w')
print('version','gene','transcript','type','bp','junctions',sep='\t',file=out)
from pathlib import Path
Path('work').mkdir(exist_ok=True)
target=open('work/target','w')
for ver,gtf,fa in [('28','data/v28.gtf.gz','raw/v28.gz'),('44','data/v44.gtf.gz','raw/tx.fa.gz'),('45','raw/v45.gz',None)]:
    ex=collections.defaultdict(dict);types={};txs={};s=''
    for l in gzip.open(gtf,'rt'):
        if not (l.startswith('chr7\t') or l.startswith('chr16\t')):continue
        if '\texon\t' not in l or not any(g in l for g in genes):continue
        gene=genes[re.search('gene_id "(ENSG[0-9]+)',l)[1]]
        tx=re.search('transcript_id "(ENST[0-9]+)',l)[1]
        a,b=map(int,l.split('\t')[3:5])
        ex[tx][int(re.search('exon_number (\\d+)',l)[1])]=b-a+1
        types[tx]=(gene,re.search('transcript_type "([^"]+)',l)[1])
    if fa:
        for l in gzip.open(fa,'rt'):
            if l.startswith('>'):
                tx=l.split('.')[0][1:]
                if tx in ex:txs[tx]=''
            elif tx in ex:txs[tx]+=l.strip()
    for tx in ex:
        g,t=types[tx];j=[];n=0
        for e,val in sorted(ex[tx].items()):
            if n:j.append(str(n))
            n+=val
        print(ver,g,tx,t,n,len(j),sep='\t',file=out)
        if fa:
            assert len(txs[tx])==n,(tx,n,len(txs[tx]))
            print(ver,g,tx,txs[tx],','.join(j) or '-',file=target)
