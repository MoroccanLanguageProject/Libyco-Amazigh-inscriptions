# ---------------- CONFIG ----------------
Q=.20; RHO=.20            # chance that a text stops after a unit; chance that a unit is a name in a mixed text
CONT=.5                   # chance that a names-only text goes on after a name
LINK={"w":.45,"wlt":.05,"g":.10,"n":.10,"":.30}   # "son of", "daughter of", Tuareg "ag", "of", nothing
# ----------------------------------------
from names import *
lib=C.CDLL(os.path.dirname(os.path.abspath(__file__))+"/fb.so"); lib.mk.restype=C.c_void_p; lib.fwd.restype=C.c_double
D_=C.c_double
MV=1-Q*(1-RHO)/(1-(1-Q)*(1-RHO))-Q*RHO/(1-(1-Q)*RHO)      # prior share of mixed texts that hold both a name and a word
class Text:
    def __init__(s,l,hold=()):
        b=mo.Model(l,hold); s.l=l; s.words=b.words; s.V=b.V; p1,lp1,D,so,sk,po=b._k; s.sk=b.sk; s.wl=np.array([len(x) for x in b.sk],np.int32); s.uni=b.uni
        # predecessors again, as Model keeps them only in C
        H=set(hold); bi=collections.Counter({"S":c,"T":t}[l].bi)
        for x in {"S":c,"T":t}[l].S:
            if tuple(x) in H:
                for a,e in zip(["<s>"]+x,x): bi[a,e]-=1
        pre=[[] for _ in range(s.V)]
        for (a,e),n in bi.items():
            if n>0 and e in b.id and (a=="<s>" or a in b.id): pre[b.id[e]].append((s.V if a=="<s>" else b.id[a],n))
        pa=[];pc=[];po=np.zeros(s.V+1,np.int32)
        for i,x in enumerate(pre): x.sort(); pa+=[q[0] for q in x]; pc+=[q[1] for q in x]; po[i+1]=len(pa)
        s.id=b.id; s.bi=bi; pa=np.array(pa,np.int32); pc=np.array(pc,np.float32)
        s.m=C.c_void_p(lib.mk(s.V,D_(MU),P(np.exp(lp1)),P(np.exp(-D)),P(sk),P(so),P(po),P(pa),P(pc)))
    def fwd(s,x,brk,pn,rho,w,n):
        e=np.frombuffer(enc(x),np.uint8); s.e=e; return lib.fwd(s.m,P(e),len(e),brk,P(pn),D_(Q),D_(rho),w,n)
    def draw(s,N,seed):
        e=s.e; o=np.zeros((N,2*ML),np.int32); L=np.zeros(N,np.int32); lib.sample(s.m,P(e),len(e),P(s.wl),N,P(o),P(L),C.c_uint64(seed)); out=[]
        for z in range(N): out.append(tuple((int(o[z,2*i]),int(o[z,2*i+1])) for i in range(L[z]-1,-1,-1)))
        return out
def pnames(nm,x):
    a=np.zeros((ML,ML)); n=len(x)
    for i in range(n):
        for j in range(i+2,n+1): a[i,j]=nm.p(x[i:j])
    return a
def only_names(x,brk,pn):
    """all names-only readings: list of (probability, ((link,start,end),...))"""
    n=len(x); out=[]
    def go(i,v,h):
        for k,pk in (LINK.items() if h else [("",1.)]):
            if not x.startswith(k,i): continue
            a=i+len(k)
            if k and brk and i<brk<a: continue
            for j in range(a+2,n+1):
                if brk and a<brk<j: break
                u=v*pk*pn[a,j]
                if u<1e-26: continue
                if j==n: out.append((u*(1-CONT),h+((k,a,j),)))
                elif n-j>=2: go(j,u*CONT,h+((k,a,j),))
    go(0,1.,()); return out
def cases(T,nm,x,brk=0,N=1500,seed=1,want=True):
    """T: dict of Text. Returns probability of the string under each case, and readings per case with their share"""
    pn=pnames(nm,x); Z={}; R={"text":collections.Counter(),"names":collections.Counter(),"mixed":collections.Counter()}
    for l,m in T.items():
        z=m.fwd(x,brk,pn,0.,1,0); Z["text",l]=z/len(T)
        if want and z>0:
            for r in m.draw(N,seed): R["text"][(l,)+r]+=z/len(T)/N
    ns=only_names(x,brk,pn); Z["names",""]=sum(v for v,_ in ns)
    for v,h in ns: R["names"][("",)+h]+=v
    for l,m in T.items():
        z0=m.fwd(x,brk,pn,RHO,1,0); z1=m.fwd(x,brk,pn,RHO,0,1); z=m.fwd(x,brk,pn,RHO,1,1); zm=max(z-z0-z1,0)/MV; Z["mixed",l]=zm/len(T)
        if want and zm>0:
            S=[r for r in m.draw(N*2,seed+7) if 0<sum(a==-1 for a,_ in r)<len(r)]
            for r in S: R["mixed"][(l,)+r]+=zm/len(T)/len(S)
    return Z,R
