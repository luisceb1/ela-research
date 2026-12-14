import os,hashlib,subprocess,sys,zipfile,json
from pathlib import Path
slot=int(sys.argv[1])
root='https://api.github.com/repos/luisceb1/ela-research/actions/'
def get(url,dest):
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','600','--proto','=https','--config','-','-o',dest,url],input=('header = "Authorization: Bearer '+os.environ['GH_TOKEN']+'"\n').encode(),check=True)
get(root+'runs/49261604626/artifacts','index.json')
a,=[x for x in json.load(open('index.json'))['artifacts'] if x['name']==f'blocks-{slot}']
assert not a['expired'] and a['size_in_bytes']<3100000000
get(root+'artifacts/'+str(a['id'])+'/zip','blocks.zip')
with open('blocks.zip','rb') as f:
    assert 'sha256:'+hashlib.file_digest(f,'sha256').hexdigest()==a['digest']
with zipfile.ZipFile('blocks.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'wrapped.bin'}|{f'{i:04}.bin' for i in range(len(z.namelist())-1)}
    for name in ['wrapped.bin','0000.bin']:
        Path('sample').mkdir(exist_ok=True)
        Path('sample',name).write_bytes(z.read(name))
