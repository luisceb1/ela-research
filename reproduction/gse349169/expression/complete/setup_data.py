"""Public references for rebuilding the index, version-locked by digest."""
from pathlib import Path
import subprocess,hashlib,time
for d in ['work','raw','data','complete/out','complete/temp','complete/log']:Path(d).mkdir(exist_ok=True,parents=True)
base='https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_'
refs={
    'raw/v28.gz':'28/gencode.v28.transcripts.fa.gz',
    'raw/tx.fa.gz':'44/gencode.v44.transcripts.fa.gz',
    'raw/v45.gz':'45/gencode.v45.primary_assembly.annotation.gtf.gz',
    'data/v28.gtf.gz':'28/gencode.v28.annotation.gtf.gz',
    'data/v44.gtf.gz':'44/gencode.v44.annotation.gtf.gz',
    'raw/v50.transcripts.fa.gz':'50/gencode.v50.transcripts.fa.gz',
    'raw/v50.annotation.gtf.gz':'50/gencode.v50.annotation.gtf.gz'}
hashes={l.split()[1]:l.split()[0] for l in Path('reference.sha256').read_text().splitlines()}
for path,suffix in refs.items():
    p=Path(path)
    if not p.exists():
        t=p.with_suffix(p.suffix+'.tmp')
        for attempt in range(7):
            r=subprocess.run(['curl','-fsSL','--max-time','420','--connect-timeout','20','-C','-',base+suffix,'-o',str(t)])
            if t.exists() and hashlib.sha256(t.read_bytes()).hexdigest()==hashes[path]:t.rename(p);break
            time.sleep(attempt+1)
    assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==hashes[path],path
    print('OK',p)
