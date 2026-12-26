# Libyco-Amazigh inscriptions: candidate readings for linguists

Short Libyco-Amazigh (Libyco-Berber) inscriptions are written without vowels and usually without word breaks. This project gives linguists a **ranked list of candidate readings** to work with, and measures how often such a list contains the right words. The worked example is the Tazzarine inscription in southern Morocco, published by W. Pichler and A. Rodrigue in 2003.

> **The Tazzarine inscription is not deciphered.** No candidate passes the joint test against chance (p = 0.65). The meanings have not been checked by a Tuareg or Southern Tamazight specialist.

## The website: how to use it

### [Open the tool](https://moroccanlanguageproject.github.io/Libyco-Amazigh-inscriptions/)

You give it the signs of an inscription, and it returns a table of candidate readings to check. It is free, needs no account and runs in your browser: your image and your text are not sent anywhere. To try it, download the [example drawing](docs/example-drawing.png), or select **Load the Tazzarine example** on the page, which opens the drawing with its signs already numbered.

**1. Load a drawing.** The site finds the signs, numbers them on the image and writes them line by line. Vertical lines are read from bottom to top, horizontal lines from right to left. For a Tuareg text, open the **Tuareg** sign table first. On a busy page, use **Find in an area only** and drag a rectangle around the signs.

**2. Check every sign.** Select a box on the image to open its sign. A doubtful sign can keep several values, each with a weight. A sign marked **?** needs a value before you can search.

![An image with numbered signs beside the text, and a sign open with three possible values](docs/guide/1-check-the-signs.png)

**3. Add or change signs.** The keyboard has 83 signs in three tables: ancient Libyco-Amazigh, Tuareg, and signs whose value you assign yourself. The same shape can have a different value in each: the circle with a dot is B in the ancient table and S in Tuareg. **Use these values for this shape everywhere** applies your choice to all copies of a sign.

![The table of Tuareg letters](docs/guide/2-sign-tables.png)

**4. Choose the options and search.** Say whether the text may be normal text, names, or both. Choose Southern Tamazight, Central Tamazight, both, or Tuareg, which joins words from several regions. You can leave out pronouns, prepositions or adverbs of place by unticking them under **Small words that may appear**. If you are not sure of the direction, let the program try the others. Then tick **I have checked every sign and every line** and select **Find candidate readings**.

![The search options](docs/guide/3-options.png)

**5. Read the tables.** Each kind of text has its own table, with a column for your verdict and one for your notes.

| Column | What it tells you |
| --- | --- |
| Reading | The words, with vowels added. Capital letters are possible names |
| Word by word | A rough meaning. Many come automatically from a dictionary, so some are wrong |
| Division of the signs | How the consonants were cut into words. `/` is a line end |
| Weight in its list | Compares the rows of one table. **It is not the chance of being right** |
| Changes to the text entered | What differs from your preferred values or reading order |
| Word list | Words found in only one of the two dictionaries |

**6. Compare with chance.** **Run the comparison** tests your text against 199 random orders of the same signs. The program finds something for almost any text, so look at this before you trust a reading.

![The table of candidate readings and the comparison with chance](docs/guide/4-candidate-readings.png)

**7. Export.** CSV opens in any spreadsheet. The PDF holds your image, the numbered signs and all the tables. **Save this text** keeps your signs in a file that you can open again later, without the image.

![First page of the PDF report](docs/guide/5-pdf-report.png)

### What it cannot do

- **It does not translate.** Every reading needs a specialist.
- **It cannot read most photos of rock.** It finds signs in clean drawings and tracings, and knows 22 of the 83 signs. With a photo, enter the signs yourself while the image stays beside the text.
- **Its Tuareg is small.** The two sources count equally. It has about 10,000 word forms from Niger and 5,000 from Mali, against about 97,000 for Southern and Central Tamazight. The Ahaggar and the Aïr have only a few dozen words each. Meanings from Niger are mostly in French. Most words from Mali have no meaning, and those marked ≈ are automatic guesses.
- **The language you choose changes the comparison with chance.** With the Tazzarine example and all reading orders, p = 0.070 for Tuareg. With the words of Niger alone it was 0.035, which would look like a match, and with those of Mali alone 0.64. This is why Tuareg is now a single choice. Choose the language before you see results.
- **So do the small words you leave out.** With the Tazzarine example in Southern and Central Tamazight, p goes from 0.070 to 0.040 without prepositions and to 0.165 without pronouns. Untick a kind for a linguistic reason, before you see results. The lists were made by hand and have not been checked by a specialist. You can correct them in [`small-words.js`](docs/small-words.js).
- **A search takes at most 40 signs.** Search a longer text line by line.

## Contents

| Folder | What it holds |
| --- | --- |
| [`docs/`](docs/) | The website, with the sign tables in [`signs.js`](docs/signs.js) |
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
