import sys,pathlib,subprocess,re,time
from pathlib import Path
def download(url,path):
 if Path(path).exists():return
 subprocess.run(['curl','-fsSL','--max-time','150','--retry','2',url,'-o',path+'.tmp'],check=True);Path(path+'.tmp').rename(path)
for k in sys.argv[1:]:
 if k.startswith('http'):download(k,k.split('/')[-1]);continue
 f=k+'.soft';download('https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE'+k+'&targ=all&form=text&view=quick',f)
 lines=Path(f).read_text(errors='replace').splitlines()
 print(k,[s[16:135] for s in lines if s.startswith('!Series_title')], [s[29:].split('/')[-1] for s in lines if s.startswith('!Series_supplementary_file')][:7],flush=True)
 time.sleep(.45)
