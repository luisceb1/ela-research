"""Non-contained pair overlap candidates using local features and pixel verification."""
import cv2
import numpy as np
from scanner import decode, corr

def compare(raw_a, raw_b):
    a,b=decode(raw_a),decode(raw_b)
    def finish(reason, **kwargs):
        return dict(status="no_candidate",method=reason,**kwargs)
    if min(float(a.std()),float(b.std()))<8:
        return dict(status="abstain",method="low_information")
    sift=cv2.SIFT_create(nfeatures=1000)
    ka,da=sift.detectAndCompute(a.astype(np.uint8),None)
    kb,db=sift.detectAndCompute(b.astype(np.uint8),None)
    if da is None or db is None or min(len(da),len(db))<2:
        return finish("insufficient_features",features=[len(ka),len(kb)])
    matcher=cv2.BFMatcher(cv2.NORM_L2)
    def ratio(x,y):
        return {m.queryIdx:m.trainIdx for pair in matcher.knnMatch(x,y,k=2)
                if len(pair)==2 for m,n in [pair] if m.distance<.75*n.distance}
    forward,reverse=ratio(db,da),ratio(da,db)
    matches=[(i,j) for i,j in sorted(forward.items()) if reverse.get(j)==i]
    if len(matches)<8:
        return finish("insufficient_mutual_matches",matches=len(matches))
    pb=np.float32([kb[i].pt for i,j in matches])
    pa=np.float32([ka[j].pt for i,j in matches])
    cv2.setRNGSeed(20261210)
    m,mask=cv2.estimateAffinePartial2D(pb,pa,method=cv2.RANSAC,ransacReprojThreshold=2,
                                      maxIters=3000,confidence=.99,refineIters=10)
    if m is None or mask is None:
        return finish("no_geometry",matches=len(matches))
    inside=mask.ravel().astype(bool)
    n=int(inside.sum())
    scale=float(np.hypot(m[0,0],m[1,0]))
    hull=[float(cv2.contourArea(cv2.convexHull(x[inside]))/z.size) if n>=3 else 0
          for x,z in [(pa,a),(pb,b)]]
    details=dict(matches=len(matches),inliers=n,inlier_fraction=n/len(matches),
                 scale=scale,inlier_hull_fraction=hull,transform_b_to_a=m.tolist())
    if n<8 or n/len(matches)<.5 or not .7<=scale<=1.4 or min(hull)<.03:
        return finish("geometry_gate",**details)
    size=(a.shape[1],a.shape[0])
    aligned=cv2.warpAffine(b,m,size,flags=cv2.INTER_LINEAR)
    valid=cv2.warpAffine(np.ones(b.shape,np.uint8),m,size,flags=cv2.INTER_NEAREST)
    valid=cv2.erode(valid,np.ones((7,7),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)>0
    count=int(valid.sum())
    fractions=[count/a.size,count/(b.size*scale**2)]
    details["overlap_fractions"]=fractions
    if not all(.15<=x<=.85 for x in fractions):
        return finish("overlap_gate",**details)
    yy,xx=np.where(valid)
    details["bbox_a_xywh"]=[int(xx.min()),int(yy.min()),int(xx.max()-xx.min()+1),int(yy.max()-yy.min()+1)]
    structure=corr(a[valid],aligned[valid])
    details["structure_correlation"]=structure
    if structure is None or structure<.95:
        return finish("structure_gate",**details)
    def grad(x):
        z=cv2.GaussianBlur(x,(0,0),2)
        return cv2.magnitude(cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3),
                             cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3))/(z[valid].std()+1e-6)
    g=grad(a)+grad(aligned)
    select=valid & (g<=np.quantile(g[valid],.5))
    ra,rb=[(x-cv2.GaussianBlur(x,(0,0),.8))[select] for x in (a,aligned)]
    sd=[float(ra.std()),float(rb.std())]
    residual=corr(ra,rb) if min(sd)>=.5 else None
    details.update(residual_sd=sd,residual_correlation=residual)
    if residual is None or residual<.25:
        return dict(status="structural_review",method="partial_unverified",**details)
    return dict(status="candidate",method="partial_local_geometry_residual",**details)
