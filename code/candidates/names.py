# ---------------- CONFIG ----------------
# ANCIENT: consonant forms cited from Libyan inscriptions (Chaker/CRB, Insaniyat 97, Jongeling's list on punic.co.uk, Pichler). V, U -> w; I -> y; S-hacek -> c
ANCIENT="""MSNSN MKWSN KWSN GYY ZLLSN GLLSN GLD WFCN SMTYLN MGDL KNDYL KNDYHL KRN KNYCN SRNH SRN KDR YFYN YFSK YFCK YFC YSK YCK YSKH YSKW YSKTN YRK YRKW YRN YRDTN YRKNH
YMR YMRTN YDR YLN YLM YMDY TLWKN MCGT NBDDSN NBDSN ZGWZKNY ZKTT WYMR RYTWL NMGNWY SMTYLN ZFR CLWKN CLKN NKSN SLDYW SLDYH SLDWH SLSW TRFNT TLBN NTWS NFZKR TFZR SLH MSWN TKNT MKRN MSTNSN"""
# MODERN: historical and modern Amazigh names (after the list of A. Negadi); obvious Arabic ones left out
MODERN="""dbira delula dihiya duna durya dalina damya dasenti dasil dasin dabar daris dasamu demer deren deri elyes eynan eysan ghella guraya gweja garama gana garas garayin garmul gawda gawa gaya gectul gezul ghilas gubul gula gulalsa gulusa gurayin gurzil
ijuya iku indi itu iza iba ibiza ibzata idas ider idibal idir idmi idras idren iesdan ifni ifren ifru ifser ifui iften igan igas igig igli igmasen igmaz igmi iguc iken ikis iksin ilalsan iles iletan ilila imilten imlul imel imruc imsen ingas iufas inifel inarus iraten irjen irnuhan isiguar isliten itimbal itri itueft iunam iyulul izar izdeg izelta izem izim izri izul
kahina kanima kela kelu kenwa kidal kula kafusa kartet kawsen keba kemlan kenan keraja ketuf kilen krumir kumaz kusil kutam lemta laysa lula lwa lakumaz lemaz lemt lemzar lilu lilua lunes luwa magara masa masela masika megdada megduda mekyasa melila menza meqiyusa mernisa metusa msisna muni maday madghan madghis madikum magher maghus magsen maius majen majer makrin maksen makud makurgun makus malu mangelat maqurtam mardenic masgawa marasen maray maris masala masiden masin masmud masmul massar massel massen massensen masezel masiwa masugrada mastanabal mastias mastilus mastina masuna matu matun matif matilam mawes maydul mazdal mazifa mazit mazitula matzul mazuka meder medri megar megen mejkan mekra meksa meld melag melal menac mendil menad menan menzu merad meri merin merwea meslagh meslata mesli mesrata mesray mestawa metus mezata mezwar midrar migin miknasa mikiyusa mindas mira misibsen misagen misunia mizri mizuar mliles muda mula mutunbal mutun
nabel naktut narawas nefus nefzau negad nibilis nitat nubal nufuzi nuwi nefta newa ngusa nsika nuna nuwa sedra sekua siga siliya sinta sirwa siswa siwa skura sufunis sula saden sala salmas samak sedmimam sedrat sefmazin segan seghada sekla seks siden sidin sifal sinifer sint sugan sugut sumata tadla tadmunt tafat tafgut tafenda tagura tahuski takama takut tamazuzt tamemt tamenbzut tamlat tamrut tamunt tanest tanila taminda tanina tanes tanubda taut taqnart tara tasa taski tasekurt tatrart tawnat tayurt tazdayt tela tigmi tikinas tilelli tima timi tinhinan tinisfan tinuzal tinzert titburt titem tizemt tiziri tucka tuda tufrint tukfa tusa tusilt tusinia tuta tafnaxt taganin tagrert tarsina temim terin tesnu tesul tililwa tidghas tifawut tiqfarin tilutan timsi tinerutan tumert
uaghmert uassin ucmet ufrin ukmet uksem uksintas ulhas ulili ultac ulukes ulzasen umghar urcik urdghis uret urflas urstif urtayas urtedin urtfyas urtifa urtilan urtrid uryaghel urzig uzalsen uzmir wagas waghlis wakurtum warzis warsisima warsutima wermina wihinam yabdas yadisgan yadras yaghut yaghmurassen yam yanat yani yaru yedder yellel yemlul yemsal yerma yeru yuba yudas yufan yughurthen yukus yulmes yunan yunas yur yurgrasel yursen yutaf zajiq zalan zali zareg zatima zayan zayen zayr zeffun zegdan zeggan zehila zelalsan zelil zelmat zenag zenat zentuk zerad zerdal zerdan zernal zerwal zidan zigen ziri znag zuara zugagh zumar amastan akli aberkan amazuz dassine moussa kella kaocen agali firhun"""
SMOOTH=.3; GAZ=.5; MINLEN=2      # GAZ: share of probability kept for listed names, the rest goes to unlisted names
# ----------------------------------------
import os,sys,math,numpy as np,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"significance"))
import model as mo
from model import enc,AL,c,t,SK,is_loan,RX,ALPHA,MU,re,C,P
ML=28
def nsk(w): return t.sk(w.replace("gh","ɣ").replace("tch","c"))
def anc(w):
    w=w.lower(); return "".join(x for i,x in enumerate(w) if i==0 or x!=w[i-1])
GZ=collections.defaultdict(set)
for w in ANCIENT.split(): GZ[anc(w)].add(w+" (inscription)")
for w in MODERN.split(): GZ[nsk(w)].add(w.capitalize())
GZ={k:v for k,v in GZ.items() if len(k)>=MINLEN}
A26=[ch for ch in "tndrlwmbyskgfzcjqxhṭḍṣẓɣ"]
class Names:
    def __init__(s,gz):
        s.g=set(gz); ix={a:i for i,a in enumerate(A26)}; n=len(A26); s.ix=ix; T=np.full((n+1,n+1),SMOOTH); T[n,n]=0
        for w in s.g:
            y=[n]+[ix[a] for a in w if a in ix]+[n]
            for a,b in zip(y,y[1:]): T[a,b]+=1
        T/=T.sum(1,keepdims=True); s.T=T; s.n=n
        s.norm=1.
        # length: share of real names with that many consonants, in place of the lengths a letter-pair chain would give
        v=T[n,:n].copy(); g={}
        for k in range(1,29): g[k]=(v*T[:n,n]).sum(); v=v@T[:n,:n]
        h=collections.Counter(len(w) for w in s.g); tot=len(s.g); e={k:(h[k]+.3*.5**max(k-6,0)) for k in range(MINLEN,29)}; z=sum(e.values()); s.len={k:e[k]/z/g[k] for k in e}
    def p(s,w):
        if len(w)<MINLEN: return 0.
        y=[s.n]+[s.ix.get(a,-1) for a in w]+[s.n]
        if -1 in y: return 1e-12
        v=1.
        for a,b in zip(y,y[1:]): v*=s.T[a,b]
        return (1-GAZ)*v*s.len[len(w)]+(GAZ/len(s.g) if w in s.g else 0)
