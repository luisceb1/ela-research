import os,csv,getpass,json,subprocess,sys,time,signal,hashlib,shutil,secrets
from pathlib import Path
import cloud,worker
os.chdir(Path(__file__).resolve().parent)
def preflight():
 import package,urllib.request
 raw=os.environ.pop('PRIVATE_MANIFEST')
 package.prepare(raw)
 canonical='\n'.join(' '.join(line.split()) for line in raw.strip().splitlines())
 if hashlib.sha256(canonical.encode()).hexdigest()!='7224d0e27766ceed9e0e91b71f733631edf1986f8e9a9abee6aff40b62f0661f':raise ValueError('Manifest differs from archived ENA records')
 rows=list(csv.DictReader(open('pilot.csv')))
 for row in rows:
  url='https://www.ebi.ac.uk/ena/portal/api/filereport?accession='+row['run_accession']+'&result=read_run&fields=run_accession,fastq_ftp,fastq_bytes,fastq_md5,read_count&format=json'
  import urllib.parse
  search='https://www.ebi.ac.uk/ena/portal/api/search?result=read_run&query='+urllib.parse.quote('run_accession="'+row['run_accession']+'"')+'&fields=run_accession,fastq_ftp,fastq_bytes,fastq_md5,read_count&format=json'
  for endpoint in [search,url]:
   try:
    with urllib.request.urlopen(endpoint,timeout=20) as res:record,=json.load(res)
    break
   except (OSError,ValueError) as err:
    print('Portal unavailable',repr(err))
  else:
   print('Archived ENA metadata used',row['run_accession'])
   continue
  for field in row:
   if str(record[field])!=row[field]:raise ValueError(('ENA mismatch',field,record[field],row[field]))
 print('Eight archived file records checked',flush=True)

def workload(ssh,out):
 try:
  execute(ssh,out)
 finally:
  # Only bounded worker logs, never the controller environment or credentials.
  cmd = "cd /root/pilot || exit 1; for f in install.log log index/Log.out Log.out align.Log.out align.Log.progress.out; do if test -f $f; then echo $f; tail -c 32768 $f; fi; done; df -h /; free -m"
  try:
   result=subprocess.run(ssh+[cmd],capture_output=True,timeout=15,check=True)
   (out/'worker.log').write_bytes(result.stdout)
  except (OSError,subprocess.SubprocessError):
   (out/'unavailable.txt').write_text('Remote log unavailable')

def execute(ssh,out):
 def call(cmd,**kw):
  return subprocess.run(ssh+[cmd],check=True,timeout=kw.pop('timeout',180),**kw)
 call('cloud-init status --wait >/dev/null && mkdir /root/pilot')
 call('export DEBIAN_FRONTEND=noninteractive; apt-get -o Acquire::Retries=3 update -qq && apt-get -o Acquire::Retries=3 install -y --no-install-recommends sra-toolkit > /root/pilot/install.log && command -v fastq-dump',timeout=480)
 for name in ['worker.py','sra_stage.py','pilot.csv','verified.json']:
  call('cat > /root/pilot/'+name,input=Path(name).read_bytes())
 for i,k in enumerate(json.loads(Path('verified.json').read_text())):
  f=k+'.sra'
  for attempt in range(2):
   try:
    with open(f,'rb') as src:call('cat > /root/pilot/'+f+'.part && mv /root/pilot/'+f+'.part /root/pilot/'+f,stdin=src,timeout=900)
    break
   except subprocess.SubprocessError:
    if attempt:raise
  if i==0:
   call('cd /root/pilot || exit 1; nohup timeout 13800 python3 -u worker.py >log 2>&1 </dev/null & sleep 2',capture_output=True)
 for r in csv.DictReader(open('pilot.csv')):
  k=r['run_accession']
  while True:
   for attempt in range(3):
    try:
     state=call("cd /root/pilot && if test -f "+k+"/summary.json; then echo ready; elif pgrep -f '^python3 -u worker.py$' >/dev/null; then echo busy; else tail -10 log; echo failed; fi",capture_output=True,text=True).stdout.strip()
     break
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
     if attempt==2:raise
     time.sleep(5)
   if state=='ready':break
   if state!='busy':raise RuntimeError('Worker stopped')
   time.sleep(30)
  dest=out/k;dest.mkdir()
  for f in ['summary.json','SJ.out.tab.gz','Log.final.out']:
   with open(dest/f,'wb') as stream:call('cat /root/pilot/'+k+'/'+f,stdout=stream)
  meta=json.loads((dest/'summary.json').read_text())
  assert meta['run']==k and meta['sha256']==worker.digest(dest/'SJ.out.tab.gz')
  import package
  package.save(out,package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT'])))
  Path('sealed.bin').replace('checkpoint.bin')
  print('Library verified',flush=True)

def main():
 import package
 os.umask(0o077)
 name='ela-four-'+os.environ['GITHUB_RUN_ID']+'-1'
 if not cloud.NAME.fullmatch(name):raise ValueError('Invalid run')
 if sys.argv[1] in ('metadata','stage'):
  import traceback,contextlib
  recipient=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT']))
  out=Path('output')
  out.mkdir(exist_ok=True)
  try:
   with open(out/(sys.argv[1]+'.log'),'w') as stream,contextlib.redirect_stdout(stream):
    if sys.argv[1]=='metadata':preflight()
    else:
     def checkpoint(*args):
      stream.flush()
      package.save(out,recipient)
      Path('sealed.bin').replace('checkpoint.bin')
     checkpoint()
     worker.pair(next(csv.DictReader(open('pilot.csv'))),report=checkpoint)
  except Exception:
   (out/'preflight-error.txt').write_text(traceback.format_exc())
   package.save(out,recipient)
   raise
  return
 api=cloud.Cloud(os.environ.pop('HCLOUD_TOKEN'))
 if sys.argv[1]=='cleanup':
  cloud.cleanup(api,name=name)
  return
 if sys.argv[1]!='run' or os.environ['GITHUB_RUN_ATTEMPT']!='1':raise ValueError('Manual first attempt only')
 recipient=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ['RECIPIENT']))
 package.seal(b'check',recipient)
 hashes=json.loads(Path('verified.json').read_text())
 assert len(hashes)==18 and all(Path(k+'.sra').is_file() for k in hashes)
 assert Path('output/conversion.json').is_file()
 out=Path('output')
 out.mkdir(exist_ok=True)
 def stop(*args):
  signal.alarm(0)
  raise TimeoutError('Pilot interrupted')
 signal.signal(signal.SIGTERM,stop)
 signal.signal(signal.SIGALRM,stop)
 signal.alarm(14100)
 try:
  cloud.run(api,name,out,workload,lease_seconds=14100)
 except Exception as exc:
  import traceback
  frames=[(Path(f.filename).name,f.name,f.lineno) for f in traceback.extract_tb(exc.__traceback__)]
  (out/'controller.json').write_text(json.dumps(dict(error=type(exc).__name__,frames=frames,code=getattr(exc,'returncode',None))))
  raise
 finally:
  signal.alarm(0)
  package.save(out,recipient)
if __name__=='__main__':main()



