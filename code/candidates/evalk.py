# ---------------- CONFIG ----------------
N=200; ND=60; LEN=(11,13); KS=(1,5,10,20,50); PROCS=2; SEED=2027
# ----------------------------------------
from doubts import *
import random,json
from multiprocessing import Pool
rd=random.Random(SEED); G=sorted(GZ); rd.shuffle(G); SEEN,NEW=G[:len(G)//2],G[len(G)//2:]
NEW=[g for g in NEW if len(g)<=6]
def sents(l,n,pool=None):
    m={"S":c,"T":t}[l]; r=random.Random(5); seen=set(); o=[]
    for s in m.S:
        if len(s)<2 or tuple(s) in seen: continue
        seen.add(tuple(s)); k=[SK[l](w) for w in s]
        if all(k) and max(map(len,k))<=6 and LEN[0]-1<=len("".join(k))<=LEN[1] and not any(is_loan(l,w) for w in s): o.append(tuple(s))
    r.shuffle(o); return o
TX={l:sents(l,0) for l in "ST"}
def make():
    out=[]
    for l in "ST":
        i=0
        for s in TX[l][:N*3]:
            k=[SK[l](w) for w in s]
            if LEN[0]<=len("".join(k))<=LEN[1]: out.append(("text",l,"".join(k),units(k,s))); i+=1
            if i==N//2: break
    r=random.Random(3)
    while sum(o[0]=="names" for o in out)<N:
        x="";u=[];h=0
        while True:
            k=r.choices(list(LINK),list(LINK.values()))[0] if h else ""; g=r.choice(NEW); x+=k; u.append((len(x),len(x)+len(g),"NAME")); x+=g; h+=1
            if len(x)>=LEN[0] or h==4: break
        if LEN[0]<=len(x)<=LEN[1] and h>=2: out.append(("names","",x,u))
    for l in "ST":
        i=0
        for s in TX[l][N*3:]:
            k=[SK[l](w) for w in s]
            if len(k)<3: continue
            j=r.randrange(len(k)); g=r.choice(NEW); k2=k[:]; k2[j]=g; s2=list(s); s2[j]="NAME"
            if LEN[0]<=len("".join(k2))<=LEN[1]: out.append(("mixed",l,"".join(k2),units(k2,s2))); i+=1
            if i==N//2: break
    return out
def units(k,s):
    e=0;u=[]
    for a,w in zip(k,s): u.append((e,e+len(a),w)); e+=len(a)
    return u
def ur(h,r):
    if h=="names": return [(a,b,"NAME") for _,a,b in r]
    p=0;o=[]
    for tk,e in r[1:]: o.append((p,e,"NAME" if tk<0 else T_[r[0]].words[tk])); p=e
    return o
def score(own,x,u,lists):
    G=set(u); o={}
    for K in KS:
        got=set(); w=False; seg=False
        for r in lists[own][:K]:
            q=set(r); got|=G&q; w|=q==G; seg|={z[:2] for z in q}=={z[:2] for z in G}
        o[K]=(len(got)/len(G),w,seg)
    return o
def one(a):
    h,l,x,u=a; Z,R=cases(T_,NM,x,N=3000); z=collections.Counter()
    for (k,_),v in Z.items(): z[k]+=v
    L={k:[ur(k,r[1:] if k=="names" else r) for r,_ in cn.most_common(max(KS))] for k,cn in R.items()}
    return h,l,score(h,x,u,L),max(z,key=z.get),sorted(z,key=z.get).index(h)
def dbt(a):
    """same doubts as Tazzarine: the preferred sign value is right only as often as its weight says"""
    i,(h,l,x,u)=a; r=random.Random(i); y=list(x)
    if len(y)!=12: return None
    W=[];pos=(5,8,11)
    for q,w in zip(pos,(W1,W2,W3)):
        ws=list(w.values()); true=x[q]; oth=r.sample([z for z in "tndrlwmbs" if z!=true],2); o=[true]+oth
        j=r.choices((0,1,2),ws)[0]; pref=o[j]; rest=[z for z in o if z!=pref]; W.append(dict(zip([pref]+rest,ws)))
    y[5],y[8],y[11]="1","2","3"
    tot,R,S=full(T_,NM,y[:6],y[6:],W,keep=25,draws=500)
    L={}
    for k in R:
        L[k]=[]
        for r_,v in sorted(R[k].items(),key=lambda q:-q[1][0])[:max(KS)]:
            L[k].append([(-1,-1,0)] if r_[0]!=x else ur(k,r_[2:] if k=="names" else r_[1:]))
    return h,l,score(h,x,u,L),max(tot,key=tot.get),0
T_=NM=None
if __name__=="__main__":
    D=make(); 
    T_={l:Text(l,[s for s in TX[l][:N*3]]+[s for s in TX[l][N*3:N*3+400]]) for l in "ST"}; NM=Names({k:GZ[k] for k in SEEN})
    res={}
    def show(tag,O):
        for h in ("text","names","mixed"):
            z=[o for o in O if o and o[0]==h]; res[tag+h]=dict(n=len(z),units={K:np.mean([o[2][K][0] for o in z]) for K in KS},whole={K:np.mean([o[2][K][1] for o in z]) for K in KS},cuts={K:np.mean([o[2][K][2] for o in z]) for K in KS},guess=dict(collections.Counter(o[3] for o in z)))
            q=res[tag+h]; print(tag,h,q["n"],"| words/names found",{k:round(v,2) for k,v in q["units"].items()},"| whole",{k:round(v,2) for k,v in q["whole"].items()},"| cuts",{k:round(v,2) for k,v in q["cuts"].items()},"| guess",q["guess"],flush=True)
    with Pool(PROCS) as p:
        show("clear ",p.map(one,D,chunksize=4))
        E=[d for d in D if len(d[2])==12]; F=[]
        for h in ("text","names","mixed"): F+=[d for d in E if d[0]==h][-ND:]
        show("doubt ",p.map(dbt,list(enumerate(F)),chunksize=1))
    json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"evalk.json"),"w"),default=float)
