import os,re,subprocess,csv,json,traceback,package
from pathlib import Path
os.chdir(Path(__file__).parent)
out=Path('output')
out.mkdir()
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
 gse=re.search(r'GSE\d+',xml)[0]
 get(f'https://ftp.ncbi.nlm.nih.gov/geo/series/{gse[:-3]}nnn/{gse}/matrix/{gse}_series_matrix.txt.gz','geo.gz')
 try:get('https://www.ebi.ac.uk/ena/portal/api/filereport?accession='+project+'&result=read_run&fields=run_accession,sample_title,read_count','ena.tsv')
 except Exception:pass
 get('https://trace.ncbi.nlm.nih.gov/Traces/sra-db-be/runinfo?acc='+project,'run.csv')
except Exception:(out/'error').write_text(traceback.format_exc())
finally:package.save(out,package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT'])))
