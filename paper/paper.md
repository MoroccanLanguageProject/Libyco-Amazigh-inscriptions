# Ranked candidate readings for short Libyco-Amazigh inscriptions: a method for linguists, with the Tazzarine inscription as a worked example

Dec 25, 2026 · **Ziri Ouberrouk**, Computer vision engineer

## Abstract

Short Libyco-Amazigh (Libyco-Berber) texts are written without vowels and usually without word breaks, so a single “best” reading is rarely reliable. This paper proposes a method with a more modest aim: **to give linguists a short, ranked list of candidate readings**, and to state how often such a list contains the right words. The text is analysed under three hypotheses: normal text, names only, or words and names together. Each has its own model.

On test texts of about 12 consonants whose reading is known, the first 50 candidates contain 84–100% of the right words and names. When the signs and the reading order are as doubtful as at Tazzarine, they contain 70–80%, against 19–34% for the single best reading. A separate test compares readings with chance. It accepts texts in nine unrelated languages only 7% of the time, but it also misses most texts in a related Amazigh language, Kabyle.

For the Tazzarine inscription (southern Morocco, 12 consonants), the method gives 150 candidates, 50 for each hypothesis. They include Tuareg *tənte dər olanat wr nere*, “the female that they (f.) resemble, we do not want / love”, and the names-only reading “TNTDR, son of NT, son of RNR”. No candidate passes the joint test against chance (p = 0.65). **The inscription remains undeciphered, and the list is a starting point for specialists.**

## 1. The problem

A reading that makes sense is weak evidence. Libyco-Amazigh script records consonants only, Amazigh languages have many short words, and several signs have disputed values. In a test for this study, 58% of random three-consonant strings matched a real form in a Moroccan Amazigh word list.

A useful method must therefore answer three questions:

1. Which readings do the signs and the languages allow?
2. Would a meaningless string of the same letters have given an equally good reading?
3. How many candidates must a linguist read to have a good chance of meeting the right words?

Existing comparisons of Libyco-Amazigh words with modern Amazigh are made by hand, one word at a time [1, 2]. Automatic decipherment of texts without word breaks has been tested on Gothic, Ugaritic and Iberian [3]. We found no published study that applies automatic segmentation, a language model and a randomisation test to a Libyco-Amazigh inscription, although our search was not exhaustive.

**Names used in this paper.** *Amazigh* is used where much of the literature writes *Berber*, and *Libyco-Amazigh* for the script and texts usually called *Libyco-Berber*. *Southern Tamazight* is also known as Tashelhit or Tachelhit, and *Central Tamazight* as Central Atlas Tamazight. *Tuareg* is the Amazigh of the Sahara. Titles of publications and databases keep their original wording.

## 2. Methodology

### 2.1 Sign extraction

Written signs are separated from drawn figures on a photograph or tracing. For each sign, the record gives its shape, its line, its position and, for parallel strokes, their angle to the direction of writing. Doubtful signs are kept and marked as doubtful.

### 2.2 Sign values and configurations

Each sign *g* receives a set of possible consonants *V(g)*, taken from published alphabets, with the best supported value marked. A **configuration** fixes every choice that must be made before reading:

```math
\theta = (\lambda,\; v,\; o,\; d) \in \Theta
```

Here λ is the language, *v* gives one value to each sign, *o* is the reading order, and *d* states whether doubtful signs are kept. For two lines there are eight orders: each line upwards or downwards, and either line first. Each configuration turns the inscription into one string of *n* consonants, *x*.

**Θ must be written down before any reading is attempted**, because its size enters the significance test.

### 2.3 Lexicon and consonant skeletons

For each language, a word list *W* is built from dictionaries and running text. Every word is reduced to its skeleton κ(*w*) in the way the script would write it:

- vowels are deleted;
- a double consonant is written once;
- *w* and *y* are kept as consonants.

Loanwords later than the presumed date of the text are removed. For Libyco-Amazigh this means Arabic and French loans.

### 2.4 Segmentation

A reading is a sequence of words whose skeletons, placed end to end, give exactly the string *x*:

```math
R_\theta(x) = \{\, (w_1,\dots,w_k) \in W^k \;:\; \kappa(w_1)\,\kappa(w_2)\cdots\kappa(w_k) = x \,\}
```

