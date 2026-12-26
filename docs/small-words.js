// Small words that a visitor can leave out of a search. Lists made by hand; add or remove words here, separated by spaces.
// A word in two lists, such as "dar-s" (at his place), is left out as soon as one of its kinds is left out.
"use strict";
const SMALL_WORDS = [
  { id: "pronouns", name: "Pronouns", hint: "he, him, its, her, they, this, who",
    tamazight: `nekkin nekkinin nekk nek neck keyyin keyyi kiyyin kiyyi cekk cegg kemmin kemmi netta nettan nettat nettanin nettenin nettnin nettenti nettentin nitni nitnti nitenti nekkʷni nekkʷnin nekkʷninti nukni nukkni kʷnni kʷnnin kʷnninti knni knniwi knimti
      yyi i k km kʷn t tt ten tent tentt aɣ ak am as awen awent awun awunt asen asent asentt iyi
      inu nu winu winnu tinu tinnu nnek nnem nnes nneɣ nnun nnuntt nnunt nnesen nnesent nnesentt winnek winnem winnes winneɣ winnun winnutt winnesen winnesentt tinnek tinnem tinnes tinneɣ tinnun tinnesen tinnesentt tinknt tinnk tinnm tinnnun winknt nwis
      wa ta wi ti win tin wad tad wid tid ww-ad tt-ad wwi-d ay-ad may-ad ɣay-ad ay-nna aynnaɣ aynna ayin ayenna aydɣ aytx watx wann tann winna tinna an
      lli nna llin naɣ ay-lli may-lli wanna tanna mad ma man mi mu mmu mami nami dmi matta iwatu kra amya walu kensis awdyan s-tt`,
    tuareg: `nak nək nakku nəkku nəkkunan kay kayy kəyy kam kəmm ənta inta əntat əntaneḍ əntənəḍ ənta-təneḍ nəkkəni nəkkənid nakkanid nakanid kawanid kawaneḍ
      i t tan-ət tən tn tanat tənat k has ham asan san sanat hasan hasnat
      in nak-in nam net ənes nes nana nanaɣ nakmat nasan nasnat imanes iman-net
      wa ta wi ti wan tan win tin wen ten wən wəndaɣ wendaɣ wədi awa awen awaɣ awendaɣ awedaɣ a-wa adi
      dər ma mi er ere eree əre`,
    // prepositions joined to a pronoun: in him, with me, on them
    joined: /^(?:g|gi|gg|ɣ|di|d|s|z|sr|sər|dar|dər|daɣ|ɣur|ɣor|fell|fəll|fel|fall|ɣif|xf|nnig|nnigh|ddaw|daw|ger-at|gar|jer|jir|dat|dəffər|dart|darat|zund|tama|akid)-(?:i|k|m|s|t|is|ik|im|as|ak|am|es|əs|ek|em|ət|net|aɣ|neɣ|nəɣ|naɣ|un|unt|wen|wən|awen|awent|sen|sent|sentt|asen|asent|asentt|isen|isent|isentt|san|sən|snat|sənat|asan|asnat)$/ },
  { id: "prepositions", name: "Prepositions", hint: "to, from, in, with, of, on",
    tamazight: `n s ɣ d f i x j di dg deg dar ar ar-d arij al ɣur ɣif xf zzeɣ zzɣ zeɣ zeg seg sg ger gar-a nger ingr ddaw daw afella nnig nnigh dat dart deffir tuẓẓart zund iwala ɣilliɣ ar-lliɣ ay-lliɣ war bla lahla s-dar ɣ-dar ɛla bzzaḥt nattakʷ akd ak-d agʷd`,
    tuareg: `n ən an s əs d əd i ye daɣ dəɣ ɣur ɣor ɣer fel fal fəl fall fəll foll ger gar gor jer jar jir dər dat data darat dəffər daraɣ daw dagma edes ibret afalla afella ar har hawendaɣ siha sər war-s dennəg dənnəg əlɣan azador ajjama` },
  { id: "place", name: "Adverbs of place", hint: "here, there, where, outside",
    tamazight: `ɣ-id ɣid ɣ-inn ɣinn ɣ-inna nn inn din dinna dinaɣ dinnaɣ da dadd daddɣ dadɣ azyin iwrd iwrin yurin ɣakud mani manza umi utmi mani-s mani-ɣ s-mani beṛṛa agnsu agʷns afella izddar ddaw udɣar yaggug aggug`,
    tuareg: `diha dihen dihin dindeɣ dihadaɣ dihad deha den di da daha əndi mənis manis mənəkk mende sihen sihad siha ajjama afalla afella azador izadoran edes igig agəz dagma dennəg dənnəg` }
];
// for each word: 1 = pronoun, 2 = preposition, 4 = adverb of place
function smallWordKinds(words, tuareg) {
  const lists = SMALL_WORDS.map(k => new Set(k[tuareg ? "tuareg" : "tamazight"].split(/\s+/))), joined = SMALL_WORDS[0].joined;
  return Uint8Array.from(words, w => { let v = 0; lists.forEach((s, i) => { if (s.has(w)) v |= 1 << i; }); return joined.test(w) ? v | 3 : v; });
}
if (typeof module !== "undefined") module.exports = { SMALL_WORDS, smallWordKinds };
