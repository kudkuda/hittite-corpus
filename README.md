# Searchable Hittite corpus: words, forms, signs

**Web version: <https://nesi.li/>.** You can search there without installing anything. The site limits wide queries and the size of a CSV; the program on your own computer has no limits.

A search tool for Hittite cuneiform texts with a convenient graphical interface. It runs on your own computer: the program downloads the corpus [TLHdig](https://hethport.net/TLHdig/) (Beta 0.4: 24,131 texts, 1.13 million words), builds a database and opens a search page in your browser. After the installation you need the internet only for links to dictionaries, editions and the TLHdig site.

You can search

- **words**: by lemma, part of speech, case, number, person, tense, enclitics;
- **forms**: by bound transcription or sign-by-sign transliteration, by plene spelling, Sumerograms, Akkadograms and determinatives;
- **signs**: by cuneiform sign, whatever its reading;
- **combinations**: up to five words at a given distance, and the place of a word in its clause.

On top of the corpus the program adds things that TLHdig itself does not have:

- [dictionary links](#dictionaries) for every lemma: the HFR glossary, the Chicago Hittite Dictionary and Kloekhorst’s etymological dictionary, opened at the right page;
- [translations](#translations) of the clauses found, taken from the critical editions of the Mainz portal;
- [clause boundaries restored](#clause-boundaries) where the corpus leaves them out;
- Akkadian prepositions as separate words, forms filled in where the corpus gives none, and the cuneiform of every single word.

The search page is in English and Russian.

**Contents:** [Installation](#installation) · [The search form](#the-search-form) · [Results](#results) · [Dictionaries](#dictionaries) · [Translations](#translations) · [Clause boundaries](#clause-boundaries) · [Examples](#examples) · [What to know about the data](#what-to-know-about-the-data) · [Licences and sources](#licences-and-sources) · [How to cite](#how-to-cite) · [Contact](#contact)

## Installation

You need Python 3.9 or newer and about 600 MB of disk space. There are no other dependencies. Tested on macOS.

1. **Check Python.** Type `python3 --version` in a terminal. If you do not have it, get it from [python.org](https://www.python.org/downloads/). On Windows the command is usually `py` instead of `python3`.
2. **Download this program** with “Code → Download ZIP” on the repository page, or with `git clone`.
3. **Go to its folder** in the terminal: `cd path/to/hittite-corpus`.
4. **Prepare the corpus.** You do this once. The program downloads 79 MB and builds the database, which takes about two minutes on a computer with 8 cores, plus the download.

   ```
   python3 hittite.py setup
   ```

5. **Open the search:**

   ```
   python3 hittite.py serve
   ```

   The page opens in your browser by itself. If it does not, go to <http://127.0.0.1:8765/>. Keep the terminal open while you use the search. To stop the program, press Ctrl+C.

Next time you need only the last step.

To run the search as a public website, see [docs/deploy.md](docs/deploy.md).

### If something goes wrong

| Problem | What to do |
|---|---|
| The corpus does not download | Get the archive from [Zenodo](https://zenodo.org/records/24373727) and run `python3 hittite.py setup --zip FILE` |
| The port is busy | `python3 hittite.py serve --port 8800` |
| After an update the program asks for `setup` | Run it again. The corpus is not downloaded a second time |
| After an update the page looks the same as before | Restart `serve` and reload the page without the cache: Cmd+Shift+R or Ctrl+Shift+R |
| You want to remove everything | Delete the program folder. The data are inside it, in `data/` |

## The search form

A query consists of one to five **words**. For each word you fill in any of the fields below; all the fields you fill in must hold at once. Press “Search” or Enter. A “?” next to an option opens a short explanation of it.

General rules for text fields:

- `*` stands for any text, `?` for one character: `*anzi`, `ḫa?-*`.
- Diacritics are optional in the lemma: `hassu` finds *ḫaššu*. In the other fields they count if you type them: `SA` finds both *ŠA* and ŠÀ, `ŠA` finds only *ŠA*.
- Capitals count if you type them. This separates Sumerograms and Akkadograms from Hittite words.
- The page follows the usual convention: syllabic Hittite in lower-case italics, Akkadograms in italic capitals, Sumerograms in upright capitals.
- In the lists with tick boxes you may tick several values, and any of them will do.

### Row 1: the word itself

| Field | What it finds | Example |
|---|---|---|
| **Lemma** | All forms of a dictionary word, as TLHdig writes it. `pai-` finds every lemma with this stem, the whole citation form `pai-/pā-` only this lemma | `pai-`, `halzai-`, `LUGAL` |
| **Form** | The word in bound transcription. The corpus writes *anta*, *tai*, *paizi*, *appa*; you may also type `anda`, `dai`, `paizzi`, `āppa` | `*anzi` finds every form ending in *-anzi* |
| **Transliteration** | The word sign by sign | `ši-pa-an-*` |
| **ignore spelling variants** (tick box) | Without it “Form” must be as the corpus writes it, apart from the habits of transcription above (`anda` for `anta`). With it single and double letters, *e*/*i* and *w*/*u* count as the same. It ignores diacritics and may join different words | `šipanti` also finds *ši-ip-pa-an-ti* |

### Row 2: grammar

These fields look at the morphological analysis of the word.

| Field | Values |
|---|---|
| **Part of speech** | verb; noun / adjective (the corpus does not separate them); proper name; pronoun; numeral, quantifier; adverb; preverb; postposition; Akkadian preposition; connective *nu*, *ta*, *šu*; conjunction; negation; interjection; particle; indeclinable |
| **Case** | nominative, accusative, genitive, dative-locative, dative (pronouns), allative, ablative, instrumental, vocative, ergative, locative, genitive unheaded; absolutive and essive for Hurrian |
| **Number** | singular, plural, collective |
| **Person** | 1st, 2nd, 3rd |
| **Tense, verb form** | present-future, past, imperative, participle, infinitive, verbal noun, supine. These exclude each other, so they share one list: tick several to get any of them. Below them, **medio-passive** and **imperfective** combine with any of the above; if ticked, they are required |
| **Gender** | common, neuter |

For example, “imperative” plus “medio-passive” finds medio-passive imperatives, and “participle” with case “nominative” and gender “common” finds participles in the nominative common.

### Row 3: writing

The four fields in the frame describe heterograms and work together.

| Field | What it finds | Example |
|---|---|---|
| **Heterogram** | Words written with a Sumerogram or Akkadogram: **any heterogram**, which ticks the next two; **no syllabic part** (LUGAL, DINGIR-*LIM*); **with a syllabic part** (LUGAL-*uš*, LUGAL-*ma*); **phonetic writing only**, the opposite: no Sumerogram or Akkadogram in the word (*ḫa-aš-šu-uš*). Determinatives and digits do not count, so <sup>URU</sup>*ḫa-at-tu-ša* is phonetic writing | “with a syllabic part” |
| **Sumerogram** | A Sumerogram inside the word; `*` means any Sumerogram. A compound is one Sumerogram: `LUGAL` does not find MUNUS.LUGAL or DUMU.LUGAL, `*LUGAL*` finds them all, `*.LUGAL` only the compounds that end in LUGAL | `LUGAL`, `*LUGAL*`, `*` |
| **Akkadogram** | An Akkadogram inside the word; `*` means any Akkadogram | `LIM` finds DINGIR-*LIM* |
| **With Akk. preposition** | The word governed by an Akkadian preposition: any, *ŠA*, *A-NA*, *I-NA*, *IŠ-TU* / *TA*, *IT-TI*, *QA-DU*, *AŠ-ŠUM*, *PA-NI*, *ŠA-PAL* | *ŠA* finds LUGAL in *ŠA* LUGAL |
| **Determinative** | A determinative in the writing of the word; **any determinative** finds every word that has one. The list is grouped: names (D, m, f), people, places, objects and materials, food and plants, animals, and the plural marks MEŠ, ḪI.A | `URU` finds <sup>URU</sup>*ḫa-at-tu-ša*, but not the word URU ‘town’ |
| **Cuneiform sign** | Every word with this sign, whatever its reading. Type a reading or the sign itself, or choose from the list that the arrow opens. A hyphen joins signs that follow each other | `an` finds *an*, DINGIR and the determinative D; `na-at` |
| **sign preserved** (tick box, appears with a sign) | Leaves out signs that the editors restored in brackets | |

The preposition itself is always a word of its own here, although the source sometimes joins it to the next word. To find the preposition, use “Akkadogram” (`ŠA`) or the lemma (`ANA` finds both *A-NA* and *ANA*).

### Row 4: position, plene, tag

| Field | What it finds |
|---|---|
| **Place in clause** | **first word**, **in the middle** or **last word** of a clause. It is given only if no lacuna stands between the word and the clause boundary. The only word of a clause is both first and last |
| **Plene** | A separate vowel sign next to a syllable with the same vowel: **any**; **at the beginning** (*a-aš-šu*); **inside** (*ma-a-an*); **at the end** (*pa-ra-a*). The place goes by the written word with its enclitics: in *pa-ra-a-ma* the plene is inside |
| **Whole tag** | The analysis as TLHdig writes it, for anything the lists do not offer: `PTCP.*.C`, `*(UNM)` for logograms without an ending, `*(ABBR)` for abbreviations |

### Enclitics

Open “enclitic 1” and tick one or more enclitics: any of them will do. Ticking a group takes all of it, for example all Wackernagel enclitics, all object pronouns, the local particles or the possessives.

“+ another enclitic” builds a chain, such as *=wa(r)* + pronoun + *=kkan*. Then choose how strict the chain is:

| Choice | Meaning |
|---|---|
| in this order, others may stand between | *=wa(r)* … *=kkan* also finds *=wa=at=kan* |
| directly one after another | nothing between the enclitics you chose |
| this is the whole chain | the word has these enclitics and no others |
| in any order | all of them are there, wherever they stand |

Wackernagel enclitics here are *=(m)a*, *=man*, *=wa(r)*, the pronouns, *=za* and the local particles.

### Several words

“+ another word” adds a word with its own fields, and for each one after the first you set the **distance from the previous word** (1 to 1 means adjacent; 1 to 10 means up to ten words later). Lacunae do not count as words; an Akkadian preposition does.

- **Search within** a clause, a line, a paragraph or a text says how far apart the words may be at most. Paragraphs are the stretches between rulings on the tablet.
- **in any order** drops the requirement that word 2 follows word 1. A passage is still one hit, even if its words fit the query in two ways.

### Filters and settings

| Control | What it does |
|---|---|
| **Genres** | The sections of the CTH catalogue: historical texts, letters, law, myths, hymns and prayers, rituals, festival rituals, divination, cult inventories and others |
| **CTH** | Numbers and ranges: `291-292, 40` |
| **Tablet** | The publication number: `KBo 3.22`. The number is taken whole: `KUB 1.1` finds KUB 1.1 and the join KUB 1.1+, not KUB 1.13. A volume finds all its tablets: `KBo 3`. Several numbers go with commas; `*` stands for any text |
| **Word language** | Hittite, Akkadian, Hurrian, Hattic, Luwian, Sumerian, Palaic. The language of the passage counts, unless the analysis of the word says otherwise: a Luwian form in a Hittite text is Luwian |
| **skip fully restored words** | Leaves out words that stand wholly in brackets |
| **only passages with a translation** | Keeps the hits that have a translation |
| **Order** | By catalogue number or random. A random sample is useful when there are thousands of hits |
| **Extra lines** | How many neighbouring lines to show around each hit |
| **restore missing clause boundaries** | See [Clause boundaries](#clause-boundaries). On by default |
| **show cuneiform** | Shows each line in cuneiform too |
| **show glosses** | Shows the German meaning and the analysis under each word |
| **show translations** | See [Translations](#translations) |

## Results

- **Levels of certainty.** TLHdig attaches candidate analyses to a word and selects one of them only for part of the corpus. Hits where the analysis is selected and matches come first. Under the number of hits you can add three more levels: several selected and some match; none selected but all candidates match; none selected and some match. Words with automatic candidates are marked “?”.
- **Each hit** shows the tablet, its CTH number and genre, the line, the words found in bold, the glosses, and links to the whole text and to the tablet in TLHdig.
- **Point at a tag** under a word to see what it means. **Click a word** to see all its candidate analyses, its cuneiform and the dictionaries.
- **Clause boundaries** are bars between words; clauses without a word found are pale. A dotted underline marks words that the editors restored in full.
- **Frequencies** count the hits by lemma, form, spelling, analysis, enclitics, genre, text or language, with the number of texts and the rate per 1000 words. For a sign search they also count each reading of the sign.
- **Download CSV** saves the hits as a table. The context holds every word found. For a tablet that the corpus holds twice, “other copies” names the other files and “other reading” gives their text where it differs.

## Dictionaries

Click any word in the results. Its window lists where the lemma stands in three dictionaries:

| Dictionary | What you get | Coverage |
|---|---|---|
| [HFR glossary](https://hethport.net/HFR/glossar.php) (Mainz) | A link to the entry, with its German meaning | The vocabulary of the festival rituals; hardly any place names |
| Chicago Hittite Dictionary (CHD) | The volume and page; the link opens the PDF of the volume at that page | Words in L, M, N, P and Š, the letters published so far |
| Kloekhorst, *The Hittite Inherited Lexicon* (2007) | The page of the entry | Inherited words in any letter |

TLHdig and the dictionaries write lemmas differently (`šipant=` against `šip(p)a(n)t-, išpant-`), so the program matches them by spelling, part of speech and, for HFR, meaning. If only the spelling agrees, the window says so. Namesakes such as *pai-* A and B are all shown. A word that TLHdig leaves without analysis gets the meaning of its logogram from HFR, marked `≈` ([details](docs/details.md#words-without-analysis)).

### Kloekhorst’s dictionary as a PDF

The program knows the page numbers of Alwin Kloekhorst’s thesis *The Hittite Inherited Lexicon* (Leiden 2007). To open the dictionary at the right page, connect your own copy:

1. Download “Full Text” from the [Leiden repository](https://hdl.handle.net/1887/11996), where it is open access.
2. Run `python3 hittite.py kloekhorst FILE.pdf` and restart `serve`.

The file stays where it is and is not copied. The book published by Brill in 2008 has other page numbers and will not do.

## Translations

Under a passage found you see the translation of the clause, taken from the critical editions of the [Hethitologie-Portal Mainz](https://hethport.net/) that have a free licence: part of the festival rituals, divination, letters and the laws. The translation is in the language of its edition (English, German or Italian), and a link opens the same place in the edition.

- The program matched the editions with the corpus itself, colon by colon. Where the match was unsure, no translation is shown.
- 276 tablets have translations, about 41,000 words. For 1,165 more (prayers, myths, incantation rituals, treaties) the edition states no licence, so the program gives only a link to it.
- “only passages with a translation” in the filters keeps the hits that have one.

## Clause boundaries

TLHdig marks clause boundaries in part of the texts and leaves some out even there. The search by place in the clause and “within a clause” depend on them, so the program restores the ones that are clearly missing:

- before the connectives *nu*, *ta*, *šu*;
- before a word with a Wackernagel enclitic, if a finite verb stands right before it;
- before *takku* ‘if’, and before the gloss wedge that stands right before it. This divides the laws, which have no clause marks at all, into their conditions.

A boundary is added only if all candidate analyses of the words agree with the rule. *takku* is the exception: where the editors chose no analysis, its spelling has automatic candidates as a verb too, so one candidate as the conjunction is enough. A word that has our own analysis (a correction, or a reading chosen from an edition) goes by it, also when the option “use updated glosses” is off. Where the rules apply in texts that do have clause marks, TLHdig itself has a boundary in 96%, 94% and 99% of the cases.

In the results a boundary from the corpus is a solid bar and a restored one is dashed, so you always see which is which. Untick “restore missing clause boundaries” to search and see only the boundaries of the corpus.

## Examples

| To find | Do this |
|---|---|
| All forms of the verb *ḫalzai-* | Lemma: `halzai-` |
| Forms in *-anzi* | Form: `*anzi` |
| *šipanti* in any spelling, such as *ši-ip-pa-an-ti* | Form: `šipanti`, and tick “ignore spelling variants” |
| Spellings that begin with *ši-pa-an-* | Transliteration: `ši-pa-an-*` |
| Medio-passive imperatives | Tense, verb form: imperative and medio-passive |
| Participles and infinitives of *pai-* | Lemma: `pai-`. Tense, verb form: participle and infinitive |
| A verb at the beginning of a clause | Part of speech: verb. Place in clause: first word |
| LUGAL in the dative-locative | Lemma: `LUGAL`. Case: dative-locative |
| LUGAL after *ŠA* or *A-NA* | Lemma: `LUGAL`. With Akk. preposition: *ŠA* and *A-NA* |
| Sumerograms with a Hittite ending | Sumerogram: `*`. Heterogram: with a syllabic part |
| Words with the phonetic complement *-LIM* | Akkadogram: `LIM` |
| Names of vessels | Determinative: DUG |
| Towns in the ablative | Determinative: URU. Case: ablative |
| *mān* written with plene | Lemma: `mān`. Plene: inside |
| The chain *=wa(r)* + pronoun + *=kkan* | Three enclitics, “directly one after another” |
| *maḫḫan* … a verb at the end of the same clause | Word 1: lemma `maḫḫan`. Word 2: verb, last word, distance 1 to 10. Search within a clause |
| A noun directly followed by its participle | Word 1: noun / adjective. Word 2: participle, distance 1 to 1 |
| The sign 𒀭 in all its readings | Cuneiform sign: `an`. “Frequencies” give the number for each reading |
| Luwian words in the rituals | Genre: rituals. Word language: Luwian |
| *ḫalzai-* only where a translation exists | Lemma: `halzai-`. Filter: only passages with a translation |

## What to know about the data

- **Not every analysis is checked.** 839,000 words have candidate analyses, 106,000 of them copied by the program from the same word elsewhere, but only 448,000 have one selected. The search shows words with a selected analysis first. You can turn on the other levels under the number of hits.
- **Frequencies in different genres are not directly comparable.** In festival rituals 92% of the analysed words have a selected analysis, in historical texts 25%.
- **Clause boundaries are not marked everywhere.** A search “within a clause” covers 3,548 of the 24,131 texts.
- **Few texts have a translation.** Only 276 tablets have one, about 41,000 words: mostly oracles, then festival rituals, the laws and a few letters. For 1,165 more the program links to an online edition instead, because that edition states no licence.
- **Some information comes from this program,** not from the editors: clause boundaries where none are marked, the bound transcription of a word (*appa* for *a-ap-pa*) where the corpus gives none, the division of cuneiform lines into words, the matches with dictionaries and translations.
- **A tablet that TLHdig holds twice is found once.** 171 files hold a tablet that another file holds too: in a second project, under a second CTH number, or as a fragment that stands once more inside its join (KBo 26.61 and KBo 26.61+). The program lays such files side by side word by word. A word found in both is one hit, shown from the better analysed copy. Under it you see the other copy: only its CTH number and project, and its number if that differs, if it reads and analyses the passage alike, the passage itself under “Another reading” or “Another analysis” if it does not, also when the word you looked for stands in one reading only. The projects number the lines differently, so the copies are matched by their words, not by line numbers; where two readings share few words, the other reading may be missing.

Exact figures, rules and other limitations: [docs/details.md](docs/details.md).

## Licences and sources

The code is under the [MIT licence](LICENSE). The data have their own licences, and you should cite the sources when you publish results.

| Source | Licence | How it gets here |
|---|---|---|
| **TLHdig**: Müller, G., Prechel, D., Rieken, E., Schwemer, D. (2026). TLHdig Beta 0.4. Zenodo. https://doi.org/10.5281/zenodo.24373727 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | downloaded by `setup` |
| **HFR glossary**: HFR-Team, hethiter.net/: HFR-Glossare (2022-01-12). https://hethport.net/HFR/glossar.php | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | downloaded by `setup` |
| **Translations** from the critical editions of the [Hethitologie-Portal Mainz](https://hethport.net/): festival rituals, divination and letters, laws. Each translation is shown with its CTH number and a link; point at the link to see the editors | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | `hittite_corpus/editions.jsonl`, shortened and rearranged; this file is under CC BY-SA 4.0, not MIT |
| **Chicago Hittite Dictionary** (CHD), [ISAC](https://isac.uchicago.edu) | CC BY-NC-ND 4.0 | only an index of headwords, parts of speech and pages |
| **Kloekhorst, A.** (2007). *The Hittite Inherited Lexicon*. Leiden. https://hdl.handle.net/1887/11996 | author’s copyright, open access | only an index of words, parts of speech and pages |
| **Gentium Book Plus** Bold Italic, SIL International. https://software.sil.org/gentium/ | [SIL Open Font License 1.1](https://openfontlicense.org) | `hittite_corpus/web/title.woff2`: only the letters of the word *nešili* in the page heading; the letter š of the site icon is drawn from it |

## How to cite

In publications, cite the corpus itself, not this program: the texts and their analysis are the work of the TLHdig editors.

> Müller, G., Prechel, D., Rieken, E., Schwemer, D. (2026). TLHdig Beta 0.4. Zenodo. https://doi.org/10.5281/zenodo.24373727

If you quote a translation or a dictionary entry shown by the program, cite the edition or the dictionary it comes from; the links in the program lead to them. You may mention this program as the tool you searched with.

## Contact

Report errors and suggest improvements in the [Issues](https://github.com/kudkuda/hittite-corpus/issues) of the repository. For anything else, write to <kudrinski@gmail.com>.