No sign may be skipped or added. A string of *n* consonants can be cut in 2ⁿ⁻¹ ways, which is 2,048 for 12 consonants, and each piece can match several words.

### 2.5 Language model

Readings are ranked by how natural they are in the language. The score is the log-probability of the word sequence under a bigram model, where *w₀* marks the start of the sentence:

```math
T_\theta(x) = \max_{(w_1,\dots,w_k) \in R_\theta(x)} \; \sum_{i=1}^{k} \log P(w_i \mid w_{i-1})
```

Counts *c* come from real sentences and are smoothed towards single-word frequencies, as in a Dirichlet language model [4]:

```math
P(w \mid u) = \frac{c(u,w) + \mu\, P_1(w)}{c(u) + \mu}, \qquad P_1(w) = \frac{c(w) + \alpha}{N + \alpha |W|}
```

We use μ = 30 and α = 0.05, and *N* is the number of words in the corpus. The maximum is found by exact dynamic programming over positions and last words, with no beam and no limit on the number of words per skeleton.

### 2.6 Significance test

The null hypothesis H₀ is that **the order of the consonants carries no linguistic information**. Under H₀, the inscription should score no better than its own letters in random order. The letters are shuffled *B* times and each shuffle *x*⁽ᵇ⁾ is decoded in exactly the same way:

```math
p_\theta = \frac{1 + \#\{\, b : T_\theta(x^{(b)}) \ge T_\theta(x) \,\}}{B + 1}
```

Adding one to both terms keeps the estimate from being zero [5]. Shuffling preserves the length and the letters of the text, so neither can create a false result. This null hypothesis is narrow: rejecting it shows that the order of the letters fits the language model, not that the text is in that language. Controls in other languages are therefore required (section 2.11).

### 2.7 Correction for the number of configurations

Trying many sign values, orders and languages raises the chance of a lucky match. The smallest p-value over Θ is therefore compared with the smallest p-value that each shuffle reaches over the same Θ, following the min-p procedure of Westfall and Young [6]:

```math
p_{\mathrm{FW}} = \frac{1 + \#\{\, b : \min_{\theta} p_\theta^{(b)} \le \min_{\theta} p_\theta \,\}}{B + 1}
```

This family-wise value, not the best single *p*, is the one to report as the result. Three rules apply:

- **One joint family.** Θ is the full product of languages, sign values, treatments of doubtful signs and reading orders. Separate corrections for parts of Θ are too optimistic.
- **The same shuffles for every configuration**, so that the dependence between configurations is kept.
- **Enough shuffles.** The smallest possible p-value is 1/(*B* + 1), so *B* must be much larger than the number of configurations. A standardised score (max-z) can be used as a check.

Choices made after a first look at the text cannot be repaired by the correction. They must be declared.

### 2.8 Three hypotheses, three models

The same string is analysed under three hypotheses. No choice is made between them in advance.

| Hypothesis | What a reading is | Model |
| --- | --- | --- |
| T: normal text | A sequence of dictionary words | The bigram model of section 2.5, for each language |
| N: names only | One or more names, linked by *w* “son of”, *wlt* “daughter of”, Tuareg *g* (*ag*), *n* “of”, or nothing | A model of names, with fixed probabilities for the links |
| M: mixed | Words and at least one name | The bigram model, in which any word may be replaced by a name |

**Model of names.** Half of the probability goes to a list of known names, reduced to consonants. The other half goes to unlisted names, through letter pairs *a* and name length *L*, both learned from the list:

```math
P_N(s) = \tfrac{1}{2}\,\frac{[\,s \in G\,]}{|G|} + \tfrac{1}{2}\,P(L = |s|)\; \frac{\prod_i a(s_{i-1}, s_i)}{\sum_{|t| = |s|} \prod_i a(t_{i-1}, t_i)}
```

The list *G* holds 435 consonant forms: historical and modern Amazigh names [17], and about 60 forms cited from Libyan inscriptions [1, 18, 19]. In the mixed model, each unit is a name with probability 0.2.

### 2.9 Weighted doubts and the candidate list

To produce candidates, the doubts are weighted instead of being treated as equal. Each configuration θ has a prior weight π(θ), and the weight of a reading *r* under hypothesis *H* is

```math
w(r \mid x, H) = \frac{\sum_{\theta} \pi(\theta)\, P(r, x_\theta \mid H)}{\sum_{\theta} \pi(\theta)\, P(x_\theta \mid H)}
```

