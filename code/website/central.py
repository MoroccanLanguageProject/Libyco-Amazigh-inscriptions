# ---------------- CONFIG ----------------
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); sys.path.insert(0,CODE)
SRC=os.path.dirname(CODE)+"/data/Abdeljalil-Ounaceur_Tamazight-NLP-dataset/data"
GLOSS_MAX=48
SKIP_GLOSS=("Allah","God","pray","mosque","Ramadan","penis","vagina","vulva","masturbat","ejaculat","butt","anus","prostitut","illeg","sex","fart","poop","semen","condom")   # religious loans and crude words
# ----------------------------------------
# Words of Central Tamazight from the 2007 dictionary (S. Alboher, Peace Corps Morocco; table by A. Ounaceur).
import csv,re,collections
from loans import is_loan
from match import norm
from lexicon import skel
SK=lambda w:norm(skel(w))
_t=[l for l in open(HERE+"/central_loans.txt",encoding="utf-8").read().split("\n") if not l.startswith("#")]; _i=_t.index("[words]")
LOAN_VERBS=set(" ".join(_t[1:_i]).split()); LOAN_WORDS=set(" ".join(_t[_i+1:]).split())
MAP=str.maketrans({"H":"ḥ","ş":"ṣ","Ş":"ṣ","ţ":"ṭ","Ţ":"ṭ","ď":"ḍ","Ď":"ḍ","ġ":"ɣ","Ġ":"ɣ","š":"c","Š":"c","ž":"j","Ž":"j","ع":"ɛ","v":"b","V":"b"})
def clean(f): return re.sub(r"\(.*?\)|\[.*?\]|[*^٭.]","",f.translate(MAP).lower()).strip(" .,;:!?*-'")
def key(w): return re.sub(r"(.)\1+",r"\1",w.replace("e","").replace("ʷ",""))   # spelling without e and without doubling
def loan(w,g,verb): return is_loan("S",w) or "ɛ" in w or w in LOAN_WORDS or (not verb and w[0]=="l" and w not in ("lig","liɣ")) or (not verb and bool(re.match(r"([nrcdzsṣṭḍ])\1",w)) and len(SK(w))>2) or any(x in g for x in SKIP_GLOSS)
def words():
    """{word: English meaning}, loans and phrases removed"""
    rows=lambda f:csv.DictReader(open(f"{SRC}/{f}.tsv",encoding="utf-8"),delimiter="\t"); L=collections.OrderedDict(); bad=set()
    def add(cell,g):
        g=g or ""; mark="*" in g; g=re.sub(r"\s*\(.*?\)|\*","",g).strip(" ;,"); verb=g.startswith("to ")
        for f in re.split(r"[;,/]",cell or ""):
            w=clean(f)
            if f.strip().startswith("-") or not w or not re.fullmatch(r"[a-zḍḥɛɣṛṣṭẓ]+",w): continue
            if mark or loan(w,g,verb): bad.add(w); continue
            g1=g.split(";")[0].strip()[:30]
            if g and len(L.setdefault(w,[]))<2 and g1 not in L[w] and not any(q.strip()==g1 for q in L[w]): L[w].append(g1)
            else: L.setdefault(w,[])
    for r in rows("tamazight_english"): add(r["ZGH_source"],r["EN_target"])
    for r in rows("english_tamazight"): add(r["ZGH_target"],r["EN_source"])
    for r in rows("verbs"):
        forms=[clean(f) for c in list(r)[1:] for f in re.split(r"[;,/]",r[c] or "")]
        if any(clean(f) in LOAN_VERBS for f in re.split(r"[;,/]",r["Infinitive"] or "")): bad.update(forms)
        else:
            for c in list(r)[1:]: add(r[c],r["English"])
    return {w:"; ".join(dict.fromkeys(g))[:GLOSS_MAX] for w,g in L.items() if w not in bad and SK(w)}
if __name__=="__main__":
    W=words(); print(len(W)); import random; random.seed(1); print("; ".join(f"{w}={W[w]}" for w in random.sample(sorted(W),70)))
