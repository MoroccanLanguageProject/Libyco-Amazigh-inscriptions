# ---------------- CONFIG ----------------
# Prior weights for the doubtful points. They are judgements, open to change by an epigrapher.
W1={"l":.8,"w":.1,"n":.1}; W2={"w":.8,"l":.1,"n":.1}; W3={"r":.7,"b":.2,"m":.1}     # stroke pair line 1, line 2, square
WV={"":.8,"d":.2}                                                                    # V: text container, or a letter D
WO={("u","u","12"):.60,("u","u","21"):.15,("d","d","21"):.10,("d","d","12"):.05,("u","d","12"):.025,("u","d","21"):.025,("d","u","12"):.025,("d","u","21"):.025}
WB={0:.5,1:.5}                                                                       # a word may run over from one line to the next, or not
KEEP=40; DRAWS=1200                                                                  # settings kept for sampling, readings drawn in each
# ----------------------------------------
from gen import *
import itertools
def settings(l1,l2,w=(W1,W2,W3)):
    """l1,l2: lines as lists; 1,2,3 mark the doubtful signs"""
    for (a,pa),(b,pb),(q,pq),(v,pv),(o,po),(k,pk) in itertools.product(w[0].items(),w[1].items(),w[2].items(),WV.items(),WO.items(),WB.items()):
        f=lambda L:[{"1":a,"2":b,"3":q}.get(z,z) for z in L]
        A,B=([v] if v else [])+f(l1),([v] if v else [])+f(l2)
        if o[0]=="d": A=A[::-1]
        if o[1]=="d": B=B[::-1]
        if o[2]=="21": A,B=B,A
        yield pa*pb*pq*pv*po*pk,"".join(A)+"".join(B),(len(A) if k else 0),dict(s1=a,s2=b,sq=q,V=v or "-",order=o,split=k)
def full(T,nm,l1,l2,w=(W1,W2,W3),keep=KEEP,draws=DRAWS):
    S=[]; tot=collections.Counter()
    for p,x,b,inf in settings(l1,l2,w):
        Z,_=cases(T,nm,x,b,want=False); z=collections.Counter()
        for (h,l),v in Z.items(): z[h]+=v*p; tot[h]+=v*p
        S.append((p,x,b,inf,z))
    R={h:collections.defaultdict(lambda:[0.,None]) for h in ("text","names","mixed")}
    for h in R:
        S.sort(key=lambda s:-s[4][h])
    use={id(s):s for h in R for s in sorted(S,key=lambda s:-s[4][h])[:keep]}
    for s in use.values():
        _,r=cases(T,nm,s[1],s[2],N=draws)
        for h,cn in r.items():
            for q,v in cn.items():
                e=R[h][(s[1],)+q]; e[0]+=v*s[0]
                if e[1] is None or s[0]>e[1][0]: e[1]=(s[0],s[3],s[2])
    return tot,R,S
