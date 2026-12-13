import os,csv,getpass,json,subprocess,sys,time,signal,hashlib,shutil,secrets
from pathlib import Path
import cloud,worker
os.chdir(Path(__file__).resolve().parent)
def workload(ssh,out):
 def call(cmd,**kw):
  return subprocess.run(ssh+[cmd],check=True,timeout=kw.pop('timeout',180),**kw)
 call('cloud-init status --wait >/dev/null && mkdir /root/pilot')
 for name in ['worker.py','pilot.csv']:
  call('cat > /root/pilot/'+name,input=Path(name).read_bytes())
 call('cd /root/pilot || exit 1; nohup timeout 13800 python3 -u worker.py >log 2>&1 </dev/null & sleep 2',capture_output=True)
 for r in csv.DictReader(open('pilot.csv')):
  k=r['run_accession']
  while True:
   state=call("cd /root/pilot && if test -f "+k+"/summary.json; then echo ready; elif pgrep -f '^python3 -u worker.py$' >/dev/null; then echo busy; else tail -10 log; echo failed; fi",capture_output=True,text=True).stdout.strip()
   if state=='ready':break
   if state!='busy':raise RuntimeError('Worker stopped')
   time.sleep(30)
  dest=out/k;dest.mkdir()
  for f in ['summary.json','SJ.out.tab.gz','Log.final.out']:
   with open(dest/f,'wb') as stream:call('cat /root/pilot/'+k+'/'+f,stdout=stream)
  meta=json.loads((dest/'summary.json').read_text())
  assert meta['run']==k and meta['sha256']==worker.digest(dest/'SJ.out.tab.gz')
  print('Library verified',flush=True)

def main():
 import package
 os.umask(0o077)
 name='ela-four-'+os.environ['GITHUB_RUN_ID']+'-1'
 if not cloud.NAME.fullmatch(name):raise ValueError('Invalid run')
 api=cloud.Cloud(os.environ.pop('HCLOUD_TOKEN'))
 if sys.argv[1]=='cleanup':
  cloud.cleanup(api,name=name)
  return
 if sys.argv[1]!='run' or os.environ['GITHUB_RUN_ATTEMPT']!='1':raise ValueError('Manual first attempt only')
 recipient=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ.pop('RECIPIENT')))
 package.seal(b'check',recipient)
 package.prepare(os.environ.pop('PRIVATE_MANIFEST'))
 out=Path('output')
 out.mkdir()
 def stop(*args):
  signal.alarm(0)
  raise TimeoutError('Pilot interrupted')
 signal.signal(signal.SIGTERM,stop)
 signal.signal(signal.SIGALRM,stop)
 signal.alarm(14400)
 try:
  cloud.run(api,name,out,workload)
 finally:
  signal.alarm(0)
  package.save(out,recipient)
if __name__=='__main__':main()
