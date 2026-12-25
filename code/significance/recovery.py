# ---------------- CONFIG ----------------
LENGTHS=(8,12,18,24); TOL=1; N=150; SHUF=999; SEED=99; REP=50
# ----------------------------------------
# Known sentences: recovery and detection with the exact decoder. Same drawing rule as the first validation.
from joint import *
import joint as J
def draw():
    rd=random.Random(SEED); S={}
    for l,m in (("S",c),("T",t)):
        pool={L:[] for L in LENGTHS}; seen=set()
        for s in m.S:
            if len(s)<2 or tuple(s) in seen: continue
            seen.add(tuple(s)); k=[SK[l](w) for w in s]
            if not all(k) or max(map(len,k))>6 or any(is_loan(l,w) for w in s): continue
            for L in LENGTHS:
                if abs(len("".join(k))-L)<=TOL: pool[L].append(tuple(s))
        for L in LENGTHS: rd.shuffle(pool[L]); S[l,L]=pool[L][:N]
    return S
S=draw(); r=np.random.default_rng(1); rr=random.Random(7); out=[]
for l in "ST": M[l]=Model(l,[x for L in LENGTHS for x in S[l,L]])
f1=lambda A,B: 1. if not A and not B else 2*len(A&B)/max(1,len(A)+len(B))
for l in "ST":
    for L in LENGTHS:
        a=[];rnd=[]
        for s in S[l,L]:
            k=[SK[l](w) for w in s]; x="".join(k); e=np.cumsum([len(q) for q in k]); G={(w,int(z)-len(q),int(z)) for w,q,z in zip(s,k,e)}; cut=set(int(z) for z in e[:-1])
            v,h=M[l].best(x); hs=set(h); hc=set(q[2] for q in h[:-1])
            E=np.frombuffer(enc(x),np.uint8); A=np.vstack([E]+[r.permutation(E) for _ in range(SHUF)]); T=np.stack([M[g].many(A) for g in (l,"T" if l=="S" else "S")],1); p,f=fam(T)
            a.append((f1(cut,hc),len(G&hs)/len(G),[q[0] for q in h]==list(s),p[0]<=.05,p[1]<=.05,1. if p[0]<p[1] else .5 if p[0]==p[1] else 0.)); rnd.append(np.mean([f1(cut,set(rr.sample(range(1,len(x)),len(cut)))) for _ in range(REP)]))
        m=np.mean(np.array(a,float),0); out.append(dict(l=l,L=L,F1=m[0],word=m[1],sent=m[2],F1rand=np.mean(rnd),det=m[3],other=m[4],right=m[5])); print({q:(round(float(z),3) if not isinstance(z,str) else z) for q,z in out[-1].items()},flush=True)
json.dump(out,open(HERE+"/baseline.json","w"),default=float)
