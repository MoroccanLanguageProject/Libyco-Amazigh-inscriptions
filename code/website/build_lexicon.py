# Word list from the two openly licensed sources only (writes lexicon.json in this folder).
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); os.chdir(HERE); sys.path.insert(0,CODE)
from lexicon import *
if __name__=="__main__":
    L={}  # form -> {gl:set, src:set, n}
    def add(form,gl,src,phrase=False):
        f=re.sub(r"\(.*?\)|\[.*?\]","",lat(form)).strip(" .,;:!?*-")
        if not f or not re.fullmatch(r"[a-zḍḥɛɣṛṣṭẓʷ' \-]+",f): return
        nw=len(re.split(r"[ ]",f))
        if nw>4: return
        k=f
        e=L.setdefault(k,{"g":[],"s":[],"n":0,"w":nw}); e["n"]+=1
        gl=re.sub(r"\s+"," ",str(gl)).strip()
        if gl and gl not in e["g"] : e["g"].append(gl)
        if src not in e["s"]: e["s"].append(src)
    sents=[]
    d=json.load(open(DATA+"/madinal_english-amazigh-dictionary/data/dictionary_data_v2.json"))
    for x in d:
        for t in x["ts"]:
            for dd in t["ds"]:
                for st in dd["sts"]:
                    for tr in st["tr"]:
                        if not tr.get("aw"): continue
                        add(tr["aw"],x["e"]+" "+t["tn"],"dictionary")
                        for ex in tr.get("ex",[]): sents.append(re.sub(r"^\(?\s*amd\.?\s*|\)$","",ex))
    TN={"ao":"aorist","acc":"perfective","accn":"neg. perf.","inacc":"imperfective","imp":"imperative","impi":"imperf. imperative"}
    for v in json.load(open(DATA+"/agnagay_Amazigh-conjugation-dataset/data/amazigh-conjugation-dataset-v1.0.json")):
        st=lambda o:[z for y in (o.values() if isinstance(o,dict) else [o]) for z in (st(y) if isinstance(y,dict) else [str(y)])]
        en="; ".join(st(v.get("en") or {})[:2]) or "; ".join(st(v.get("fr") or {})[:2])
        add(v["lemma"],en,"IRCAM verbs")
        for t,tn in TN.items():
            for p,g in (v.get(t) or {}).items():
                if isinstance(g,dict):
                    for gg,f in g.items():
                        if f: add(f,f"{en} [{lat(v['lemma'])}, {tn} {p}{gg[0]}]","IRCAM verbs")
    lex=[{"f":f,"k":skel(f),**e} for f,e in L.items() if skel(f)]
    json.dump({"lex":lex,"sents":sorted(set(sents))},open("lexicon.json","w"),ensure_ascii=False)
    print(len(lex),"forms",len(set(e['k'] for e in lex)),"skeletons",len(set(sents)),"sentences")
