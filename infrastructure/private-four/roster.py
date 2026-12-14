import os,re,subprocess,json,traceback,time,package
import xml.etree.ElementTree as ET
from pathlib import Path
root='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
out=Path('output')
def request(endpoint,parse):
 for attempt in range(3):
  time.sleep(2**attempt)
  try:
   data=subprocess.check_output(['curl','-fsSL','--max-time','24',root+endpoint],timeout=30)
   return parse(data)
  except (subprocess.SubprocessError,ValueError,KeyError,ET.ParseError,IndexError):
   if attempt==2:raise RuntimeError('NCBI response incomplete') from None
def lookup(term):
 def parse(data):
  result=json.loads(data)['esearchresult']
  ids=result['idlist']
  if not ids or len(set(ids))!=int(result['count']) or not all(i.isdigit() for i in ids):raise ValueError()
  return ids
 return request('esearch.fcgi?db=sra&retmode=json&retmax=500&term='+term,parse)
def fetch(ids):
 def parse(data):
  node=ET.fromstring(data)
  if any(e.tag.lower()=='error' for e in node.iter()) or len(node.findall('EXPERIMENT_PACKAGE'))!=len(ids):raise ValueError()
  return data
 return request('efetch.fcgi?db=sra&retmode=xml&id='+','.join(ids),parse)
def block(ids,start):
 try:data=fetch(ids)
 except RuntimeError:
  if len(ids)<=5:raise
  mid=len(ids)//2
  block(ids[:mid],start)
  block(ids[mid:],start+mid)
 else:(out/f'set{start}.xml').write_bytes(data)
def main():
 os.chdir(Path(__file__).resolve().parent)
 out.mkdir(exist_ok=True)
 k=os.environ.pop('PRIVATE_MANIFEST').split()[0]
 if not re.fullmatch('SRR[0-9]+',k):raise ValueError()
 uid,=lookup(k)
 project=re.search(rb'PRJNA\d+',fetch([uid]))[0].decode()
 ids=lookup(project)
 for i in range(0,len(ids),20):block(ids[i:i+20],i)
