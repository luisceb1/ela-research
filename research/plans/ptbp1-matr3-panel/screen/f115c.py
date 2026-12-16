import json,statistics as st,math
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location("p","psi.py"); p=module_from_spec(sp); sp.loader.exec_module(p)
tri=json.load(open("triplets.json")); G=json.load(open("gtex_background.json"))
PANEL=["SETD5","ZBTB38","PLEKHA3","PIGX","C7orf44"]
groups={
 "untransfected":[989501,989516,989531],
 "yfp_ctrl":[989545,989561,989579],
 "MATR3wt_OE":[989598,991245,991261],
 "MATR3_F115C_OE":[991276,991295,991310],
}
def psi_for(ev,rails,mindenom=20):
    chrom=ev["chr"];up=ev["up"];dn=ev["dn"];sk=ev["skip"]
    a=min(up[0],dn[0],sk[0])-60;b=max(up[1],dn[1],sk[1])+60
    txt=p.fetch_cache("srav3h",chrom,a,b)
    U=p.junc(txt,*up);D=p.junc(txt,*dn);S=p.junc(txt,*sk)
    out=[]
    for r in rails:
        u=U.get(r,0);d=D.get(r,0);s=S.get(r,0);incl=(u+d)/2.0;den=incl+s
        out.append(round(incl/den,4) if den>=mindenom else None)
    return out
res={}
print(f'{"gene":9} {"GTExmed":>7} | {"untransf":>18} {"yfp_ctrl":>18} {"MATR3wt_OE":>18} {"F115C_OE":>18}')
for g in PANEL:
    ev=tri[g]; row={}
    cells=[]
    for grp in ["untransfected","yfp_ctrl","MATR3wt_OE","MATR3_F115C_OE"]:
        vals=[v for v in psi_for(ev,groups[grp]) if v is not None]
        row[grp]=dict(vals=vals,n=len(vals),mean=round(st.mean(vals),4) if vals else None)
        m=row[grp]["mean"]
        cells.append(f'{(str(m)+" (n"+str(len(vals))+")") if m is not None else "NA":>18}')
    print(f'{g:9} {G[g]["median"]:7.3f} | {cells[0]} {cells[1]} {cells[2]} {cells[3]}')
    res[g]=row
# deltas
print("\nDeltas (prediction: WT_OE < ctrl for repressed exon; F115C>WT if F115C is loss-of-function):")
for g in PANEL:
    r=res[g]; c=r["yfp_ctrl"]["mean"]; wt=r["MATR3wt_OE"]["mean"]; mu=r["MATR3_F115C_OE"]["mean"]; un=r["untransfected"]["mean"]
    def d(a,b): return f'{b-a:+.3f}' if (a is not None and b is not None) else "NA"
    print(f'  {g:9} WT_OE-yfpctrl={d(c,wt)}  WT_OE-untransf={d(un,wt)}  F115C-WT={d(wt,mu)}  F115C-yfpctrl={d(c,mu)}')
json.dump(res,open("f115c_results.json","w"),indent=1)
