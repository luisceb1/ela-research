import os,tempfile,hashlib,zipfile
from pathlib import Path
import package,restore_archive
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    key=package.X25519PrivateKey.generate()
    raw=os.urandom(32)
    aes=AESGCM(raw)
    a=b'a'*(32*1024**2)
    b=b'end'
    m=dict(slot=0,size=len(a+b),md5=hashlib.md5(a+b).hexdigest(),blocks=[hashlib.sha256(x).hexdigest() for x in (a,b)],verified=True)
    with zipfile.ZipFile('data.zip','w') as z:
        z.writestr('wrapped.bin',package.seal(raw,key.public_key()))
        for i,part in enumerate([a,b]):
            nonce=os.urandom(12)
            z.writestr(f'{i:04}.bin',nonce+aes.encrypt(nonce,part,f'0:{i}'.encode()))
    try:restore_archive.restore(dict(m,verified=False,blocks=m['blocks'][:1]),'data.zip',key,'sim')
    except ValueError:pass
    assert Path('sim.partial').read_bytes()==a
    restore_archive.restore(m,'data.zip',key,'sim')
    assert Path('sim').read_bytes()==a+b
print('Verified partial recovery and final MD5')
