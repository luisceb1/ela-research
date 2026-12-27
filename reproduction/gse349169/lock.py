from pathlib import Path
import pandas as pd,hashlib
t=pd.read_csv('PRJNA1537506.tsv',sep='\t')
t['line']=t.sample_title.str.extract('(CTRL[1345])')[0];t['arm']=t.sample_title.str.split(' ').str[0]
assert len(t)==t.run_accession.nunique()==80 and (t.base_count==t.read_count*202).all()
assert t.groupby('library_name').size().eq(4).all() and t.library_name.nunique()==20
assert t.groupby(['line','arm']).library_name.nunique().eq(1).all() and t.groupby(['line','arm']).ngroups==20
for sec in Path('349169.soft').read_text(errors='replace').split('^SAMPLE = ')[1:]:
 gsm=sec.splitlines()[0].strip();q=t[t.library_name==gsm];assert len(q)==4 and q.sample_title.nunique()==1
 assert '!Sample_title = '+q.sample_title.iloc[0]+'\n' in sec and 'genotype: '+q.line.iloc[0]+'\n' in sec
t=t.sort_values(['line','arm','run_accession'])
t[['line','arm','library_name','run_accession','read_count']].to_csv('design.tsv',index=False,sep='\t')
