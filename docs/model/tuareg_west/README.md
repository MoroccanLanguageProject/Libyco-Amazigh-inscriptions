# The second Tuareg model of the website: Mali, with a few words of the Ahaggar and the Aïr

**Licence of this folder: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).** You may share and change these files if you name the sources and use the same licence. It covers this folder only, not the rest of the repository.

| Source | Region | Used for | Licence |
| --- | --- | --- | --- |
| [OLDI Seed](https://huggingface.co/datasets/openlanguagedata/oldi_seed), first published as NLLB Seed (NLLB Team, 2022; [Maillard and others, 2023](https://aclanthology.org/2023.acl-long.154)) | Mali, Tamasheq | 6,193 sentences: words, counts, word pairs | CC BY-SA 4.0 |
| [ASJP Database](https://asjp.clld.org), version 21 (Wichmann and others, 2025) | Ahaggar (Tamahaq), Aïr (Tayart), Mali | Short word lists | CC BY 4.0 |
| [Numeral Systems of the World's Languages](https://github.com/numeralbank/numerals) (Chan, 2019) | The same | Numbers | CC BY 4.0 |
| [Wiktionary](https://en.wiktionary.org/wiki/Category:Tuareg_lemmas), Tuareg entries | Mixed | Spelling of some words in the short lists | CC BY-SA 4.0 |

**Changes made:** spelling simplified; names, French and English words and most Arabic borrowings removed; words seen only once left out; words and word pairs counted; meanings added. No sentence is included.

**Limits**

- It holds 5,350 word forms. Only 96 come from the short lists of the regions, so **the Ahaggar and the Aïr are hardly covered**.
- The sentences are modern encyclopedia articles translated from English. Their words suit an old inscription less well than those of a dictionary. The spelling is not regular, and some borrowings remain.
- Only about 1,040 forms have a meaning. About 760 of these start with `≈`: they were found automatically by comparing the sentences with their English translation, and **many are wrong**. The others were written by hand and have not been checked by a specialist.

**Tuareg, all regions.** For this choice the page adds the words of this folder and of [`../tuareg/`](../tuareg/) together in the visitor's browser. The files stay apart because their licences differ. A table made with it contains words under both licences, so it may not be used commercially.

`code/website/tuareg_west_model.py` writes the files.
