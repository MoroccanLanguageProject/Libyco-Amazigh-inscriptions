# ---------------- CONFIG ----------------
LEXICON = "lexicon.json"            # built by lexicon.py
OUT = "hypotheses.json"
# each position: {letter: penalty}. Bottom-to-top reading.
V   = {"d":0.0,"g":0.4}             # V / inverted V
SQ  = {"b":0.1,"r":0.3}             # square
ACR = {"l":0.0,"w":0.6}             # two strokes across the line
ALO = {"w":0.0,"l":0.6}             # two strokes along the line
T,N,R = {"t":0.0},{"n":0.0},{"r":0.0}
LINES = {"Left":[V,T,N,T,V,R,ACR], "Right":[V,N,T,ALO,R,N,SQ]}
MAX_WHOLE, MAX_PHRASE, MAX_TOTAL = 30, 20, 100
MAX_WORDS = 4                       # words per split
N_RANDOM, SEED = 400, 7
# ----------------------------------------
import json,re,random,itertools,collections
from lexicon import skel
from rapidfuzz import process,distance
D=json.load(open(LEXICON))
SUB={}
def s(a,b,c): SUB[a,b]=SUB[b,a]=c
for a,b,c in [("d","ḍ",.3),("t","ṭ",.3),("r","ṛ",.1),("d","t",.5),("ḍ","t",.6),("d","ṭ",.6),("b","f",.6),("b","m",.7),("r","l",.6),("n","l",.7),("n","m",.6),("g","k",.5),("g","j",.6),("b","w",.7),("g","ɣ",.7),("d","ẓ",.8),("d","z",.8),("ṛ","l",.6)]: s(a,b,c)
INS={"y":.6,"w":.7,"h":.7}
def dist(line,k):
    prev=[0]
    for c in k: prev.append(prev[-1]+INS.get(c,1))
    for pos in line:
        dele=.6 if "w" in pos and pos["w"]==0 else 1
        cur=[prev[0]+dele]
        for j,c in enumerate(k,1):
            sub=min(p+(0 if a==c else SUB.get((a,c),1)) for a,p in pos.items())
            cur.append(min(prev[j]+dele,cur[-1]+INS.get(c,1),prev[j-1]+sub))
        prev=cur
    return round(prev[-1],2)
bad=lambda e:any(g in("Nauru","hostel") for g in e["g"])
norm=lambda k:k.replace("ṛ","r")
words=[e for e in D["lex"] if e["w"]==1 and "-" not in e["f"] and not bad(e)]
by=collections.defaultdict(list)
for e in words: by[norm(e["k"])].append(e)
# attested sequences of 2-5 words from Southern Tamazight example sentences + dictionary phrases
seq=collections.defaultdict(dict)
for t in D["sents"]:
    w=[x for x in re.split(r"[\s,.;:!?()\"«»]+",t) if x]
    ks=[skel(x) for x in w]
    for i in range(len(w)):
        for j in range(i+2,min(i+6,len(w)+1)):
            k="".join(ks[i:j])
            if 5<=len(k)<=9 and ks[i] and ks[j-1]: seq[norm(k)].setdefault(" ".join(w[i:j]),t)
            if len(k)>9: break
