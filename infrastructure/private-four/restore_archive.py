"""Offline recovery. Pass report ZIP, blocks ZIP, private key path, output path.
Keep the recovery key off public runners. Re-run to resume at a verified boundary.
"""
import json,io,tarfile,sys,hashlib,zipfile,os
from pathlib import Path
import package
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def read_report(path,key):
    with zipfile.ZipFile(path) as z:
        data=package.unseal(z.read('checkpoint.bin'),key)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        return json.load(tar.extractfile('output/probe.json'))

def restore(meta,blocks,key,dest):
    dest=Path(dest)
    if dest.exists():raise FileExistsError(dest)
    partial=Path(str(dest)+'.partial')
    md=hashlib.md5()
    length=0
    with zipfile.ZipFile(blocks) as z:
        aes=AESGCM(package.unseal(z.read('wrapped.bin'),key))
        with partial.open('a+b') as out:
            out.seek(0)
            for i,sha in enumerate(meta['blocks']):
                n=min(32*1024**2,meta['size']-length)
                data=out.read(n)
                if len(data)!=n or hashlib.sha256(data).hexdigest()!=sha:
                    out.seek(length)
                    out.truncate()
                    blob=z.read(f'{i:04}.bin')
                    data=aes.decrypt(blob[:12],blob[12:],f"{meta['slot']}:{i}".encode())
                    if len(data)!=n or hashlib.sha256(data).hexdigest()!=sha:
                        raise ValueError('Block mismatch')
                    out.write(data)
                    out.flush()
                md.update(data)
                length+=len(data)
            out.truncate(length)
    if not meta['verified'] or length!=meta['size'] or md.hexdigest()!=meta['md5']:
        raise ValueError('Incomplete or invalid archive, retained as partial')
    partial.rename(dest)
if __name__=='__main__':
    os.umask(0o077)
    report,blocks,secret,dest=sys.argv[1:]
    key=package.X25519PrivateKey.from_private_bytes(Path(secret).read_bytes())
    restore(read_report(report,key),blocks,key,dest)
