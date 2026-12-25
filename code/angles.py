# ---------------- CONFIG ----------------
IMG="figure3.jpg"   # scan of Pichler and Rodrigue 2003, fig. 3 (not included)
MIN_AREA=60; Y_MAX=905   # ignore caption and scale bar
OUT="angles.json"
# ----------------------------------------
import cv2,numpy as np,json
g=cv2.imread(IMG,0); print(g.shape)
b=(g<110).astype(np.uint8); n,l,s,c=cv2.connectedComponentsWithStats(b,connectivity=8)
o=[]
for i in range(1,n):
    x,y,w,h,a=s[i]
    if a<MIN_AREA or x<15 or y>870 or (y+h>Y_MAX+5): continue
    p=np.argwhere(l==i)[:,::-1].astype(float); m=p.mean(0); u,sv,v=np.linalg.svd(p-m,full_matrices=False)
    ang=np.degrees(np.arctan2(-v[0][1],v[0][0]))%180
    o.append(dict(x=int(x),y=int(y),w=int(w),h=int(h),a=int(a),cx=round(m[0],1),cy=round(m[1],1),ang=round(float(ang),1),elong=round(float(sv[0]/max(sv[1],1e-6)),1)))
o.sort(key=lambda d:-d["cy"]); [print(d) for d in o]; json.dump(o,open(OUT,"w"))
