# Word pairs switched off (very large MU): share of words found at 12 consonants
import model; model.MU=1e9
import contextlib,io,sys
src=open("recovery.py").read().split("f1=lambda")[0]
exec(src)
for l in "ST":
    z=[]
    for s in S[l,12]:
        k=[SK[l](w) for w in s]; e=np.cumsum([len(q) for q in k]); G={(w,int(b)-len(q),int(b)) for w,q,b in zip(s,k,e)}; z.append(len(G&set(M[l].best("".join(k))[1]))/len(G))
    print(l,np.mean(z))
