# ---------------- CONFIG ----------------
LEXICON="lexicon.json"; OUT="chain.json"
TWO="wln"; LAST="m"            # LAST: value of the square ("m", also tried: "r","b")
TOPK=10; BEAM=400; WORDS_PER_SKEL=40
EXTRA={"dern":"High Atlas (place name)"}
N_RANDOM=400; SEED=5
# ----------------------------------------
import json,re,random,math,itertools,collections
from lexicon import skel
from match import norm
D=json.load(open(LEXICON)); low=lambda x:x.lower()
S=[[low(x) for x in re.split(r"[\s,.;:!?()\"«»…]+",t) if x] for t in D["sents"]]
uni=collections.Counter(x for s in S for x in s); bi=collections.Counter((a,b) for s in S for a,b in zip(["<s>"]+s,s)); N=sum(uni.values())
starts=collections.Counter({"<s>":len(S)})+uni
for e in D["lex"]:
    if e["w"]==1 and "-" not in e["f"] and e["f"] not in uni: uni[e["f"]]=0
for w in EXTRA: uni.setdefault(w,0)
LEXF={e["f"] for e in D["lex"]}
for w in [w for w in uni if uni[w]<3 and w not in LEXF and w not in EXTRA]: del uni[w]
V=len(uni); P1=lambda w:(uni[w]+.05)/(N+.05*V)
by=collections.defaultdict(list)
for w in uni:
    k=norm(skel(w))
    if k and not re.search(r"[^a-zḍḥɛɣṛṣṭẓʷý'\-]",w): by[k].append(w)
for k in by: by[k].sort(key=lambda w:-uni[w]); by[k]=by[k][:WORDS_PER_SKEL]+[w for w in EXTRA if w in by[k][WORDS_PER_SKEL:]]
T1=300.
def lp(a,b): return math.log((bi[a,b]+T1/10*P1(b))/(starts[a]+T1/10))
def best(s,k=TOPK,beam=BEAM):
    st=[dict() for _ in range(len(s)+1)]; st[0]={("<s>",()):0.}
    for i in range(len(s)):
        cur=sorted(st[i].items(),key=lambda x:-x[1])[:beam]
        for j in range(i+1,min(len(s),i+6)+1):
            for w in by.get(s[i:j],()):
                for (a,h),v in cur:
                    key=(w,h+(w,)); st[j][key]=max(st[j].get(key,-1e9),v+lp(a,w))
    return [(round(v,2),h) for (a,h),v in sorted(st[-1].items(),key=lambda x:-x[1])[:k]]
if __name__=="__main__":
    out={}
    for q in ("m","r","b"):
        for a,b in itertools.product(TWO,TWO):
            s="tntdr"+a+"nt"+b+"rn"+q; out[s]=best(s)
            print("##",s); 
            for v,h in out[s][:TOPK if q=="m" else 3]: print("  ",v," ".join(h),"| linked:",[f"{x} {y}" for x,y in zip(h,h[1:]) if bi[x,y]])
    rnd=random.Random(SEED); ref=max(best("tntdr"+a+"nt"+b+"rnm",1,60)[0][0] for a in TWO for b in TWO); sc=[]
    for _ in range(N_RANDOM):
        l=list("tntdr1nt2rnm"); rnd.shuffle(l); l="".join(l)
        sc.append(max((best(l.replace("1",a).replace("2",b),1,25) or [(-99,)])[0][0] for a in TWO for b in TWO))
    print("best",ref,"shuffled mean",sum(sc)/len(sc),"share >=",sum(x>=ref for x in sc)/len(sc))
    json.dump(dict(out=out,ref=ref,mean=sum(sc)/len(sc),share=sum(x>=ref for x in sc)/len(sc)),open(OUT,"w"),ensure_ascii=False)
