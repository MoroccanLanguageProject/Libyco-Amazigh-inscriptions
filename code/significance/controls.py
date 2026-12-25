# ---------------- CONFIG ----------------
import os; UD=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"data","udhr2"); N=120; SHUF=999; L=12; SEED=8; PROCS=1; OUT="controls.json"
LANGS=dict(tzm="Berber (tzm file)",mlt="Maltese",heb="Hebrew",arb="Arabic",hau_NE="Hausa",som="Somali",wol="Wolof",eus="Basque",lat="Latin",fra="French")
NAMES="MSNSN MKWSN GYY ZLLSN KWSN WFCN SMTYLN MGDL".lower().split()   # ancient names attested in the sources read; Š written c
TAZ="tntdrlntwrnr"
# ----------------------------------------
from joint import *
import unicodedata,random
HEB=dict(zip("אבגדהוזחטיכךלמםנןסעפףצץקרשת","'bgdhwzxtykklmmnns'ffssqrct")); ARB=dict(zip("ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإآؤئ","'bttjhxdzrzscsdtz'ɣfqklmnhwy't'''''"))
def skg(w,lg):
    if lg=="tzm": w=w.replace("tch","c").replace("gh","ɣ").replace("ch","c").replace("kh","x").replace("dj","j")
    if lg=="heb": s="".join(HEB.get(x,"") for x in w).replace("'","")
    elif lg=="arb": s="".join(ARB.get(x,"") for x in w).replace("'","")
    else: return t.sk(w.replace("ħ","h").replace("għ","ɣ").replace("ħ","h"))
    o=""
    for x in s: o+=x if not o or o[-1]!=x else ""
    return o
def chunks(lg):
    tx=open(f"{UD}/{lg}.txt",encoding="utf-8").read().split("---")[-1]; ws=[skg(w,lg) for w in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*",tx.lower())]; ws=[w for w in ws if w]
    out=[];i=0
    while i<len(ws):
        s="";j=i
        while j<len(ws) and len(s)<L: s+=ws[j]; j+=1
        if len(s)==L and j-i>=2: out.append(s); i=j
        else: i+=1
    out=[s for s in dict.fromkeys(out)]; random.Random(1).shuffle(out); return out[:N]
def ps(x,r):
    e=np.frombuffer(enc(x),np.uint8); A=np.vstack([e]+[r.permutation(e) for _ in range(SHUF)]); T=np.stack([M[l].many(A) for l in "TS"],1); p,f=fam(T); return float(p[0]),float(p[1]),float(f),float(T[0,0]),float(T[0,1])
def lname(l,x,conn="wn"):
    """best log-probability as names only: NAME (connector? NAME)*, letters from the consonant bigram model"""
    e=list(enc(x)); n=len(e); cb=M[l].cb; seg=lambda i,j: cb[31,e[i]]+sum(cb[e[q],e[q+1]] for q in range(i,j-1))+cb[e[j-1],31]
    b=[-1e9]*(n+1); bk=[None]*(n+1); C_=[int(enc(q)[0]) for q in conn]
    for j in range(2,n+1):
        b[j]=seg(0,j)+math.log(.5); bk[j]=(0,"")
        for i in range(2,j-1):
            v=b[i]+math.log(.5*.5)+seg(i,j)
            if v>b[j]: b[j]=v; bk[j]=(i,"")
            if i>=2 and e[i] in C_ and j-i>=3:
                v=b[i]+math.log(.5*.25)+seg(i+1,j)
                if v>b[j]: b[j]=v; bk[j]=(i,x[i])
    out=[];j=n
    while j>0: i,k=bk[j]; out.insert(0,(k+"-" if k else "")+x[i+len(k):j]); j=i
    return b[n],out
import math
if __name__=="__main__":
    H={l:tests(l,N) for l in "ST"}
    for l in "ST": M[l]=Model(l,H[l])
    eps={l:sum(1 for w in M[l].uni if M[l].uni[w]==1)/sum(M[l].uni.values()) for l in "ST"}; print("Good-Turing unknown rate",eps)
    r=np.random.default_rng(SEED); res={}
    real={l:["".join(SK[l](w) for w in s) for s in H[l]] for l in "ST"}
    sets={"Tuareg (own)":real["T"],"Southern Tamazight (own)":real["S"]}; sets.update({v:chunks(k) for k,v in LANGS.items()})
    nm=[a+"w"+b for a in NAMES for b in NAMES if a!=b and 9<=len(a+b)<=12]; sets["Ancient names X w Y"]=nm
    fl=[]
    for a in NAMES[:4]+["kwsn","wfcn"]: fl+=[a+"gldt","gldt"+a]
    for n,X in sets.items():
        Q=np.array([ps(x,r) for x in X]); res[n]=dict(n=len(X),T=float((Q[:,0]<=.05).mean()),S=float((Q[:,1]<=.05).mean()),either=float((Q[:,2]<=.05).mean()),noparse=float(((Q[:,3]<-900)&(Q[:,4]<-900)).mean()),e01=float((Q[:,2]<=.012).mean())); print(n,res[n],X[:2],flush=True)
    # sentence against names: log-likelihood ratio, per language
    print("--- sentence vs names"); LR={}
    for l in "TS":
        f=lambda x:M[l].best(x)[0]-lname(l,x)[0]
        for n,X in (("sent",real[l]),("names",nm),("shuf",["".join(random.Random(i).sample(x,len(x))) for i,x in enumerate(real[l])])): LR[l,n]=[f(x) for x in X]
        a,b=np.array(LR[l,"sent"]),np.array(LR[l,"names"]); auc=(a[:,None]>b[None]).mean(); z=f(TAZ)
        print(l,"median sentence",np.median(a).round(2),"names",np.median(b).round(2),"shuffled",np.median(LR[l,"shuf"]).round(2),"AUC",auc.round(3),"| Tazzarine",round(z,2),"share of sentences below",(a<z).mean().round(3),"share of names above",(b>z).mean().round(3),"share shuffled above",(np.array(LR[l,"shuf"])>z).mean().round(3),"names parse",lname(l,TAZ)); res["LR"+l]=dict(sent=a.tolist(),names=b.tolist(),shuf=LR[l,"shuf"],taz=float(z),auc=float(auc))
    # open vocabulary
    print("--- open vocabulary")
    for l in "TS":
        for e in (eps[l],.05,.1,.2):
            M[l].eps(e); v,w=M[l].best(TAZ); u=lambda x:sum(q[2]-q[1] for q in M[l].best(x)[1] if q[0]=="?")/len(x)
            k=[u(x) for x in real[l]]; g=[u(x) for x in nm]; print(l,"eps",round(e,3),"Tazzarine",round(v,2),[(q[0] if q[0]!="?" else "["+TAZ[q[1]:q[2]]+"]") for q in w],"unexplained: sentences",round(np.mean(k),2),"names",round(np.mean(g),2))
            for x in ("msnsngldtwgyy","mkwsngldt"): print("     ",x,[(q[0] if q[0]!="?" else "["+x[q[1]:q[2]]+"]") for q in M[l].best(x)[1]])
        M[l].eps(0)
        for x in ("msnsngldtwgyy","mkwsngldt"): print("  closed",l,x,[q[0] for q in M[l].best(x)[1]],ps(x,r)[:3], lname(l,x))
    json.dump(res,open(HERE+"/controls.json","w"),default=float)
