import os,tempfile,csv
import cloud,package
from cryptography.exceptions import InvalidTag
key=package.X25519PrivateKey.generate()
blob=package.seal(b'dummy',key.public_key())
assert package.unseal(blob,key)==b'dummy'
try:package.unseal(blob[:-1]+bytes([blob[-1]^1]),key)
except InvalidTag:pass
else:raise AssertionError
assert not cloud.owned({'name':'other'},'other')
class Mock:
 def request(self,*args):
  return {'server_types':[{'prices':[{'location':'nbg1','price_hourly':{'gross':'0.60'}}]}]}
try:cloud.check_price(Mock())
except RuntimeError:pass
else:raise AssertionError
with tempfile.TemporaryDirectory() as tmp:
 os.chdir(tmp)
 spec='\n'.join('SRR1234560%d 1 1;1 %s;%s'%(i,'a'*32,'b'*32) for i in range(4))
 package.prepare(spec)
 assert len(list(csv.DictReader(open('pilot.csv'))))==4
 try:package.prepare(spec.replace('SRR12345600','../fake'))
 except ValueError:pass
 else:raise AssertionError
print('Synthetic checks passed')

import launch,io,tarfile,subprocess
from unittest.mock import patch
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 os.chdir(tmp)
 out=Path('output')
 out.mkdir()
 marker=b'private synthetic worker failure'
 with patch.object(launch,'execute',side_effect=RuntimeError('test')), patch.object(subprocess,'run',return_value=subprocess.CompletedProcess([],0,stdout=marker)):
  try:launch.workload([],out)
  except RuntimeError:pass
  else:raise AssertionError
 package.save(out,key.public_key())
 sealed=Path('sealed.bin').read_bytes()
 assert marker not in sealed
 with tarfile.open(fileobj=io.BytesIO(package.unseal(sealed,key))) as archive:
  assert archive.extractfile('output/worker.log').read()==marker
print('Encrypted failure test passed')
