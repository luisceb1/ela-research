"""Matrix QC. Parse the two XDR character vectors from the exact published RDS, without instantiating any R objects."""
from pathlib import Path
import numpy as np,pandas as pd,struct,gzip,hashlib,re
O=Path('out')
def w(df,name):df.to_csv(O/(name+'.tsv'),sep='\t',float_format='%.12g',index=False)
def file(name):
 p=Path(name);assert hashlib.sha256(p.read_bytes()).hexdigest()==next(l.split()[0] for l in Path('sources.sha256').read_text().splitlines() if l.endswith('  '+name))
 return p
g={'ENSG00000120948':'TARDBP','ENSG00000089280':'FUS','ENSG00000116560':'SFPQ','ENSG00000104435':'STMN2','ENSG00000090861':'AARS1','ENSG00000131018':'SYNE1','ENSG00000166546':'BEAN1'}
n=1038684
def features():
 b=gzip.open(file('GSE349169_feature_ranges.rds'),'rb').read()
 def strings(start):
  assert struct.unpack_from('>II',b,start)==(16,n)
  i=start+8
  for _ in range(n):
   flag,l=struct.unpack_from('>Ii',b,i);assert flag==262153 and l>=0
   i+=8;yield b[i:i+l];i+=l
 assert b'feature_id' in b[-450:] and b'hash_id' in b[-450:]
 ids=np.array(list(strings(319722245)),dtype='S8')
 starts=np.frombuffer(b,dtype='>i4',count=n,offset=554098)
 widths=np.frombuffer(b,dtype='>i4',count=n,offset=4708863)
 genes=set(k.encode() for k in g)
 selected=[]
 for i,desc in enumerate(strings(266115526)):
  if desc[:15] in genes:
   gid,chrom,left,right,strand,kind=desc.decode().split(':')
   assert starts[i]==int(left) and starts[i]+widths[i]-1==int(right)
   selected.append(dict(idx=i,hash_id=ids[i].decode(),gene=g[gid],id=gid,chrom=chrom,start=left,end=right,strand=strand,kind=kind))
 assert i+1==n
 return ids,pd.DataFrame(selected)
def main():
 ids,sel=features()
 design=pd.read_csv('design.tsv',sep='\t').drop_duplicates('library_name').set_index('library_name')
 columns={}
 for sec in file('349169.soft').read_text(errors='replace').split('^SAMPLE = ')[1:]:
  gsm=sec.splitlines()[0].strip();d=re.findall('^!Sample_description = (.+)',sec,re.M)
  columns[d[1]]=gsm
 assert len(columns)==20
 x=pd.read_csv(file('GSE349169_counts.tsv.gz'),sep='\t',index_col=0)
 assert set(x.columns)==set(columns) and len(x)==n
 print('row order',np.sum(ids==x.index.to_numpy(dtype='S8')),'duplicate IDs',x.index.duplicated().sum(),flush=True)
 assert np.array_equal(ids,x.index.to_numpy(dtype='S8'))
 assert not x.index.duplicated(keep=False)[sel.idx].any()
 x=x.rename(columns=columns)
 w(pd.concat([sel,x.iloc[sel.idx].reset_index(drop=True)],axis=1),'selected_features')
 # Exonic features as the control for gene expression, not an isoform assay.
 e=sel[sel.kind=='exon'].copy();print(e.gene.value_counts(),flush=True)
 assert len(e.gene.unique())==len(g)
 xx=x.to_numpy(float);assert np.isfinite(xx).all() and (xx>=0).all()
 p=xx[xx.min(axis=1)>0];mr=np.median(p/np.exp(np.log(p).mean(axis=1,keepdims=True)),axis=0)
 d=design.loc[x.columns,['line','arm']].copy();d['MR']=mr;d['total']=xx.sum(axis=0);d['positive']=len(p)
 for gene,u in e.groupby('gene'):
  d[gene]=xx[u.idx].sum(axis=0)
  d[gene+'_mr']=d[gene]/mr
 w(d.reset_index(),'matrix')
 ratio=[]
 for arm,y in d.groupby('arm'):
  if arm=='Scramble':continue
  for col in g.values():
   ctrl=d[d.arm=='Scramble'].set_index('line').sort_index();case=y.set_index('line').sort_index()
   a=ctrl[col+'_mr'];z=case[col+'_mr']
   ratio.append(dict(arm=arm,gene=col,R=z.mean()/a.mean(),CPM=(case[col]/case.total).mean()/(ctrl[col]/ctrl.total).mean(),**(z/a).to_dict()))
 w(pd.DataFrame(ratio),'matrix_effects')
if __name__=='__main__':main()
