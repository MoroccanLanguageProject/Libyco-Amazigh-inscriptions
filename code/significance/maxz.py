# ---------------- CONFIG ----------------
B_TAZ=4999; B_TXT=399; N_TXT=30; PROCS_=2; SEED_=11; OUTF="maxz.json"
# ----------------------------------------
# Joint test with a standardised score (max-z) in place of the smallest p-value: no floor at 1/(shuffles+1).
import joint as J
from joint import *
def maxz(T):
    T=T.copy()
    for j in range(T.shape[1]):
        ok=T[:,j]>-900
        T[~ok,j]=T[ok,j].min()-1 if ok.any() else 0
    Z=(T-T.mean(0))/(T.std(0)+1e-9); m=Z.max(1); return Z[0],float((m>=m[0]-1e-9).mean())
def one(a):
    l,x,sd,b=a; r=np.random.default_rng(sd); y=list(enc(x)); L=[int(z) for z in enc("tndrlwmbs")]
    alts=[[z]*3 for z in y]
    for q in SLOT: alts[q]=[y[q]]+[int(z) for z in r.choice([z for z in L if z!=y[q]],2,replace=False)]
    X=np.vstack([np.arange(12)]+[r.permutation(12) for _ in range(b)]); T=np.hstack([run(g,X,alts) for g in "TS"]); Z,f=maxz(T)
    ix=[j for j,c in enumerate(CF) if c[1]==0 and c[5:]==("u","u","12") and c[2:5]==(0,0,0)]
    return l,f,maxz(T[:,ix])[1]
if __name__=="__main__":
    for l in "ST": M[l]=Model(l)
    y=[[int(z)]*3 for z in enc("tntdrttttrnt")]
    for q,a in zip(SLOT,(A1,A2,A3)): y[q]=[int(z) for z in enc(a)]
    r=np.random.default_rng(SEED_); X=np.vstack([np.arange(12)]+[r.permutation(12) for _ in range(B_TAZ)])
    with Pool(PROCS_) as p: Q=p.map(chunk,[(l,X[i:i+500],y) for l in "TS" for i in range(0,B_TAZ+1,500)],chunksize=1)
    h=len(Q)//2; T=np.hstack([np.vstack(Q[:h]),np.vstack(Q[h:])]); Z,f=maxz(T); j=CF.index(("T",0,0,0,0,"u","u","12"))
    print("Tazzarine joint max-z p",f,"| rank of preferred setting",int((Z>Z[j]).sum())+1,"z",Z[j].round(2),"max",Z.max().round(2),CF[int(Z.argmax())],flush=True)
    ix=[k for k,c_ in enumerate(CF) if c_[1:]==(0,0,0,0,"u","u","12")]; print("preferred setting, both languages:",maxz(T[:,ix])[1],flush=True)
    H={l:tests(l,N_TXT) for l in "ST"}
    for l in "ST": M[l]=Model(l,H[l])
    with Pool(PROCS_) as p: R=p.map(one,[(l,"".join(SK[l](w) for w in s),i,B_TXT) for l in "ST" for i,s in enumerate(H[l])],chunksize=1)
    for l in "ST": z=[q for q in R if q[0]==l]; print("POWER",l,len(z),"joint 864:",np.mean([q[1]<=.05 for q in z]).round(3),"median p",np.median([q[1] for q in z]),"| fixed setting, 2 languages:",np.mean([q[2]<=.05 for q in z]).round(3),flush=True)
    json.dump(dict(taz=f,R=R),open(OUTF,"w"))
