# Build a consonant-skeleton lexicon from Moroccan Amazigh dictionaries
import os; DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"data")   # folder filled by data/get_data.sh
OUT = "lexicon.json"
import json,csv,re,collections,unicodedata
TIF=dict(zip("ⴰⴱⴳⴷⴹⴻⴼⴽⵀⵃⵄⵅⵇⵉⵊⵍⵎⵏⵓⵔⵕⵖⵙⵚⵛⵜⵟⵡⵢⵣⵥⵯⴲⴴⴿⴵ","abgdḍefkhḥɛxqijlmnurṛɣsṣctṭwyzẓʷbgkj"))
def lat(s):
    s="".join(TIF.get(c,c) for c in s).lower()
    for a,b in (("ġ","ɣ"),("γ","ɣ"),("ع","ɛ"),("š","c"),("ž","j"),("ε","ɛ"),("v","b"),("ř","r"),("ā","a"),("ə","e"),("º","ʷ"),("°","ʷ")): s=s.replace(a,b)
    return unicodedata.normalize("NFC",s)
VOW=set("aeiuoʷ"); CONS=set("bcdḍfghḥjklmnqɣrṛsṣtṭwxyzẓɛpʔ")
def skel(s):
    """drop vowels, one letter per geminate; the script marks neither"""
    out=[];prev=None
    for c in lat(s):
        if c in CONS:
            if c!=prev: out.append(c)
            prev=c
        elif c!='ʷ': prev=None
    return "".join(out)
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
                        add(tr["aw"],x["e"]+" "+t["tn"],"Southern Tamazight")
                        for ex in tr.get("ex",[]): sents.append(re.sub(r"^\(?\s*amd\.?\s*|\)$","",ex))
    for r in list(csv.DictReader(open(DATA+"/Abdeljalil-Ounaceur_Tamazight-NLP-dataset/data/english_tamazight.tsv"),delimiter="\t")):
        for f in re.split(r"[;,/]",r["ZGH_target"] or ""): add(f,r["EN_source"],"Central Atlas (2007)")
    for r in csv.DictReader(open(DATA+"/Abdeljalil-Ounaceur_Tamazight-NLP-dataset/data/tamazight_english.tsv"),delimiter="\t"):
        for f in re.split(r"[;,/]",r["ZGH_source"] or ""): add(f,r["EN_target"],"Central Atlas (2007)")
    for r in csv.DictReader(open(DATA+"/Abdeljalil-Ounaceur_Tamazight-NLP-dataset/data/verbs.tsv"),delimiter="\t"):
        for c in list(r)[1:]:
            for f in re.split(r"[;,/]",r[c] or ""): add(f,r["English"]+("" if c=="Infinitive" else f" [{c}]"),"Central Atlas (2007)")
    for x in json.load(open(DATA+"/Lakhouane-Mehdi_awal-dictionary-source/src/data/dictionary.json")):
        for f in re.split(r"[;,/]",x["tamazight"]): add(f,x["english"],"Central Atlas (Ahansal 2016)")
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
    json.dump({"lex":lex,"sents":sorted(set(sents))},open(OUT,"w"),ensure_ascii=False)
    print(len(lex),"forms",len(set(e['k'] for e in lex)),"skeletons",len(set(sents)),"sentences")
