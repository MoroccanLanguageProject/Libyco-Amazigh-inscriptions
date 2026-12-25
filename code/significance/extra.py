# ---------------- CONFIG ----------------
SEED=21; NSH=2000
# ----------------------------------------
import controls as k; from controls import *
for l in "ST": M[l]=Model(l)
r=np.random.default_rng(SEED)
# 2. sentence-against-names score for shuffles of the inscription itself (same letters)
res=json.load(open(HERE+"/controls.json"))
for l in "TS":
    z=[]
    for i in range(NSH): x="".join(random.Random(i).sample(TAZ,12)); z.append(M[l].best(x)[0]-lname(l,x)[0])
    z=np.array(z); T=res["LR"+l]["taz"]; nm=np.array(res["LR"+l]["names"]); print(l,"inscription",round(T,2),"its shuffles: median",round(np.median(z),2),"share >= inscription",(z>=T).mean(),"share above every ancient name",(z>nm.max()).mean(),"share >0",(z>0).mean(),"names >0",(nm>0).mean())
# 3. filiation formula in line 2: NT-W-RNR. How often does a shuffle put W with two or more letters on each side of it in a line?
n=0
for i in range(20000):
    x=random.Random(i).sample(TAZ,12); a,b=x[:6],x[6:]; n+=any("w" in q and 2<=q.index("w")<=3 for q in (a,b))
print("W inside a line with 2+ letters each side:",n/20000)
# 4. beam: old search against exact search, same words
os.chdir(SRC); import clean
from clean import t as tt
e=enc; g=[]
for i in range(400):
    x="".join(random.Random(i).sample(TAZ,12)); a=M["T"].best(x)[0]; b=[(tt.best(x,1,w) or [(0,-99,())])[0][1] for w in (20,200)]; g.append((a-b[0],a-b[1]))
g=np.array(g); print("exact minus beam 20 / 200: median",np.median(g,0),"share > 0.5",(g>.5).mean(0),"max",g.max(0))
