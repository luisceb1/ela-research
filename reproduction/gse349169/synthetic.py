from pathlib import Path
import subprocess
pairs=[];want=[]
def rc(s):return s.translate(str.maketrans('ACGT','TGCA'))[::-1]
for r in Path('junctions.tsv').read_text().splitlines():
 g,a,b,_=r.split()
 for h in [11,12,15,16,20,32]:
  for f in [lambda x:x,rc]:
   for i in [1,2,3]:
    q=f(a[-h:]+b[:h]).ljust(101,'N');z='N'*101
    pairs.append((q if i&1 else z)+(q if i&2 else z))
    if h>=12:want.append(('sample',str(len(pairs)),g,str(h),str(i)))
pairs.append(('N'*85+a[-16:]+b[:16]+'N'*85))
p=subprocess.run(['./paired','sample','101',str(len(pairs)),'1'],input='\n'.join(pairs)+'\n',text=True,capture_output=True,check=True)
assert [tuple(x.split()) for x in p.stdout.splitlines()]==want
print(len(pairs),'pairs OK')
