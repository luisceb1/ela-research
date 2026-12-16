import json,statistics as st
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("p","psi.py"); p=module_from_spec(sp); sp.loader.exec_module(p)
tri=json.load(open("triplets.json"))
G=json.load(open("gtex_background.json"))
# positive-control rail_id groups
HeLa_ctrl_cyt=[467333,467341,467357]; HeLa_ctrl_nuc=[467349,467365,467373]
HeLa_kd_cyt=[467381,467397,467460,467476,467493,467508]; HeLa_kd_nuc=[467389,467404,467468,467484,467501,467516]
Hep_kd=[1001545,1001560]; Hep_nt=[1000232,1000248,1001512,1001528]
K562_kd=[502454,502462]; K562_nt=[1000265,1000281,1001032,1001596,1001609]
def psi_for(comp,ev,rails,mindenom=20):
    chrom=ev["chr"]; up=ev["up"]; dn=ev["dn"]; sk=ev["skip"]
    a=min(up[0],dn[0],sk[0])-60; b=max(up[1],dn[1],sk[1])+60
    txt=p.fetch_cache(comp,chrom,a,b)
    U=p.junc(txt,up[0],up[1]); D=p.junc(txt,dn[0],dn[1]); S=p.junc(txt,sk[0],sk[1])
    out={}
    for r in rails:
        u=U.get(r,0); d=D.get(r,0); s=S.get(r,0); incl=(u+d)/2.0; denom=incl+s
        out[r]=round(incl/denom,4) if denom>=mindenom else None
    return out
def summ(d):
    v=[x for x in d.values() if x is not None]
    return (round(st.mean(v),4),len(v)) if v else (None,0)
order=["DDAH1","PIGX","PLEKHA3","SETD5","ZBTB38","C7orf44","ST7","KIAA1712"]
rows=[]
print(f'{"gene":9} {"GTExmed":>7} | HeLa cyt ctrl->KD (d) | HeLa nuc ctrl->KD (d) | HepG2 nt->KD | K562 nt->KD')
res={}
for g in order:
    ev=tri[g]
    hcc=summ(psi_for("srav3h",ev,HeLa_ctrl_cyt)); hck=summ(psi_for("srav3h",ev,HeLa_kd_cyt))
    hnc=summ(psi_for("srav3h",ev,HeLa_ctrl_nuc)); hnk=summ(psi_for("srav3h",ev,HeLa_kd_nuc))
    hpc=summ(psi_for("srav3h",ev,Hep_nt)); hpk=summ(psi_for("srav3h",ev,Hep_kd))
    kcc=summ(psi_for("srav3h",ev,K562_nt)); kck=summ(psi_for("srav3h",ev,K562_kd))
    def fmt(c,k):
        if c[0] is None or k[0] is None: return f"  NA({c[1]}/{k[1]})"
        return f"{c[0]:.3f}->{k[0]:.3f} ({k[0]-c[0]:+.3f})"
    gm=G[g]["median"]
    print(f'{g:9} {gm:7.3f} | {fmt(hcc,hck)} | {fmt(hnc,hnk)} | {fmt(hpc,hpk)} | {fmt(kcc,kck)}')
    res[g]=dict(gtex_median=gm,
                hela_cyt=dict(ctrl=hcc,kd=hck),hela_nuc=dict(ctrl=hnc,kd=hnk),
                hepg2=dict(nt=hpc,kd=hpk),k562=dict(nt=kcc,kd=kck))
json.dump(res,open("poscontrol.json","w"),indent=1)
