import openpyxl, json, statistics, math, collections, csv
from pathlib import Path
w=openpyxl.load_workbook('luan2.xlsx',read_only=True,data_only=True)
targets={'Stmn2','Unc13a','Rap1gap','Syt7','Kalrn'};output={'DEG':{},'DEU':{},'metadata':{}}
for phase,sh in [('onset','Onset (2 wk) DEG'),('recovery','Rec (2+6 wk) DEG')]:
 it=w[sh].values;h=next(it);idx=h.index('GeneSymbol');hits=collections.defaultdict(list);n=0
 for row in it:
  n+=1
  if row[idx] in targets: hits[row[idx]].append({k:row[h.index(k)] for k in ['gene_id','GeneSymbol','baseMean','log2FoldChange','lfcSE','pvalue','padj']})
 assert n==w[sh].max_row-1
 assert set(hits)==targets and all(len(v)==1 for v in hits.values())
 output['DEG'][phase]={k:v[0] for k,v in hits.items()};print(sh,n)
 for k,v in sorted(output['DEG'][phase].items()): print(k,v['log2FoldChange'],v['pvalue'],v['padj'],v['baseMean'])
for phase,sh in [('onset','Onset (2 wk) DEU'),('recovery','Rec (2+6 wk) DEU')]:
 it=w[sh].values;h=next(it);pages=[];qvals=[];n=0;genes=set();hits=collections.defaultdict(list)
 for row in it:
  n+=1; qvals.append(row[h.index('padj')]);g=row[h.index('GeneSymbol')];genes.add(g)
  if g in targets:
   keep=['Ensembl','GeneSymbol','groupID','featureID','exonBaseMean','pvalue','padj','genomicData.seqnames','genomicData.start','genomicData.end','genomicData.strand'];d={k:row[h.index(k)] for k in keep}; fold=next(k for k in h if k.startswith('log2fold_'));d['log2fold']=row[h.index(fold)]; hits[g].append(d)
 assert n==w[sh].max_row-1
 output['DEU'][phase]={k:hits[k] for k in sorted(targets)};output['metadata'][phase]={'rows':n,'genes':len(genes),'q_max':max(q for q in qvals if isinstance(q,(int,float))),'q_gt_05':sum(q>0.05 for q in qvals if isinstance(q,(int,float))),'q_non_numeric':sum(not isinstance(q,(int,float)) for q in qvals)}
 print(sh,output['metadata'][phase]);
 for k,v in output['DEU'][phase].items():print(k,[(x['featureID'],x['log2fold'],x['padj'],x['genomicData.start'],x['genomicData.end']) for x in v])
for k in sorted(targets):
 a=output['DEU']['onset'][k];b=output['DEU']['recovery'][k]; coords=lambda z:(z['genomicData.seqnames'],z['genomicData.start'],z['genomicData.end'],z['genomicData.strand']);
 print('same exact mouse exon bins',k,set(map(coords,a))&set(map(coords,b)))
# SRA confirms sample classes only; not used to reconstruct authors' count matrices.
r=list(csv.DictReader(open('luan_runinfo.csv')));assert len(r)==len({x['Run'] for x in r}) and all(x['BioProject']=='PRJNA1298393' and x['ScientificName']=='Mus musculus' for x in r)
output['metadata']['SRA_samples']=[{'run':x['Run'],'sample':x['SampleName'],'library':x['LibraryName']} for x in r]; print('SRA sample names:',[(x['Run'],x['SampleName']) for x in r]);
Path('luan_results.json').write_text(json.dumps(output,indent=2)+'\n')
