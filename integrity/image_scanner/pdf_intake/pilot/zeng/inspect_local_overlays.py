"""Posthoc local Zeng placement diagnostic; no forensic comparison or pixel exports.
Requires a lawfully obtained exact source PDF; no network access.
"""
import json, hashlib, io, platform, sys
from contextlib import closing
from pathlib import Path
import pypdfium2 as p, pypdfium2.raw as raw
import numpy as np
from PIL import Image
from importlib.metadata import version
P=Path(sys.argv[1])
OUT=Path(sys.argv[2])
def sha(x): return hashlib.sha256(x).hexdigest()
if OUT.exists():
    raise ValueError("Output must be new")
if P.stat().st_size!=53293 or sha(P.read_bytes())!="c24736ef700174906839ac95e9ba463d4920e0700f1ed1af4bc2d5f7c3e19f65":
    raise ValueError("Exact source identity mismatch")
def metrics(x,y,mask):
    xx,yy=x[mask],y[mask]; lx=xx@np.array([.299,.587,.114]); ly=yy@np.array([.299,.587,.114]); sd=[float(lx.std()),float(ly.std())]; corr=float(np.corrcoef(lx,ly)[0,1]) if min(sd)>=8 else None
    mae=float(np.abs(xx-yy).mean()); return dict(n=len(xx),sd=sd,r=corr,mae=mae,consistent=corr is not None and corr>=.95 and mae<=12)
report={'pdf_sha256':sha(P.read_bytes()),'pdf_bytes':P.stat().st_size,'versions':{k:version(k) for k in ['pypdfium2','Pillow','numpy']},'python':platform.python_version(),'margin_pt':2,'results':[]}
with p.PdfDocument(P) as doc:
 with closing(doc[0]) as pg:
  objs=list(pg.get_objects()); print('objects',len(objs)); assert pg.get_rotation()==0 and list(pg.get_bbox())==[0,0,612,792]
  with closing(pg.render(scale=2)) as b: rendered=np.array(b.to_pil().convert('RGB'))
  natives=[]
  for i,obj in enumerate(objs):
   if obj.type==raw.FPDF_PAGEOBJ_IMAGE:
    with closing(obj.get_bitmap(render=False)) as b: im=b.to_pil().convert('RGB'); a=np.array(im); w,h=im.size; f=io.BytesIO();im.save(f,format='PNG'); natives.append((i,a,sha(f.getvalue()),sha(f'RGB:{w}:{h}:'.encode()+a.tobytes())))
  for i,a,png_hash,key in natives:
   h,w=a.shape[:2]; aw,sy,sx,ah,e,f=objs[i].get_matrix().get(); assert not sx and not sy and aw>0 and ah>0
   X=e+aw*(np.arange(2,w-2)+.5)/w; Y=f+ah-ah*(np.arange(2,h-2)+.5)/h; xx=np.floor(X*2).astype(int); yy=np.floor((792-Y)*2).astype(int)
   x=a[2:-2,2:-2].astype(float); y=rendered[yy[:,None],xx[None,:]].astype(float)
   valid=np.ones(x.shape[:2],bool); overlays=[]
   for j,obj in enumerate(objs[i+1:],i+1):
    if obj.type not in (raw.FPDF_PAGEOBJ_TEXT,raw.FPDF_PAGEOBJ_PATH): continue
    l,b,r,t=obj.get_bounds(); mask=(X[None,:]>=l-2)&(X[None,:]<=r+2)&(Y[:,None]>=b-2)&(Y[:,None]<=t+2)
    if mask.any(): overlays.append({'index':j,'type':int(obj.type),'bbox':[l,b,r,t]});valid &= ~mask
   full=metrics(x,y,np.ones_like(valid)); outside=metrics(x,y,valid); inside=metrics(x,y,~valid); other=next(a2 for j,a2,*_ in natives if j!=i)[2:-2,2:-2].astype(float); negative=metrics(other,y,valid)
   sq=((x-y)**2).sum(axis=2); report['results'].append(dict(index=i,resource=key,png_sha256=png_hash,overlay_objects=overlays,excluded_pixels=int((~valid).sum()),excluded_fraction=float((~valid).mean()),fraction_squared_error_excluded=float(sq[~valid].sum()/sq.sum()),full=full,outside=outside,inside=inside,wrong_resource_control=negative))
print(json.dumps(report,indent=2));OUT.write_text(json.dumps(report,indent=2)+'\n')