The sums are exact for the text and mixed models (forward algorithm), and readings are drawn from the exact distribution. Names-only readings are all listed. Readings with the same division of the signs are grouped in one row, with the other possible words beside the best one.

**The output is three lists of 50 rows.** Each row gives the reading, a word-by-word meaning, the division of the signs, what must change in the preferred signs, and similar known names. The weight compares rows of the same list. It is not the probability that a row is right.

### 2.10 Sentence against names

As a check on the lists, a separate score compares the best sentence with the best names-only reading:

```math
\Lambda(x) = T_\theta(x) - \log P_{\mathrm{names}}(x)
```

The value of Λ is read against real sentences and against attested ancient names, not against zero.

### 2.11 Validation and controls

Before the method is applied, it is run on sentences whose reading is known. They are stripped of vowels and spaces, and their word counts are removed from the model. These quantities are reported at the length of the inscription:

- **recovery**: the share of words and of whole sentences found correctly;
- **detection rate**: the share of real sentences that pass the test of section 2.6;
- **language identification**: how often the correct language gives the smaller p-value.

Three kinds of control are added: texts in unrelated languages, which should fail; a text in another Amazigh language, which measures the effect of language distance; and ancient texts of known meaning.

### 2.12 Levels of evidence

| Level | Name | Requirement |
| --- | --- | --- |
| 0 | Exploratory | A reading exists, but it passes neither test below |
| 1 | Supported for a declared setting | *p* ≤ 0.05 for one configuration fixed and published before any decoding |
| 2 | Supported jointly | *p*(FW) ≤ 0.05 over the whole of Θ |
| 3 | Confirmed | Level 1 or 2, plus evidence from outside the text, such as a parallel inscription, a bilingual text or a known name |

A good p-value for a setting chosen after the fact earns no level. For the inscription of section 4, 99% of random texts reach p ≤ 0.05 in at least one of the 864 settings.

**Levels 1 and 2 show that the order of the letters is not random with respect to a language. They do not confirm each word of the translation.** Section 3 shows why.

## 3. Validation

### 3.1 Test material

We drew 1,200 different sentences at random from the two corpora: 150 for each language at about 8, 12, 18 and 24 consonants. Sentences containing a listed loanword, or a word of more than six consonants, were left out. Every copy of a test sentence was removed from the word counts, but the word list itself was not reduced.

### 3.2 Recovery

**Word boundaries are found well, words moderately and whole sentences rarely.** At 12 consonants, the decoder places boundaries far better than chance (F1 of 89% and 83%, against 38% and 33% for random cuts). It finds the complete sentence only 20% of the time in Southern Tamazight and 19% in Tuareg.

The word pairs matter. With single-word frequencies alone, the share of correct words at 12 consonants falls from 67% to 52% in Southern Tamazight and from 57% to 40% in Tuareg.

![Two line charts, Southern Tamazight and Tuareg, showing boundaries, words and whole sentences recovered at 8, 12, 18 and 24 consonants](figures/fig1_recovery.png)

Figure 1. Recovery of sentences whose reading is known, 150 per point. The grey band marks the length of the Tazzarine text.

### 3.3 Detection and language identification

| Consonants | Southern Tamazight: detected | Tuareg: detected | Southern Tamazight: right language | Tuareg: right language |
| --- | --- | --- | --- | --- |
| 8 | 65% | 77% | 83% | 90% |
| 12 | 91% | 85% | 95% | 94% |
| 18 | 98% | 97% | 99% | 95% |
| 24 | 99% | 96% | 97% | 97% |

*Detected: p ≤ 0.05 in the sentence’s own language, letters and order known. Right language: that language has the smaller p-value, ties counted as half. Each cell uses 150 sentences and 999 shuffles.*

**Uncertainty about letters and order is expensive.** We gave 60 sentences of 12 consonants the same doubts as the Tazzarine text, which makes 864 settings. In the joint test (max-z, 399 shuffles), detection fell to 57% in Southern Tamazight and 50% in Tuareg.

### 3.4 Controls

