import chain as c, tuareg as t
from loans import is_loan
rem={}
for l,m in (("S",c),("T",t)):
    n=0; r=[]
    for k in list(m.by):
        keep=[w for w in m.by[k] if not is_loan(l,w)]; r+=[(m.uni[w],w) for w in m.by[k] if is_loan(l,w)]
        if keep: m.by[k]=keep
        else: del m.by[k]
    rem[l]=sorted(r,reverse=True)
if __name__=="__main__":
    import time
    for l in rem: print(l,len(rem[l]),rem[l][:60])
    L=set("dtnrlwmb")
    for l,m in (("S",c),("T",t)):
        w=sorted(((m.uni[x],x) for k in m.by if set(k)<=L and len(k)<=5 for x in m.by[k]),reverse=True); print(l,len(w)," ".join(x for _,x in w[:420]))
    s=time.time(); [t.best("tntdrlntwrnr",1,20) for _ in range(5)]; print((time.time()-s)/5); s=time.time(); [c.best("tntdrlntwrnr",1,25) for _ in range(5)]; print((time.time()-s)/5)
