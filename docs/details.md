# The data and the program in detail

Installation and features are described in the [README](../README.md).

## How far to trust the hits

The database has 1.13 million words. Of these, 49,000 are Akkadian prepositions, whose analysis is added by the program. Of the rest, 839,000 have an analysis: 733,000 from TLHdig and 106,000 that TLHdig leaves without one and that have the candidates of the same word analysed elsewhere (see below). The source files attach candidate analyses to a word, and only 448,000 words have one of them selected. Hits are therefore divided into four levels:

1. The analysis is selected and matches the query.
2. Several candidates are selected and some match.
3. Nothing is selected, but all candidates match.
4. Nothing is selected and some candidates match.

The first level is shown by default. If the query does not ask about the analysis (only form, spelling or place in the clause), there are no levels. The files do not say whether a person or a program made the selection.

The share of selected analyses depends strongly on the genre. Where it is small, tick the other levels too, and do not compare frequencies between genres.

| Section | Analysed words | of these with candidates copied by the program | Analysis selected |
|---|---:|---:|---:|
| Festival rituals | 280,699 | 3,257 | 91% |
| Divination, dreams, vows | 102,289 | 1,882 | 63% |
| Texts in other languages | 42,376 | 8,156 | 53% |
| Administrative and technical texts | 51,396 | 2,106 | 43% |
| Myths | 26,790 | 458 | 38% |
| Law | 14,206 | 165 | 29% |
| Other and unidentified | 30,959 | 6,533 | 24% |
| Cult inventories | 36,073 | 603 | 24% |
| Rituals | 137,193 | 52,489 | 24% |
| Letters | 22,173 | 4,268 | 23% |
| Historical fragments | 7,677 | 446 | 22% |
| Hymns and prayers | 17,478 | 613 | 22% |
| Lexical texts and translated literature | 2,719 | 242 | 18% |
| Historical texts | 66,163 | 22,535 | 17% |
| Sumero-Akkadian literature | 1,443 | 1,325 | 2% |

## Limitations

- Not all texts have clause boundaries (the tag `clb`). A search “within a clause” covers 3,548 of the 24,131 texts: those with more than one mark and at most 20 words per clause. The threshold is ours. We have not checked the marks themselves.
- TLHdig gives whole lines in cuneiform, not divided into words. The program assigns the signs to words with the table `hittite_corpus/signs.tsv` (reading → signs). The table was derived from these lines by `tools/learn_signs.py` and reproduces 97% of whole lines correctly. It does not tell variant forms of a sign apart, because the cuneiform in TLHdig is made from the transliteration.
- The program adds clause boundaries where they are clearly missing (“restore missing clause boundaries”, on by default): before `nu`, `ta`, `šu`, and before a word with a Wackernagel enclitic right after a finite verb. Where these rules apply in texts with clause marks, TLHdig itself has a boundary in 96% and 94% of the cases. The rules find about a fifth of all boundaries.
- The place in the clause is given only if the edge of the clause is preserved. If there is a lacuna or a broken edge between the word and the boundary, the word counts as neither first nor last.
- A word that TLHdig leaves without analysis gets the candidates that TLHdig gives the word elsewhere (`parse.transfer`): 105,568 words, most of them in texts that have no analysis at all. Nothing is selected, and the word card says that the candidates are copied and how they were found.
  - **The same spelling** (99,379 words), in the same language, and both after an Akkadian preposition or both not, because TLHdig gives a noun other candidates there.
  - **Another spelling of the same word form** (4,929 words), where the spelling itself is analysed nowhere: `a+na` and `ana` like `a-na`, `ka₄-du` like `qa-du`, a name written with a capital letter (`Ḫa-at-ti`) like `ḫa-at-ti`. The key is the bound form of `morph.bound`, so plene and double writing are left out too (`parse.normal`).
  - **A numeral** (1,209 words) takes the analysis of the same number in any language; a number that TLHdig analyses nowhere is a cardinal (`QUANcar`).
  - **A word with `-pát`** (51 words): `a-pé-el-pát` is `a-pé-el` with the analyses that TLHdig gives the chain elsewhere (`parse.chain_table`). Other enclitics are not split off: the signs `-ia`, `-wa`, `-ma`, `-kán` are too often a part of the stem or an ending.
  - **A damaged word** (22,459 of the words above) gets candidates only if the editors restore it to a whole word, with every sign read or restored: `a-n[a`, `[nu]`. The card says that the word is damaged or restored. The words it takes its candidates from are always whole.
  - Nothing is given to a word with `x`, to a word with `(-)` (the editors do not know where it ends), to a piece of a word at the edge of a lacuna (`]-zi`, `da-[`) and to a determinative whose word is lost.
  - TLHdig gives 7,575 spellings different lists of candidates from place to place (`da-a-i` has 11, `GAL` 81), and the most frequent list often lacks an analysis found elsewhere. The word therefore gets all the candidates that TLHdig gives anywhere.
  - A candidate marked as of another language (`PAL.`, `LUW.`, `HURR.`, `HATT`) is taken only where the text has words in that language. If there are no other candidates, they are taken anyway.
  - **How good the candidates are** is measured on the words that TLHdig does analyse (`tools/check_transfer.py`): such a word gets candidates from the other tablets only, and they are compared with its own. By the same spelling, the analysis that TLHdig selects is among the candidates for 98.9% of the words (98.5% of the damaged ones), its lemma for 99.7%; a word has 17 candidates where TLHdig has 7. By another spelling of the word form: 92%, lemma 97%. With `-pát`: 98%.
  - The build reads the corpus twice for this. 239,000 words still have no analysis: pieces of words and words with unread signs (half of them), words in Akkadian, Hurrian and Hattic, and Hittite words that TLHdig analyses nowhere.
