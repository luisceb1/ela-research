import csv,gzip,json,re,statistics as st,collections as co,math
from pathlib import Path
m=json.loads(Path('row_map.json').read_text());targets={f"{r['gene']}:{r['role']}":r['matrix_row_1based'] for r in m['targets']}
with gzip.open('study.ID.gz','rt') as f: ids=[r['rail_id'] for r in csv.DictReader(f,delimiter='\t')]
with gzip.open('metadata.gz','rt') as f: meta={r['rail_id']:r for r in csv.DictReader(f,delimiter='\t')}
with open('ena.tsv') as f: ena={r['run_accession']:r for r in csv.DictReader(f,delimiter='\t')}
geo={}; gsm=None
for l in Path('geo.soft').read_text().splitlines():
 if l.startswith('^SAMPLE = '): gsm=l.split(' = ')[1];geo[gsm]={}
 if gsm and l.startswith('!Sample_title = '):geo[gsm]['title']=l.split(' = ',1)[1]
 if gsm and l.startswith('!Sample_characteristics_ch1 = treatment: '):geo[gsm]['group']=l.split('treatment: ',1)[1]
 if gsm and l.startswith('!Sample_relation = SRA: '):geo[gsm]['experiment']=l.split('term=')[1]
assert len(ids)==len(meta)==len(ena)==len(geo)==21 and set(ids)==set(meta) and {r['external_id'] for r in meta.values()}==set(ena)
assert {r['library_name'] for r in meta.values()}==set(geo)
groups=['control','GapmerA','GapmerA CAn 1uM','GapmerA CAn 5uM','GapmerB','GapmerB CAn 1uM','GapmerB CAn 5uM']
selected=list(csv.DictReader(open('selected.tsv'),delimiter='\t'));assert len(selected)==21
assert m['columns']==21 and m['rows']==1987003
samples=[]
for i,r in enumerate(selected):
 assert int(r['matrix_column'])==i+1
 a=meta[ids[i]];b=ena[a['external_id']];g=geo[a['library_name']];
 assert a['study']==b['secondary_study_accession']=='SRP466639' and b['study_accession']=='PRJNA1028630'
 assert a['library_name']==b['sample_alias']==b['library_name'] and a['sample_title']==b['sample_title']==g['title'] and g['experiment']==a['experiment_acc'];assert a['sample_attributes'].split('treatment;;')[-1]==g['group']
 out={'gsm':a['library_name'],'run':a['external_id'],'rail_id':a['rail_id'],'group':g['group'],'ASGM':re.search(r'ASGM-(\d+)',g['title']).group(1),'total_spots':int(a['run_total_spots'])}
 for k,v in targets.items():out[k]=int(r[str(v)]) if v is not None else 0
 samples.append(out)
assert co.Counter(x['group'] for x in samples)=={g:3 for g in groups}
samples.sort(key=lambda x:(groups.index(x['group']),int(x['ASGM'])))
with open('sample_counts.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=samples[0],delimiter='\t');w.writeheader();w.writerows(samples)
results=[]
for k in targets:
 if k.endswith(':canonical'):continue
 gene=k.split(':')[0]; nkey=gene+':canonical'
 for threshold in ('pair30','pair10','canonical30'):
  for group in groups:
   ss=[x for x in samples if x['group']==group];n=[x[nkey] for x in ss];c=[x[k] for x in ss];ratio=[100*cc/(cc+nn) for nn,cc in zip(n,c) if ((nn+cc>=30 if threshold=='pair30' else nn+cc>=10 if threshold=='pair10' else nn>=30))]
   results.append({'edge':k,'filter':threshold,'group':group,'n':n,'c':c,'eligible':len(ratio),'support_c_ge_2':sum(cc>=2 for cc in c),'ratio_mean':st.mean(ratio) if len(ratio)==3 else None,'ratio_range':[min(ratio),max(ratio)] if len(ratio)==3 else None,'eligible_ratios':ratio})
Path('results.json').write_text(json.dumps(results,indent=2)+'\n')
for k in [x for x in targets if not x.endswith(':canonical')]:
 print('\n',k)
 for r in results:
  if r['edge']==k and r['filter']=='pair30':print(r['group'],r['n'],r['c'],f"{r['ratio_mean']:.3f}%" if r['ratio_mean'] is not None else f"NA ({r['eligible']}/3)")
# Orthogonal QC on exact normal junctions in supplementary data (normalized, not raw)
with gzip.open('processed.gz','rt') as f: sup=list(csv.DictReader(f,delimiter='\t'))
qc=[]
for t in m['targets']:
 ch,stt,end,strand=t['coordinates'];key=f'{ch[3:]}.{stt-1}.{end+1}';hits=[r for r in sup if r['junction']==key and r['SYMBOL']==t['gene']]; assert len(hits)<=1
 if hits:
  v=[float(hits[0]['ASGM'+x['ASGM']]) for x in samples];raw=[x[t['gene']+':'+t['role']] for x in samples];
  from scipy.stats import spearmanr
  qc.append({'edge':t['gene']+':'+t['role'],'supplement_junction':key,'spearman_normalized_vs_recount3':float(spearmanr(v,raw).statistic),'normalized_group_mean':{g:st.mean([a for a,x in zip(v,samples) if x['group']==g]) for g in groups}})
Path('supplement_qc.json').write_text(json.dumps(qc,indent=2)+'\n');print('\nQC:',qc)
