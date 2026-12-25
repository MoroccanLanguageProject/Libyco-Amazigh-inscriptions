# The language model of the website

These files hold words, how often they occur, which words follow each other, and short English meanings. **They hold no sentences.** Arabic and French loanwords were removed by hand and by spelling patterns, so a few may remain.

| File | Content |
| --- | --- |
| `words.txt` | Word, consonants, number of occurrences, language (1 Southern Tamazight, 2 Central Tamazight, 3 both), short meaning |
| `pairs.bin` | Counts of word pairs |
| `names.json` | Amazigh names by consonants |
| `meta.json` | Totals and settings |

**Sources**

- Southern Tamazight: [English–Amazigh dictionary](https://github.com/madinal/english-amazigh-dictionary), MIT licence, copyright (c) 2025, based on the dictionary by Lahsen Oulhadj. Licence text: [`LICENSE-dictionary.txt`](LICENSE-dictionary.txt).
- Central Tamazight: *Tamazight–English Dictionary* (Peace Corps Morocco, 2007) by Stacy Alboher, with Mohamed Arguine and Lahcen Azaguagh, after Laurel Groh and Eric Poolman (1997). Table by Abdeljalil Ounaceur, published under [CC BY 4.0](https://huggingface.co/datasets/Abdeljalil-Ounaceur/English-Tamazight-Dictionnary-2007); its GitHub page describes the purpose as research, education and other non-commercial use. Changes made: spelling converted, borrowings and phrases removed, meanings shortened.
- [Moroccan Tamazight verb conjugation dataset](https://github.com/agnagay/Amazigh-conjugation-dataset), CC BY 4.0. Changes made: verb forms reduced to consonants and merged with the dictionary.
- Names: after the list of A. Negadi, and consonant forms cited from Libyan inscriptions (see the paper).

Meanings of the most frequent words were written for this project. The others were taken automatically from the dictionary, so some are wrong or partial.

**What to know about the languages**

- About 2,500 words come from the Central Tamazight dictionary, and 1,359 of them are not in the Southern list. The verb table is of standard Moroccan Tamazight, so its forms count for both.
- "In one list only" means that the word was not found in the other dictionary. It may still exist in that form of Amazigh.
- Only the Southern dictionary has example sentences. Word frequencies and word pairs therefore come from Southern Tamazight, also when Central Tamazight is chosen.

This model differs from the one in the paper: its Tuareg is in two separate, smaller models, [`tuareg/`](tuareg/) for Niger and [`tuareg_west/`](tuareg_west/) for Mali, each with its own licence, and it leaves out one of the paper's two Central Tamazight dictionaries.
