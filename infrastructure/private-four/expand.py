import os,csv,json,hmac,re,shutil,collections
import xml.etree.ElementTree as ET
from pathlib import Path

def select(canonical):
 pins=json.loads(Path('cohort_pins.json').read_text())
 assert len(pins)==len(set(pins))==20
 pilots={line.split()[0] for line in canonical.splitlines()}
 found={}
 donors=set()
 regions={}
 for f in Path('output').glob('set*.xml'):
  for x in ET.parse(f).iter('EXPERIMENT_PACKAGE'):
   attrs={a.findtext('TAG'):a.findtext('VALUE') for a in x.iter('SAMPLE_ATTRIBUTE')}
   for run in x.iter('RUN'):
    k=run.get('accession')
    if k in pilots:donors.add(attrs['isolate'])
    for v in run.iter('SRAFile'):
     if v.get('semantic_name')!='SRA Normalized':continue
     row=(k,run.get('total_spots'),v.get('size'),v.get('md5'))
     pin=hmac.digest(canonical.encode(),':'.join(row).encode(),'sha256').hex()
     if pin not in pins:continue
     assert pin not in found and k not in pilots and re.fullmatch('SRR[0-9]{8}',k)
     assert int(run.get('total_bases'))==200*int(row[1])
     assert attrs['disease']=='ALS'
     regions[pin]=attrs['tissue'].split()[0]
     found[pin]=(row,attrs['isolate'])
 assert [regions[p] for p in pins]==['cervical','lumbar']*10
 assert all(found[a][1]==found[b][1] for a,b in zip(pins[::2],pins[1::2]))
 subjects={s for _,s in found.values()}
 assert len(donors)==4 and len(subjects)==10 and subjects.isdisjoint(donors)
 return [found[p][0] for p in pins]

def prepare(canonical):
 os.environ['PRIVATE_MANIFEST']=canonical
 import roster
 roster.main()
 if Path('output/error').exists():raise RuntimeError('metadata unavailable')
 rows=select(canonical)
 if shutil.disk_usage('.').free<sum(int(r[2]) for r in rows)+5000000000:raise RuntimeError('disk')
 with open('pilot.csv','w') as stream:
  csv.writer(stream).writerows([['run_accession','read_count','size','md5'],*rows])
 for p in Path('output').glob('*.xml'):p.unlink()
 Path('sealed.bin').unlink()


