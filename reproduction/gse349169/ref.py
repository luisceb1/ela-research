from pathlib import Path
import csv,subprocess,json
w=Path('ref');w.mkdir(exist_ok=True)
for chrom,a,b in [('chr6',152132000,152135325),('chr6',152433740,152436150),('chr8',79611050,79636950),('chr16',70271810,70276650)]:
 p=w/(chrom+'_'+str(a)+'.json')
 if not p.exists():subprocess.run(['curl','-fsSL','--retry','3','--max-time','60',f'https://api.genome.ucsc.edu/getData/sequence?genome=hg38;chrom={chrom};start={a};end={b}','-o',str(p)],check=True)
 z=json.loads(p.read_bytes());assert z['genome']=='hg38' and z['start']==a and z['end']==b and z['chrom']==chrom and len(z['dna'])==b-a
with open('junctions.tsv','w') as f:
 for r in csv.DictReader(open('events.tsv'),delimiter='\t'):
  a=int(r['start'])-1;b=int(r['end'])
  for p in w.glob(r['chrom']+'_*.json'):
   d=json.loads(p.read_bytes());s=d['dna'].upper();i=a-d['start'];j=b-d['start']
   if i>=32 and j+32<=len(s):
    print(r['name'],s[i:i+2]+s[j-2:j])
    print(r['name'],s[i-32:i],s[j:j+32],s[i:i+2]+s[j-2:j],sep='\t',file=f);break
  else:raise ValueError(r)
