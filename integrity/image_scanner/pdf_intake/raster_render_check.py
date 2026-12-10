"""Compare a native RGB raster to its own rendered page placement, not another blot."""
import numpy as np

def assess(native, rendered, page_bbox, matrix, scale=2):
    # This pilot admits only unrotated, positive axis-aligned placements.
    l,b,r,t=page_bbox
    a,shear_y,shear_x,d,e,f=matrix
    if shear_y or shear_x or a<=0 or d<=0 or e<l or f<b or e+a>r or f+d>t:
        return {"status":"unresolved","reason":"unsupported_geometry"}
    if native.ndim!=3 or native.shape[2]!=3 or rendered.ndim!=3 or rendered.shape[2]!=3:
        raise ValueError("RGB arrays required")
    h,w=native.shape[:2]
    if min(h,w)<64:
        return {"status":"unresolved","reason":"insufficient_dimensions"}
    if rendered.shape[:2]!=(int(np.ceil((t-b)*scale)),int(np.ceil((r-l)*scale))):
        raise ValueError("Rendered dimensions differ from unrotated page box")
    # Sample page pixel containing each native pixel center. Two-pixel border excluded.
    xs=np.floor((e-l+a*(np.arange(2,w-2)+.5)/w)*scale).astype(int)
    ys=np.floor((t-f-d+d*(np.arange(2,h-2)+.5)/h)*scale).astype(int)
    if xs.min()<0 or ys.min()<0 or xs.max()>=rendered.shape[1] or ys.max()>=rendered.shape[0]:
        raise ValueError("Coordinates outside page rendering")
    x=native[2:-2,2:-2].astype(float)
    y=rendered[ys[:,None],xs[None,:]].astype(float)
    mae=float(np.abs(x-y).mean())
    weights=np.array([.299,.587,.114])
    lx=(x@weights).ravel()
    ly=(y@weights).ravel()
    sd=[float(lx.std()),float(ly.std())]
    corr=float(np.corrcoef(lx,ly)[0,1]) if min(sd)>=8 else None
    status="consistent" if corr is not None and corr>=.95 and mae<=12 else "inconclusive"
    return dict(status=status,mean_absolute_rgb_error=mae,luminance_correlation=corr,
                luminance_sd=sd,sampled_pixels=len(lx),thresholds=dict(min_corr=.95,max_mae=12,min_sd=8),
                manual_identity_verified=False)
