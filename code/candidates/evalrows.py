import evalk; from evalk import *
from rows import rows,ALT
def sc(h,x,u,R):
    o={}; G=set(u); Q=rows(h,R,evalk.T_); 
    for K in KS:
        got=set();whole=False
        for (y,l,cut),q in Q[:K]:
            if y!=x: continue
            hit=set()
            for (k,a,b,ty),s in zip(cut,q["sl"]):
                for w in (["NAME"] if ty=="N" else [w for w,_ in s.most_common(ALT)]):
                    if (a,b,w) in G: hit.add((a,b,w))
            got|=hit; whole|=hit==G
        o[K]=(len(got)/len(G),whole,0)
    return o
def one(a):
    h,l,x,u=a; Z,R=cases(evalk.T_,evalk.NM,x,N=3000); z=collections.Counter()
    for (k,_),v in Z.items(): z[k]+=v
    R2={k:{(x,)+r:[v,None] for r,v in cn.items()} for k,cn in R.items()}
    s=sorted(z,key=z.get)
    return h,l,sc(h,x,u,R2),s[-1],z[h]/sum(z.values())
def dbt(a):
    i,(h,l,x,u)=a; r=random.Random(i); y=list(x); W=[]
    for q,w in zip((5,8,11),(W1,W2,W3)):
        ws=list(w.values()); true=x[q]; o=[true]+r.sample([z for z in "tndrlwmbs" if z!=true],2); j=r.choices((0,1,2),ws)[0]; W.append(dict(zip([o[j]]+[z for z in o if z!=o[j]],ws)))
    y[5],y[8],y[11]="1","2","3"; tot,R,S=full(evalk.T_,evalk.NM,y[:6],y[6:],W)
    return h,l,sc(h,x,u,R),max(tot,key=tot.get),tot[h]/sum(tot.values())
if __name__=="__main__":
    D=make(); evalk.T_={l:Text(l,TX[l][:N*3+400]) for l in "ST"}; evalk.NM=Names({k:GZ[k] for k in SEEN}); res={}
    with Pool(PROCS) as p:
        E=[d for d in D if len(d[2])==12]; F=[]
        for h in ("text","names","mixed"): F+=[d for d in E if d[0]==h][-ND:]
        for tag,O in (("clear",p.map(one,D,chunksize=4)),("doubt",p.map(dbt,list(enumerate(F)),chunksize=1))):
            for h in ("text","names","mixed"):
                z=[o for o in O if o[0]==h]; q=dict(n=len(z),units={K:float(np.mean([o[2][K][0] for o in z])) for K in KS},whole={K:float(np.mean([o[2][K][1] for o in z])) for K in KS},guess=dict(collections.Counter(o[3] for o in z))); res[tag+h]=q
                print(tag,h,q["n"],"units",{k:round(v,2) for k,v in q["units"].items()},"whole",{k:round(v,2) for k,v in q["whole"].items()},q["guess"],flush=True)
    json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"evalrows.json"),"w"))
