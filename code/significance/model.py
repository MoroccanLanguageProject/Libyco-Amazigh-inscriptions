# ---------------- CONFIG ----------------
MU=30.; ALPHA=.05; CHAR_SMOOTH=.5
import os; SRC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the code/ folder
# ----------------------------------------
import sys,re,ctypes as C,numpy as np,collections,os
sys.path.insert(0,SRC); _h=os.path.dirname(os.path.abspath(__file__)); _c=os.getcwd(); os.chdir(SRC)
import chain as c,tuareg as t
from loans import is_loan; os.chdir(_c)
HERE=os.path.dirname(os.path.abspath(__file__)); lib=C.CDLL(HERE+"/dec.so"); lib.mk.restype=C.c_void_p; lib.decode.restype=C.c_double
SK={"S":lambda w:c.norm(c.skel(w)),"T":t.sk}; RX={"S":r"[a-zḍḥɛɣṛṣṭẓʷý'\-]+","T":r"[a-zḍḥɣṣṭẓəǝ'’ʼ\-]+"}
AL={}
def enc(s): return bytes(AL.setdefault(x,len(AL)) for x in s)
for x in "tndrlwmbyskgfzcjqxhpv": enc(x)
P=lambda a:a.ctypes.data_as(C.c_void_p)
class Model:
    def __init__(s,l,hold=()):
        m={"S":c,"T":t}[l]; s.l=l; H=set(hold); uni=collections.Counter(m.uni); bi=collections.Counter(m.bi); nS=len(m.S)
        s.words=[w for w in uni if re.fullmatch(RX[l],w) and SK[l](w) and not is_loan(l,w)]
        for x in m.S:
            if tuple(x) in H:
                nS-=1
                for a,b in zip(["<s>"]+x,x): bi[a,b]-=1; uni[b]-=(b in uni)
        s.uni=uni; s.id={w:i for i,w in enumerate(s.words)}; V=len(s.words); N=sum(uni.values()); s.V=V
        p1=np.array([(max(uni[w],0)+ALPHA)/(N+ALPHA*len(uni)) for w in s.words]); lp1=np.log(MU*p1)
        D=np.log(np.array([max(uni[w],0) for w in s.words]+[nS])+MU).astype(float)
        pre=[[] for _ in range(V)]
        for (a,b),n in bi.items():
            if n>0 and b in s.id and (a=="<s>" or a in s.id): pre[s.id[b]].append((V if a=="<s>" else s.id[a],n))
        po=np.zeros(V+1,np.int32); pa=[];pc=[]
        for i,x in enumerate(pre): x.sort(); pa+=[q[0] for q in x]; pc+=[q[1] for q in x]; po[i+1]=len(pa)
        s.sk=[enc(SK[l](w)) for w in s.words]; so=np.cumsum([0]+[len(x) for x in s.sk]).astype(np.int32); sk=np.frombuffer(b"".join(s.sk),np.uint8)
        cb=np.full((32,32),CHAR_SMOOTH)
        for x in set(s.sk):
            y=[31]+list(x)+[31]
            for a,b in zip(y,y[1:]): cb[a,b]+=1
        n=len(AL); cb[:,n:31]=0; cb[31,31]=0; cb/=cb.sum(1,keepdims=True)+1e-300
        with np.errstate(divide="ignore"): cb=np.maximum(np.log(cb),-50.)
        s.cb=cb.copy(); s._k=[p1,lp1,D,so,sk,po]
        pa=np.array(pa,np.int32);pc=np.array(pc,np.float32); s.m=C.c_void_p(lib.mk(V,C.c_double(MU),P(lp1),P(D),P(sk),P(so),P(po),P(pa),P(pc),P(cb)))
    def eps(s,e): lib.seteps(s.m,C.c_double(e))
    def best(s,x):
        b=np.frombuffer(enc(x) if isinstance(x,str) else bytes(x),np.uint8); o=np.zeros(2*len(b)+4,np.int32); n=C.c_int()
        v=lib.decode(s.m,P(b),len(b),P(o),C.byref(n)); k=n.value; r=[];p=0
        for i in range(k-1,-1,-1): w,e=o[2*i],o[2*i+1]; r.append(("?" if w>s.V else s.words[w],p,int(e))); p=int(e)
        return v,r
    def many(s,A):
        A=np.ascontiguousarray(A,np.uint8); o=np.zeros(len(A)); lib.many(s.m,P(A),A.shape[1],len(A),P(o)); return o
