import csv,gzip,json,collections as co,statistics as st,re,math
from pathlib import Path
m=json.load(open('row_map.json')); targets={r['gene']+':'+r['role']:r['matrix_row_1based'] for r in m['targets']}; ids=[r['rail_id'] for r in csv.DictReader(gzip.open('study.ID.gz','rt'),delimiter='\t')]; meta={r['rail_id']:r for r in csv.DictReader(gzip.open('metadata.gz','rt'),delimiter='\t')}; runinfo={r['Run']:r for r in csv.DictReader(open('../hela_runinfo.csv'))}
geo={}; gsm=None
for l in gzip.open('../hela.soft.gz','rt'):
 l=l.strip()
 if l.startswith('^SAMPLE = '): gsm=l.split(' = ')[1];geo[gsm]={}
 if gsm and l.startswith('!Sample_title = '):geo[gsm]['title']=l.split(' = ',1)[1]
 if gsm and l.startswith('!Sample_characteristics_ch1 = genotype: '):geo[gsm]['group']=l.split('genotype: ',1)[1]
 if gsm and l.startswith('!Sample_description = '):geo[gsm]['arf']=l.split(' = ',1)[1]
 if gsm and l.startswith('!Sample_relation = SRA: '):geo[gsm]['experiment']=l.split('term=')[1]
 if gsm and l.startswith('!Sample_relation = BioSample: '):geo[gsm]['biosample']=l.split('/')[-1]
assert len(ids)==len(meta)==len(runinfo)==len(geo)==6 and set(ids)==set(meta) and {r['external_id'] for r in meta.values()}==set(runinfo)
assert {r['SampleName'] for r in runinfo.values()}==set(geo)
groups=['TDP-43 KO','Rescued TDP-43 KO']; selected=list(csv.DictReader(open('selected.tsv'),delimiter='\t'));assert len(selected)==6; ss=[]
for i,r in enumerate(selected):
 assert int(r['matrix_column'])==i+1
 a=meta[ids[i]];b=runinfo[a['external_id']];g=geo[b['SampleName']];assert a['study']==b['SRAStudy']=='SRP219885' and b['BioProject']=='PRJNA562297';assert a['sample_title']==g['title'] and a['experiment_acc']==b['Experiment']==g['experiment'] and b['BioSample']==g['biosample'] and b['SampleName'] in a['experiment_title'] and a['sample_acc']==b['Sample']
 out={'gsm':b['SampleName'],'run':a['external_id'],'rail_id':a['rail_id'],'group':g['group'],'arf':g['arf'],'spots':int(b['spots'])}
 for k,v in targets.items():out[k]=int(r[str(v)]) if v is not None else 0
 ss.append(out)
assert co.Counter(x['group'] for x in ss)=={g:3 for g in groups};ss.sort(key=lambda x:(groups.index(x['group']),x['gsm']))
with open('sample_counts.tsv','w') as f:w=csv.DictWriter(f,fieldnames=ss[0],delimiter='\t');w.writeheader();w.writerows(ss)
results=[]
for k in targets:
 if k.endswith(':canonical'):continue
 gene=k.split(':')[0];nkey=gene+':canonical'
 for threshold in ('pair30','pair10','canonical30'):
  for group in groups:
   s=[x for x in ss if x['group']==group];n=[x[nkey] for x in s];c=[x[k] for x in s];ratio=[100*cc/(cc+nn) for nn,cc in zip(n,c) if ((nn+cc>=30 if threshold=='pair30' else nn+cc>=10 if threshold=='pair10' else nn>=30))]
   results.append({'edge':k,'found':targets[k] is not None,'canonical_found':targets[nkey] is not None,'filter':threshold,'group':group,'n':n,'c':c,'eligible':len(ratio),'support_c_ge_2':sum(cc>=2 for cc in c),'ratio_mean':st.mean(ratio) if len(ratio)==3 else None,'eligible_ratios':ratio})
Path('results.json').write_text(json.dumps(results,indent=2)+'\n')
for r in results:
 if r['filter']=='pair30':print(r['edge'],r['group'],r['n'],r['c'],r['eligible'],r['ratio_mean'])
# FPKM supplement columns omit label for gene index; explicitly check first row dimensions and exact column mapping to GEO descriptions.
with gzip.open('fpkm.gz','rt') as f:
 reader=csv.reader(f,delimiter='\t');h=next(reader);assert set(h)=={x['arf'] for x in ss}; rows={};want=set(['RAP1GAP','STMN2','UNC13A','KALRN','SYT7','TARDBP','NUP188'])
 for r in reader:
  assert len(r)==len(h)+1
  if r[0] in want:assert r[0] not in rows;rows[r[0]]={k:float(v) for k,v in zip(h,r[1:])}
assert set(rows)==want
fpkm=[]
for gene in sorted(rows):
 vals={g:[rows[gene][x['arf']] for x in ss if x['group']==g] for g in groups};a,b=[st.mean(vals[g]) for g in groups];r={'gene':gene,'values':vals,'KO_mean':a,'rescue_mean':b,'fold_rescue_over_KO':b/a if a>0 else None};fpkm.append(r);print('FPKM',gene,a,b,r['fold_rescue_over_KO'])
Path('fpkm_results.json').write_text(json.dumps(fpkm,indent=2)+'\n')
# independently read and verify all nonzero entries and extracted cells
counter=co.Counter();hitrows={v for v in targets.values() if v is not None}
with gzip.open('study.MM.gz','rt') as f:
 assert next(f).startswith('%%MatrixMarket');line=next(f)
 while line.startswith('%'):line=next(f)
 nr,nc,nnz=map(int,line.split());assert (nr,nc)==(m['rows'],m['columns']);nlines=0
 for line in f:
  r,c,v=map(int,line.split());nlines+=1
  if r in hitrows:counter[r,c]+=v
 assert nlines==nnz
for i,r in enumerate(selected,1):
 for k,v in r.items():
  if k!='matrix_column':assert int(v)==counter[int(k),i]
print('Independent check:',nnz,'entries,',len(counter),'selected nonzero cells,',len(hitrows)*len(ids),'cells verified')
