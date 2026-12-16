import json,statistics as st
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("p","psi.py"); p=module_from_spec(sp); sp.loader.exec_module(p)
tri=json.load(open("triplets.json")); G=json.load(open("gtex_background.json"))
PANEL=["SETD5","ZBTB38","PLEKHA3","PIGX"]
# rail -> study ; study -> title ; rail->sampletitle
rail_study={}; study_title={}
for ln in open("rail_meta.tsv"):
    f=ln.rstrip("\n").split("\t")
    if len(f)<3: continue
    rail_study[f[0]]=f[1]; study_title.setdefault(f[1],f[2])
MATR3_STUDIES={"SRP013565","ERP105194","SRP132715","DRP003718","SRP091981"}  # exclude MATR3-perturbation/CLIP studies from discovery
def per_sample_psi(ev,mindenom=20):
    chrom=ev["chr"];up=ev["up"];dn=ev["dn"];sk=ev["skip"]
    a=min(up[0],dn[0],sk[0])-60;b=max(up[1],dn[1],sk[1])+60
    txt=p.fetch_cache("srav3h",chrom,a,b)
    U=p.junc(txt,*up);D=p.junc(txt,*dn);S=p.junc(txt,*sk)
    rails=set(U)|set(D)|set(S); out={}
    for r in rails:
        u=U.get(r,0);d=D.get(r,0);s=S.get(r,0);incl=(u+d)/2.0;denom=incl+s
        if denom>=mindenom: out[r]=incl/denom
    return out
# study -> gene -> list of psi
from collections import defaultdict
study_vals=defaultdict(lambda: defaultdict(list))
p90={g:G[g]["p90"] for g in PANEL}
for g in PANEL:
    psi=per_sample_psi(tri[g])
    for rail,v in psi.items():
        stu=rail_study.get(str(rail))
        if not stu: continue
        study_vals[stu][g].append(v)
# score studies
rows=[]
for stu,gv in study_vals.items():
    if stu in MATR3_STUDIES: continue
    hits=0; details=[]; ncov=0
    for g in PANEL:
        vals=gv.get(g,[])
        if len(vals)>=3:
            med=st.median(vals); ncov+=1
            above=med>p90[g]
            if above: hits+=1
            details.append(f"{g}:{med:.2f}(n{len(vals)}){'*' if above else ''}")
    if ncov>=2:
        rows.append((hits,ncov,stu,study_title.get(stu,'')[:70]," ".join(details)))
rows.sort(key=lambda x:(-x[0],-x[1]))
print("GTEx p90 thresholds:",{g:round(p90[g],3) for g in PANEL})
print(f"\nTop studies by #reporters above GTEx-p90 (>=2 reporters covered, MATR3 studies excluded):\n")
for hits,ncov,stu,tit,det in rows[:25]:
    print(f"[{hits}/{ncov}] {stu} {tit}\n        {det}")
json.dump([dict(hits=h,ncov=n,study=s,title=t,detail=d) for h,n,s,t,d in rows],open("discovery_rank.json","w"),indent=1)
print("\nstudies scored:",len(rows))
