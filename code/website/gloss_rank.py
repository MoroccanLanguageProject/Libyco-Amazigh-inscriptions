# For each word, the English headwords where it is listed first and among few translations come first.
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); os.chdir(HERE); sys.path.insert(0,CODE)
import json,re,collections
BAD=re.compile(r'bitch|bastard|whore|arse|fuck|slut|prostitut|bloke|son of|weekend|:|/',re.I)
from lexicon import lat
d=json.load(open(os.path.dirname(CODE)+"/data/madinal_english-amazigh-dictionary/data/dictionary_data_v2.json")); S=collections.defaultdict(dict)
for x in d:
    e=re.sub(r"\s*\(.*?\)","",x["e"]).strip()
    for t in x["ts"]:
        for si,dd in enumerate(t["ds"]):
            for st in dd["sts"]:
                n=len(st["tr"])
                for i,tr in enumerate(st["tr"][:2]):
                    if BAD.search(e): continue
                    aw=re.sub(r"\(.*?\)|\[.*?\]","",tr.get("aw") or "")
                    for j,f in enumerate(re.split(r"[,;/]",aw)):
                        f=lat(f).strip(" .,;:!?*-"); f=re.sub(r" (i|n|s|d|f|g|ɣ)$","",f)
                        if not f or " " in f: continue
                        sc=i*1.0+n*.3+si*.5+j*.1+(0 if len(e)<12 else .4); S[f][e]=min(S[f].get(e,99),sc)
R={f:[e for e,_ in sorted(g.items(),key=lambda z:(z[1],len(z[0])))[:2]] for f,g in S.items()}
json.dump(R,open("gloss_rank.json","w"),ensure_ascii=False)
if __name__=="__main__": print(len(R),{w:R.get(w) for w in "argaz tamɣart aman tigemmi awal tafukt ixf tamazirt aɣaras afus ass iḍ azzar irgazen timɣarin".split()})
