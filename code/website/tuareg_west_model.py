# ---------------- CONFIG ----------------
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.dirname(HERE); ROOT=os.path.dirname(CODE); sys.path[:0]=[CODE,HERE]
TAQ=ROOT+"/data/oldi_seed/taq_Latn.txt"; ENG=ROOT+"/data/oldi_seed/eng_Latn.txt"   # not in the repository, see docs/model/tuareg_west/README.md
OUT=ROOT+"/docs/model/tuareg_west"
MU=30.; ALPHA=.05; MINFREQ=2; LONGEST=14; GLOSS_MAX=48
ROUNDS=8; MINPROB=.25; MINPAIRS=3; MINDICE=.12      # automatic meanings: word alignment with the English side
FOREIGN=2.                                          # a word this common (Zipf scale) in French or English is left out
# ----------------------------------------
# Second Tuareg model of the website: Tamasheq of Mali (OLDI Seed) and short word lists of the Ahaggar and the Aïr. Only words, counts and short meanings are written, no sentences.
import json,re,collections
from tuareg_model import orth,sk
from loans import is_loan
from wordfreq import zipf_frequency
# Tuareg words that look like French or English words
KEEP=set("i a e u was an waren salan tila tiga adar azar adal bahu illa amos ilan iman iban aman kala elan amas ille ness kanan inna ajit elam tarda ines amel hara tina alan data tende santo manna amass eman tilik tit adrar afus isem isim abarid akal awal teha edag kel agna tamat tamara amara tara asses essan".split())
SMALL=set("the of and les des une de du et la le by to on for with from or st mr dr xe er an is it he his was are be not par sur au aux qui que un dans pour en ch gh".split())
# Arabic and French borrowings that the general rule misses, and spelling debris
LOAN=re.compile(r"^(?:[tndls]?[aə]l[bcdfghḥjkmnqrstwxɣzḍṭṣ]|[tndls]?[aəe](?:ddaw|ddəw|ddwl|ddowl|zzam|zzilz|ssahat|ssaat|ssaha|ttar[ei]x|ttrex|ssexat|ssaxat|ssaxra|nniya|ttalab|ttaɣam|ddaman|ssafar|ssaxd|ssixd|ccare|ccaɣə|ssukar|ddalwa|ttakas|ssorat|rrizej|rraxb|ddabar|ddunya|dduniy|ddiat|ḍḍin|ddal[ie]l|ddəl)"
    r"|[nsdti]?(?:maḍin|madin|f[ou]l[ai]tik|sistem|silma|islam|muslim|allah|məssina|wala|nabi|issa|xalif|xukum|hukum|hakim|kilom|taliban|d[eə]mo|univers|teknolo|telef|radio|musik|film|filoz|cinema|sinema|jumɣa|ɣarab|larab|arab|saddeq|xar[bf]|gabil|jamaɣat|ɣalim|laɣda|lektor|litera|histo|metr|santim|orkestr|teatr|minist|presid|komp|kont|akad|atom|serv|afrik|amerik|e?[uo]?[ru]?ro[bf]a|faran|fransa|ingl|esfan|spania|alman|itali|yunan|latin|crist|kriken|kalvin|baskan|gotik|okay|dollar|mily|million|milliard|sport|konst|kons|elekt|energ|enerj|fisik|fizik|kimi|biol|geol|socio|antro|matem|astro|fərans|fransi"
    r"|muca[mk]|farak|batil|hadit|jogra|aqtisad|lakkol|kapital|egliz|katedral|fanetir|brit|rejion|marci|rezo|organi|karti|kod$|sit$|mesaj|gaz$|intaj|ac?car?eɣa|afaham|azaman|aduni|majal|ekonom|adn$|ogm|colo|genet|genes|bacter|virus|protein|icaɣib|alasal|aliste|muzy|rayis|ɣisa|cato$|aɣabad|a?xad|a?xda|inaxd|exda|a?dabar|liɣit|labarat|marsal|vilaj|aplik|algor|degre|romain|kittab|kitab|cine|batu$|londr|misr|biro|uran|anifham|maxl|amaxl|mamala|asafar|a?rizz?[ei]j|fiziq|talib|wote|ade?mokr|hebu))")
def pre(s):
    s=s.lower()
    for a,b in (("tch","c"),("ch","c"),("gh","ɣ"),("kh","x"),("sh","c"),("ɗ","ḍ"),("ƭ","ṭ"),("ᾰ","a"),("ś","c"),("ǝ","ə")): s=s.replace(a,b)
    return orth(s)
toks=lambda s:re.findall(r"[^\W\d_]+",s)
def align(T,E):   # IBM model 1: chance of an English word for each Tuareg word
    t=collections.defaultdict(lambda:1e-3); ET=[["<none>"]+e for e in E]
    for _ in range(ROUNDS):
        c=collections.defaultdict(float); tot=collections.defaultdict(float)
        for s,e in zip(T,ET):
            for w in e:
                z=sum(t[w,x] for x in s) or 1
                for x in s: v=t[w,x]/z; c[w,x]+=v; tot[x]+=v
        t=collections.defaultdict(float,{k:v/tot[k[1]] for k,v in c.items() if v>1e-6})
    return t