- Akkadian possessive suffixes have one form in the tag: `_PPRO.1SG.GEN` (`-IA`), `_PPRO.2SG.M.GEN` (`-KA`), `_PPRO.2SG.F.GEN` (`-KI`), `_PPRO.3SG.M.GEN` (`-ŠU`, `-ŠÚ`, `-SÚ`, `-ZU`), `_PPRO.3SG.F.GEN` (`-ŠA`), `_PPRO.1PL.GEN` (`-NI`), `_PPRO.2PL.M.GEN` (`-KU-NU`), `_PPRO.2PL.F.GEN` (`-KI-NA`), `_PPRO.3PL.M.GEN` (`-ŠU-NU`), `_PPRO.3PL.F.GEN` (`-ŠI-NA`). TLHdig writes them as `_DEM2/3.GEN.SG`, `_PPRO.3SG.GEN`, `_PPRO.3SG.M.GEN`, `_PPRO.3SG.D/L`, `=POSS.3SG…` or not at all; the build rewrites all of these (`morph.possessive_tags`). This changes the tags of 6,800 words.
  - Where the tag and the spelling disagree, the spelling decides (`DINGIR-LIM-KU-NU` tagged `_DEM2/2.GEN.PL`).
  - Where a word is written with a suffix and a nominal reading names none, the suffix is added to the tag. A suffix is recognised when it follows a Sumerogram or an Akkadogram as a piece of its own (`DUMU-ŠU`) and at the end of an Akkadogram (`A-BI-ŠU`), also before Akkadian `-MA`. `UTU-ŠI` is *Šamšī* ‘my Sun’ and has `-IA`.
  - Not added: after a number (`3-ŠU` ‘three times’) or a broken sign; to adverbs and verbs (`EGIR-ŠU` ‘afterwards’ stays `ADV`, `EGIR-ŠU` ‘behind him’ has the suffix); to a word whose lemma ends so itself (`BU-RA-A-ŠU`, *burāšu* ‘juniper’).
  - `-NI` and `-KI` at the end of an Akkadogram, and `-NI` after `KASKAL`, `EZEN₄`, `NA₄`, may be the end of the word (`PA-NI`, `IL-KI`, `KASKAL-NI` = *ḫarrāni*). They count as a suffix only if TLHdig tags the same spelling with one somewhere: `BE-LÍ-NI` does, `PA-NI` does not.
  - A word that TLHdig leaves without analysis and that is written with a suffix gets an analysis of ours: the lemma, the meaning and the tag `_PPRO…GEN` alone, without case and enclitics (3,784 words). The lemma is that of the same spelling analysed elsewhere in the corpus (2,957 words), else the first form of the entry of HFR-Glossar (315), else the logogram as it is written, without a meaning (512). Such a word counts as analysed automatically, not as selected, so a search by tag finds it on the level “automatic, all candidates fit”. It is not counted among the words with analyses of TLHdig.
  - The word card says what was done: “our analysis, made automatically” with the origin of the lemma, or “the possessive suffix in the tag is written by our rule” with the readings of TLHdig as they were. These notes are rows of the table `corrections` with the status `auto` and `tag`.
  - The list “With Akk. possessive” of the search form finds a word if an analysis with the suffix is selected, or if every candidate has the suffix. A word with an open choice between a reading with the suffix and one without is not found: `EGIR-ŠU` is ‘afterwards’ far more often than ‘behind him’. For the same reason a spelling that TLHdig selects as an adverb more often than it tags it with the suffix gets no automatic analysis.
  - With “use updated glosses” off, the list finds only the words whose own tag in TLHdig names the suffix.
