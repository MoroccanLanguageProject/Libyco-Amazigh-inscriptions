# Libyco-Amazigh inscriptions: candidate readings for linguists

Short Libyco-Amazigh (Libyco-Berber) inscriptions are written without vowels and usually without word breaks. This project gives linguists a **ranked list of candidate readings** to work with, and measures how often such a list contains the right words. The worked example is the Tazzarine inscription in southern Morocco, published by W. Pichler and A. Rodrigue in 2003.

> **The Tazzarine inscription is not deciphered.** No candidate passes the joint test against chance (p = 0.65). The meanings have not been checked by a Tuareg or Southern Tamazight specialist.

## The website

**[Open the tool](https://moroccanlanguageproject.github.io/Libyco-Amazigh-inscriptions/)**: load a drawing or enter an inscription sign by sign, check every sign, choose the options and get a table of candidate readings to export as CSV or PDF. The PDF includes the image. Everything runs in your browser. It covers Southern Tamazight, Central Tamazight and names. Tuareg needs the permission of its sources' authors.

The tool finds the signs in **clean drawings and tracings**. It uses geometry, not a trained model, and knows 22 of the 83 signs on the keyboard. It cannot read most photos of rock: the image then stays beside the text while you enter the signs. You must check every sign before a search.

The keyboard has three tables, in [`docs/signs.js`](docs/signs.js): ancient Libyco-Amazigh signs, Tuareg letters with their regional forms and joined letters, and signs whose value you assign yourself. The same shape can have a different value in each table: the circle with a dot is B in the ancient tables and S in Tuareg.

## Contents

| Folder | What it holds |
| --- | --- |
| [`docs/`](docs/) | The website |
| [`paper/`](paper/) | The paper, as [PDF](paper/paper.pdf) and [text](paper/paper.md), with its figures |
| [`candidates/`](candidates/) | 150 candidate readings of the Tazzarine text, as an Excel file with columns for a specialist's verdict, and as CSV |
| [`code/`](code/) | The programs (Python and C) |
| [`data/`](data/) | A script that downloads the word lists and texts, which are not stored here |
| [`results/`](results/) | Raw results of the tests reported in the paper |

## The method in short

1. Each sign gets one or more possible consonants, with a weight.
2. The text is analysed three ways: **normal text**, **names only**, or **words and names together**.
3. Readings are ranked with a language model for Southern Tamazight and Tuareg, and a model of Amazigh names.
4. A separate test compares the best reading with randomised texts, corrected for every setting tried.

## Does the list contain the right words?

Share of the right words and names found, on test texts of about 12 consonants whose signs are as doubtful as at Tazzarine:

| Case | Best reading only | First 50 candidates |
| --- | --- | --- |
| Normal text | 34% | 77% |
| Names only | 19% | 80% |
| Words and names | 28% | 70% |

![Share of right words found by number of candidates read](paper/figures/fig2_candidate_recall.png)

These tests use modern Southern Tamazight and Tuareg. Lower figures are likely for an ancient text or another form of Amazigh.

## How to help

- **Linguists:** fill in the verdict and note columns of the [candidate table](candidates/), or open an issue that names the candidate (for example, T01).
- **Photographs or parallel inscriptions** would help most. The signs to settle are the two pairs of parallel strokes, the square and the V.
- Please do not post the exact position of the site. Engravings at a neighbouring site have been deliberately destroyed.

## Author

Ziri Ouberrouk, Computer vision engineer. The programs, statistics and drafting were done with Claude, an AI assistant.