| Text, 12 consonants | Samples | Pass, either language, p ≤ 0.05 |
| --- | --- | --- |
| Southern Tamazight sentences | 120 | 88% |
| Tuareg sentences | 120 | 80% |
| Kabyle, an Amazigh language outside the model | 120 | 21% |
| Nine unrelated languages | 9 × 120 | 7% on average (5% to 10%) |
| Ancient names in the formula “X, son of Y” | 38 | 8% |

*Letters and order known, corrected for two languages. The Kabyle and unrelated texts come from translations of the Universal Declaration of Human Rights [15]. The nine are Arabic, Basque, French, Hausa, Hebrew, Latin, Maltese, Somali and Wolof.*

**The test is specific.** Unrelated languages pass at close to the 5% expected.

**It does not travel well between Amazigh languages.** Kabyle passes only 21% of the time. Its Arabic loans and unusual spelling explain part of this. An ancient form of Amazigh could be missed in the same way.

**Known ancient formula.** In the string MSNSN GLDT W GYY, “Massinissa the king, son of Gaia”, the names and the title *gld* are established [1]. The method finds no significant reading (p = 0.45 to 0.48), which is the right outcome for a text made mostly of names. It still offers a meaningless sentence as its best guess. In MKWSN GLDT, “Micipsa the king”, it correctly finds *agellid*, “king”, in Southern Tamazight, but cuts the name into words. Two short formulas are not a full ancient validation.

**Sentence against names.** The score Λ of section 2.10 separates real sentences from ancient names in 93% of pairs in Tuareg and 97% in Southern Tamazight. The names are 38 combinations of only eight attested names, all from the eastern part of the Libyco-Amazigh area.

### 3.5 How good are the candidate lists?

**Reading 50 candidates instead of one roughly doubles to quadruples the share of right words when the signs are doubtful.** A word or name counts as found if it appears, in its right place, in at least one of the rows read.

The normal texts are real sentences left out of the model. In the mixed texts, one word of a real sentence was replaced by a name. The names-only texts were built from names and links. All the names used were hidden from the model.

![Three line charts, normal text, names and mixed, showing the share of right words found as more candidates are read, with known and with doubtful signs](figures/fig2_candidate_recall.png)

Figure 2. Share of the right words and names found, by number of candidates read from the list of the right hypothesis. 200 texts per hypothesis with known signs, 60 with doubts.

The complete reading is harder to find. With doubtful signs, the 50 rows contain it in 40% of normal texts, 72% of names-only texts and 40% of mixed texts.

**The hypothesis itself cannot be chosen by the model.** With known signs it picks the right one in 56%, 71% and 77% of cases (normal, names, mixed). All three lists must therefore be read.

Two cautions apply. The names-only tests use the same links as the model, which favours it. The doubts were drawn with the same weights as in section 4.7, so the figures hold only if those weights are reasonable.

### 3.6 What this means for inscriptions

- **Settle the letters and the reading order first.** Fixing them from epigraphic evidence, before decoding, is worth more than any improvement of the model.
- **Prefer texts of 18 consonants or more.**
- **Failing the test does not prove a reading wrong**, especially for a form of Amazigh far from the model.
- **Passing the test does not prove the translation.** Even with the right language and every letter known, about four sentences in five contain at least one wrong word.

The figures of sections 3.2 and 3.3 are an upper limit. The test sentences are modern, their letters are certain, and they come from the same collections as the model.

## 4. Worked example: the Tazzarine inscription

### 4.1 The text

Werner Pichler found the inscription in 2000 on a small hill in the rock art area around Tazzarine, southern Morocco, and published it with Alain Rodrigue in 2003 [7]. It has two vertical lines of seven signs and stands beside a group of animals. The publication gives no transcription, translation or date, and it does not name the animals. The exact position is left out here because engravings at a neighbouring site have been deliberately destroyed [8].

### 4.2 Sign values

The signs were taken from the published tracing, not from the rock. Three decisions were needed:

- **Two parallel strokes** are read W when they run along the line and L when they cross it [2]. On the tracing, the pair on line 1 lies 79° from its line (L) and the pair on line 2 only 6° (W). N was tested as a further alternative for both.
- **The square** at the end of line 2 is read R, as a variant of the circle [2]. B and M were also tested.
- **The V** that opens both lines is treated as a start sign, not a letter. This is an assumption, so the text was also tested with V read as D.

The best supported string is **TNTDRL / NTWRNR**, read upwards with the left line first.

![Diagram of the seven signs on each line of the Tazzarine inscription with the letter given to each](figures/fig3_signs.png)

