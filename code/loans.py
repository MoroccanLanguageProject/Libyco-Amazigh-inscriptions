# Arabic (and French) loans removed from both vocabularies. Checked by hand on every word that reached a top reading.
import re
S_LOANS=set("ddunit ddin ddinn udden uddn iddn ddn ddnn iddin addin idden nnuba nnur annur lbab ttub tub itub nttub tubn dalil llil lmal ddula ddwa bnu bna bni bnan ibna ibnu tabna tmr ttmr lmut ttmn nnwi nwi inwa nwa nwala drbl dariba rbḥ rbu? ndm wld lwld amr lamr euro internet nmr nnmr mdn mdint tamdint lmdint lmun mumn amn amnn iman limam umma lumma amma mra lmra ntr rrai rray nnaṛ nnar nar nadr mrr murr murd rrml mrt rmm rmmn bdl bdr bddl trbn ddr? adad nmil nml llwn lwn ttr tur? dlil lbn bld lbld bab wrd lwrd".replace("?","").split())
S_KEEP={"ddr","rbu","tur"}          # native, kept
S_LOANS|=set("rebbi ṛebbi amubil umubil tamubil ttamubil imubilen lmutt walu wallu ṛṛebbi".split())
S_LOANS-=S_KEEP
T_PAT=re.compile(r"^(?:[tndils]-)?(?:annab|ənnab|ennab|enneb|nneb|annur|ənnur|ennur|addun|əddun|eddun|addin|əddin|eddin|əddən|edden|adden|addan|almum|almut|alam|əlam|ənnar|ǝnnar|ennar|ətna|omo|dunya|rabb|amr|lamr|tuba|ətub|utub|bab|dawla|dalil|wali|mulan|mulay|alwal|əlwal|lwal|walad|nabi|lumma|lamma|ibn|bni|bəni|bnu|adam|abram|dawud|marta|addalil|əddəlil|binta)")
T_LOANS=set("adduutten addutten ula wala nur amen amin imam mm malam almami wadden".split())-{"wadden"}
def is_loan(lang,w):
    w=w.lower()
    if lang=="T" and re.match(r"^(?:[nds]-|n-|i-)?iman",w): return False   # "self, soul": native
    if lang=="S": return w in S_LOANS or bool(re.match(r"^(l|ll)[^aeiu]",w) and not w.startswith(("lli","lla","llan","lm","lantt","llantt"))) 
    return w in T_LOANS or bool(T_PAT.match(w)) or bool(re.match(r"^(?:[tndi]-)?(?:al|əl|el)[bdfgkmnqrstwzɣḥxj]",w))
