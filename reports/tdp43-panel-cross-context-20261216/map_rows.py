import csv,gzip,json
from pathlib import Path
T=json.loads(Path('targets.json').read_text());targets={tuple(t['coordinates']):t for t in T};hits={}
with gzip.open('study.RR.gz','rt') as f:
 for i,r in enumerate(csv.DictReader(f,delimiter='\t'),1):
  t=(r['chromosome'],int(r['start']),int(r['end']),r['strand'])
  if t in targets:
   assert t not in hits
   hits[t]=i
 rows=i
with gzip.open('study.ID.gz','rt') as f: ids=[r['rail_id'] for r in csv.DictReader(f,delimiter='\t')]
assert len(ids)==len(set(ids))
M=[{**t,'matrix_row_1based':hits.get(tuple(t['coordinates']))} for t in T]
Path('row_map.json').write_text(json.dumps({'rows':rows,'columns':len(ids),'targets':M},indent=2)+'\n')
print('Rows:',rows,'columns:',len(ids),'matched:',len(hits),'of',len(T));print('\n'.join(str(t) for t in M))
