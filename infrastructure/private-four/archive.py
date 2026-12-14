import os,csv,time,json,hashlib,subprocess,re,sys
from pathlib import Path
import package
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
os.chdir(Path(__file__).parent)
def fetch(url,start,end,total):
    import threading
    header='headers-'+str(threading.get_ident())
    for attempt in range(6):
        try:
            r=subprocess.run(['curl','-fsS','--connect-timeout','12','--max-time','120','--range',f'{start}-{end}','--max-filesize',str(end-start+1),'-D',header,url],capture_output=True,check=True,timeout=130)
            if len(r.stdout)==end-start+1 and f'content-range: bytes {start}-{end}/{total}' in Path(header).read_text().lower().splitlines():
                return r.stdout
        except subprocess.SubprocessError:pass
        time.sleep(2**attempt)
    raise RuntimeError('range unavailable')

def main():
    os.umask(0o077)
    recipient=package.X25519PublicKey.from_public_bytes(bytes.fromhex(os.environ.pop('RECIPIENT')))
    package.prepare(os.environ.pop('PRIVATE_MANIFEST'))
    slot=int(sys.argv[1])
    row=list(csv.DictReader(open('pilot.csv')))[slot]
    k=row['run_accession']
    url=f'https://sra-pub-run-odp.s3.amazonaws.com/sra/{k}/{k}'
    report=Path('output')
    report.mkdir()
    folder=Path('blocks')
    folder.mkdir()
    key=os.urandom(32)
    aes=AESGCM(key)
    (folder/'wrapped.bin').write_bytes(package.seal(key,recipient))
    started=time.monotonic()
    state=dict(slot=slot,run=k,verified=False,blocks=[])
    def save():
        state['seconds']=round(time.monotonic()-started,2)
        (report/'probe.json').write_text(json.dumps(state))
        package.save(report,recipient)
        Path('sealed.bin').replace('checkpoint.bin')
    save()
    try:
        raw=subprocess.check_output(['curl','-fsS','--retry','4','--max-time','25','https://locate.ncbi.nlm.nih.gov/sdl/2/retrieve?acc='+k])
        info,=[x for x in json.loads(raw)['result'][0]['files'] if x['type']=='sra']
        size=int(info['size'])
        expected=info['md5']
        if not (0<size<3_000_000_000 and re.fullmatch('[a-f0-9]{32}',expected)):raise ValueError('metadata')
        if hashlib.sha256(f'{k}:{size}:{expected}'.encode()).hexdigest() not in PINS:raise ValueError('snapshot mismatch')
        state.update(size=size,md5=expected)
        md=hashlib.md5()
        block=32*1024**2
        for n,start in enumerate(range(0,size,block)):
            data=fetch(url,start,min(size,start+block)-1,size)
            md.update(data)
            nonce=os.urandom(12)
            aad=f'{slot}:{n}'.encode()
            cipher=aes.encrypt(nonce,data,aad)
            if aes.decrypt(nonce,cipher,aad)!=data:raise ValueError('encryption')
            (folder/f'{n:04}.bin').write_bytes(nonce+cipher)
            state['blocks'].append(hashlib.sha256(data).hexdigest())
            save()
        if md.hexdigest()!=expected:raise ValueError('MD5')
        state['verified']=True
    except Exception as exc:
        state['error']=str(exc)[:400]
        raise
    finally:save()
PINS=['764080f4f031067444ab60abcfe26bd1cb63959c48879555cf16a8b83e7e80ee', '76c55eab185faa890f31972fd485d5f4cc8dcec15e6950b5d59cbc4de9e0d1cb', 'cd2e0aa9546718e40a78857465b16cd0a0d93a164481d4ad28cae13192550236', '0e3c7b326d9ae48a4ca59f73b88d0ffe0799f1234b48d85723e7a42b23f688ae']
if __name__=='__main__':main()

