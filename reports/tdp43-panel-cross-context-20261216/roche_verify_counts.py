import csv,gzip,json,collections as co
m=json.load(open('row_map.json')); targets={x['matrix_row_1based'] for x in m['targets']}; out=co.Counter()
with gzip.open('study.MM.gz','rt') as f:
 assert next(f).startswith('%%MatrixMarket');line=next(f)
 while line.startswith('%'):line=next(f)
 rows,cols,nnz=map(int,line.split());assert (rows,cols)==(m['rows'],m['columns'])
 allrows=0
 for line in f:
  r,c,v=map(int,line.split());allrows+=1
  if r in targets:out[r,c]+=v
 assert allrows==nnz
with open('selected.tsv') as f:
 for line in csv.DictReader(f,delimiter='\t'):
  c=int(line.pop('matrix_column'))
  for r,v in line.items():assert int(v)==out[int(r),c]
assert sum(v>0 for v in out.values())==270
print(f'Independent Python verification: {nnz:,} entries; all {len(targets)*cols} selected cells equal; {len(out)} nonzero.')