- The source sometimes joins Akkadian prepositions (`ŠA`, `A-NA`, `I-NA`, `IŠ-TU`, `IT-TI`, `QA-DU`, `AŠ-ŠUM`, `PA-NI`, `ŠA-PAL`, `TA`) to the next word and sometimes does not, depending on the section of the corpus and the end of the line. The program always makes the preposition a separate word with one lemma, and remembers which word it belongs to. The two share their place in the clause. If the source had its own analysis of the preposition, it is not kept.
- For 174,000 words (16%) the corpus does not give the form. The program fills it in with the most frequent form of the same spelling or, if there is none, by rule. On words whose form is known the rule is right in 98.9% of the cases, not counting marks of lacunae. The window of the word says when a form is filled in.
- The corpus writes the form of `da-a-i` as `tai`, `an-da` as `anta`, `pa-iz-zi` as `paizi`. The program converts queries such as `dai`, `anda`, `paizzi` to this notation.
- Plene spelling is found from the transliteration: a separate vowel sign next to a syllable with the same vowel. The glide in `i-ia` and restored signs do not count. But in `ti-i-e-er` the sign `i` after `ti` counts, although it may stand for a glide.
- Heterograms are found by the tags `sGr` and `aGr`, so they need no analysis. Where TLHdig forgot the tag, we add it ([details](#logograms-without-a-mark)). Determinatives and digits do not count, including the `10` in the name of the Storm-god.
- Paragraphs are the stretches between horizontal rulings on the tablet.
- Lacunae are not words. Two words at the edges of a lacuna may turn out to be “adjacent”.
- The files have no syntactic annotation and no dates of the texts.
- The annotation does not separate nouns from adjectives.
- About 160 tablets occur in the corpus more than once, usually under different CTH numbers. Their words are counted each time.
- 14 files have XML errors and are read approximately.
- The genres are the sections of the CTH catalogue, not a separate annotation.

## Dictionaries

### HFR glossary

`setup` downloads eleven lists of lemmas from the Mainz portal (5,300 entries, about 1 MB) and keeps them in `data/hfr.json`. If the download fails, the search works without them. To update the glossary, delete this file and run `setup` again.

TLHdig and HFR write the same lemma differently: `šipant=` and `šip(p)a(n)t-, išpant- (II, I)`. The program compares the spelling, with its variants, and the German meaning. Among Hittite words with a selected analysis, 82% of the occurrences have an entry: 73% of those written syllabically, 89% of Sumerograms and Akkadograms. For another 1% only the spelling agrees, and the window of the word says so. There are no entries for `nu`, for most place names and for some derived stems (`mem=išk-`). The matches were checked by hand only in samples.

#### Words without analysis

TLHdig leaves some words without any analysis, for example `DUMU.MUNUS{MEŠ}-ŠA` in KBo 22.2 obv. 17. If such a word begins with a Sumerogram or an Akkadogram, the program looks the logogram up in the HFR lists `sgr` and `agr` and shows the German meaning under the word, marked `≈`. The window of the word names the entry and says that the meaning is not from TLHdig. Of the 68,000 words of this kind, 43,000 get a meaning.

The logogram must be whole and must have the accents of the entry, because the accents tell signs apart (`GUB` is not `GÙB`). A logogram of four letters or more may differ in accents if only one entry fits: `DUMU.NITA` is `DUMU.NÍTA` in HFR. An Akkadogram is found in its dictionary form only. Names of gods and persons, broken logograms and suffixes such as `-ŠA` get nothing. A phonetic complement chooses the entry: `EGIR-pa` is the entry `EGIR-pa`, not `EGIR`. This meaning is only shown: the search for a meaning and the statistics do not use it.

### Chicago Hittite Dictionary

The link opens the PDF of the volume (L–N, P or Š) on the ISAC site at the page where the entry begins. The pages come from the index `hittite_corpus/chd.tsv`. It has only headwords, parts of speech and page numbers, no definitions. The PDFs are not in this repository.

- A page was found for 94% of the occurrences of Hittite words in L, M, N, P and Š, not counting `nu`. In the other cases the link opens the volume at the beginning.
- The volume L–N is a scan with poorly recognised text, so the index has only those of its headwords that could be matched with lemmas of the corpus.
- If several entries fit a spelling, all are shown. Not every match was checked by hand, so there may be mistakes.

### Kloekhorst

The index `hittite_corpus/kloekhorst.tsv` has 2,435 rows: headwords, derivatives, cross-references and their pages in the thesis of 2007. It was made from the PDF by `tools/learn_kloekhorst.py`.

- A page was found for 87% of the occurrences of Hittite words. The dictionary covers the inherited vocabulary, so many loanwords are not in it.
- The match goes by spelling and by noun or verb, not by meaning. Namesakes are all shown: *āšš-* ‘to be loved’ and *āšš-* ‘to remain’.
- The page numbers were made and checked with a copy of 1,247 pages in which one page of the PDF is one printed page. If your copy has up to five pages more, the program takes them for a cover at the beginning and shifts the pages.

## Our corrections

TLHdig leaves some words without analysis and gives others a wrong one. `hittite_corpus/corrections.tsv` holds our analyses for such words, one row for each word, written as TLHdig writes its records. `setup` lays them over the corpus when it builds the database; the archive of TLHdig is not changed.

### What is ours and what is TLHdig's

The database keeps two states of every word: what TLHdig has, and the same with all that we add. The search page has the checkbox “✎ use updated glosses”. It is on at first.

- On: the page shows and searches all our additions. These are the rows of `corrections.tsv` and `readings/`, the candidates copied to words without analysis, the tags of possessive suffixes written in one way and the analyses made for words with such a suffix, the analyses of prepositions, and the meanings of logograms from the glossary. Search, statistics and export go by them. A gloss that is not from TLHdig is marked ✎ in the results (? and ≈ where nothing is selected); the window of the word says what kind of addition it is and shows what TLHdig has there.
- Off: the corpus is as TLHdig has it, and search, statistics, export and the window of a word use the analyses of the source only. The window of a word that has an analysis of ours says so.

A request to the API without the key `ours` is answered as with the checkbox on. The option “✎ restore missing clause boundaries” is marked in the same way: it is the other addition of ours that can be switched off. The numbers in the footer of the page count the corpus with our additions.

In the database the table `links_all` holds the analyses of each word with a column `kind` (0 in both states, 1 TLHdig only, 2 ours only); `words.selected` and `nread` describe TLHdig, `oselected` and `onread` the state with our additions; the table `corrections` lists the words whose analysis is not that of TLHdig, with the kind of the addition.

Each row names the file, the line, the word and the first analysis that TLHdig has for it. If a later edition of the corpus has something else there, the row is not applied and `setup` reports it.

A row is a `draft` until the editor approves it; then it becomes `ok`. Drafts are not applied. To look at them in the search page, build the database with `python3 hittite.py setup --drafts`: the window of the word then says that the analysis is a draft. Do not do this for a public site. The columns of the file are described in `hittite_corpus/corrections.py`.

### Texts read with their edition

Where TLHdig gives a word several analyses and chooses none, or gives none, the choice is made by hand from the edition of the text, word by word. Such rows have the same columns and statuses as the corrections and are kept one file a text in `hittite_corpus/readings/`. The note of a row names the edition and, where the choice is not plain, the reason. An analysis is taken from the candidates of TLHdig wherever one fits; a new one is written only where none does. A word whose reading or case the edition leaves open gets no row.

- `CTH 106 Bronze Tablet.tsv`: Bo 86/299 after H. Otten, *Die Bronzetafel aus Boğazköy* (StBoT Beiheft 1), 1988. 3,803 analyses, approved 2026-12-25, for the two records of the tablet in TLHdig (`Bo 86_299` and `StBoTB 1`).
- `CTH 3 Zalpa KBo 22.2.tsv`: KBo 22.2 after G. Holland and M. Zorman, *The Tale of Zalpa* (Studia Mediterranea 19), 2007: transliteration, translation and the index of forms (pp. 135–154). 162 analyses, approved 2026-12-25: one analysis for every word that TLHdig leaves with several candidates, and `še` Rs. 13′, the only choice of TLHdig that the index contradicts. The first 21 analyses of this text are in `corrections.tsv`; three of them were changed after the comparison.

### Logograms without a mark

TLHdig marks every Sumerogram and Akkadogram. In some words the mark is missing: `LUGAL-uš` in KBo 49.95, 2′ is in capitals and is analysed as *LUGAL* ‘king’, but nothing says that it is a Sumerogram. Such a word would count as written syllabically, it would be shown in italics, and a search for the Sumerogram LUGAL would miss it.

`hittite_corpus/writing.tsv` holds our marks for such words: one row for each word, with the word written as TLHdig would mark it (`<sGr>LUGAL</sGr>-uš`). `setup` lays them over the corpus, and from then on the word is a logogram everywhere: in the results, in the searches by heterogram, Sumerogram, Akkadogram and preposition, and in the statistics of signs. A preposition marked in this way becomes a word of its own, as everywhere. The window of the word says that the mark is ours.

Only plain slips of the source are marked: words that TLHdig itself analyses as a logogram. Capitals may also stand for a sign that the editors did not read (`ḪAR-ši`, a lone `AN` in a fragment), and that is no slip. Where this is possible, the word gets no row and stays as it is: a lone sign in a fragment with an automatic analysis, the place name `SIG₄-an-ḫi-la`, which TLHdig never marks, and every word in capitals that TLHdig leaves without analysis. `tools/find_unmarked.py` lists the candidates; the editor decides.

## Translations

The critical editions of the Hethitologie-Portal Mainz divide a text into cola, each with a translation, and say which words of a colon stand on which line of which tablet. `tools/learn_editions.py` has put this into `hittite_corpus/editions.jsonl`. During `setup` each line is compared with the same line of the corpus, and each word gets its colon.

- 215 editions with 11,809 translated cola are included. 9,229 of their 9,658 lines were found in the corpus. This gives a translation to 40,834 words on 276 tablets, 3.6% of the corpus: divination 30,119 words, festival rituals 4,503, texts in other languages 3,881, laws 1,713, letters 643.
- Another 1,165 tablets have a link to an edition. Some small fragments have no translation there.
- The matches were checked by hand only in samples.
- The translation is that of the whole colon. If the tablet is broken, it may contain words that stand only on another copy.
- The language is that of the edition: English for divination and letters, English or German for festival rituals, Italian for the laws.
- In CTH 561.1 the portal itself shows the wrong translations for a stretch of cola (about 26 to 117): they begin with numbers that are not in the Hittite text. The program leaves this stretch out.
- The editions of prayers, myths, incantation rituals, treaties and annals state no licence. Their translations are not copied. The program only links to the edition that contains the tablet.
- Printed editions are not used. Most are under copyright, and their translations are not divided in a way that could be matched with clauses automatically.

## Files

| File | Purpose |
|---|---|
| `hittite.py` | the commands `setup`, `serve`, `kloekhorst` and `log` |
| `hittite_corpus/morph.py` | reads the morphological records (`mrp0sel`, `mrp1`…) |
| `hittite_corpus/parse.py` | reads the XML |
| `hittite_corpus/build.py` | downloads the corpus and builds the SQLite database |
| `hittite_corpus/signs.py`, `signs.tsv` | cuneiform signs of the words |
| `hittite_corpus/clitics.py` | chains of enclitics |
| `hittite_corpus/dictionary.py`, `chd.tsv`, `kloekhorst.tsv` | dictionaries |
| `hittite_corpus/editions.py`, `editions.jsonl` | translations |
| `hittite_corpus/search.py` | queries |
| `hittite_corpus/server.py`, `web/` | the server (127.0.0.1 only, unless started with `--site`) and the page |
| `hittite_corpus/journal.py` | the log of queries of the public website |
| `Dockerfile`, `deploy/` | the public website, see [deploy.md](deploy.md) |
| `tools/` | scripts that made the tables above. You need them only for a new version of the sources. `learn_chd.py` and `learn_kloekhorst.py` require PyMuPDF. `find_unmarked.py` lists logograms that TLHdig left without a mark. `search_fuzz.py` checks the search itself: it asks random queries and compares each answer with what `search_oracle.py` finds by going through all the words |

Tests: `python3 -m unittest discover tests`