def hand_glosses():
    h={}
    for m in re.finditer(r'^T="""(.*?)"""',open(CODE+"/gloss.py",encoding="utf-8").read(),re.S|re.M): h.update(x.strip().split("=",1) for x in m[1].replace("\n"," ").split(";") if "=" in x)
    f=lambda t:[x.strip().split("=",1) for x in t.replace("\n",";").split(";") if "=" in x]; r={}
    lines=lambda n:"".join(l for l in open(HERE+"/"+n,encoding="utf-8") if not l.startswith("#"))
    h.update(f(lines("tuareg_gloss.txt"))); h.update(f(lines("tuareg_west_gloss.txt")))
    ah,air,mali=[dict((orth(a),b) for a,b in f(x.split("\n",1)[1])) for x in re.split(r"\n# ",open(HERE+"/tuareg_regions.txt",encoding="utf-8").read())[1:]]
    for w in ah|air|mali: r[w]=(ah|air|mali)[w]+("" if w in mali else " (Ahaggar, Aïr)" if w in ah and w in air else " (Ahaggar)" if w in ah else " (Aïr)")
    return h,r
def main(show=0):
    raw=[toks(l) for l in open(TAQ,encoding="utf-8")]; eng=[toks(l) for l in open(ENG,encoding="utf-8")]
    S=[[pre(w) for w in s] for s in raw]; low=[[w.lower() for w in e] for e in eng]
    uni=collections.Counter(w for s in S for w in s); copied=collections.Counter(); spelled=collections.defaultdict(collections.Counter)
    for r,s,e in zip(raw,S,low):
        e=set(e)
        for a,w in zip(r,s): copied[w]+=len(a)>2 and a.lower() in e; spelled[w][a.lower()]+=1
    hand,region=hand_glosses()
    def native(w):
        if w in region or w in KEEP: return True
        if not re.fullmatch(r"[abcdḍefgɣhḥijklmnoqrsṣtṭuwxyzẓə]+",w) or w in SMALL or copied[w]>=.5*uni[w] or is_loan("T",w) or LOAN.match(w): return False
        return len(w)<4 or max(zipf_frequency(spelled[w].most_common(1)[0][0],l) for l in("fr","en"))<FOREIGN
    allw=set(region)|{w for w in uni if uni[w]>=MINFREQ}
    W=sorted((w for w in allw if 0<len(sk(w))<=LONGEST and native(w)),key=lambda w:(-uni[w],w)); I={w:i for i,w in enumerate(W)}; V=len(W)
    stop=set("the of and a an to in on is was were are be been by for with as at from that which it its this these those or not no but has have had he she his her they their them also s t d th san non can may such more most other some many one".split())
    t=align(S,low); en=collections.Counter(w for e in low for w in set(e)); ts=collections.Counter(w for s in S for w in set(s)); both=collections.Counter((e,x) for s,l in zip(S,low) for x in set(s) for e in set(l)); auto={}; best=collections.defaultdict(list)
    for (e,x),p in t.items():
        if p>=MINPROB and x in I and len(sk(x))>1 and e not in stop and e!="<none>" and both[e,x]>=MINPAIRS and 2*both[e,x]/(en[e]+ts[x])>=MINDICE: best[x].append((p,e))
    for x,l in best.items(): auto[x]="≈ "+", ".join(e for _,e in sorted(l,reverse=True)[:2])
    gl=lambda w:hand.get(w) or region.get(w) or auto.get(w,"")
    bi=collections.Counter((a,b) for s in S for a,b in zip(["<s>"]+s,s))
    os.makedirs(OUT,exist_ok=True); open(OUT+"/words.txt","w",encoding="utf-8").write("\n".join("\t".join((w,sk(w),str(uni[w]),"3",gl(w)[:GLOSS_MAX])) for w in W))
    prev=[[] for _ in W]
    for (a,b),n in bi.items():
        if b in I and (a=="<s>" or a in I): prev[I[b]].append((V if a=="<s>" else I[a],n))
    o=bytearray()
    def vi(x):
        while x>127: o.append(x&127|128); x>>=7
        o.append(x)
    for p in prev:
        p.sort(); vi(len(p)); l=0
        for a,n in p: vi(a-l); l=a; vi(n)
    open(OUT+"/pairs.bin","wb").write(o); N=sum(uni.values()); kept=sum(uni[w] for w in W)
    json.dump(dict(V=V,restN=N-kept,restV=len(allw)-V,sentences=len(S),mu=MU,alpha=ALPHA),open(OUT+"/meta.json","w"))
    print("words",V,"region words",len(region),"sentences",len(S),"tokens",N,"kept",kept,"pairs",sum(map(len,prev)),"with meaning",sum(bool(gl(w)) for w in W),"automatic",sum(gl(w).startswith("≈") for w in W))
    if show: print([(w,uni[w],gl(w)) for w in W[:show]]); print("OUT",[(w,uni[w]) for w in sorted((w for w in allw if w not in I and copied[w]<.5*uni[w]),key=lambda w:-uni[w])[:330]])
if __name__=="__main__": main(int(sys.argv[1]) if len(sys.argv)>1 else 0)
