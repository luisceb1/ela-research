import json,urllib.request,urllib.parse,time,os,statistics as st
BASE="https://snaptron.cs.jhu.edu/%s/snaptron?regions=%s&exact=0"
def fetch_cache(comp,chrom,a,b):
    fn="cache/%s_%s_%d_%d.tsv"%(comp,chrom,a,b)
    if os.path.exists(fn) and os.path.getsize(fn)>0: return open(fn).read()
    u=BASE%(comp,urllib.parse.quote("%s:%d-%d"%(chrom,a,b)))
    for k in range(5):
        try:
            with urllib.request.urlopen(u,timeout=120) as r: d=r.read().decode(); break
        except Exception:
            if k==4: raise
            time.sleep(3*2**k)
    open(fn,"w").write(d); return d
def samples(field):
    d={}
    for tok in field.split(","):
        if ":" in tok:
            r,c=tok.split(":"); 
            try: d[int(r)]=int(c)
            except: pass
    return d
def junc(txt,s0,e0):
    """return samples dict for the junction with exact start s0,end e0"""
    for ln in txt.splitlines():
        if ln.startswith("DataSource") or not ln.strip(): continue
        f=ln.split("\t")
        try:
            if int(f[3])==s0 and int(f[4])==e0: return samples(f[12])
        except: pass
    return {}
def psi_map(comp,ev,mindenom=20):
    chrom=ev["chr"]; up=ev["up"]; dn=ev["dn"]; sk=ev["skip"]
    a=min(up[0],dn[0],sk[0])-60; b=max(up[1],dn[1],sk[1])+60
    txt=fetch_cache(comp,chrom,a,b)
    U=junc(txt,up[0],up[1]); D=junc(txt,dn[0],dn[1]); S=junc(txt,sk[0],sk[1])
    rails=set(U)|set(D)|set(S); out={}
    for r in rails:
        u=U.get(r,0); d=D.get(r,0); s=S.get(r,0)
        incl=(u+d)/2.0; denom=incl+s
        if denom>=mindenom: out[r]=incl/denom
    return out
if __name__=="__main__":
    tri=json.load(open("triplets.json"))
    order=["ST7","DDAH1","PIGX","PLEKHA3","SETD5","C7orf44","ZBTB38","KIAA1712"]
    rep={}
    for g in order:
        m=psi_map("gtexv2",tri[g])
        vals=sorted(m.values())
        n=len(vals)
        med=st.median(vals) if vals else None
        p90=vals[int(.9*n)] if n else None
        frac50=sum(v>0.5 for v in vals)/n if n else None
        rep[g]=dict(n=n,median=round(med,4) if med is not None else None,
                    p90=round(p90,4) if p90 is not None else None,
                    frac_incl_gt50=round(frac50,4) if frac50 is not None else None)
        print(f"{g:9} n={n:6} medianPSI={med:.4f} p90={p90:.4f} frac>0.5={frac50:.4f}")
    json.dump(rep,open("gtex_background.json","w"),indent=1)
