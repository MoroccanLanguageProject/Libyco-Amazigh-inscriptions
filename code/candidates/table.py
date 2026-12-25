# ---------------- CONFIG ----------------
import os
TOPN=50; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"candidates.json")
SKIP={"radio","-wr","omo","annabi","ennebi","at","r"}
# ----------------------------------------
import re,json
src=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"gloss.py")).read(); G={}
for m in re.finditer(r'^([A-Z])="""(.*?)"""',src,re.S|re.M): G[m[1]]=dict(x.strip().split("=",1) for x in m[2].replace("\n"," ").split(";") if "=" in x)
X={"S":"""nna=which;nu=of (mine);llan=which are, they are;lan=who have;ilin=may there be;llin=which (pl.);tawwuri-nna=that work;tewwuri-nna=that work;inn=there;idder=he lives;ittewuri=it is worked;iýṛa=he called;arra=bring, give;ttinit=say (you);addur=honour;itti-nn=he turned;rad=will;ar-d=until;allen=eyes;mmu=for which;illa-nn=he is there;dderen=they live;ttuddrn=they live;itteddu=he goes;tedra=she fell;ttuddr=live;idir=(name) Idir;ttdrun=they fall;idra=he fell;iri=he wants;urri=return;ili=be;urd=not (it is);ttdru=fall;iddar=he lives;ida=he went;aman=water;man=which;imun=he went along with;mani=where;nettnin=they, them;nettenin=they, them;ttddrn=they live;ara=give! / not;ittdru=he falls;dren=they fell;ider=fall!;tawra=(unclear);tidi=sweat;ura=nor, he wrote;ira=he wants;idrnan=doughnuts;iddern=alive;ittadern=who comes down;nettan=he, him;tadert=(unclear);t=him, it;d=and, with;tin=that of (f.);inna=he said;tenna=she said;tennit=you said;tinit=say (you);nera=we want, love;anir=(unclear);innra=he defeated;an=that;at=(unclear)""",
"T":"""tənte=female;tente=female;tunte=female;tanut=well;tanat=order, decision;n-ere=of whoever;t-iwaran=who is upon him / her;t-waran=who are upon him / her;t-waren=who are upon him / her;iwaran=who is upon;itwaran=who is upon;iweren=who is upon;əllan-t=there are;ǝllan-t=there are;ellant=there are (f.);ellanet=there are (f.);lanat=they (f.) have;dd-orawan=that they brought forth;ad-dd-orawan=that they brought forth;dd-oraw=he fathered, brought forth;dd-arəw=father, bring forth;ad-dd-arəw=will bring forth;dd-orew=he fathered;t-dd-orawan=that brought him / her forth;dar-wan=with you (pl.);ad-dar-wan=with you (pl.);dar-i=with me;ad-dar-i=with me;ad=that, will;əd=and;ed-d=that;d-ere=with whoever;d-i=and I;e-d=(particle);a-di=that;da=here;at=(unclear);ət=(unclear);er=(unclear);allon-net=his / her grain;ala-net=his / her leaf;war-e=not (will);wrn=who are not;awara=(unclear);ǝnta-i=it is he;ənta-i=it is he;əddarnen=living (pl.);eddernen=living (pl.);daran=feet;deran=(unclear);deranan=wishes;nerre=(unclear);nera=we want, love;n-ara=of the child;iwar=he is upon;iwer=he is upon;ewar=(unclear);əwaran=(unclear);waran=who are not;aner=(unclear);nar=(unclear);əlan=they have;ilan=who has;əlen=they have;ader=bottom;ider=(unclear);tadriwen=trunks;todrawen=trunks;i-ta=to the one (f.);i-ti=to the ones (f.);arwa=not yet;annet=his / her;ennet=his / her;ti-net=his / hers;eba=lack, death;aratan-net=his / her children;i-aratan-net=to his / her children;arraw=child, offspring;aruwnet=they (f.) give birth;tnt=them (f.);lnt=(unclear)"""}
for l in X: G[l].update(dict(x.strip().split("=",1) for x in X[l].replace("\n"," ").split(";")))
d=json.load(open("taz.json")); L={"S":"Southern Tamazight","T":"Tuareg","":"Any"}
LK={"w":"son of","wlt":"daughter of","g":"son of (Tuareg ag)","n":"of"}
out=[];miss=set()
for h,pre in (("text","T"),("names","N"),("mixed","M")):
    n=0
    for r in d["rows"][h]:
        if any(q["type"]=="W" and q["best"] in SKIP for q in r["u"]): continue
        n+=1
        if n>TOPN: break
        l=r["l"]; b=6 if r["set"]["V"]=="-" else 7; rd=[];ms=[];cut=[];alt=[];nm=[]; first=True
        for q in r["u"]:
            s0=q["a"]-len(q["link"]); cr=q["a"]<b<q["b"]
            if s0>=b and first: sep="/ "; first=False
            else: sep=""
            seg=q["seg"].upper(); 
            if cr: seg=seg[:b-q["a"]]+"/"+seg[b-q["a"]:]; first=False
            lk=q["link"].upper()
            if lk and q["a"]-len(lk)<b<=q["a"]-0 and s0<b: pass
            cut.append(sep+(lk+"·" if lk else "")+seg)
            if q["type"]=="N":
                rd.append((lk+" " if lk else "")+q["seg"].upper()); ms.append((LK[q["link"]]+" " if q["link"] else "")+"["+q["seg"].upper()+"]")
                ex,ne=q["near"]; 
                if ex: nm.append(q["seg"].upper()+" = "+", ".join(ex[:3]))
                elif ne: nm.append(q["seg"].upper()+" ~ "+", ".join(ne[:4]))
            else:
                g=G[l].get(q["best"]); 
                if g is None: miss.add((l,q["best"])); g="?"
                g=g.split(";")[0]; rd.append(q["best"]); ms.append(g)
                a=[w for w in dict.fromkeys(z.replace('ǝ','ə') for z in q['alt']) if w!=q['best'] and w not in SKIP][:3]
                if a: alt.append(q["best"]+": "+", ".join(a))
        st=r["set"]; ch=[]
        if st["s1"]!="l": ch.append("line 1 strokes = "+st["s1"].upper())
        if st["s2"]!="w": ch.append("line 2 strokes = "+st["s2"].upper())
        if st["sq"]!="r": ch.append("square = "+st["sq"].upper())
        if st["V"]!="-": ch.append("V = D")
        o=st["order"]
        if o[2]=="21": ch.append("line 2 first")
        if o[0]=="d": ch.append("line 1 downwards")
        if o[1]=="d": ch.append("line 2 downwards")
        out.append(dict(id=f"{pre}{n:02d}",case=h,lang=L[l],reading=" ".join(rd),meaning=" | ".join(ms),cuts=" ".join(cut).replace("  "," "),share=r["share"],change=", ".join(ch) or "none",alt="; ".join(alt),names="; ".join(nm)))
json.dump(out,open(OUT,"w"),ensure_ascii=False); print("missing",miss,len(out))
for o in out:
    if int(o["id"][1:])<=16: print(o["id"],round(100*o["share"],1),o["lang"][:4],"|",o["reading"],"|",o["meaning"],"|",o["cuts"],"|",o["change"],"|",o["names"][:60])
