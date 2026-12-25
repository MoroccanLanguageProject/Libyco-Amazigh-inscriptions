# ---------------- CONFIG ----------------
ALT=5      # alternative words shown for each slot
# ----------------------------------------
import collections
def rows(h,R,T):
    """R[h]: reading -> [weight, best setting]. One row per letter string, language and word division; words listed by weight."""
    g={}
    for r,(v,st) in R[h].items():
        x=r[0]; l=r[1]
        if h=="names": cut=tuple((k,a,b,"N") for k,a,b in r[2:]); ws=[None]*len(cut)
        else:
            p=0;cut=[];ws=[]
            for tk,e in r[2:]: cut.append(("",p,e,"N" if tk<0 else "W")); ws.append(None if tk<0 else T[l].words[tk]); p=e
            cut=tuple(cut)
        q=g.setdefault((x,l,cut),dict(w=0.,sl=[collections.Counter() for _ in cut],best=None,bw=0,st=None,sw=0))
        q["w"]+=v
        for s,a in zip(q["sl"],ws):
            if a: s[a]+=v
        if v>q["bw"]: q["bw"]=v; q["best"]=ws
        if st and st[0]>q["sw"]: q["sw"]=st[0]; q["st"]=st
    return sorted(g.items(),key=lambda z:-z[1]["w"])