Figure 3. The two lines, redrawn and straightened after Pichler and Rodrigue (2003), with the letter values used here.

### 4.3 Data

|  | Southern Tamazight | Tuareg |
| --- | --- | --- |
| Word lists | English–Southern Tamazight [9], two Central Tamazight dictionaries [10, 11], about 3,000 conjugated verbs [12] | Tamajaq–French [13], short Tamasheq word list [14] |
| Sentences | 35,937 | 27,976, mostly religious texts [14] |

Arabic loans were removed by hand and by spelling patterns, so a few may remain.

### 4.4 Result

With the best supported letters and the usual order, the best reading is Tuareg:

> *tenna: ta dər olanat, wr nere*
>
> “She said: the one (f.) they (f.) resemble, we do not want / love.”

| Signs | Word | Meaning |
| --- | --- | --- |
| T N | *tenna* | she said |
| T | *ta* | the one (feminine) |
| D R | *dər* | whom, with whom |
| L, then N T on line 2 | *olanat* | they (feminine) resemble |
| W R | *wr* | not |
| N R | *nere* | we want, we love |

The best Southern Tamazight sequence is *tanut ad ur ilan tawwuri nna ur* (p = 0.038 alone). It starts well, “this small well that has no work”, but its end does not form a sentence.

### 4.5 Significance

| Test | Settings | p |
| --- | --- | --- |
| Best reading, tested alone | 1 | 0.013 |
| The same letters and order, two languages | 2 | 0.026 |
| **All settings jointly, min-p** | **864** | **0.65** |
| All settings jointly, max-z (check) | 864 | 0.70 |

The 864 settings are two languages, V left out or read D, three values for each stroke pair, three values for the square and eight reading orders. The min-p test uses 9,999 shuffles.

**The reading stays at Level 0: exploratory.** Seven other settings score better than the preferred one. They need less likely letters, such as M for the square or D for the V, and their word sequences make little sense, but the statistics alone cannot exclude them.

A joint result this weak is uncommon for a real sentence. Only 2 of the 60 sentences given the same doubts reached p ≥ 0.70 in the max-z test. This counts against a sentence in a language close to modern Southern Tamazight or Tuareg, though not against a more distant form of Amazigh or a name.

The values 0.013 and 0.026 cannot be used as evidence. The V was set aside after a first attempt, and the preferred letters were not fixed in writing before decoding.

### 4.6 Sentence or name?

**The model prefers a sentence.** In Tuareg, Λ is 4.9 for the inscription, near the median of real sentences (5.4) and higher than 97% of the ancient names (median −6.3). The reading contains no unknown word until ε reaches 0.2.

**This is weaker than it looks.** The text uses only T, N, D, R, L and W, which are common in short Amazigh words. One shuffle in five of the same letters also scores above zero, against 8% of the names.

**A name remains possible.** The word *w*, “son of”, is established in Libyco-Amazigh, and the known texts consist mainly of names and titles [16]. Line 2 can be cut as **NT W RNR**, “NT, son of RNR”. This cut alone proves little, because a random order of the letters puts W in such a position 34% of the time. Finding NT or RNR as a name elsewhere would change the picture.

### 4.7 Candidates for linguists

The [full list](../candidates/tazzarine_candidates.csv) holds 150 candidates, with columns for a specialist’s verdict and notes. The first four of each hypothesis are:

