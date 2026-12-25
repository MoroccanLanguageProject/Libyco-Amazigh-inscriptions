#!/usr/bin/env bash
# Downloads the word lists and texts used by the scripts, at the versions used for the paper.
# They are not stored in this repository: each keeps its own licence. See data/README.md.
set -e
cd "$(dirname "$0")"
get() { # folder, repository, commit
  [ -d "$1" ] && return
  git clone -q "https://github.com/$2" "$1"
  git -C "$1" checkout -q "$3"
}
get madinal_english-amazigh-dictionary madinal/english-amazigh-dictionary bd5da836eedee78f8be23664036aca42bd7223a4
get Abdeljalil-Ounaceur_Tamazight-NLP-dataset Abdeljalil-Ounaceur/Tamazight-NLP-dataset 7e131d8a583cd81927e8d5b3340eab11d6c80d3a
get Lakhouane-Mehdi_awal-dictionary-source Lakhouane-Mehdi/awal-dictionary-source 11f857c14538d663d2a8360c51b7bf5cbc956b72
get agnagay_Amazigh-conjugation-dataset agnagay/Amazigh-conjugation-dataset 2b7c7913871d3725f973c669005dd0c55f815701
get tq_Tamajaq-Ontolex-Project_JehadOumer JehadOumer/Tamajaq-Ontolex-Project 328f4d093735917d3aa792968d4b484da88ca3aa
get tq_Tamasheq-English-French_mmorrisj mmorrisj/Tamasheq-English-French a74ea1546bdd741c458de68ab76eba233dc595f6
# OLDI Seed: the files are in the history of the archived repository
get oldi_seed_repository openlanguagedata/seed 45849676b869d0d724e43d33aa01ec8899ff62f7
mkdir -p oldi_seed; for f in taq_Latn eng_Latn; do cp "oldi_seed_repository/seed/$f" "oldi_seed/$f.txt"; done
B=tq_Tamasheq-English-French_mmorrisj/bible-data
[ -d bt_x ] || unzip -q $B/bible-tamasheq.zip -d bt_x
[ -d bh_x ] || unzip -q $B/bible-tamahaq.zip -d bh_x
[ -d udhr2 ] || { curl -sSfL -o udhr2.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr2.zip; unzip -q udhr2.zip; rm udhr2.zip; }
echo "Data ready."
