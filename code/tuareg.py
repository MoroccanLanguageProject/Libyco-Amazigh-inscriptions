# ---------------- CONFIG ----------------
import os; DATA=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"data")
TEXTS={"no V, joined":"tntdr{a}nt{b}rn{q}","V as D, joined":"dtntdr{a}dnt{b}rn{q}","Left with V":"dtntdr{a}","Right with V":"dnt{b}rn{q}","Left no V":"tntdr{a}","Right no V":"nt{b}rn{q}"}
TWO="lnw"; SQ="mrb"; TOPK=8; BEAM=600; PER=40; MINFREQ=2; N_RANDOM=200; SEED=5
OUT="tuareg.json"
# ----------------------------------------
import json,re,unicodedata,collections,math,itertools,random
def latn(s):
    s=unicodedata.normalize("NFD",s.lower())
    s=re.sub("[\u0300-\u0308\u030a-\u0322\u0324-\u036f]","",s)      # strip accents, keep under-dot (0323)
    return unicodedata.normalize("NFC",s)
def orth(s):
    s=unicodedata.normalize("NFC",s.lower())
    for a,b in (("ǧ","g"),("š","c"),("ž","j"),("č","c"),("ŋ","n"),("ṃ","m"),("ṇ","n"),("ḷ","l"),("ḅ","b"),("ṛ","r"),("γ","ɣ"),("ḥ","ḥ")): s=s.replace(a,b)
    return latn(s)
CONS=set("bcdḍfghḥjklmnqɣrsṣtṭwxyzẓpv")
def sk(w):
    o=[];p=None
    for c in orth(w):
        if c in CONS:
            if c!=p: o.append(c)
            p=c
        elif c not in "-'’ʼ": p=None
    return "".join(o)
R=DATA+"/tq_Tamajaq-Ontolex-Project_JehadOumer/dilaf_tmh_fra_v1.3.json"
d=json.load(open(R)); L=next(v for v in d.values() if isinstance(v,list) and len(v)>1000)
G=collections.defaultdict(list); sents=[]
def gl(f,g):
    f=unicodedata.normalize("NFC",f.lower().strip())
    if g and g not in G[orth(f)]: G[orth(f)].append(g)
LEM={}
for e in L:
    s=e.get("sense") or {}; s=s if isinstance(s,dict) else s[0]; g=s.get("glossFra") or ""
    gl(e["lemma"],g); LEM[orth(e["lemma"])]=1
    for p in e.get("plurals",[]) or []: gl(p,g+" (pl.)"); LEM[orth(p)]=1
    sents+=s.get("examples") or []
    if s.get("definitionTmh"): sents.append(s["definitionTmh"])
B=DATA+"/tq_Tamasheq-English-French_mmorrisj/bilingual-dictionary/full-biling-dict.txt"
P=DATA+"/tq_Tamasheq-English-French_mmorrisj/bilingual-dictionary/"
E1=[x.strip() for x in open(P+"eng-biling.txt",encoding="utf-8-sig")]; T1=[x.strip() for x in open(P+"taq-biling.txt",encoding="utf-8-sig")]
if len(E1)==len(T1):
    for a,b in zip(E1,T1):
        for w in b.split(): gl(w,a); LEM[orth(w)]=1
for f in ("bt_x/bible-tamasheq/final-tamasheq-bible.txt","bh_x/bible-tamasheq/final-tamahaq-bible.txt"):
    for l in open(f"{DATA}/{f}",encoding="utf-8-sig"): sents+=re.split(r"[.!?;:]",l)
S=[[orth(x) for x in re.split(r"[\s,.;:!?()\"«»…“”\[\]/0-9]+",t) if x.strip("-'’")] for t in sents]; S=[s for s in S if s]
uni=collections.Counter(x for s in S for x in s); bi=collections.Counter((a,b) for s in S for a,b in zip(["<s>"]+s,s)); N=sum(uni.values())
starts=collections.Counter({"<s>":len(S)})+uni
for w in LEM:
    if " " not in w: uni.setdefault(w,0)
for w in [w for w in uni if uni[w]<MINFREQ and w not in LEM]: del uni[w]
V=len(uni); P1=lambda w:(uni[w]+.05)/(N+.05*V)
by=collections.defaultdict(list)
for w in uni:
    k=sk(w)
    if k and re.fullmatch(r"[a-zḍḥɣṣṭẓəǝ'’ʼ\-]+",w): by[k].append(w)
for k in by: by[k].sort(key=lambda w:-uni[w]); by[k]=by[k][:PER]
def lp(a,b): return math.log((bi[a,b]+30*P1(b))/(starts[a]+30))
def best(s,k=TOPK,beam=BEAM):
    st=[dict() for _ in range(len(s)+1)]; st[0]={("<s>",()):0.}
    for i in range(len(s)):
        cur=sorted(st[i].items(),key=lambda x:-x[1])[:beam]
        for j in range(i+1,min(len(s),i+7)+1):
            for w in by.get(s[i:j],()):
                for (a,h),v in cur: st[j][(w,h+(w,))]=max(st[j].get((w,h+(w,)),-1e9),v+lp(a,w))
    out={}
    for (a,h),v in sorted(st[-1].items(),key=lambda x:-x[1]):
        key="-".join(sk(w) for w in h)
        if key not in out: out[key]=(round(v,2),h)
        if len(out)==k: break
    return [(k,v,h) for k,(v,h) in out.items()]
if __name__=="__main__":
    print("sentences",len(S),"tokens",N,"vocab",V,"skeletons",len(by),"dict forms",len(LEM))
    res={}
    for n,t in TEXTS.items():
        a_=TWO if "{a}" in t else "-"; b_=TWO if "{b}" in t else "-"; q_=SQ if "{q}" in t else "-"
        r=[]
        for a,b,q in itertools.product(a_,b_,q_):
            s=t.format(a=a,b=b,q=q)
            for k,v,h in best(s): r.append((v,a,b,q,k,h))
        r.sort(key=lambda x:-x[0]); res[n]=r
        print("#####",n,len(r))
        for v,a,b,q,k,h in r[:16]: print("  ",v,a,b,q,k," ".join(h),"| linked",sum(1 for x,y in zip(h,h[1:]) if bi[x,y]),"/",len(h)-1)
        ph=[(v,a,b,q,k,h) for v,a,b,q,k,h in r if (a in"l-")and(b in"w-")][:8]
        print("  -- stroke-consistent"); [print("  ",x[0],x[3],x[4]," ".join(x[5])) for x in ph]
    json.dump(res,open(OUT,"w"),ensure_ascii=False)
    rnd=random.Random(SEED)
    for n in ("no V, joined","V as D, joined","Left with V","Right with V","Left no V","Right no V"):
        t=TEXTS[n]; ref=res[n][0][0]; toks=re.findall(r"\{.\}|.",t); sc=[]
        for _ in range(N_RANDOM):
            u=toks[:]; rnd.shuffle(u); u="".join(u); m=-99
            for a,b,q in itertools.product(TWO if"{a}"in t else"-",TWO if"{b}"in t else"-",SQ if"{q}"in t else"-"):
                x=best(u.format(a=a,b=b,q=q),1,20)
                if x: m=max(m,x[0][1])
            sc.append(m)
        res0=[best(t.format(a=a,b=b,q=q),1,20) for a,b,q in itertools.product(TWO,TWO,SQ)]; ref=max(x[0][1] for x in res0 if x)
        print("CHANCE",n,ref,"mean",round(sum(sc)/len(sc),2),"share as good",sum(x>=ref for x in sc)/len(sc))
