import os,csv,gzip,tempfile,io,tarfile,json,hashlib
from pathlib import Path
import package
targets={('chr8','79611215','79636801','1'):'SB',('chr16','70271973','70276485','2'):'AB'}
def counts(path):
 found={}
 with gzip.open(path,'rt') as f:
  for line in f:
   if not line.startswith(('chr8\t','chr16\t')):continue
   a=line.split()
   t=targets.get(tuple(a[:4]))
   if t:
    assert t not in found and len(a)==9
    found[t]=int(a[6])
 return [found.get(t,0) for t in ('SB','AB')]
def main():
 os.chdir(Path(__file__).resolve().parent)
 rows=list(csv.DictReader(open('pilot.csv')))
 assert len(rows)==len(set(r['run_accession'] for r in rows))==18
 key=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT']))
 with tempfile.TemporaryDirectory() as tmp:
  report=Path(tmp)/'qc.csv'
  with report.open('w') as f:
   w=csv.writer(f)
   w.writerow(['id','region','run','SB','AB'])
   for i,r in enumerate(rows):
    k=r['run_accession']
    d=Path('output')/k
    m=json.loads((d/'summary.json').read_text())
    sj=d/'SJ.out.tab.gz'
    assert m['run']==k and m['pairs']==int(r['read_count'])
    assert hashlib.sha256(sj.read_bytes()).hexdigest()==m['sha256']
    w.writerow([f'P{i//2+21:02d}',('cervical','lumbar')[i%2],k,*counts(sj)])
  buf=io.BytesIO()
  with tarfile.open(fileobj=buf,mode='w:gz') as ar:ar.add(report,arcname='output/qc.csv')
  Path('coverage.bin').write_bytes(package.seal(buf.getvalue(),key))
if __name__=='__main__':main()


