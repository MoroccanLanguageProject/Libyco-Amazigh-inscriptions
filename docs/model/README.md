# The language model of the website

These files hold words, how often they occur, which words follow each other, and short English meanings. **They hold no sentences.** Arabic and French loanwords were removed by hand and by spelling patterns, so a few may remain.

| File | Content |
| --- | --- |
| `words.txt` | Word, consonants, number of occurrences, short meaning |
| `pairs.bin` | Counts of word pairs |
| `names.json` | Amazigh names by consonants |
| `meta.json` | Totals and settings |

**Sources**

- [English–Amazigh (Tachelhit) dictionary](https://github.com/madinal/english-amazigh-dictionary), MIT licence, copyright (c) 2025. The application is based on the *English Amazigh Dictionary (Tachelhit)* by Lahsen Oulhadj. Licence text: [`LICENSE-dictionary.txt`](LICENSE-dictionary.txt).
- [Moroccan Tamazight verb conjugation dataset](https://github.com/agnagay/Amazigh-conjugation-dataset), CC BY 4.0. Changes made: verb forms reduced to consonants and merged with the dictionary.
- Names: after the list of A. Negadi, and consonant forms cited from Libyan inscriptions (see the paper).

Meanings of the most frequent words were written for this project. The others were taken automatically from the dictionary, so some are wrong or partial.

This model differs from the one in the paper: it has no Tuareg and no Central Tamazight dictionaries, because their terms do not clearly allow republication.
