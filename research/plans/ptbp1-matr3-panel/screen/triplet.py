import json,urllib.request,urllib.parse,time,sys
BASE="https://snaptron.cs.jhu.edu/%s/snaptron?regions=%s&exact=0"
def fetch(comp,region):
    u=BASE%(comp,urllib.parse.quote(region))
    for a in range(4):
        try:
            with urllib.request.urlopen(u,timeout=90) as r: return r.read().decode()
        except Exception as e:
            if a==3: raise
            time.sleep(3*2**a)
def parse(txt):
    out=[]
    for ln in txt.splitlines():
        if ln.startswith("DataSource") or not ln.strip(): continue
        f=ln.split("\t")
        # cols: [3]=start [4]=end [12]=samples [13]=count [14]=covsum
        try: out.append((int(f[3]),int(f[4]),f[12],int(f[13]),int(f[14])))
        except: pass
    return out
def triplet(ev,comp="gtexv2"):
    cs,ce=ev["cs"],ev["ce"]; ss,se=ev["ss"],ev["se"]
    txt=fetch(comp,"%s:%d-%d"%(ev["chr"],ss-60,se+60))
    js=parse(txt)
    def near(v,t,tol=4): return abs(v-t)<=tol
    # skip: start~ss and end~se (se = liftover_skip_end-1 ; allow tol 3)
    skip=max([j for j in js if near(j[0],ss) and near(j[1],se,3)],key=lambda j:j[3],default=None)
    if not skip: return None
    A,B=skip[0],skip[1]
    up=max([j for j in js if j[0]==A and j[1]<cs and (cs-j[1])<=5],key=lambda j:j[3],default=None)
    dn=max([j for j in js if j[1]==B and j[0]>ce and (j[0]-ce)<=5],key=lambda j:j[3],default=None)
    return skip,up,dn
if __name__=="__main__":
    ev=json.load(open("events.json"))
    res={}
    for e in ev:
        t=triplet(e)
        if not t or not t[1] or not t[2]:
            print(e["gene"],"NO_TRIPLET"); continue
        skip,up,dn=t
        print(f'{e["gene"]:10} up={up[0]}-{up[1]}({up[3]}) dn={dn[0]}-{dn[1]}({dn[3]}) skip={skip[0]}-{skip[1]}({skip[3]})')
        res[e["gene"]]=dict(chr=e["chr"],up=[up[0],up[1]],dn=[dn[0],dn[1]],skip=[skip[0],skip[1]])
    json.dump(res,open("triplets.json","w"),indent=1)
    print("resolved",len(res),"/",len(ev))
