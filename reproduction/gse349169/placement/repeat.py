"""Summarize the overlap with UCSC RepeatMasker. Coordinates are BED style."""
import json
from pathlib import Path
from align import write
data=json.loads(Path('repeat.json').read_text())
assert (data['genome'],data['track'],data['chrom'],data['start'],data['end'])==('hg38','rmsk','chr16',70272795,70272882)
r,=data['rmsk']
assert r['genoName']==data['chrom'] and r['genoStart']<=data['start']<data['end']<=r['genoEnd']
write('repeat.tsv',[dict(chrom=r['genoName'],start0=r['genoStart'],end0=r['genoEnd'],
                         repeat_strand=r['strand'],family=r['repFamily'],name=r['repName'],
                         included_bp=data['end']-data['start'],track_date=data['dataTime'][:10])])
