import json,statistics as st,re
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("p","psi.py"); p=module_from_spec(sp); sp.loader.exec_module(p)
tri=json.load(open("triplets.json")); G=json.load(open("gtex_background.json"))
PANEL=["SETD5","ZBTB38","PLEKHA3","PIGX"]
# group map for SRP056477
grp={}
import csv
with open("srav3h_samples.tsv") as fh:
    h=fh.readline().split("\t")
    for ln in fh:
        f=ln.rstrip("\n").split("\t")
        if len(f)<25 or f[2]!="SRP056477": continue
        attr=f[23]
        gt=re.search(r"genotype;;([^|]+)",attr); ts=re.search(r"tissue;;([^|]+)",attr)
        g=(gt.group(1) if gt else "?").strip(); t=(ts.group(1) if ts else "?").strip()
        dz="ALS" if ("ALS" in g) else ("Healthy" if "Healthy" in g else g)
        grp[int(f[0])]=(dz,g,t)
def psi_all(ev,mindenom=20):
    chrom=ev["chr"];up=ev["up"];dn=ev["dn"];sk=ev["skip"]
    a=min(up[0],dn[0],sk[0])-60;b=max(up[1],dn[1],sk[1])+60
    txt=p.fetch_cache("srav3h",chrom,a,b)
    U=p.junc(txt,*up);D=p.junc(txt,*dn);S=p.junc(txt,*sk)
    out={}
    for r in set(U)|set(D)|set(S):
        u=U.get(r,0);d=D.get(r,0);s=S.get(r,0);incl=(u+d)/2.0;den=incl+s
        if den>=mindenom: out[r]=incl/den
    return out
from itertools import combinations
def ranksum(a,b):
    # Mann-Whitney U two-sided normal approx
    import math
    comb=[(x,0) for x in a]+[(y,1) for y in b]; comb.sort()
    n1,n2=len(a),len(b); 
    if n1==0 or n2==0: return None
    ranks=[0]*len(comb); i=0
    while i<len(comb):
        j=i
        while j+1<len(comb) and comb[j+1][0]==comb[i][0]: j+=1
        r=(i+j)/2.0+1
        for k in range(i,j+1): ranks[k]=r
        i=j+1
    R1=sum(ranks[k] for k in range(len(comb)) if comb[k][1]==0)
    U1=R1-n1*(n1+1)/2.0; mu=n1*n2/2.0; sd=math.sqrt(n1*n2*(n1+n2+1)/12.0)
    if sd==0: return None
    z=(U1-mu)/sd
    pp=math.erfc(abs(z)/math.sqrt(2))
    return round(pp,4)
print("SRP056477 (Prudencio 2015, GSE67196): ALS vs Healthy, by tissue\n")
res={}
for tissue in ["Frontal Cortex","Cerebellum"]:
    print(f"== {tissue} ==")
    for g in PANEL:
        psi=psi_all(tri[g])
        als=[v for r,v in psi.items() if r in grp and grp[r][0]=="ALS" and grp[r][2]==tissue]
        hea=[v for r,v in psi.items() if r in grp and grp[r][0]=="Healthy" and grp[r][2]==tissue]
        if als and hea:
            pp=ranksum(hea,als)
            print(f"  {g:8} Healthy med={st.median(hea):.3f}(n{len(hea)})  ALS med={st.median(als):.3f}(n{len(als)})  d={st.median(als)-st.median(hea):+.3f}  MWU p={pp}")
            res[f"{tissue}|{g}"]=dict(healthy_med=round(st.median(hea),4),healthy_n=len(hea),als_med=round(st.median(als),4),als_n=len(als),delta=round(st.median(als)-st.median(hea),4),mwu_p=pp)
        else:
            print(f"  {g:8} insufficient (ALS n{len(als)} Healthy n{len(hea)})")
json.dump(res,open("als_contrast.json","w"),indent=1)