| No. | Reading | Rough sense | Division of the signs | Weight in its list | Change needed |
| --- | --- | --- | --- | --- | --- |
| T01 | *tənte dər olanat wr nere* (Tuareg) | The female that they (f.) resemble, we do not want / love | TNT DR L/NT WR NR | 16% | None |
| T02 | *tenna ta dər olanat wr nere* (Tuareg) | She said: the one (f.) they (f.) resemble, we do not want / love | TN T DR L/NT WR NR | 13% | None |
| T03 | *tanut dar-i illan tewwuri nna ur* (Southern Tamazight) | The small well that I have; the work which is not … | TNT DR L/N TWR N R | 11% | None |
| T04 | *tanut ad ur ilan tawwuri nna ur* (Southern Tamazight) | This small well that has no work which … | TNT D R L/N TWR N R | 8% | None |
| N01 | TNT DRN N TWRNR | TNT, DRN, of TWRNR | TNT DRN / N·TWRNR | 11% | Strokes on line 1 = N |
| N02 | TNTDR W NT W RNR | TNTDR, son of NT, son of RNR | TNTDR W·NT / W·RNR | 5% | Strokes on line 1 = W |
| N03 | TNTDRN N TWRNR | TNTDRN of TWRNR | TNTDRN / N·TWRNR | 4% | Strokes on line 1 = N |
| N04 | TNTDR LNT W RNR | TNTDR, LNT, son of RNR | TNTDR L/NT W·RNR | 3% | None |
| M01 | TNT *dar-i illan tewwuri nna ur* (Southern Tamazight) | TNT, who is at my place; the work which is not … | TNT DR L/N TWR N R | 7% | None |
| M02 | TNT *dər olanat wr nere* (Tuareg) | TNT, whom they (f.) resemble, we do not want / love | TNT DR L/NT WR NR | 6% | None |
| M03 | TNT *ad ur ilan tawwuri nna ur* (Southern Tamazight) | TNT, who has no work which … | TNT D R L/N TWR N R | 4% | None |
| M04 | TNTD *ur ilan tawwuri nna ur* (Southern Tamazight) | TNTD, who has no work which … | TNTD R L/N TWR N R | 4% | None |

Capital letters are possible names, given by their consonants only. T02 is the best single word sequence of section 4.4. T01 ranks above it because its row adds up several similar sequences.

**Prior weights.** Line 1 strokes: L 0.8, W 0.1, N 0.1. Line 2 strokes: W 0.8, L 0.1, N 0.1. Square: R 0.7, B 0.2, M 0.1. V: left out 0.8, D 0.2. Usual reading order 0.6, the other seven share 0.4. They are judgements, and an epigrapher can change them.

**What recurs across the lists is the most useful part:**

- **TNT** opens most of the high-ranked rows: Tuareg *tənte* “female”, Southern Tamazight *tanut* “small well”, or a name.
- **WR NR** ends the best Tuareg rows as *wr nere*, “we do not want / love”.
- **W RNR** ends several names-only rows as “son of RNR”.
- **DRN** matches the listed names Deren and Idren, but only if the strokes on line 1 are N.

## 5. Limits of the method

- **Language distance.** The models use modern Southern Tamazight and Tuareg. The Kabyle control shows that even a living relative is usually missed, so an ancient text may be missed too.
- **Spelling.** The skeletons assume that *w* and *y* are always written and that no consonant is left out. Ancient writers may have followed other habits.
- **Names.** The model of names was learned mostly from modern and medieval names, and only about 60 ancient names were listed, almost all from Algeria and Tunisia.
- **Corpus.** The Tuareg sentences are mostly religious, which favours some words, such as *tenna*, “she said.”
- **Order of the work.** The Tazzarine configurations were listed after a first reading. A valid Level 1 or 2 result needs a new text, or new evidence on this one, with Θ published in advance.
- **Ancient control.** Only two short formulas were tested. The complete bilingual texts of Dougga remain to be done.

## 6. Most likely explanation, and what is missing

**No reading is established.** One line of explanation for each hypothesis deserves to be tested first:

1. **Normal text (T01, T02):** a remark in a language close to Tuareg about a female that others resemble and that “we do not want”. It fits the best supported letters. The animals beside the text could be meant, but this is a guess until they are identified.
2. **Names (N02):** “TNTDR, son of NT, son of RNR”. It fits the usual content of Libyco-Amazigh texts, but it needs the strokes on line 1 to be W. The names have not yet been looked for in other inscriptions.
3. **Mixed (M02):** “TNT, whom they resemble, we do not want / love”, with TNT as a name.

The validation calls for caution. Even for real Tuareg sentences of this length, the method gets the whole sentence right only about 19% of the time. If the text is a sentence, some words of the reading are probably wrong.

**A first source to consult** is the Libyco-Berber Inscriptions database of the Institutum Canarium, which lists this inscription as site TAZZ1. The project documents each inscription with a photograph and a drawing [20]. The record itself could not be opened for this study.

