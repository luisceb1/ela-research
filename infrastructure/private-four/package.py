import hashlib,os,base64,json,csv,io,re,tarfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PublicKey,X25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

def derive(priv,pub):
    return HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=b'private-pilot-v1').derive(priv.exchange(pub))

def seal(data,recipient):
    ephemeral=X25519PrivateKey.generate()
    prefix=ephemeral.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
    iv=os.urandom(12)
    return prefix+iv+AESGCM(derive(ephemeral,recipient)).encrypt(iv,data,prefix)

def unseal(blob,key):
    peer=X25519PublicKey.from_public_bytes(blob[:32])
    return AESGCM(derive(key,peer)).decrypt(blob[32:44],blob[44:],blob[:32])

def canonical(spec):
    return '\n'.join(' '.join(line.split()) for line in spec.strip().splitlines())

def prepare(spec,count=4,pin=None,max_bytes=4000000000):
    if pin is not None and hashlib.sha256(canonical(spec).encode()).hexdigest()!=pin:
        raise ValueError('Manifest differs from the pinned manifest')
    rows=[]
    for line in spec.strip().splitlines():
        k,n,size,md=line.split()
        if not re.fullmatch(r'SRR[0-9]{8}',k) or not re.fullmatch(r'[a-f0-9]{32};[a-f0-9]{32}',md):
            raise ValueError('Manifest format')
        if not 0<int(n)<=100000000 or not re.fullmatch(r'[0-9]{1,10};[0-9]{1,10}',size) or max(map(int,size.split(';')))>max_bytes:
            raise ValueError('Manifest bounds')
        stem=f'ftp.sra.ebi.ac.uk/vol1/fastq/{k[:6]}/0{k[-2:]}/{k}/{k}'
        rows.append([k,n,size,stem+'_1.fastq.gz;'+stem+'_2.fastq.gz',md])
    if len(rows)!=count or len(set(r[0] for r in rows))!=count:raise ValueError(f'Need {count} distinct runs')
    with open('pilot.csv','w') as f:
        csv.writer(f).writerows([['run_accession','read_count','fastq_bytes','fastq_ftp','fastq_md5'],*rows])

def save(directory,recipient):
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w:gz') as archive:
        archive.add(directory,arcname='output')
    Path('sealed.bin').write_bytes(seal(buf.getvalue(),recipient))
