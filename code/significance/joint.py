# ---------------- CONFIG ----------------
B=9999; B_POWER=199; N_POWER=40; PROCS=2; SEED=20261225; OUT="joint.json"
LINE1,LINE2="tntdr1","nt2rn3"           # 1,2 = stroke pairs, 3 = square; the V signs stay in place and are read D or not read
A1,A2,A3="lnw","wln","rmb"
# ----------------------------------------
# Every combination at once: 2 languages x 2 V x 3 x 3 stroke values x 3 square values x 8 orders = 864, all on the same shuffles.
from model import *
import itertools,json,time,random
from multiprocessing import Pool
M={}
CF=[(l,v,i,j,k,d1,d2,o) for l in "TS" for v in (0,1) for i in range(3) for j in range(3) for k in range(3) for d1 in "ud" for d2 in "ud" for o in ("12","21")]
dD=enc("d")[0]
def strings(X,alts):
    """X: shuffles x 12 token numbers (0..11); alts: 12 lists of 3 letter codes. Returns {config without language: array}"""
    out={}
    for v,i,j,k,d1,d2,o in dict.fromkeys(c[1:] for c in CF):
        lut=np.array([alts[q][{SLOT[0]:i,SLOT[1]:j,SLOT[2]:k}.get(q,0)] for q in range(12)],np.uint8); Y=lut[X]
        a,b=Y[:,:6],Y[:,6:]
        if v: z=np.full((len(X),1),dD,np.uint8); a=np.hstack([z,a]); b=np.hstack([z,b])
        if d1=="d": a=a[:,::-1]
        if d2=="d": b=b[:,::-1]
        out[v,i,j,k,d1,d2,o]=np.hstack([a,b] if o=="12" else [b,a])
    return out
SLOT=(5,8,11)
def fam(T):
    """T: (1+B) x configs, row 0 observed"""
    n=len(T); R=np.empty(T.shape,np.float32)
    for j in range(T.shape[1]):
        s=np.sort(T[:,j]); R[:,j]=(n-np.searchsorted(s,T[:,j]-1e-9))/n
    m=R.min(1); return R[0],(m<=m[0]+1e-9).mean()
def run(l,X,alts):
    S=strings(X,alts); return np.stack([M[l].many(S[c[1:]]) for c in CF if c[0]==l],1)
def chunk(a): l,X,alts=a; return run(l,X,alts)
def power(a):
    l,x,sd=a; r=np.random.default_rng(sd); y=list(enc(x)); L=[int(z) for z in enc("tndrlwmbs")]
    alts=[[z]*3 for z in y]
    for q in SLOT: alts[q]=[y[q]]+[int(z) for z in r.choice([z for z in L if z!=y[q]],2,replace=False)]
    X=np.vstack([np.arange(12)]+[r.permutation(12) for _ in range(B_POWER)]); T=np.hstack([run(g,X,alts) for g in "TS"]); p,f=fam(T)
    j=CF.index((l,0,0,0,0,"u","u","12")); return l,float(p[j]),float(f),CF[int(np.argmin(p))][0]
def tests(l,n,L=12):
    import random; m={"S":c,"T":t}[l]; rd=random.Random(99); seen=set(); P=[]
    for s in m.S:
        if len(s)<2 or tuple(s) in seen: continue
        seen.add(tuple(s)); k=[SK[l](w) for w in s]
        if all(k) and max(map(len,k))<=6 and len("".join(k))==L and not any(is_loan(l,w) for w in s): P.append(tuple(s))
    rd.shuffle(P); return P[:n]
if __name__=="__main__":
    for l in "ST": M[l]=Model(l)
    y=[[int(enc(ch)[0])]*3 for ch in "tntdr?nt?rn?".replace("?","t")]
    for q,a in zip(SLOT,(A1,A2,A3)): y[q]=[int(z) for z in enc(a)]
    r=np.random.default_rng(SEED); X=np.vstack([np.arange(12)]+[r.permutation(12) for _ in range(B)]); t0=time.time()
    with Pool(PROCS) as p: Q=p.map(chunk,[(l,X[i:i+500],y) for l in "TS" for i in range(0,B+1,500)],chunksize=1)
    h=len(Q)//2; T=np.hstack([np.vstack(Q[:h]),np.vstack(Q[h:])]); p1,f=fam(T); print("time",time.time()-t0)
    show=[]
    St=strings(X[:1],y); inv={b:x for x,b in AL.items()}
    for j in np.argsort(p1)[:15]:
        cf=CF[j]; s=St[cf[1:]][0]; v,w=M[cf[0]].best(s.tobytes()); show.append((cf[0],"D" if cf[1] else "-",A1[cf[2]],A2[cf[3]],A3[cf[4]],cf[5]+cf[6],cf[7],"".join(inv[z] for z in s),round(float(p1[j]),4)," ".join(x[0] for x in w))); print(*show[-1],flush=True)
    sub=lambda g:fam(T[:,[j for j,c in enumerate(CF) if g(c)]])
    res={"joint864":float(f)}; U=lambda c:c[5:]==("u","u","12")
    for n,g in (("alone",lambda c:c==("T",0,0,0,0,"u","u","12")),("12",lambda c:U(c) and c[2]==0 and c[3]==0),("108",U),("48",lambda c:c[1:4]==(0,0,0))): res[n]=float(sub(g)[1])
    ma=T[0]; print(res); j=CF.index(("T",0,0,0,0,"u","u","12")); print("rank of published setting",int((p1<p1[j]-1e-9).sum())+1,p1[j])
    json.dump(dict(res=res,top=show,p=p1.tolist(),rank=int((p1<p1[j]-1e-9).sum())+1),open(OUT,"w"),default=float)
    H={l:tests(l,N_POWER) for l in "ST"}
    for l in "ST": M[l]=Model(l,H[l])
    with Pool(PROCS) as p: R=p.map(power,[(l,"".join(SK[l](w) for w in s),i) for l in "ST" for i,s in enumerate(H[l])],chunksize=1)
    for l in "ST":
        z=[q for q in R if q[0]==l]; print("POWER",l,len(z),"alone",np.mean([q[1]<=.05 for q in z]),"joint 864",np.mean([q[2]<=.05 for q in z]),"joint p<=0.39",np.mean([q[2]<=.39 for q in z]),"median joint",np.median([q[2] for q in z]))
    json.dump(dict(res=res,top=show,p=p1.tolist(),rank=int((p1<p1[j]-1e-9).sum())+1,power=R),open(OUT,"w"),default=float); print("time",time.time()-t0)
