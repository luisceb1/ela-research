import os,re,subprocess,csv,json,traceback,package
from pathlib import Path
os.chdir(Path(__file__).parent)
out=Path('output')
out.mkdir(exist_ok=True)
def get(url,name):
 p=out/name
 subprocess.run(['curl','-fsSL','--retry','2','--max-time','20',url,'-o',p],check=True)
 return p.read_text() if not name.endswith('gz') else ''
try:
 k=os.environ.pop('PRIVATE_MANIFEST').split()[0]
 assert re.fullmatch('SRR[0-9]+',k)
 root='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
 uid=json.loads(get(root+'esearch.fcgi?db=sra&retmode=json&term='+k,'lookup'))['esearchresult']['idlist'][0]
 xml=get(root+'efetch.fcgi?db=sra&retmode=xml&id='+uid,'study.xml')
 project=re.search(r'PRJNA\d+',xml)[0]
 ids=json.loads(get(root+"esearch.fcgi?db=sra&retmode=json&retmax=500&term="+project,"project"))["esearchresult"]["idlist"]
 import time
 for i in range(0,len(ids),40):
  time.sleep(1)
  get(root+"efetch.fcgi?db=sra&retmode=xml&id="+",".join(ids[i:i+40]),f"set{i}.xml")
except Exception:(out/"error").write_text(traceback.format_exc())
finally:package.save(out,package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT'])))
