# Running the programs

Settings are at the top of each file. Tested on Linux with Python 3 and gcc.

```bash
pip install -r code/requirements.txt
./data/get_data.sh
cd code && python3 lexicon.py                 # builds the word list (lexicon.json)
cd significance && gcc -O3 -march=native -shared -fPIC -o dec.so dec.c -lm
cd ../candidates && gcc -O3 -march=native -shared -fPIC -o fb.so fb.c -lm
python3 taz.py && python3 table.py && python3 export.py   # makes candidates.csv
```

| File | Purpose |
| --- | --- |
| `lexicon.py`, `match.py`, `chain.py` | Southern and Central Tamazight word list and language model |
| `tuareg.py` | Tuareg word list and language model |
| `loans.py`, `clean.py` | Removal of Arabic and French loanwords |
| `gloss.py` | Short English meanings |
| `angles.py` | Direction of the strokes, measured on a scan (not included) |
| `fig_signs.py` | Figure 3 |

**`significance/`: the test against chance**

| File | Purpose |
| --- | --- |
| `dec.c`, `model.py` | Exact decoder |
| `recovery.py`, `uni.py`, `figval.py` | Known sentences (section 3.2 and 3.3, Figure 1) |
| `joint.py`, `maxz.py`, `two.py` | Joint test over 864 settings (section 4.5). Use the detection rates of `maxz.py`: `joint.py` uses too few shuffles for them |
| `controls.py`, `extra.py` | Other languages and ancient names (sections 3.4 and 4.6) |

**`candidates/`: the ranked lists**

| File | Purpose |
| --- | --- |
| `names.py` | Name list and model of names |
| `fb.c`, `gen.py` | The three models |
| `doubts.py` | Weights of the doubtful signs and reading orders: change them here |
| `taz.py`, `table.py`, `export.py` | The 150 Tazzarine candidates |
| `evalk.py`, `evalrows.py`, `figrec.py` | How often the right words are in the list (section 3.5, Figure 2) |

**`website/`: the model used by the website**

`build_lexicon.py`, `gloss_rank.py`, then `export_model.py` write the files of `docs/model/` from the three openly licensed sources. `central.py` reads the Central Tamazight dictionary, and `central_loans.txt` lists the borrowings removed from it by hand. `gloss_hand.txt` holds the meanings written by hand. `tuareg_model.py` writes the Tuareg model of Niger. `tuareg_west_model.py` writes that of Mali, with the short lists of `tuareg_regions.txt` and the meanings of `tuareg_west_gloss.txt`; it also needs the Python package `wordfreq`. The search itself is in `docs/engine.js`, and the sign detection in `docs/detect.js`. To try the website on your computer, run `python3 -m http.server` in `docs/`.
