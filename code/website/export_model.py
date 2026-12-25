# ---------------- CONFIG ----------------
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); os.chdir(HERE); sys.path.insert(0,CODE)
OUT=os.path.dirname(CODE)+"/docs/model"; TABLE=CODE+"/candidates/table.py"
GLOSS_MAX=48; MU=30.; ALPHA=.05
SKIP={"radio","at","r","amd","mad.","adm","chld","amad"}
# ----------------------------------------
# Builds the browser model of Southern Tamazight from the two openly licensed sources only: no sentence is exported, only counts.
import re,os,json,struct,collections,sys
import chain as c
from loans import is_loan
from match import norm
from lexicon import skel
SK=lambda w:norm(skel(w)); RX=r"[a-zḍḥɛɣṛṣṭẓʷý'\-]+"
G={}
for f in (CODE+"/gloss.py",):
    for m in re.finditer(r'^S="""(.*?)"""',open(f).read(),re.S|re.M): G.update(x.strip().split("=",1) for x in m[1].replace("\n"," ").split(";") if "=" in x)
m=re.search(r'X=\{"S":"""(.*?)"""',open(TABLE).read(),re.S); G.update(x.strip().split("=",1) for x in m[1].replace("\n"," ").split(";") if "=" in x)
G.update(x.strip().split("=",1) for x in open("gloss_hand.txt",encoding="utf-8").read().replace("\n",";").split(";") if "=" in x)
D=collections.defaultdict(list)
for e in c.D["lex"]: D[e["f"]]+=[g for g in e["g"] if g]
GR=json.load(open('gloss_rank.json'))
D2={e['f']:e['g'][:1] for e in c.D['lex'] if 'IRCAM verbs' in e['s']}
def gl(w):
    g=G.get(w)
    if g is None and w in GR: g='; '.join(GR[w])
    if g is None: g='; '.join(dict.fromkeys(x for x in (re.sub(r'\s*\(.*?\)|\s*\[.*?\]','',y).strip() for y in D2.get(w,[])) if x))
    return re.sub(r"[\t\n]"," ",g)[:GLOSS_MAX]
W=[w for w in c.uni if re.fullmatch(RX,w) and SK(w) and not is_loan("S",w) and w not in SKIP and len(SK(w))<=14]; W.sort(key=lambda w:-c.uni[w]); I={w:i for i,w in enumerate(W)}; V=len(W)
pre=[[] for _ in W]
for (a,b),n in c.bi.items():
    if n>0 and b in I and (a=="<s>" or a in I): pre[I[b]].append((V if a=="<s>" else I[a],n))
os.makedirs(OUT,exist_ok=True)
open(OUT+"/words.txt","w",encoding="utf-8").write("\n".join("\t".join((w,SK(w),str(c.uni[w]),gl(w))) for w in W))
b=bytearray()
def vi(x):
    while x>127: b.append(x&127|128); x>>=7
    b.append(x)
for p in pre:
    p.sort(); vi(len(p)); l=0
    for a,n in p: vi(a-l); l=a; vi(n)
open(OUT+"/pairs.bin","wb").write(b)
sys.path.insert(0,CODE+"/candidates")
from names import GZ
json.dump({k:sorted(v) for k,v in sorted(GZ.items())},open(OUT+"/names.json","w"),ensure_ascii=False,separators=(",",":"))
json.dump(dict(V=V,N=sum(c.uni.values()),Vall=len(c.uni),sentences=len(c.S),mu=MU,alpha=ALPHA),open(OUT+"/meta.json","w"))
print("words",V,"pairs",sum(map(len,pre)))
