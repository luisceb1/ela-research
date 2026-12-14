import os,csv,json,urllib.request,urllib.parse,time,xml.etree.ElementTree as ET
from pathlib import Path
import package
os.chdir(Path(__file__).parent)
key=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ.pop('RECIPIENT')))
package.prepare(os.environ.pop('PRIVATE_MANIFEST'))
out=Path('output')
out.mkdir()
results={}
for r in csv.DictReader(open('pilot.csv')):
 k=r['run_accession']
 results[k]={}
 for name,url in [('aws',f'https://sra-pub-run-odp.s3.amazonaws.com/sra/{k}/{k}'),('src',f'https://sra-pub-src-2.s3.amazonaws.com/?list-type=2&prefix={k}/&max-keys=8'),('sdl',f'https://locate.ncbi.nlm.nih.gov/sdl/2/retrieve?acc={k}')]:
  try:
   req=urllib.request.Request(url,headers={'Range':'bytes=0-1048575'} if name=='aws' else {})
   t=time.monotonic()
   with urllib.request.urlopen(req,timeout=10) as f:
    b=f.read(1048576)
    if name=='aws':v=[f.status,f.headers.get('Content-Range'),f.headers.get('ETag'),len(b),round(time.monotonic()-t,2),b[:8].hex()]
    elif name=='src':v=[e.text for e in ET.fromstring(b).findall('.//{*}Key')]
    else:v=[[z.get('type'),z.get('size'),z.get('md5'),[urllib.parse.urlparse(l.get('link','')).hostname for l in z.get('locations',[])]] for z in json.loads(b)['result'][0]['files']]
  except Exception as e:v=str(e)[:80]
  results[k][name]=v
  (out/'probe.json').write_text(json.dumps(results))
  package.save(out,key)
  Path('sealed.bin').replace('checkpoint.bin')