def main():
    res={}
    PART={"d":("d / ad","and, with; it is / preverb 'will', 'this'"),"n":("n / nn","of / there, that"),"t":("t","him, it (object)"),"w":("u","son of"),"r":("ur / ar","not / until, imperfective"),"g":("g / ig","in / be, do"),"l":("ul","heart")}
    COST={1:1.5,2:1.25,3:.9,4:.75}
    for name,line in LINES.items():
        whole=[]
        for k,es in by.items():
            if len(k)>=4 and abs(len(k)-7)<=3:
                c=dist(line,k)
                if c<=3.6: whole.append((c,k,es))
        whole.sort(key=lambda x:(x[0],-sum(e["n"] for e in x[2])))
        ph=sorted(((dist(line,k),k,v) for k,v in seq.items() if abs(len(k)-7)<=2),key=lambda x:x[0])
        splits=[]
        for letters in itertools.product(*[p.items() for p in line]):
            st="".join(a for a,_ in letters); pen=sum(p for _,p in letters)
            for m in range(1,MAX_WORDS+1):
                for cut in itertools.combinations(range(1,7),m-1):
                    seg=[st[a:b] for a,b in zip((0,)+cut,cut+(7,))]
                    if all(x in PART if len(x)==1 else x in by for x in seg):
                        if sum(len(x)==1 for x in seg)>2: continue
                        splits.append((round(pen+sum(COST.get(len(x),.6) for x in seg),2),seg))
        splits.sort(key=lambda x:x[0])
        res[name]=dict(
          whole=[(c,k,[(e["f"],e["g"][:3],e["s"]) for e in sorted(es,key=lambda e:-e["n"])[:4]]) for c,k,es in whole[:80]],
          phrases=[(c,k,list(v.items())[:2]) for c,k,v in ph[:60]],
          splits=[(c,sg) for c,sg in splits],
          nsplit=len(splits))
        print("####",name,"splits",len(splits))
        for x in res[name]["whole"][:32]: print("W",x[0],x[1],[(f,g[:2]) for f,g,_ in x[2][:2]])
        for x in res[name]["phrases"][:22]: print("P",x[0],x[1],x[2][:1])
        for c,sg in splits[:70]: print("S",c,"-".join(sg),end="; ")
        print()
    # dictionary slots needed by splits
    slot={k:[(e["f"],e["g"][:3],e["s"],e["n"]) for e in sorted(es,key=lambda e:-e["n"])] for k,es in by.items()
          if any(k in sg for r in res.values() for _,sg in r["splits"])}
    res["slot"]=slot
    # chance baseline with plain letters
    keys=list(by); sk=list(seq); rnd=random.Random(SEED)
    pool="".join(skel(x) for t in D["sents"] for x in t.split())
    def stat(x):
        lw=max([b-a for a in range(7) for b in range(a+2,8) if x[a:b] in by] or [0])
        nsp=0
        for m in range(1,5):
            for cut in itertools.combinations(range(1,7),m-1):
                seg=[x[a:b] for a,b in zip((0,)+cut,cut+(7,))]
                nsp+=all((len(y)==1 and y in PART) or (len(y)>1 and y in by) for y in seg) and sum(len(y)==1 for y in seg)<=2
        bw=process.extractOne(x,keys,scorer=distance.Levenshtein.distance)[1]
        bp=process.extractOne(x,sk,scorer=distance.Levenshtein.distance)[1]
        return lw,nsp,bw,bp
    base={}
    for nm,x in (("Left","dtntdrl"),("Right (sq=B)","dntwrnb"),("Right (sq=R)","dntwrnr")):
        o=stat(x); 
        perm=[stat("".join(rnd.sample(x,7))) for _ in range(N_RANDOM)]
        ran=[]
        while len(ran)<N_RANDOM:
            y="".join(rnd.choice(pool) for _ in range(7))
            if all(a!=b for a,b in zip(y,y[1:])): ran.append(stat(y))
        def pct(S,i,hi): return round(100*sum((q[i]>=o[i]) if hi else (q[i]<=o[i]) for q in S)/len(S),1)
        base[nm]=dict(obs=o,shuffled=[pct(perm,i,h) for i,h in enumerate((1,1,0,0))],random=[pct(ran,i,h) for i,h in enumerate((1,1,0,0))],
            meanperm=[round(sum(q[i] for q in perm)/len(perm),2) for i in range(4)],meanran=[round(sum(q[i] for q in ran)/len(ran),2) for i in range(4)])
        print(nm,base[nm])
    res["base"]=base
    print("seqs",len(seq),"word skeletons",len(by),"words",len(words))
    json.dump(res,open(OUT,"w"),ensure_ascii=False)
if __name__=="__main__": main()
