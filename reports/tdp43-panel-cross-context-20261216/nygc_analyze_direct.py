"""Private analysis on exact recount3 study matrix rows; aggregate outputs only."""
from pathlib import Path
import pandas as pd,numpy as np, scipy.stats as st
import csv,gzip,re,collections,json,hashlib,sys
from sklearn.model_selection import StratifiedKFold,cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
P=Path(__file__).parent;inp=P.parent/'nygc_inputs'
def vals(s):
 s=np.asarray(s,dtype=float);s=s[np.isfinite(s)]
 return {'n':len(s),'mean':float(s.mean()) if len(s) else None,'median':float(np.median(s)) if len(s) else None}
def bh(items):
 n=len(items);v=sorted(items,key=lambda x:x[1]);q=1.
 for i,(r,p) in reversed(list(enumerate(v,1))):
  q=min(q,p*n/i);r['BH_q']=q
def readgz(p):
 with gzip.open(p,'rt',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rowmap=json.loads((P/'row_map.json').read_text())
raw=pd.read_csv(P/'selected_columns.tsv',sep='\t')
assert len(raw)==rowmap['columns'] and raw.matrix_column.tolist()==list(range(1,1+len(raw)))
raw=raw.rename(columns={str(r['matrix_row_1based']):r['gene']+':'+r['role'] for r in rowmap['hits']})
assert len(raw.columns)-1==len(rowmap['hits'])
ids=readgz(P/'study.ID.gz');md=readgz(P/'recount_metadata.gz')
with open(P/'ena.tsv',newline='') as f:ena=list(csv.DictReader(f,delimiter='\t'))
assert len(ids)==len(md)==len(raw)==len({r['rail_id'] for r in md})==len({r['external_id'] for r in md})
assert {r['rail_id'] for r in ids}=={r['rail_id'] for r in md}
assert all(r['study']=='SRP270799' for r in md)
assert len(ena)==len({r['run_accession'] for r in ena})
assert all(r['secondary_study_accession']=='SRP270799' for r in ena)
raw['rail_id']=[r['rail_id'] for r in ids];raw=raw.set_index('rail_id').drop(columns='matrix_column')
assert raw.notna().all().all() and (raw>=0).all().all()
with gzip.open(inp/'splice_count_data_NYGC_ALS_Consortium.csv.gz','rt') as f: samples=set(next(csv.reader(f))[1:])
rail={r['external_id']:r['rail_id'] for r in md}; mapping=collections.defaultdict(list)
for r in ena:
 a=set(re.findall(r'CGND-HRA-\d+',r['sample_title'] or ''));b=set(re.findall(r'CGND-HRA-\d+',r['experiment_title'] or ''))
 if len(a)==1 and a==b and next(iter(a)) in samples:mapping[next(iter(a))].append(r['run_accession'])
valid={k:[rail[v] for v in vs] for k,vs in mapping.items() if all(v in rail for v in vs)}
assert len({s for vs in valid.values() for s in vs})==sum(map(len,valid.values()))
cols=raw.columns.tolist()
lib=pd.DataFrame([[k,*raw.loc[v].sum(axis=0).tolist()] for k,v in valid.items()],columns=['rna_id',*cols])
meta=pd.read_excel(inp/'NYGC_Flagship_ST_1_4_Metadata.xlsx',sheet_name='ST4',header=1,usecols=['rna_id','donor_id','tissue_clean','disease_group','rin','pmi'])
donor=pd.read_excel(inp/'NYGC_Flagship_ST_1_4_Metadata.xlsx',sheet_name='ST1',header=1,usecols=['donor_id','disease_group','subject_group','sex_call','age_at_death'])
assert meta.rna_id.is_unique and donor.donor_id.is_unique
m=lib.merge(meta,on='rna_id',validate='one_to_one').merge(donor,on='donor_id',suffixes=('','_donor'),validate='many_to_one')
assert len(m)==len(lib) and (m.disease_group==m.disease_group_donor).all()
assert m['STMN2:canonical'].sum()>0 and m['STMN2:cryptic_assay'].sum()>0
mapping_report={'ENA_runs':len(ena),'study_counts_columns':len(raw),'matched_libraries':len(mapping),'complete_libraries':len(valid),'matched_runs':sum(map(len,mapping.values())),'complete_runs':sum(map(len,valid.values())),'multi_run_libs':sum(len(v)>1 for v in valid.values()),'unique_donors':int(m.donor_id.nunique()),'groups_donors':{str(k):int(v) for k,v in m.groupby('disease_group').donor_id.nunique().items()},'groups_libraries':{str(k):int(v) for k,v in m.groupby('disease_group').size().items()},'exact_column_ID_set_match':True,'ENA_sha256':sha(P/'ena.tsv'),'metadata_sha256':sha(P/'recount_metadata.gz')}
coverage=[{'junction':c,'all_study_runs_with_reads':int((raw[c]>0).sum()),'all_study_reads':int(raw[c].sum()),'matched_libraries_with_reads':int((m[c]>0).sum()),'matched_reads':int(m[c].sum())} for c in cols]
for c in ['age_at_death','rin','pmi']:m[c]=pd.to_numeric(m[c],errors='coerce')
m=m[((m.disease_group=='ALS')&(m.subject_group=='ALS Spectrum MND'))|((m.disease_group=='Control')&(m.subject_group=='Non-Neurological Control'))].copy()
assert m.groupby('donor_id').disease_group.nunique().max()==1
agg={c:(c,'sum') for c in cols};agg.update(libraries=('rna_id','size'),rin=('rin','median'),pmi=('pmi','median'),age=('age_at_death','first'))
d=m.groupby(['donor_id','disease_group','tissue_clean']).agg(**agg).reset_index()
primaries={'STMN2':('STMN2:canonical','STMN2:cryptic_assay'), 'RAP1GAP':('RAP1GAP:canonical','RAP1GAP:cryptic_assay'), 'KALRN':('KALRN:canonical','KALRN:cryptic_assay'),'UNC13A':('UNC13A:canonical','UNC13A:cryptic_common'),'SYT7':('SYT7:cryptic_assay','SYT7:canonical')}
secondary={'KALRN_other':('KALRN:canonical','KALRN:cryptic_other_predicted'),'UNC13A_short':('UNC13A:canonical','UNC13A:cryptic_short'),'UNC13A_long':('UNC13A:canonical','UNC13A:cryptic_long')}
if 'SYT7:cryptic_other_qpcr' in cols:secondary['SYT7_other']=('SYT7:cryptic_assay','SYT7:cryptic_other_qpcr')
seed=np.random.default_rng(20261216);results=[]
for event,(N,C) in {**primaries,**secondary}.items():
 ratio=d[C]/(d[N]+d[C]).replace(0,np.nan)
 d[event+'_ratio']=ratio
 for label,mask in [('N_ge30',d[N]>=30),('pair_ge30',d[N]+d[C]>=30),('N_ge10',d[N]>=10)]:
  for tissue,t in d.groupby('tissue_clean',sort=True):
   elig=t.loc[mask.loc[t.index]];o={'event':event,'threshold':label,'tissue':tissue,'groups':{}}
   for g in ['ALS','Control']:
    y=elig[elig.disease_group==g]; all_=t[t.disease_group==g]
    o['groups'][g]={'donors_total':len(all_),'libraries_total':int(all_.libraries.sum()),'eligible':len(y),'C_ge1':int((y[C]>=1).sum()),'C_eq1':int((y[C]==1).sum()),'C_ge2':int((y[C]>=2).sum()),'C_sum':int(y[C].sum()),'N_sum':int(y[N].sum()),'normal_reads_median':float(y[N].median()) if len(y) else None,'cryptic_reads_median':float(y[C].median()) if len(y) else None,'fraction':vals(ratio.loc[y.index]),'age':vals(y.age),'rin':vals(y.rin),'pmi':vals(y.pmi)}
   A=ratio.loc[elig[elig.disease_group=='ALS'].index].to_numpy();B=ratio.loc[elig[elig.disease_group=='Control'].index].to_numpy()
   if len(A) and len(B):o['delta_mean']=float(A.mean()-B.mean());o['delta_median']=float(np.median(A)-np.median(B))
   if len(A)>=10 and len(B)>=10:
    # Post-extraction diagnostic of sparse support, not primary hypothesis test.
    for tag in ['C_ge1','C_ge2']:
     a=o['groups']['ALS'][tag];b=o['groups']['Control'][tag]
     o['diagnostic_fisher_'+tag]=float(st.fisher_exact([[a,len(A)-a],[b,len(B)-b]],alternative='two-sided').pvalue)
    o['mann_whitney_p']=float(st.mannwhitneyu(A,B,alternative='two-sided',method='asymptotic').pvalue)
    bs=A[seed.integers(len(A),size=(10000,len(A)))].mean(axis=1)-B[seed.integers(len(B),size=(10000,len(B)))].mean(axis=1)
    o['bootstrap95_delta_mean']=[float(x) for x in np.quantile(bs,[.025,.975])]
   results.append(o)
for label in ['N_ge30','pair_ge30','N_ge10']:
 bh([(r,r['mann_whitney_p']) for r in results if r['threshold']==label and r['tissue']=='Cervical_Spinal_Cord' and r['event'] in primaries and r['event']!='STMN2' and 'mann_whitney_p' in r])
 bh([(r,r['mann_whitney_p']) for r in results if r['threshold']==label and (r['tissue']!='Cervical_Spinal_Cord' or r['event'] in secondary) and 'mann_whitney_p' in r])
# Both observed edges (do not claim molecule phasing); denominators same as primary.
co=[]
for gene,other in [('KALRN','KALRN:cryptic_other_predicted'),('SYT7','SYT7:cryptic_other_qpcr'),('UNC13A',None)]:
 if other is not None and other not in cols:continue
 N,C=primaries[gene]; second=d[other] if other is not None else d['UNC13A:cryptic_short']+d['UNC13A:cryptic_long']
 for (tissue,g),t in d.groupby(['tissue_clean','disease_group']):
  y=t[t[N]>=30];co.append({'gene':gene,'tissue':tissue,'group':g,'eligible':len(y),'both_edges_ge2':int(((y[C]>=2)&(second.loc[y.index]>=2)).sum())})
# Fixed within-cervical complete-case panel; no feature selection using outcomes.
panel_results=[]; cervical=d[d.tissue_clean=='Cervical_Spinal_Cord'].copy()
for genes in [list(primaries),['STMN2','RAP1GAP','UNC13A']]:
 elig=cervical.copy()
 for g in genes:elig=elig[elig[primaries[g][0]]>=30]
 y=(elig.disease_group=='ALS').astype(int).to_numpy();nA=int(y.sum());nB=len(y)-nA
 out={'genes':genes,'complete_ALS':nA,'complete_control':nB,'minimum_per_group':30,'evaluated':False}
 if min(nA,nB)>=30:
  split=list(StratifiedKFold(5,shuffle=True,random_state=20261216).split(elig,y))
  def auc(gs):
   X=elig[[g+'_ratio' for g in gs]].to_numpy()
   pred=cross_val_predict(make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000)),X,y,cv=split,method='predict_proba')[:,1]
   return float(roc_auc_score(y,pred))
  out.update(evaluated=True,STMN2_AUROC=auc(['STMN2']),panel_AUROC=auc(genes))
  out['delta_AUROC']=out['panel_AUROC']-out['STMN2_AUROC']
 panel_results.append(out)
summary={'mapping':mapping_report,'coverage':coverage,'ratios':{k:{'normal':v[0],'cryptic':v[1]} for k,v in {**primaries,**secondary}.items()},'groups':results,'co_detection':co,'panel_cv':panel_results}
(P/'aggregate_results.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
print('Mapping:',mapping_report,flush=True)
for r in results:
 if r['threshold']=='N_ge30' and r['tissue'] in ['Cervical_Spinal_Cord','Lumbar_Spinal_Cord'] and r['event'] in primaries:
  print(r['event'],r['tissue'],[(g,v['eligible'],v['C_ge2'],round(v['fraction']['mean']*100,4) if v['fraction']['mean'] is not None else None) for g,v in r['groups'].items()],r.get('mann_whitney_p'),r.get('BH_q'),r.get('bootstrap95_delta_mean'),flush=True)
print('Panels:',panel_results)
