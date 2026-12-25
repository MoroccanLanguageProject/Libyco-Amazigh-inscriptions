from joint import *
for l in "ST": M[l]=Model(l)
r=np.random.default_rng(4); e=np.frombuffer(enc("tntdrlntwrnr"),np.uint8); X=np.vstack([e]+[r.permutation(e) for _ in range(99999)])
T=np.stack([M[l].many(X) for l in "TS"],1); p,f=fam(T); print("T,S alone",p,"two languages",f)
