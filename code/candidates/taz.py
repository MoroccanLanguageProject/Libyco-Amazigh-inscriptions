# ---------------- CONFIG ----------------
import os
LINE1,LINE2="tntdr1","nt2rn3"; TOP=60; DR=12000; KEEPS=80; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"taz.json")
# ----------------------------------------
from doubts import *
from rows import rows
import json
def near(s):
    """names in the list with the same letters, or one letter different, added or missing"""
    ex=sorted(GZ.get(s,())); o=[]
    if len(s)>=3:
        L=set("tndrlwmbyskgfzcjqxhɣ"); c1={s[:i]+a+s[i+1:] for i in range(len(s)) for a in L}|{s[:i]+s[i+1:] for i in range(len(s))}|{s[:i]+a+s[i:] for i in range(len(s)+1) for a in L}
        for k in sorted(c1-{s}):
            if len(k)>=3: o+=sorted(GZ.get(k,()))
    return ex,o
T={l:Text(l) for l in "ST"}; NM=Names(GZ)
LEXS=collections.defaultdict(list)
for e in c.D["lex"]: LEXS[e["f"]]+= [str(e.get("gl",""))]
def gloss(l,w):
    if l=="T": return "; ".join(t.G.get(w,[])[:3])
    return "; ".join(dict.fromkeys(LEXS.get(w,[])))[:120]
if __name__=="__main__":
    tot,R,S=full(T,NM,list(LINE1),list(LINE2),keep=KEEPS,draws=DR); s=sum(tot.values()); print("case weights",{k:round(v/s,3) for k,v in tot.items()})
    # which settings carry the weight
    z=collections.defaultdict(collections.Counter)
    for p,x,b,inf,q in S:
        v=sum(q.values())
        for k in inf: z[k][str(inf[k])]+=v
    for k in z: print(k,{a:round(v/s,3) for a,v in z[k].most_common()})
    out={}
    for h in R:
        Q=rows(h,R,T); W=tot[h]; out[h]=[]; print("=====",h,len(Q))
        for (x,l,cut),q in Q[:TOP]:
            u=[]
            for (k,a,b,ty),sl,bw in zip(cut,q["sl"],q["best"]):
                u.append(dict(link=k,seg=x[a:b],a=a,b=b,type=ty,best=bw,alt=[w for w,_ in sl.most_common(6)],near=near(x[a:b]) if ty=="N" else None))
            st=q["st"]; out[h].append(dict(x=x,l=l,share=q["w"]/W,u=u,set=st[1],b=st[2]))
            print(round(100*q["w"]/W,2),l,x," | ".join((z["link"]+"+" if z["link"] else "")+(z["seg"].upper() if z["type"]=="N" else z["best"]) for z in u),"".join(str(st[1][k]) for k in ("s1","s2","sq","V")),"".join(st[1]["order"]))
    json.dump(dict(tot={k:v/s for k,v in tot.items()},rows=out,marg={k:{a:v/s for a,v in z[k].items()} for k in z}),open(OUT,"w"),ensure_ascii=False,default=float)
    V=collections.Counter(); 
    for h in ("text","mixed"):
        for r in out[h]:
            for q in r["u"]:
                if q["type"]=="W":
                    for w in q["alt"][:3]: V[r["l"],w]+=1
    print(len(V)); print("\n".join(f"{l} {w} : {gloss(l,w)}" for (l,w),_ in V.most_common()))
    N_=set(q["seg"] for h in ("names","mixed") for r in out[h] for q in r["u"] if q["type"]=="N"); print({s:near(s) for s in N_ if any(near(s))})