| Missing information | What it would decide |
| --- | --- |
| 1. A photograph or tracing of the whole panel | Whether the last sign is a closed square, how the stroke pairs are spaced, and whether the two lines belong together |
| 2. The same letter groups in other inscriptions | Whether TNT, DRL, NT or RNR return as words, names or formulas |
| 3. The role of the V in other Moroccan texts | A start sign if it almost always comes first, a letter if it also appears mid-line |
| 4. A list of ancient Amazigh personal names | Whether a name explains the text better than a sentence |
| 5. The species and sex of the animals | Whether “the one they resemble” could refer to them |
| 6. The date of the text and of the animals | Whether they belong together, and which stage of the language to compare |
| 7. A blind reading by Tuareg and Southern Tamazight speakers | Whether they find the same sentence without being told the answer |

Readers who have a photograph of the panel, know a parallel inscription or speak Tuareg are invited to contribute.

## References and data

1. Centre de Recherche Berbère, study of Libyan titles and their possible Amazigh cognates, centrederechercheberbere.fr (term-libyque.pdf).
2. D. Casajus (2011), [Déchiffrages. Quelques réflexions sur l’écriture libyco-berbère](https://journals.openedition.org/afriques/688), *Afriques*.
3. J. Luo, F. Hartmann, E. Santus, R. Barzilay and Y. Cao (2021), [Deciphering Undersegmented Ancient Scripts Using Phonetic Prior](https://aclanthology.org/2021.tacl-1.5), *Transactions of the ACL* 9, 69–81.
4. D. J. C. MacKay and L. C. Bauman Peto (1995), [A hierarchical Dirichlet language model](https://doi.org/10.1017/s1351324900000218), *Natural Language Engineering* 1(3), 289–307.
5. B. Phipson and G. K. Smyth (2010), [Permutation P-values should never be zero](https://doi.org/10.2202/1544-6115.1585), *Statistical Applications in Genetics and Molecular Biology* 9(1), article 39.
6. P. H. Westfall and S. S. Young (1993), *Resampling-Based Multiple Testing*, Wiley.
7. W. Pichler and A. Rodrigue (2003), [Some new Libyco-Berber inscriptions in Southern Morocco](https://www.yumpu.com/en/document/read/16779818/some-new-libyco-berber-inscriptions-in-southern-morocco), *Cahiers de l’AARS* 8, 23–24, fig. 3.
8. [Projet de Parc Saghro-Tafilalet](https://portailsudmaroc.com/documents/Projet_de_Parc_Saghro_Tafilalet_pdf.pdf), report on the heritage of the region.
9. [English–Amazigh (Tachelhit) dictionary](https://github.com/madinal/english-amazigh-dictionary).
10. [Tamazight–English Dictionary, 2007, cleaned dataset](https://github.com/Abdeljalil-Ounaceur/Tamazight-NLP-dataset).
11. C. Erickson and I. Barda (2016), Tamazight–English Dictionary of the Zaouiat Ahansal dialect, through [Awal](https://github.com/Lakhouane-Mehdi/awal-dictionary-source).
12. [Moroccan Tamazight verb conjugation dataset](https://github.com/agnagay/Amazigh-conjugation-dataset), CC BY 4.0.
13. DiLAF Tamajaq–French dictionary, through [Tamajaq OntoLex](https://github.com/JehadOumer/Tamajaq-Ontolex-Project).
14. [Tamasheq–English–French corpus](https://github.com/mmorrisj/Tamasheq-English-French), for academic, non-commercial use.
15. Universal Declaration of Human Rights, translations in the udhr2 corpus of the NLTK data collection, github.com/nltk/nltk\_data.
16. M. G. Kossmann (2020), [Sibilants in Libyco-Berber](https://scholarlypublications.universiteitleiden.nl/access/item%3A3220795/view), *Journal of the American Oriental Society* 140(4), 875–888.
17. A. Negadi, list of 750 Amazigh first names, inumiden.com.
18. Latin names from African sources, with Libyan parallels, punic.co.uk/phoenician/latnames.
19. Les recherches en onomastique libyco-berbère : éléments pour un état des lieux, Insaniyat 97 (2022), 92–115.
20. Libyco-Berber Inscriptions (LBI) database, Institutum Canarium, institutum-canarium.org/lbi-project.

**Tables:** [Tazzarine inscription: word hypotheses](../candidates/tazzarine_candidates.csv).

**Use of AI:** the programs, statistics and drafting were done with Claude, an AI assistant. The sentence translations have not been checked by a Tuareg or Southern Tamazight specialist.
