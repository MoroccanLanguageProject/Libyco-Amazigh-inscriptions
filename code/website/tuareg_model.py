# ---------------- CONFIG ----------------
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); sys.path.insert(0,CODE)
SRC=os.path.dirname(CODE)+"/data/tq_Tamajaq-Ontolex-Project_JehadOumer/dilaf_tmh_fra_v1.3.json"
OUT=os.path.dirname(CODE)+"/docs/model/tuareg"
GLOSS_MAX=48; MU=30.; ALPHA=.05; MINFREQ=2; LONGEST=14
# ----------------------------------------
# Tuareg model of the website, from the DiLAF Tamajaq-French dictionary only (CC BY-NC-SA 2.0). Only words, counts and short meanings are written, no sentences.
import json,re,unicodedata,collections
from loans import is_loan
norm=lambda k:k.replace("ṛ","r")   # as in match.py
def orth(s):
    s=unicodedata.normalize("NFC",s.lower())
    for a,b in (("ǧ","g"),("š","c"),("ž","j"),("č","c"),("ŋ","n"),("ṃ","m"),("ṇ","n"),("ḷ","l"),("ḅ","b"),("ṛ","r"),("γ","ɣ")): s=s.replace(a,b)
    s=re.sub("[\u0300-\u0308\u030a-\u0322\u0324-\u036f]","",unicodedata.normalize("NFD",s))   # accents off, dot below kept
    return unicodedata.normalize("NFC",s)
CONS=set("bcdḍfghḥjklmnqɣrsṣtṭwxyzẓpv")
def sk(w):
    o=[];p=None
    for c in w:
        if c in CONS:
            if c!=p: o.append(c)
            p=c
        elif c not in "-'’ʼ": p=None
    return norm("".join(o))
def main():
    d=json.load(open(SRC,encoding="utf-8")); G=collections.defaultdict(list); LEM=set(); sents=[]
    def add(form,g):
        f=orth(form).strip(" .,;:!?*'’-")
        if not f or " " in f: return
        LEM.add(f); g=re.sub(r"\s*\(.*?\)","",g or "").strip(" ;,.")
        if g and g not in G[f]: G[f].append(g)
    for e in d["entries"]:
        s=e.get("sense") or {}; s=s if isinstance(s,dict) else s[0]; g=s.get("glossFra") or ""
        add(e["lemma"],g); [add(p,g+" [pl.]" if g else "") for p in e.get("plurals") or []]
        sents+=s.get("examples") or []; sents+=[s["definitionTmh"]] if s.get("definitionTmh") else []
    S=[[orth(x).strip("'’-") for x in re.split(r"[\s,.;:!?()\"«»…“”\[\]/0-9]+",t) if x.strip("-'’")] for t in sents]; S=[[w for w in s if w] for s in S]; S=[s for s in S if s]
    uni=collections.Counter(x for s in S for x in s); bi=collections.Counter((a,b) for s in S for a,b in zip(["<s>"]+s,s))
    ok=lambda w:re.fullmatch(r"[a-zḍḥɣṣṭẓəǝ'’ʼ\-]+",w) and 0<len(sk(w))<=LONGEST and not is_loan("T",w)
    allw=set(LEM)|{w for w in uni if uni[w]>=MINFREQ}; W=sorted((w for w in allw if ok(w)),key=lambda w:(-uni[w],w)); I={w:i for i,w in enumerate(W)}; V=len(W)
    hand={}                                                     # short English meanings written by hand
    for m in re.finditer(r'^T="""(.*?)"""',open(CODE+"/gloss.py",encoding="utf-8").read(),re.S|re.M): hand.update(x.strip().split("=",1) for x in m[1].replace("\n"," ").split(";") if "=" in x)
    hand.update(x.strip().split("=",1) for x in "".join(l for l in open(HERE+"/tuareg_gloss.txt",encoding="utf-8") if not l.startswith("#")).replace("\n",";").split(";") if "=" in x)
    gl=lambda w:hand.get(w) or "; ".join(G.get(w,[])[:2])
    os.makedirs(OUT,exist_ok=True); open(OUT+"/words.txt","w",encoding="utf-8").write("\n".join("\t".join((w,sk(w),str(uni[w]),"3",re.sub(r"\s+"," ",gl(w))[:GLOSS_MAX])) for w in W))
    pre=[[] for _ in W]
    for (a,b),n in bi.items():
        if b in I and (a=="<s>" or a in I): pre[I[b]].append((V if a=="<s>" else I[a],n))
    o=bytearray()
    def vi(x):
        while x>127: o.append(x&127|128); x>>=7
        o.append(x)
    for p in pre:
        p.sort(); vi(len(p)); l=0
        for a,n in p: vi(a-l); l=a; vi(n)
    open(OUT+"/pairs.bin","wb").write(o); N=sum(uni.values()); kept=sum(uni[w] for w in W)
    json.dump(dict(V=V,restN=N-kept,restV=len(allw)-V,sentences=len(S),mu=MU,alpha=ALPHA),open(OUT+"/meta.json","w"))
    print("words",V,"dictionary forms",len(LEM),"sentences",len(S),"tokens",N,"pairs",sum(map(len,pre)),"with meaning",sum(bool(gl(w)) for w in W),"English",sum(w in hand for w in W)); print([(w,uni[w],gl(w)) for w in W[:70]])
    print("removed as loans",sorted((w for w in allw if is_loan("T",w)),key=lambda w:-uni[w])[:40])
if __name__=="__main__": main()
