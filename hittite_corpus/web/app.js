"use strict";
const T = {
ru: {title:"Хеттский корпус с поиском: слова, формы, знаки", other:"English", help:"Как искать",
 word:"Слово", remove:"убрать", add:"+ ещё слово", within:"Искать в пределах", anyorder:"в любом порядке",
 clause:"клаузы", line:"строки", para:"абзаца", doc:"текста",
 filters:"Фильтры: жанр, номер CTH, табличка, язык", cth:"CTH", docname:"Табличка", lang:"Язык слова", attested:"без полностью восстановленных слов",
 search:"Искать", reset:"очистить", order:"Порядок", corpus:"по каталогу", random:"случайный", context:"Соседние строки", glosses:"показывать глоссы (значение и форма)",
 showtr:"показывать переводы", translated:"только места с переводом", trNote:"Перевод издания; колон {n}", edition:"Критическое издание на сайте HPM (перевод есть не у всех фрагментов)",
 also:"та же табличка в корпусе ещё раз", alsoSame:"текст и разбор те же", otherReading:"Другое чтение", otherAnalysis:"Другой разбор",
 stats:"Частоты", csv:"Скачать CSV", form:"Форма", lemma:"Лемма", pos:"Часть речи", translit:"Транслитерация", tag:"Тег целиком",
 case:"Падеж", number:"Число", gender:"Род", person:"Лицо", vform:"Время, форма глагола", sumPh:"LUGAL, * – любая", akkPh:"ŠA, * – любая", vOne:"Подойдёт любое из отмеченных", vAlso:"И при этом обязательно", det:"Детерминатив",
 sign:"Клинописный знак", pickSign:"выбрать знак из списка", filterSign:"отбор по чтению: an, kur, gur4", byFreq:"по частоте", byAbc:"по алфавиту", signRow:"несколько знаков подряд", kept:"знак сохранился", keptHint:"не считать знаки, восстановленные в скобках", cunei:"показывать клинопись", noSign:"такого чтения или знака нет", restore:"✎ восстанавливать пропущенные границы клауз", partClauses:"клаузы размечены частично", addedEdge:"граница клаузы: в TLHdig её нет, восстановлена программой", noClauses:"клаузы не размечены", clauseEdge:"граница клаузы", place:"Место в клаузе", prep:"С аккад. предлогом", poss:"С притяж. суффиксом", script:"Гетерограмма", anyDet:"любой детерминатив", akk:"Аккадограмма", sum:"Шумерограмма", ownTag:"нет в списке TLHdig, расшифровка наша", legend:"Сокращения", clitics:"Энклитики", clitic:"энклитика", addClitic:"+ ещё энклитика", chain:"цепочка", mode_has:"среди энклитик слова есть такая", mode_order:"в этом порядке, между ними могут быть другие", mode_adjacent:"именно подряд", mode_whole:"это вся цепочка, других нет", mode_any:"порядок не важен", loose:"форма в любом написании", looseHint:"не различать двойные и одиночные буквы, <i>e</i> и <i>i</i>, <i>w</i> и <i>u</i>", plene:"Plene", clear:"снять всё", dist:"расстояние от предыдущего слова: от", to:"до", any:"—",
 found:"Найдено", of:"из", page:"Страница", prev:"← назад", next:"вперёд →", none:"Ничего не найдено.", noneLevel:"С отмеченными уровнями ничего нет. Отметьте другие уровни ниже.", searching:"Ищу…", empty:"Заполните хотя бы одно поле у каждого слова.",
 l1:"разбор выбран", l2:"выбрано несколько, подходит часть", l3:"не выбран, но подходят все варианты", l4:"не выбран, подходит часть вариантов",
 clauseNote:"Границы клауз размечены только в {n} текстах из {m}: остальные в этом поиске не участвуют.",
 whole:"весь текст", by:"Группировать", forWord:"для слова", n:"Вхождений", d:"Текстов", ipm:"На 1000 слов", shown:"показаны первые {n} из {m}", multi:"Слово с несколькими подходящими разборами учтено в каждой строке.",
 byreading:"по чтениям знака", occ:"Считаются вхождения знака: в одном слове их может быть несколько", st_:"слоговое", st_x:"заглавными, без пометы в TLHdig", st_s:"шумерограмма", st_a:"аккадограмма", st_d:"детерминатив", st_n:"число", bylemma:"по лемме", byform:"по форме", bytranslit:"по написанию", bytag:"по разбору", bycltag:"по энклитикам", bygenre:"по жанру", bydoc:"по тексту", bylang:"по языку",
 chosen:"Разбор выбран в TLHdig", ours:"Разбор наш, не из TLHdig", oursDraft:"Разбор наш, не из TLHdig (черновик, не утверждён)", useOurs:"✎ разборы с нашими дополнениями", useOursHint:"С галкой показано и ищется всё, что мы добавили к TLHdig: наши исправления и выбор разбора по изданиям, кандидаты, перенесённые на слова без разбора, единая запись притяжательных суффиксов, разборы предлогов, значения логограмм из глоссария. Такие глоссы помечены ✎. Без галки корпус такой, как в TLHdig", oursNone:"В TLHdig разбора нет", oursAuto:"Разбор наш, составлен автоматически: слово и притяжательный суффикс, падеж и энклитики не определены", oursTag:"Притяжательный суффикс в теге записан по нашему правилу", oursCopy:"В TLHdig у этого слова разбора нет. Кандидаты взяты у того же написания в других местах корпуса, выбор не сделан", oursCopyForm:"В TLHdig у этого слова разбора нет. Кандидаты взяты у других написаний той же словоформы, выбор не сделан", oursCopyNumeral:"В TLHdig у этого числительного разбора нет. Разбор взят у того же числа в других местах корпуса", oursCopyEnclitics:"В TLHdig у этого слова разбора нет. Кандидаты собраны из разборов того же слова без -pát и разборов этой энклитики в других местах корпуса, выбор не сделан", oursCopyDamaged:"Слово повреждено или восстановлено издателями", oursMark:"Гетерограмма помечена нами: в TLHdig эти заглавные стоят без пометы шумерограммы или аккадограммы", oursFix:"У нас есть разбор этого слова, которого нет в TLHdig: включите «✎ разборы с нашими дополнениями»", oursMarkDraft:"Гетерограмма помечена нами (черновик, не утверждён): в TLHdig эти заглавные стоят без пометы", auto_twin:"Лемма взята у того же написания с разбором в другом месте корпуса", auto_hfr:"Лемма взята из HFR-Glossar", auto_spelling:"Леммы нет ни в корпусе, ни в глоссарии: стоит написание", oursWas:"В TLHdig", auto:"Автоматические варианты, выбор не сделан", noan:"Разбора в TLHdig нет", ownGloss:"значение логограммы по HFR-Glossar: подставлено программой, в TLHdig его нет", derived:"форма восстановлена программой", cls:"тип", texts:"текстов",
 dicts:"Словари", noDict:"В словарях такой леммы не нашлось.", page_:"с. {n}", noPdf:"свой PDF можно подключить: см. README", otherMeaning:"написание то же, значение другое: проверьте", hfrOnly:"только праздничные ритуалы", volume:"том {v}", chdPage:"{v}, с. {n}", noHead:"статьи с таким заголовком нет в нашем указателе",
 foot:"Данные: {e}, CC BY 4.0. Слов: {w}, с разбором: {r}, из них разбор выбран: {s}.", footHfr:"Глоссарий: {g}, CC BY-SA 4.0.", footTr:"Переводы: {g}, CC BY-SA 4.0.",
 footPublic:"Корпус TLHdig составили G. Müller, D. Prechel, E. Rieken, D. Schwemer. Программа добавила от себя: границы клауз там, где они не размечены; связную запись слова (<i>appa</i> для <i>a-ap-pa</i>) там, где корпус её не даёт; разбивку клинописных строк на слова; разборы с пометой ✎, исправленные или дополненные нами. Сайт не сохраняет IP-адреса и не использует cookie. {g}", code:"Код программы и сообщения об ошибках",
 limit_rows:"Слишком много результатов. Уточните запрос или уменьшите расстояние между словами. Программа, установленная на свой компьютер, ищет без ограничений.", limit_time:"Запрос выполняется слишком долго. Уточните его. Программа, установленная на свой компьютер, ищет без ограничений.", limit_export:"На сайте можно скачать не больше {n} результатов. Уточните запрос или установите программу на свой компьютер.", limit_rate:"Слишком много запросов подряд. Подождите немного.", limit_busy:"Сайт сейчас занят. Повторите запрос через несколько секунд.", internal:"Ошибка в программе. Запрос не выполнен."},
en: {title:"Searchable Hittite corpus: words, forms, signs", other:"Русский", help:"How to search",
 word:"Word", remove:"remove", add:"+ another word", within:"Search within", anyorder:"in any order",
 clause:"a clause", line:"a line", para:"a paragraph", doc:"a text",
 filters:"Filters: genre, CTH number, tablet, language", cth:"CTH", docname:"Tablet", lang:"Word language", attested:"skip fully restored words",
 search:"Search", reset:"clear", order:"Order", corpus:"catalogue", random:"random", context:"Extra lines", glosses:"show glosses (meaning and form)",
 showtr:"show translations", translated:"only passages with a translation", trNote:"Translation of the edition; colon {n}", edition:"Critical edition at HPM (some fragments have no translation)",
 also:"the same tablet once more in the corpus", alsoSame:"same text and analysis", otherReading:"Another reading", otherAnalysis:"Another analysis",
 stats:"Frequencies", csv:"Download CSV", form:"Form", lemma:"Lemma", pos:"Part of speech", translit:"Transliteration", tag:"Whole tag",
 case:"Case", number:"Number", gender:"Gender", person:"Person", vform:"Tense, verb form", sumPh:"LUGAL, * for any", akkPh:"ŠA, * for any", vOne:"Any of those ticked", vAlso:"And in addition", det:"Determinative",
 sign:"Cuneiform sign", pickSign:"choose a sign from the list", filterSign:"filter by reading: an, kur, gur4", byFreq:"by frequency", byAbc:"alphabetically", signRow:"several signs in a row", kept:"sign preserved", keptHint:"leave out signs restored in brackets", cunei:"show cuneiform", noSign:"no such reading or sign", restore:"✎ restore missing clause boundaries", partClauses:"clauses marked in part", addedEdge:"clause boundary: not in TLHdig, restored by this program", noClauses:"clauses not marked", clauseEdge:"clause boundary", place:"Place in clause", prep:"With Akk. preposition", poss:"With Akk. possessive", script:"Heterogram", anyDet:"any determinative", akk:"Akkadogram", sum:"Sumerogram", ownTag:"not in the TLHdig list, our explanation", legend:"Abbreviations", clitics:"Enclitics", clitic:"enclitic", addClitic:"+ another enclitic", chain:"chain", mode_has:"the word has it among its enclitics", mode_order:"in this order, others may stand between", mode_adjacent:"directly one after another", mode_whole:"this is the whole chain", mode_any:"in any order", loose:"form in any spelling", looseHint:"ignore double letters, <i>e</i> or <i>i</i>, <i>w</i> or <i>u</i>", plene:"Plene", clear:"clear", dist:"distance from the previous word: from", to:"to", any:"—",
 found:"Found", of:"of", page:"Page", prev:"← previous", next:"next →", none:"Nothing found.", noneLevel:"Nothing at the ticked levels. Tick other levels below.", searching:"Searching…", empty:"Fill in at least one field for every word.",
 l1:"analysis selected", l2:"several selected, some match", l3:"not selected, but all candidates match", l4:"not selected, some candidates match",
 clauseNote:"Clause boundaries are marked in {n} of {m} texts only: the others are left out of this search.",
 whole:"whole text", by:"Group", forWord:"for word", n:"Hits", d:"Texts", ipm:"Per 1000 words", shown:"first {n} of {m} shown", multi:"A word with several matching readings is counted in each row.",
 byreading:"by reading of the sign", occ:"Occurrences of the sign are counted: a word may have several", st_:"syllabic", st_x:"in capitals, kind not marked in TLHdig", st_s:"Sumerogram", st_a:"Akkadogram", st_d:"determinative", st_n:"number", bylemma:"by lemma", byform:"by form", bytranslit:"by spelling", bytag:"by analysis", bycltag:"by enclitics", bygenre:"by genre", bydoc:"by text", bylang:"by language",
 chosen:"Analysis selected in TLHdig", ours:"Our analysis, not from TLHdig", oursDraft:"Our analysis, not from TLHdig (a draft, not approved)", useOurs:"✎ use updated glosses", useOursHint:"Checked, the page shows and searches all that we added to TLHdig: our corrections and the analyses selected from the editions, the candidates copied to words without analysis, the uniform tags of possessive suffixes, the analyses of prepositions, the meanings of logograms from the glossary. Such glosses are marked ✎. Unchecked, the corpus is as TLHdig has it", oursNone:"TLHdig has no analysis", oursAuto:"Our analysis, made automatically: the word and the possessive suffix; case and enclitics are not determined", oursTag:"The possessive suffix in the tag is written by our rule", oursCopy:"TLHdig has no analysis of this word. The candidates are those of the same spelling elsewhere in the corpus, none selected", oursCopyForm:"TLHdig has no analysis of this word. The candidates are those of other spellings of the same word form, none selected", oursCopyNumeral:"TLHdig has no analysis of this numeral. The analysis is that of the same number elsewhere in the corpus", oursCopyEnclitics:"TLHdig has no analysis of this word. The candidates are put together from the analyses of the same word without -pát and of this enclitic elsewhere in the corpus, none selected", oursCopyDamaged:"The word is damaged or restored by the editors", oursMark:"The logogram is marked by us: TLHdig has these capitals without the mark of a Sumerogram or Akkadogram", oursFix:"We have an analysis of this word that TLHdig does not have: check “✎ use updated glosses”", oursMarkDraft:"The logogram is marked by us (a draft, not approved): TLHdig has these capitals without the mark", auto_twin:"The lemma is that of the same spelling analysed elsewhere in the corpus", auto_hfr:"The lemma is from HFR-Glossar", auto_spelling:"Neither the corpus nor the glossary has a lemma: the spelling stands for it", oursWas:"TLHdig has", auto:"Automatic candidates, none selected", noan:"No analysis in TLHdig", ownGloss:"meaning of the logogram from the HFR glossary: added by this program, not in TLHdig", derived:"form restored by the program", cls:"class", texts:"texts",
 dicts:"Dictionaries", noDict:"No such lemma was found in the dictionaries.", page_:"p. {n}", noPdf:"you can connect your own PDF, see the README", otherMeaning:"same spelling, other meaning: please check", hfrOnly:"festival rituals only", volume:"volume {v}", chdPage:"{v}, p. {n}", noHead:"our index has no such headword",
 foot:"Data: {e}, CC BY 4.0. Words: {w}, analysed: {r}, with a selected analysis: {s}.", footHfr:"Glossary: {g}, CC BY-SA 4.0.", footTr:"Translations: {g}, CC BY-SA 4.0.",
 footPublic:"TLHdig was compiled by G. Müller, D. Prechel, E. Rieken and D. Schwemer. The program adds four things of its own: clause boundaries where none are marked; the bound transcription of a word (<i>appa</i> for <i>a-ap-pa</i>) where the corpus gives none; the division of cuneiform lines into words; and the glosses marked ✎, which we corrected or added. The site does not store IP addresses and does not use cookies. {g}", code:"Source code and bug reports",
 limit_rows:"Too many hits. Narrow the query or make the distance between the words smaller. The program installed on your own computer has no limits.", limit_time:"The query takes too long. Please narrow it. The program installed on your own computer has no limits.", limit_export:"You can download up to {n} hits from the site. Narrow the query or install the program on your own computer.", limit_rate:"Too many requests in a row. Please wait a little.", limit_busy:"The site is busy. Please repeat the query in a few seconds.", internal:"An error in the program. The query was not carried out."}};
// value: [Russian, English]
const V = {
 pos:{V:["глагол","verb"],N:["имя (сущ. / прил.)","noun / adjective"],NAME:["имя собственное","proper name"],PRON:["местоимение","pronoun"],NUM:["числительное, квантор","numeral, quantifier"],ADV:["наречие","adverb"],PREV:["преверб","preverb"],POSP:["послелог","postposition"],PREP:["аккадский предлог","Akkadian preposition"],CONN:["связка nu, ta, šu","connective nu, ta, šu"],CNJ:["союз","conjunction"],NEG:["отрицание","negation"],INTJ:["междометие","interjection"],PTC:["частица","particle"],INDCL:["неизменяемое","indeclinable"]},
 case:{NOM:["именительный","nominative"],ACC:["винительный","accusative"],GEN:["родительный","genitive"],"D/L":["дательно-местный","dative-locative"],DAT:["дательный (местоим.)","dative (pronouns)"],ALL:["аллатив","allative"],ABL:["аблатив","ablative"],INS:["инструменталис","instrumental"],VOC:["звательный","vocative"],ERG:["эргатив","ergative"],ABS:["абсолютив (хурр.)","absolutive (Hurrian)"],ESS:["эссив (хурр.)","essive (Hurrian)"],GENunh:["родительный без главного слова","genitive unheaded"],LOC:["местный","locative"]},
 number:{SG:["единственное","singular"],PL:["множественное","plural"],COLL:["собирательное","collective"]},
 gender:{C:["общий","common"],N:["средний","neuter"]},
 person:{1:["1-е лицо","1st person"],2:["2-е лицо","2nd person"],3:["3-е лицо","3rd person"]},
 tense:{PRS:["настоящее-будущее","present-future"],PST:["прошедшее","past"]}, mood:{IMP:["повелительное","imperative"]},
 voice:{MP:["медиопассив","medio-passive"]}, aspect:{IMPF:["имперфектив","imperfective"]},
 verbform:{FIN:["личная форма","finite"],PTCP:["причастие","participle"],INF:["инфинитив","infinitive"],VBN:["отглагольное имя","verbal noun"],SUP:["супин","supine"]},
 writing:{UNM:["логограмма без окончания","logogram without ending"],ABBR:["сокращение","abbreviation"],STF:["чистая основа","bare stem"]},
 lang:{HURR:["хурритский","Hurrian"],LUW:["лувийский","Luwian"],PAL:["палайский","Palaic"],HATT:["хаттский","Hattic"],AKK:["аккадский","Akkadian"]}};
// properties of the word itself, not of a reading
const WV = {
 plene:{any:["любое","any"],first:["в начале слова: _a-aš-šu_","at the beginning: _a-aš-šu_"],middle:["внутри слова: _ma-a-an_","inside: _ma-a-an_"],last:["в конце слова: _pa-ra-a_","at the end: _pa-ra-a_"]},
 poss:{ANY:["любым","any"],IA:["_-IA_ «мой» (и _UTU-ŠI_)","_-IA_ ‘my’ (and _UTU-ŠI_)"],KA:["_-KA_ «твой»","_-KA_ ‘your’ (sg.)"],KI:["_-KI_ «твой» (ж.)","_-KI_ ‘your’ (sg. f.)"],"ŠU":["_-ŠU, -ŠÚ, -SÚ_ «его»","_-ŠU, -ŠÚ, -SÚ_ ‘his’"],"ŠA":["_-ŠA_ «её»","_-ŠA_ ‘her’"],NI:["_-NI_ «наш»","_-NI_ ‘our’"],KUNU:["_-KU-NU_ «ваш»","_-KU-NU_ ‘your’ (pl.)"],KINA:["_-KI-NA_ «ваш» (ж.)","_-KI-NA_ ‘your’ (pl. f.)"],"ŠUNU":["_-ŠU-NU, -SÚ-NU_ «их»","_-ŠU-NU, -SÚ-NU_ ‘their’"],"ŠINA":["_-ŠI-NA_ «их» (ж.)","_-ŠI-NA_ ‘their’ (f.)"]},
 prep:{ANY:["любым","any"],ŠA:["_ŠA_","_ŠA_"],ANA:["_A-NA_","_A-NA_"],INA:["_I-NA_","_I-NA_"],"IŠTU":["_IŠ-TU, TA_","_IŠ-TU, TA_"],ITTI:["_IT-TI_","_IT-TI_"],QADU:["_QA-DU_","_QA-DU_"],"AŠŠUM":["_AŠ-ŠUM_","_AŠ-ŠUM_"],"PĀNI":["_PA-NI_","_PA-NI_"],"ŠAPAL":["_ŠA-PAL_","_ŠA-PAL_"]},
 place:{first:["первое слово","first word"],middle:["в середине","in the middle"],last:["последнее слово","last word"]},
 script:{any:["любая гетерограмма","any heterogram"],full:["без слоговой части (LUGAL)","no syllabic part (LUGAL)"],part:["со слоговой частью (LUGAL_-uš_)","with a syllabic part (LUGAL_-uš_)"],syll:["только фонетическое написание (_ḫa-aš-šu-uš_)","phonetic writing only (_ḫa-aš-šu-uš_)"]}};
const WL = {Hit:["хеттский","Hittite"],Akk:["аккадский","Akkadian"],Hur:["хурритский","Hurrian"],Hat:["хаттский","Hattic"],Luw:["лувийский","Luwian"],Sum:["шумерский","Sumerian"],Pal:["палайский","Palaic"],"":["не указан","not given"]};
// determinatives, see DETERMINATIVES in parse.py
const DETS = [
 ["Имена","Names",[["D","божество","deity"],["m","мужчина","man"],["f","женщина","woman"]]],
 ["Люди","People",[["LÚ","мужчина, профессия","man, profession"],["MUNUS","женщина","woman"]]],
 ["Места","Places",[["URU","город","town"],["KUR","страна","country"],["KI","место (после слова)","place (after the word)"],["ḪUR.SAG","гора","mountain"],["ÍD","река","river"],["PÚ","источник, колодец","spring, well"],["A.ŠÀ","поле","field"],["É","дом, постройка","house, building"]]],
 ["Предметы и материалы","Objects and materials",[["GIŠ","дерево, деревянный предмет","wood, wooden object"],["GI","тростник","reed"],["NA₄","камень","stone"],["URUDU","медь","copper"],["IM","глина","clay"],["DUG","сосуд","vessel"],["TÚG","одежда","garment"],["GADA","лён, полотно","linen"],["SÍG","шерсть","wool"],["KUŠ","кожа","leather, hide"]]],
 ["Еда, растения, тело","Food, plants, body",[["NINDA","хлеб","bread"],["TU₇","суп, похлёбка","soup, stew"],["UZU","мясо, часть тела","meat, body part"],["ŠÀ","внутренности","innards"],["Ú","растение","plant"],["SAR","овощи (после слова)","garden plants (after the word)"],["ŠIM","ароматическое вещество","aromatic substance"]]],
 ["Животные и прочее","Animals and other",[["GU₄","крупный скот","cattle"],["UDU","овца","sheep"],["MUŠEN","птица (после слова)","bird (after the word)"],["MUŠ","змея","snake"],["PÍŠ","мышь","mouse"],["MUL","звезда","star"],["ITU","месяц","month"]]],
 ["Не детерминативы, но пишутся так же","Not determinatives, but written small too",[["MEŠ","множественное число","plural"],["ḪI.A","множественное число","plural"],["DIDLI","множественное число («разные»)","plural (‘various’)"],["KAM","при числах и сроках","with numbers and dates"]]]];
const MAIN = ["pos","case","number","person","vform","gender"];
// present, past, imperative and the non-finite forms exclude each other, so they share one panel; voice and aspect combine with any of them
const VFORM = ["tense:PRS","tense:PST","mood:IMP","verbform:PTCP","verbform:INF","verbform:VBN","verbform:SUP"], VALSO = ["voice:MP","aspect:IMPF"];

let lang = localStorage.getItem("lang") || ((navigator.language || "").startsWith("ru") ? "ru" : "en");
let info, query = null, terms = [{}], page = 1, seed = 1, levels = [1], last = null, serial = 0;
const $ = id => document.getElementById(id);
const li = () => lang === "ru" ? 0 : 1;
const t = (k, p = {}) => (T[lang][k] ?? k).replace(/\{(\w)\}/g, (_, x) => p[x]);
const num = n => Number(n).toLocaleString(lang === "ru" ? "ru-RU" : "en-US");
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const vname = (k, v) => { const x = V[k] && V[k][v]; return x ? x[li()] : v; };
const genre = id => { const g = info.sections.find(x => x[0] === id); return g ? g[3 + li()] : id; };

// an analysis with every known tag wrapped for the tooltip; FNL(…) is one tag
const tagged = s => s.replace(/FNL\([^)]*\)|[^\s.=|:_(){}→+?!]+|[^]/g, x => {
  const key = x.startsWith("FNL(") ? "FNL" : x;
  return tagInfo(key, 0) ? `<span class="t" data-tag="${esc(key)}">${esc(x)}</span>` : esc(x);
});
const legend = list => `<dl class="legend">` + list.map(k => {
  const [text, own] = tagInfo(k, li());
  return `<dt>${esc(k)}</dt><dd>${esc(text)}${own ? ` <small class="mut">(${t("ownTag")})</small>` : ""}</dd>`;
}).join("") + "</dl>";
function tip(el) {
  const box = $("tip");
  box.hidden = !el;
  if (!el) return;
  const [text, own] = tagInfo(el.dataset.tag, li());
  box.innerHTML = `<strong>${esc(el.dataset.tag)}</strong> – ${esc(text)}${own ? `<small>${t("ownTag")}</small>` : ""}`;
  // a modal dialog covers everything outside it
  (el.closest("dialog") || document.body).append(box);
  const r = el.getBoundingClientRect(), b = box.getBoundingClientRect();
  box.style.left = Math.max(6, Math.min(r.left, innerWidth - b.width - 6)) + "px";
  box.style.top = (r.bottom + 6 + b.height > innerHeight ? r.top - b.height - 6 : r.bottom + 6) + "px";
}

async function api(path, q) {
  const r = await fetch("/api/" + path + "?q=" + encodeURIComponent(JSON.stringify(q)));
  const j = await r.json();
  if (!r.ok) throw new Error(j.error);
  return j;
}
// [value, name] of every choice for a feature that occurs in the corpus
function featValues(key) {
  let vals = (info.feats[key] || []).filter(([, n]) => n >= 5);
  const known = Object.keys(V[key] || {});
  const rank = v => known.includes(v) ? known.indexOf(v) : 999;
  vals = [...vals].sort((a, b) => rank(a[0]) - rank(b[0]) || b[1] - a[1]);
  return vals.map(([v]) => {
    const n = vname(key, v);
    return [key + ":" + v, n === v ? n : `${n} (${v})`];
  });
}
// Hittite text by the usual convention: syllabic signs in lower-case italics, Akkadograms in italic capitals, Sumerograms upright
function hx(text) {
  const akk = hx.akk ??= new Set(info.akk || []), it = x => `<i>${esc(x)}</i>`;
  const caps = span => span.split(".").map(part => {
    const p = part.split("-"); let out = [];
    for (let i = 0; i < p.length;) {
      let j = p.length;
      while (j > i && !akk.has(p.slice(i, j).join(""))) j--;
      if (j > i) { out.push(it(p.slice(i, j).join("-"))); i = j; } else out.push(esc(p[i++]));
    }
    return out.join("-");
  }).join(".");
  let out = "", last = 0;
  for (const m of String(text).matchAll(/(\p{Lu}?\p{Ll}[\p{Ll}\p{M}]*(?:-\p{Ll}[\p{Ll}\p{M}]*)*)|(\p{Lu}[\p{Lu}\p{M}\p{N}.\-]*[\p{Lu}\p{M}\p{N}]|\p{Lu})/gu)) {
    out += esc(text.slice(last, m.index)) + (m[1] ? it(m[1]) : caps(m[2])); last = m.index + m[0].length;
  }
  return out + esc(String(text).slice(last));
}
// "lemma «German meaning»": only the lemma is Hittite
const hxLemma = v => { const i = v.indexOf(" «"); return i < 0 ? hx(v) : hx(v.slice(0, i)) + esc(v.slice(i)); };
// _..._ in the name of a choice marks an example that is set in italics
const ital = s => esc(s).replace(/_([^_]+)_/g, "<i>$1</i>");
// a drop-down panel where several values may be ticked
const multiValues = key => key === "det" ? [["ANY", t("anyDet")], ...DETS.flatMap(g => g[2]).map(d => [d[0], `${d[0]}: ${d[1 + li()]}`])] : WV[key] ? Object.entries(WV[key]).map(([v, n]) => [v, n[li()]]) : key === "vform" ? [...VFORM, ...VALSO].map(f => [f, `${vname(...f.split(":"))} (${f.split(":")[1]})`]) : featValues(key);
// the heading before a value in a panel with groups
const heading = (key, v) => key === "det" ? DETS.find(g => g[2][0][0] === v)?.[li()] : key === "vform" ? v === VFORM[0] ? t("vOne") : v === VALSO[0] && t("vAlso") : "";
// "any" in a panel is all its values: it ticks them, and all of them tick it. "any heterogram" is "no syllabic part"
// and "with a syllabic part"; a word written phonetically has no heterogram
const ANY_OF = {script: ["any", v => v === "full" || v === "part"], plene: ["any"], prep: ["ANY"], poss: ["ANY"], det: ["ANY"]};
function anyOf(key) {
  if (!ANY_OF[key]) return null;
  const [any, fits = () => true] = ANY_OF[key];
  return [any, multiValues(key).map(([v]) => v).filter(v => v !== any && fits(v))];
}
const withAll = (key, chosen) => anyOf(key) && chosen.includes(anyOf(key)[0]) ? [...new Set([...chosen, ...anyOf(key)[1]])] : chosen;
function multiText(key, chosen) {
  if (anyOf(key) && chosen.includes(anyOf(key)[0])) chosen = chosen.filter(v => !anyOf(key)[1].includes(v));
  const names = multiValues(key).filter(([v]) => chosen.includes(v)).map(([, n]) => n.replace(/ \([^)]*\)$|: .*$|_/g, ""));
  return names.join(", ") || t("any");
}
function multi(i, key) {
  const chosen = withAll(key, (terms[i].m || {})[key] || []);
  return `<div class="cell"><span id="l${i}${key}">${t(key)}</span><details class="multi" data-i="${i}" data-m="${key}"><summary aria-labelledby="l${i}${key} s${i}${key}"><span id="s${i}${key}">${esc(multiText(key, chosen))}</span></summary><div class="panel">` +
    multiValues(key).map(([v, n]) => `${heading(key, v) ? `<b>${esc(heading(key, v))}</b>` : ""}<label><input type="checkbox" value="${esc(v)}" ${chosen.includes(v) ? "checked" : ""}> ${ital(n)}</label>`).join("") +
    `<button type="button" class="link" data-clear>${t("clear")}</button></div></details></div>`;
}
function chainRow(i) {
  const ch = terms[i].ch ??= {slots: [[]], mode: "order"}, many = ch.slots.length > 1;
  return `<div class="chain"><span class="mut">${t("clitics")}</span>` + ch.slots.map((x, n) =>
    `${n ? "<b>=</b>" : ""}<span class="slot"><details class="multi clit" data-i="${i}" data-s="${n}"><summary aria-label="${t("clitic")} ${n + 1}"><span>${esc(cliticText(x, lang, `${t("clitic")} ${n + 1}`))}</span></summary><div class="panel">${cliticPanel(x, lang)}<button type="button" class="link" data-clear>${t("clear")}</button></div></details>` +
    (many ? `<button type="button" class="x" data-rmclit="${i},${n}" aria-label="${t("remove")}: ${t("clitic")} ${n + 1}">×</button>` : "") + "</span>").join("") +
    (ch.slots.length < 8 ? `<button type="button" class="link" data-addclit="${i}">${t("addClitic")}</button>` : "") +
    `<label ${many || ch.slots[0].length ? "" : "hidden"}>${t("chain")} <select data-mode="${i}">${(many ? ["order", "adjacent", "whole", "any"] : ["order", "whole"]).map(m =>
      `<option value="${m}" ${m === ch.mode ? "selected" : ""}>${t(many || m !== "order" ? "mode_" + m : "mode_has")}</option>`).join("")}</select></label></div>`;
}
function drawTerms() {
  const field = (i, k, ph = "") => `<label>${t(k)}<input data-i="${i}" data-k="${k}" value="${esc(terms[i][k] || "")}" placeholder="${esc(ph)}" spellcheck="false"></label>`;
  const check = (i, k) => `<label><input type="checkbox" data-i="${i}" data-k="${k}" ${terms[i][k] ? "checked" : ""}> ${t(k)} <small class="mut">${t(k + "Hint")}</small></label>`;
  const own = (i, k) => `<label>${t(k)}<select data-i="${i}" data-k="${k}"><option value="">${t("any")}</option>${Object.entries(WV[k]).map(([v, n]) => `<option value="${v}" ${terms[i][k] === v ? "selected" : ""}>${esc(n[li()])}</option>`).join("")}</select></label>`;
  $("terms").innerHTML = terms.map((x, i) => `<fieldset class="term"><div class="termhead"><strong>${t("word")} ${i + 1}</strong>` +
    (i ? `<span class="dist">${t("dist")} <input type="number" min="1" max="200" data-i="${i}" data-k="min" value="${x.min || 1}" aria-label="min"> ${t("to")} <input type="number" min="1" max="200" data-i="${i}" data-k="max" value="${x.max || 3}" aria-label="max"></span>` : "") +
    (terms.length > 1 ? `<button type="button" class="link" data-rm="${i}">${t("remove")}</button>` : "") +
    `</div><div class="grid r3">${field(i, "lemma", "pai-")}${field(i, "form", "*anzi")}${field(i, "translit", "ši-pa-an-*")}</div><div class="row">${check(i, "loose")}</div>` +
    `<div class="grid r6">${MAIN.map(k => multi(i, k)).join("")}</div>` +
    `<div class="grid r6"><div class="group" role="group" aria-label="${t("script")}">${multi(i, "script")}${field(i, "sum", t("sumPh"))}${field(i, "akk", t("akkPh"))}${multi(i, "prep")}${multi(i, "poss")}</div><div class="signcell">${field(i, "sign", "an, KUR, 𒀭")}<details class="multi pick" data-p-sign="${i}"><summary aria-label="${t("pickSign")}" title="${t("pickSign")}"></summary><div class="panel"></div></details></div></div><div class="signs" data-signs="${i}" hidden></div><div class="row" data-kept="${i}" hidden>${check(i, "kept")}</div>` +
    `<div class="grid r6">${multi(i, "det")}${own(i, "place")}${multi(i, "plene")}${field(i, "tag", "PTCP.*.C")}</div>${chainRow(i)}</fieldset>`).join("");
  document.querySelectorAll("#terms .clit").forEach(cliticGroups);
  terms.forEach((_, i) => signHint(i));
  $("unitbox").hidden = $("orderbox").hidden = terms.length < 2;
  $("add").hidden = terms.length >= 5;
}
// the list of signs; drawn when it is opened
const foldSign = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ḫ/g, "h").replace(/[₀-₉]/g, c => c.charCodeAt(0) - 0x2080);
const signPrefs = {abc: false, row: false};
function drawPick(box) {
  box.querySelector(".panel").innerHTML = `<div class="row"><input type="search" data-sf placeholder="${t("filterSign")}" aria-label="${t("filterSign")}" spellcheck="false"><select data-ss aria-label="${t("order")}"><option value="">${t("byFreq")}</option><option value="1" ${signPrefs.abc ? "selected" : ""}>${t("byAbc")}</option></select><label><input type="checkbox" data-sr ${signPrefs.row ? "checked" : ""}> ${t("signRow")}</label></div><div class="signgrid"></div>`;
  fillPick(box);
  box.querySelector("[data-sf]").focus();
}
function fillPick(box) {
  const typed = box.querySelector("[data-sf]").value.trim().toLowerCase(), q = foldSign(typed), chosen = document.querySelector(`[data-i="${box.dataset.pSign}"][data-k="sign"]`).value;
  let list = info.signs;
  if (q) {
    const rank = x => x[0] === q || x[2].some(r => r.toLowerCase() === typed) ? 0 : Math.min(...x[3].split(" ").map(r => r === q ? 1 : r.startsWith(q) ? 2 : 3));
    list = list.map(x => [rank(x), x]).filter(x => x[0] < 3).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  }
  if (signPrefs.abc) list = [...list].sort((a, b) => foldSign(a[2][0]).replace("(", "").localeCompare(foldSign(b[2][0]).replace("(", "")));
  // the caption: the reading that fits the filter, then the commonest one
  const caption = r => [...new Set([q && (r.find(x => x.toLowerCase() === typed) || r.find(x => foldSign(x).startsWith(q))), ...r].filter(Boolean))].slice(0, 2).join(", ");
  box.querySelector(".signgrid").innerHTML = list.map(([s, n, r]) => `<button type="button" data-sign="${esc(s)}" class="${chosen.includes(s) ? "on" : ""}" title="${esc(r.join(", "))} · ${num(n)}"><b class="cu">${esc(s)}</b><small>${hx(caption(r))}</small></button>`).join("") || `<span class="mut">${t("noSign")}</span>`;
}
function pickSign(box, sign) {
  const field = document.querySelector(`[data-i="${box.dataset.pSign}"][data-k="sign"]`);
  // signs in a row are added to those chosen before, but not to a reading typed by hand
  field.value = signPrefs.row && !/\p{L}/u.test(field.value.replace(/[\u{12000}-\u{1254f}]/gu, "")) ? field.value.trim() + sign : sign;
  signHint(box.dataset.pSign);
  if (signPrefs.row) box.querySelectorAll("[data-sign]").forEach(b => b.classList.toggle("on", field.value.includes(b.dataset.sign)));
  else { box.open = false; box.querySelector("summary").focus(); }
}
document.addEventListener("click", e => {
  const b = e.target.closest("[data-sign]");
  if (b) pickSign(b.closest(".pick"), b.dataset.sign);
});
document.addEventListener("input", e => { if (e.target.matches("[data-sf]")) fillPick(e.target.closest(".pick")); });
document.addEventListener("keydown", e => {        // Enter in the filter takes the first sign instead of starting the search
  if (e.key !== "Enter" || !e.target.matches("[data-sf]")) return;
  e.preventDefault();
  const b = e.target.value.trim() && e.target.closest(".pick").querySelector("[data-sign]");
  if (b) b.click();
});
// under the field: which sign was meant and how it is read
async function signHint(i) {
  const box = document.querySelector(`[data-signs="${i}"]`), text = document.querySelector(`[data-i="${i}"][data-k="sign"]`).value.trim();
  document.querySelector(`[data-kept="${i}"]`).hidden = box.hidden = !text;
  if (!text) return;
  const me = box.dataset.text = text;
  try {
    const r = await api("signs", {text});
    if (box.dataset.text !== me) return;
    box.innerHTML = r.length ? r.map(x => `<span>` + x.readings.map(([s, rr]) => `<b class="cu">${esc(s)}</b> ${rr.map(hx).join(", ")}`).join(" <i>+</i> ") + "</span>").join("") : `<span class="mut">${t("noSign")}</span>`;
  } catch (e) { box.hidden = true; }
}
let signTimer;
document.addEventListener("input", e => {
  if (e.target.dataset && e.target.dataset.k === "sign") { clearTimeout(signTimer); signTimer = setTimeout(() => signHint(e.target.dataset.i), 200); }
});
function readTerms() {
  document.querySelectorAll("#terms [data-k]").forEach(e => { terms[e.dataset.i][e.dataset.k] = e.type === "checkbox" ? e.checked : e.value; });
  document.querySelectorAll("#terms .clit").forEach(e => { terms[e.dataset.i].ch.slots[e.dataset.s] = cliticLeaves(e); });
  document.querySelectorAll("#terms [data-mode]").forEach(e => { terms[e.dataset.mode].ch.mode = e.value; });
  document.querySelectorAll("#terms [data-m]").forEach(e => { (terms[e.dataset.i].m ??= {})[e.dataset.m] = [...e.querySelectorAll("input:checked")].map(x => x.value); });
}
const options = (id, list) => { const old = $(id).value; $(id).innerHTML = list.map(([v, n]) => `<option value="${esc(v)}">${esc(n)}</option>`).join(""); if (list.some(x => String(x[0]) === old)) $(id).value = old; };
function drawAll() {
  document.documentElement.lang = lang;
  document.title = "nešili — " + t("title"); $("title").innerHTML = "<i>nešili</i> " + esc(t("title"));
  $("langbtn").textContent = t("other"); $("helpbtn").textContent = t("help"); $("add").textContent = t("add");
  document.querySelectorAll("[data-t]").forEach(e => { e.textContent = t(e.dataset.t); });
  $("oursbox").title = t("useOursHint");
  options("unit", ["line", "clause", "para", "doc"].map(u => [u, t(u)]));
  options("order", [["corpus", t("corpus")], ["random", t("random")]]);
  options("context", [0, 1, 2, 5, 10].map(n => [n, n]));
  options("lang", [["", t("any")], ...info.langs.filter(x => x[0]).map(([l]) => [l, (WL[l] || [l, l])[li()]])]);
  const on = new Set([...document.querySelectorAll("#genres input:checked")].map(e => e.value));
  const size = Object.fromEntries(info.genres.map(g => [g[0], g]));
  $("genres").innerHTML = info.sections.filter(g => size[g[0]]).map(g => `<label><input type="checkbox" value="${g[0]}" ${on.has(g[0]) ? "checked" : ""}> ${esc(g[3 + li()])} <small>${num(size[g[0]][1])}</small></label>`).join("");
  const m = info.meta;
  $("foot").innerHTML = `${t("foot", {e: `<a href="https://doi.org/${esc(m.doi)}" target="_blank" rel="noopener">${esc(m.edition)}</a>`, w: num(m.words), r: num(m.readings), s: num(m.selected)})}${+m.hfr ? " " + t("footHfr", {g: ext("https://hethport.net/HFR/glossar.php", "HFR-Glossar")}) : ""} ${t("footTr", {g: ext("https://hethport.net/", "Hethitologie-Portal Mainz")})}${info.public ? " " + t("footPublic", {g: ext("https://github.com/kudkuda/hittite-corpus", t("code"))}) : ""}`;
  document.body.classList.toggle("public", !!info.public);
  $("help").innerHTML = HELP[lang].replace("{n}", num(info.export || 0)).replace(/<i>([^<]*\p{Lu}[^<]*)<\/i>/gu, (_, x) => hx(x.replace(/&[a-z]+;/g, "")));
  drawTerms();
  if (last) show(last);
}
function buildQuery() {
  readTerms();
  return {terms: terms.map(x => ({form: x.form, lemma: x.lemma, translit: x.translit, tag: x.tag, place: x.place, prep: x.m.prep, poss: x.m.poss, script: x.m.script, sign: x.sign, kept: !!(x.sign || "").trim() && x.kept, akk: x.akk, sum: x.sum, loose: x.loose, plene: x.m.plene, det: x.m.det, clitics: {slots: x.ch.slots.filter(s => s.length).map(s => cliticChoice(s)), mode: x.ch.mode}, min: x.min, max: x.max, feats: [...MAIN.map(k => x.m[k].filter(v => !VALSO.includes(v))).filter(v => v.length), ...x.m.vform.filter(v => VALSO.includes(v))]})),
    unit: $("unit").value, anyorder: $("anyorder").checked, restore: $("restore").checked, ours: $("ours").checked, genres: [...document.querySelectorAll("#genres input:checked")].map(e => e.value),
    cth: $("cth").value, doc: $("doc").value, lang: $("lang").value, attested: $("attested").checked, translated: $("translated").checked};
}
// levels of certainty make sense only if the query asks about the analysis
const byReading = () => query.terms.some(x => x.feats.length || x.clitics.slots.length || [x.lemma, x.tag].some(v => (v || "").trim()));
const lv = () => byReading() ? levels : [1];
const full = () => ({...query, levels: lv(), page, seed, order: $("order").value, context: $("context").value});
function fail(e) {
  if (e.message === "internal") e = new Error(t("internal"));
  if (e.message.startsWith("limit:")) e = new Error(t(e.message.replace(":", "_"), {n: num(info.export)}));
  $("status").innerHTML = `<span class="err">${esc(e.message === "empty" || e.message === "empty pattern" ? t("empty") : e.message.startsWith("sign: ") ? `${t("noSign")}: ${e.message.slice(6)}` : e.message)}</span>`;
}
async function run(fresh) {
  const me = ++serial;
  $("status").textContent = t("searching");
  if (fresh) { $("stats").hidden = true; }
  try {
    const r = await api("search", full());
    if (me !== serial) return;
    last = r; show(r);
  } catch (e) {
    if (me !== serial) return;
    last = null; $("results").innerHTML = $("levels").innerHTML = $("pager").innerHTML = ""; $("tools").hidden = $("stats").hidden = true;
    fail(e);
  }
}
// a tablet that the corpus holds twice: under which number and in which project
const copyName = (d, project, name) => `${name && d.doc !== name ? esc(d.doc) + " · " : ""}CTH ${d.cth} · ${esc(genre(d.genre))}${project && d.project ? ` (${esc(d.project)})` : ""}`;
// the other copies of the tablet: only named if they read the passage alike, else shown
function copiesHTML(h) {
  const same = h.also.filter(x => x.kind === "same"), other = h.also.filter(x => x.kind !== "same");
  const whole = x => `<button type="button" class="link" data-doc="${x.doc_id}">${t("whole")}</button>`;
  return other.map(x => `<div class="copy"><p class="mut">${t(x.kind === "reading" ? "otherReading" : "otherAnalysis")}: ${copyName(x, true, h.doc)} ${whole(x)}</p>${linesHTML(x.lines, x.ids)}</div>`).join("") +
    (same.length ? `<p class="copy mut">${t("also")}: ${same.map(x => `${copyName(x, true, h.doc)} ${whole(x)}`).join("; ")} – ${t("alsoSame")}</p>` : "");
}
function show(r) {
  const all = Object.values(r.counts).reduce((a, b) => a + b, 0);
  $("status").textContent = !all ? t("none") : !r.total ? t("noneLevel") : `${t("found")}: ${num(r.total)}` + (r.total < all ? ` ${t("of")} ${num(all)}` : "");
  if (query.terms.length > 1 && query.unit === "clause" || !query.restore && query.terms.some(x => x.place)) $("status").insertAdjacentHTML("beforeend", `<br><small class="mut">${t("clauseNote", {n: num(info.meta.clause_docs), m: num(info.meta.docs)})}</small>`);
  $("levels").innerHTML = all && byReading() ? [1, 2, 3, 4].map(l => `<label><input type="checkbox" value="${l}" ${levels.includes(l) ? "checked" : ""}> ${t("l" + l)} <span class="mut">${num(r.counts[l])}</span></label>`).join("") : "";
  $("tools").hidden = !r.total;
  $("results").innerHTML = r.hits.map(h => `<article class="hit"><div class="hithead"><strong>${esc(h.doc)}</strong><span>${copyName(h, h.also.length)}</span>` +
    (h.clauses.length ? "" : `<span class="mut">${t(h.lines.some(l => l.words.some(w => w.added)) ? "partClauses" : "noClauses")}</span>`) +
    (lv().length > 1 ? `<span class="mut">${t("l" + h.level)}</span>` : "") +
    `<button type="button" class="link" data-doc="${h.doc_id}">${t("whole")}</button><a href="https://hethport.net/TLHdig/tlh_xtx.php?d=${encodeURIComponent(h.doc).replace(/%20/g, "+")}" target="_blank" rel="noopener">TLHdig</a></div>${linesHTML(h.lines, h.ids, h.clauses)}${hitTranslation(h)}${copiesHTML(h)}</article>`).join("");
  $("pager").innerHTML = r.pages > 1 ? `<button type="button" class="link" data-p="${r.page - 1}" ${r.page < 2 ? "disabled" : ""}>${t("prev")}</button><span>${t("page")} ${num(r.page)} ${t("of")} ${num(r.pages)}</span><button type="button" class="link" data-p="${r.page + 1}" ${r.page >= r.pages ? "disabled" : ""}>${t("next")}</button>` : "";
}
const store = new Map();
// clauses: those with a word found; the others are pale. A bar stands at every clause boundary,
// marked <wbr> in the text between the words, see CLAUSE_MARK in parse.py
// a kolon of a critical edition: the translation and where it is from
const kolonHTML = k => `<p class="tr"><span lang="${esc(k.lang)}">${esc(k.text)}</span> ${ext(k.url, "CTH " + esc(k.cth), `${t("trNote", {n: k.n})}. ${k.cite}`)}</p>`;
const editionsHTML = list => $("showtr").checked && list.length ? `<p class="tr mut">${t("edition")}: ${list.map(([cth, url, cite]) => ext(url, "CTH " + esc(cth), cite)).join(", ")}</p>` : "";
// under a passage found: the translation of what is not pale
function hitTranslation(h) {
  if (!$("showtr").checked) return "";
  const shown = new Set(h.lines.flatMap(l => l.words).filter(w => h.clauses.length ? h.clauses.includes(w.cl) : h.ids.includes(w.id)).map(w => w.id));
  return h.tr.filter(k => k.words.some(w => shown.has(w))).map(kolonHTML).join("") || editionsHTML(h.editions);
}
function linesHTML(lines, ids = [], clauses = [], tr = []) {
  const all = lines.flatMap(l => l.words);
  // a text without clause marks: only the boundaries we restored divide it, so what is not pale may still be several clauses
  if (ids.length && !clauses.length && all.some(w => w.added)) {
    let part = 0;
    for (const w of all) w.cl = "part" + (part += w.added ? 1 : 0);
    clauses = all.filter(w => ids.includes(w.id)).map(w => w.cl);
  }
  const pale = cl => clauses.length && !clauses.includes(cl) ? "dim" : "";
  let n = 0;
  // what stands between two words: up to the first bar it belongs to the clause before, after the last bar to the next
  const between = (html, before, after) => {
    const s = html.split("<wbr>"), bar = `<span class="cb" title="${t("clauseEdge")}"></span>`;
    return s.map((x, i) => x.trim() && `<span class="pre ${s.length === 1 || i === 0 ? pale(before) : i === s.length - 1 ? pale(after) : pale()}">${x}</span>`).join(bar);
  };
  const g = $("gloss").checked, sg = ids.length && last ? last.signs : [];
  // the cuneiform of a word; the sign looked for is marked in the words found
  const cunei = w => {
    const alts = sg[ids.indexOf(w.id)] || [];
    if (!w.cu || !alts.length && !$("cunei").checked) return "";
    let s = esc(w.cu);
    const a = alts.find(x => s.includes(x));
    if (a) s = s.split(a).join(`<mark>${a}</mark>`);
    return `<span class="cu">${s}</span>`;
  };
  // html, pre and tail are built by our own converter from escaped text
  return lines.map(l => `<div class="tl"><span class="lab">${esc(l.label)}</span>` + l.words.map(w => {
    store.set(w.id, w);
    const last = all[n - 1]?.cl;
    n++;
    const f = w.read[0];
    const gl = f ? esc(f[1] || f[0]) + (f[2] ? ":" + tagged(f[2]) : "") + (f[4] ? "=" + tagged(f[4]) : "") + (w.read.length > 1 ? ` +${w.read.length - 1}` : "") : "";
    // no analysis in the corpus: the meaning of the logogram from the glossary, marked as ours
    const og = !f && w.own.length ? esc(w.own[0][1]) + (w.own.length > 1 ? ` +${w.own.length - 1}` : "") : "";
    return between(w.pre, w.pre.includes("<wbr>") || w.added ? last : w.cl, w.added ? last : w.cl) +
      (w.added ? `<span class="cb add" title="${t("addedEdge")}"></span>` : "") +
      `<button type="button" class="w l-${esc(w.lang)} r${w.rest} ${pale(w.cl)} ${ids.includes(w.id) ? "hitw" : ""}" data-w="${w.id}"><span class="f">${w.html}</span>${cunei(w)}${g && gl ? `<span class="g ${w.sel ? "" : "auto"} ${mine(w) ? "ed" : ""}" ${mine(w) ? `title="${t("ours")}"` : ""}>${gl}</span>` : g && og ? `<span class="g own" title="${t("ownGloss")}">${og}</span>` : ""}</button>`;
  }).join("") + between(l.tail, all[n - 1]?.cl ?? all[n]?.cl, all[n]?.cl) + "</div>" +
    ($("showtr").checked ? tr.filter(k => l.words.some(w => w.id === k.words[0])).map(kolonHTML).join("") : "")).join("");
}
const mine = w => !!w.edited;   // the analysis is not that of TLHdig
function showWord(w) {
  $("dlgbody").innerHTML = `<h2><span class="w"><span class="f">${w.html}</span></span></h2><p class="mut">${hx(w.form)}${w.derived ? ` (${t("derived")})` : ""} · ${esc((WL[w.lang] || [w.lang, w.lang])[li()])}</p>` +
    (w.read.length ? `<p>${w.ours && w.ours[0] !== "tag" ? t({draft: "oursDraft", auto: "oursAuto", copy: {form: "oursCopyForm", numeral: "oursCopyNumeral", enclitics: "oursCopyEnclitics"}[w.ours[2].split(",")[0]] || "oursCopy"}[w.ours[0]] || "ours") + (w.ours[0] === "copy" && w.ours[2].endsWith(",damaged") ? ". " + t("oursCopyDamaged") : "") : t(w.edited ? "ours" : w.sel ? "chosen" : "auto")}:</p><table>` + w.read.map(r => `<tr><td><strong>${hx(r[0])}</strong></td><td>${esc(r[1])}</td><td>${tagged(r[2])}${r[4] ? "=" + tagged(r[4]) : ""}</td><td class="mut">${r[5] ? t("cls") + " " + esc(r[5]) : ""}</td></tr>`).join("") + "</table>" + (w.ours ? `<p class="mut">${w.ours[0] === "tag" ? t("oursTag") + ". " : ""}${w.ours[1].length ? t("oursWas") + ": " + w.ours[1].map(r => `<strong>${hx(r[0])}</strong> ${esc(r[1])} ${esc(r[2])}${r[3] ? "=" + esc(r[3]) : ""}`).join("; ") : t("oursNone")}${w.ours[2] && w.ours[0] !== "copy" ? ". " + esc(w.ours[0] === "auto" ? t("auto_" + w.ours[2]) : w.ours[2]) : ""}</p>` : "") + (w.fix ? `<p class="mut">✎ ${t("oursFix")}.</p>` : "") + `<section id="dict"></section><details open><summary>${t("legend")}</summary>${legend([...new Set(w.read.flatMap(r => tagParts(r[2] + "=" + r[4])))])}</details>` : `<p>${t("noan")}</p>` + (w.fix ? `<p class="mut">✎ ${t("oursFix")}.</p>` : "") + (w.own.length ? `<p>${t("ownGloss")}:</p><table>` + w.own.map(([lemma, gloss, url]) => `<tr><td><strong>${ext(url, hx(lemma))}</strong></td><td>‘${esc(gloss)}’</td></tr>`).join("") + "</table>" : ""));
  if (!$("dlg").open) $("dlg").showModal();
  if (w.read.length) showDictionaries(w.id, $("dict"));
}
const ext = (url, text, title = "") => `<a href="${esc(url)}" ${title ? `title="${esc(title)}"` : ""} target="_blank" rel="noopener">${text}</a>`;
const KLOEKHORST = "https://hdl.handle.net/1887/11996";
async function showDictionaries(word, box) {
  let found;
  try { found = await api("dictionaries", {word, ours: $("ours").checked}); } catch { return; }     // the analysis is shown anyway
  if (!found.some(x => x.hfr.length || x.chd.length || x.kl.length)) {
    box.innerHTML = `<p class="mut">${t("noDict")}</p>`;
    return;
  }
  box.innerHTML = `<h3>${t("dicts")}</h3><table>` + found.filter(x => x.hfr.length || x.chd.length || x.kl.length).map(x => `<tr><td><strong>${hx(x.lemma)}</strong></td><td>` +
    x.hfr.map(([lemma, gloss, url, sure]) => `<div>HFR <small class="mut">(${t("hfrOnly")})</small>: ${ext(url, hx(lemma))} ‘${esc(gloss)}’${sure ? "" : ` <small class="mut">(${t("otherMeaning")})</small>`}</div>`).join("") +
    (x.chd.length ? `<div>CHD: ${x.chd.map(([name, head, page, url]) => page ? `${ext(url, hx(head))} (${t("chdPage", {v: name, n: page})})` : `${ext(url, t("volume", {v: name}))} <small class="mut">(${t("noHead")})</small>`).join("; ")}</div>` : "") +
    (x.kl.length ? `<div>Kloekhorst 2007: ${x.kl.map(([head, page]) => `${ext(info.kloekhorst ? `/kloekhorst.pdf#page=${page + info.kloekhorst.shift}` : KLOEKHORST, hx(head))} (${t("page_", {n: page})})`).join("; ")}${info.kloekhorst ? "" : ` <small class="mut local">(${t("noPdf")})</small>`}</div>` : "") + "</td></tr>").join("") + "</table>";
}
// "d:D" -> D, determinative; several signs in a row have no single kind
function readingCell(v) {
  const [st, r] = [v.slice(0, v.indexOf(":")), v.slice(v.indexOf(":") + 1)];
  return `${st === "a" ? `<i>${esc(r)}</i>` : st ? esc(r) : hx(r)} ${r.includes("-") ? "" : `<small class="mut">${t(!st && /\p{Lu}/u.test(r) && r === r.toUpperCase() ? "st_x" : "st_" + st)}</small>`}`;
}
async function stats(by = "", term = 0) {
  const sign = !!(query.terms[term].sign || "").trim();
  if (!by || by === "reading" && !sign) by = sign ? "reading" : "lemma";
  const box = $("stats"); box.hidden = false; box.textContent = t("searching");
  try {
    const r = await api("stats", {...query, levels: lv(), by, term});
    const keys = [...(sign ? ["reading"] : []), "lemma", "form", "translit", "tag", "cltag", "genre", "doc", "lang"], max = 500, g = by === "genre";
    const name = v => g ? genre(v) : by === "lang" ? (WL[v] || [v, v])[li()] : v || "–";
    box.innerHTML = `<div class="row"><label>${t("by")} <select id="sby">${keys.map(k => `<option value="${k}" ${k === by ? "selected" : ""}>${t("by" + k)}</option>`).join("")}</select></label>` +
      (query.terms.length > 1 ? `<label>${t("forWord")} <select id="sterm">${query.terms.map((_, i) => `<option value="${i}" ${i === term ? "selected" : ""}>${i + 1}</option>`).join("")}</select></label>` : "") +
      (by === "reading" ? `<small class="mut">${t("occ")}</small>` : "") + (["lemma", "tag", "cltag"].includes(by) ? `<small class="mut">${t("multi")}</small>` : "") + (r.rows.length > max ? `<small class="mut">${t("shown", {n: max, m: num(r.rows.length)})}</small>` : "") +
      `</div><div class="scroll"><table><tr><th></th><th class="num">${t("n")}</th>${g ? `<th class="num">${t("ipm")}</th>` : ""}<th class="num">${t("d")}</th></tr>` +
      r.rows.slice(0, max).map(([v, n, d]) => `<tr><td>${by === "reading" ? readingCell(v) : by === "tag" || by === "cltag" ? tagged(name(v)) : by === "lemma" ? hxLemma(name(v)) : by === "form" || by === "translit" ? hx(name(v)) : esc(name(v))}</td><td class="num">${num(n)}</td>${g ? `<td class="num">${num((1000 * n / r.sizes[v]).toFixed(2))}</td>` : ""}<td class="num">${num(d)}</td></tr>`).join("") + "</table></div>";
    const again = () => stats($("sby").value, $("sterm") ? +$("sterm").value : 0);
    $("sby").onchange = again; if ($("sterm")) $("sterm").onchange = again;
  } catch (e) { box.hidden = true; fail(e); }
}
const HELP = {
ru: `<ul><li><b>Лемма</b> – словарная форма: <code>pai-</code>, <code>halzai-</code>, <code>LUGAL</code>. Диакритику можно не писать: <code>hassu</code> найдёт <i>ḫaššu</i>. В остальных полях, если вы её ввели, она учитывается: <code>SA</code> найдёт и <i>ŠA</i>, и <i>ŠÀ</i>, а <code>ŠA</code> – только <i>ŠA</i>. <code>*</code> – любые знаки, <code>?</code> – один знак.</li>
<li>Для части речи, падежа, числа, лица, рода, времени и формы глагола, детерминатива, гетерограммы, аккадского предлога и plene можно отметить несколько вариантов: подойдёт любой из них. Разные признаки действуют вместе. Настоящее, прошедшее, повелительное, причастие, инфинитив, отглагольное имя и супин исключают друг друга и потому стоят в одном списке. Медиопассив и имперфектив с ними сочетаются: если они отмечены, они обязательны.</li>
<li><b>Форма</b> – слово в слитной записи, как в корпусе: <code>*anzi</code>. Корпус пишет <code>anta</code>, <code>tai</code>, <code>paizi</code>, но можно вводить и <code>anda</code>, <code>dai</code>, <code>paizzi</code>. Галочка <b>«форма в любом написании»</b> не различает двойные и одиночные буквы, <i>e</i> и <i>i</i>, <i>w</i> и <i>u</i>: <code>šipanti</code> найдёт и <i>ši-ip-pa-an-ti</i>. Она может слить и разные слова, диакритика при ней не учитывается. <b>Транслитерация</b> – по знакам: <code>ši-pa-an-*</code>.</li>
<li>Если в запросе есть заглавные буквы, регистр учитывается: так отличают шумерограммы и аккадограммы.</li>
<li><b>Аккадские предлоги</b> (<i>ŠA, A-NA, I-NA, IŠ-TU, IT-TI, QA-DU, AŠ-ŠUM, PA-NI, ŠA-PAL, TA</i>) здесь всегда отдельные слова, хотя в исходнике они то соединены со следующим словом, то нет. Сам предлог ищите полем «Аккадограмма» (<code>ŠA</code> или <code>sa</code>) или леммой (<code>ANA</code> найдёт и <i>A-NA</i>, и <i>ANA</i>). Слово при предлоге ищите признаком «С аккад. предлогом». В расстоянии предлог считается за слово, а место в клаузе у него общее с его словом.</li>
<li><b>Аккадские притяжательные суффиксы</b> в теге всегда записаны одинаково, после знака <code>_</code>: <code>_PPRO.1SG.GEN</code> (<i>-IA</i>), <code>_PPRO.2SG.M.GEN</code> (<i>-KA</i>), <code>_PPRO.2SG.F.GEN</code> (<i>-KI</i>), <code>_PPRO.3SG.M.GEN</code> (<i>-ŠU, -ŠÚ, -SÚ</i>), <code>_PPRO.3SG.F.GEN</code> (<i>-ŠA</i>), <code>_PPRO.1PL.GEN</code> (<i>-NI</i>), <code>_PPRO.2PL.M.GEN</code> (<i>-KU-NU</i>), <code>_PPRO.3PL.M.GEN</code> (<i>-ŠU-NU</i>), <code>_PPRO.3PL.F.GEN</code> (<i>-ŠI-NA</i>). В TLHdig суффикс записан по-разному или пропущен; здесь запись приведена к одной, а пропущенный суффикс дописан. Ищите тегом целиком, например <code>*_PPRO.3SG.M.GEN*</code> или <code>*_PPRO.*</code>, либо списком «С притяж. суффиксом». Словам, которые TLHdig оставил без разбора, составлен наш автоматический разбор: лемма и суффикс, без падежа; в карточке это сказано. Такие слова и слова без выбранного разбора показываются на уровнях «автоматические разборы», включите их под числом находок. Список находит все уровни сразу. <i>UTU-ŠI</i> «моё Солнце» считается словом с суффиксом <i>-IA</i>; <i>3-ŠU</i> «трижды», <i>EGIR-ŠU</i> «затем» и <i>KASKAL-NI</i> – нет.</li>
<li><b>Аккадограмма</b> и <b>шумерограмма</b> ищут части внутри слова: <code>LIM</code> найдёт <i>DINGIR-LIM</i>, а <code>*</code> – слово с любой шумерограммой или аккадограммой. Регистр здесь не важен. Составная шумерограмма – одно целое: <code>LUGAL</code> не найдёт <i>MUNUS.LUGAL</i>, а <code>*LUGAL*</code> найдёт.</li>
<li><b>Несколько слов:</b> добавьте слово и задайте расстояние. 1 – соседние слова. Лакуны в расстояние не входят.</li>
<li><b>Границы клауз</b> отмечены чертой. Бледным показаны клаузы, в которых нет найденных слов. Если у текста написано «клаузы не размечены», границ в корпусе нет и всё показано одинаково. С галочкой «восстанавливать пропущенные границы» бледным станет и там всё, что лежит за восстановленной границей; яркая часть при этом может состоять из нескольких клауз. Пунктиром подчёркнуты слова, целиком восстановленные издателями.</li>
<li><b>Клинописный знак.</b> Введите чтение (<code>an</code>, <code>KUR</code>) или сам знак (<code>𒀭</code>): найдутся все слова с этим знаком, как бы он ни читался. Стрелка справа открывает список всех знаков с отбором по чтению. Так, <code>an</code> найдёт и <i>an</i>, и <i>DINGIR</i>, и детерминатив <i>D</i>. Через дефис можно задать несколько знаков подряд: <code>na-at</code>. Если нужно одно определённое чтение, добавьте поле «Транслитерация». «Частоты» покажут, сколько раз знак прочитан тем или иным образом. Знаки взяты из записи строк клинописью в TLHdig. Она сама получена из транслитерации, поэтому варианты начертания знака в ней не различаются, а вид знака зависит от шрифта.</li>
<li><b>Восстановленные границы.</b> В TLHdig часть границ пропущена. Программа добавляет границу перед <i>nu</i>, <i>ta</i>, <i>šu</i>, перед <i>takku</i> «если» и перед словом с ваккернагелевской энклитикой, если сразу перед ним стоит финитный глагол. Такая черта пунктирная. Чтобы видеть и искать только границы самого корпуса, снимите галочку «восстанавливать пропущенные границы клауз». Граница добавляется, только если с правилом согласны все варианты разбора; для <i>takku</i> достаточно одного варианта «союз». Слово с нашим разбором идёт по нему. Правило действует и в текстах без разметки клауз. Оно находит там лишь часть границ, поэтому «в середине» для них не указывается, а поиск «в пределах клаузы» их не охватывает.</li>
<li><b>Место в клаузе</b> указано, если между словом и границей клаузы нет лакуны. Границы, пропущенные в TLHdig, могут его исказить. Клауза из одного слова – сразу первое и последнее. «В середине» – знаки есть с обеих сторон.</li>
<li><b>Энклитики.</b> В панели отметьте одну или несколько: подойдёт любая из отмеченных. Галочка у группы отмечает её целиком, например «ваккернагелевские» или «все объектные» местоимения. Кнопка «ещё энклитика» строит цепочку: <i>=wa(r) = местоимение = =kkan</i>. Справа выберите, могут ли между ними стоять другие. Ваккернагелевские здесь – <i>=(m)a</i>, <i>=man</i>, <i>=wa(r)</i>, местоимения, <i>=za</i> и локальные частицы. <i>=mu</i>, <i>=tta</i>, <i>=šmaš</i> часто размечены и как прямой, и как косвенный объект.</li>
<li><b>Plene</b> – отдельный знак гласного рядом со слогом с той же гласной: <i>ma-a-an</i>, <i>e-ep-zi</i>, <i>ki-i</i>. Начальное, внутреннее и конечное различаются по месту знака в записи, вместе с энклитиками: в <i>pa-ra-a-ma</i> оно внутреннее. Если слово обломано сразу у этого знака, оно найдётся только по «любое». Не считаются <i>ša-an</i>, глайд в <i>i-ia</i> и знак, восстановленный в лакуне.</li>
<li><b>Детерминатив</b> ищется в самом написании слова, разбор для этого не нужен; «любой детерминатив» найдёт все слова, у которых он есть: <code>URU</code> найдёт <i><sup>URU</sup>ḫa-at-tu-ša</i>, но не само слово <i>URU</i> «город». <i>LÚ.MEŠ</i> находится и по LÚ, и по MEŠ. Учтены и детерминативы, восстановленные издателями.</li>
<li><b>Гетерограмма</b> – слово записано шумерограммой или аккадограммой, какой именно, уточняют соседние поля. «Со слоговой частью» – есть и слоговая запись: <i>LUGAL-uš</i>, <i>LUGAL-ma</i>. «Только фонетическое написание» – наоборот, гетерограмм в слове нет: с леммой <code>ḫaššu-</code> найдёт <i>ḫa-aš-šu-uš</i>, но не <i>LUGAL-uš</i>. Детерминативы и цифры не считаются: <i><sup>URU</sup>ḫa-at-tu-ša</i> – фонетическое написание.</li>
<li><b>Уровни надёжности</b> под числом находок. «Разбор выбран» значит, что в корпусе отмечен подходящий вариант; проверял ли его человек, из файлов не видно. У остальных слов стоят автоматические варианты, они помечены «?».</li>
<li><b>✎ Разборы с нашими дополнениями.</b> С галкой (так по умолчанию) показано и ищется всё, что мы добавили к разборам TLHdig: наши исправления и выбор разбора по изданиям, кандидаты, перенесённые на слова без разбора, единая запись притяжательных суффиксов, разборы предлогов, значения логограмм из глоссария. По ним идут поиск, статистика и CSV, такие глоссы помечены ✎, а в окне слова видно, что было в TLHdig. Без галки корпус такой, как в TLHdig. Вторая настройка с ✎, восстановленные границы клауз, – тоже наше дополнение.</li>
<li><b>Язык слова</b> (в фильтрах) – язык, которым в корпусе помечен отрывок. Если разбор говорит другое, например лувийская форма стоит в хеттском тексте, учитывается разбор.</li>
<li>Значения под словами записаны по-немецки. Существительные и прилагательные в разметке не различаются. Синтаксической разметки в корпусе нет.</li>
<li>Наведите курсор на тег под словом, чтобы увидеть расшифровку. Нажмите на слово, чтобы увидеть все его разборы и сокращения. Источник расшифровок – <a href="https://hethport.net/TLHdig/annotation_abkrz.php" target="_blank" rel="noopener">список TLHdig</a>, перевод на русский наш.</li>
<li><b>Словари.</b> В окне слова есть ссылки на глоссарий HFR (Майнц) и на страницу Чикагского словаря (CHD). Глоссарий охватывает тексты праздничных ритуалов, топонимов в нём почти нет. Леммы в нём записаны иначе, поэтому статью подбирает программа – по написанию и значению. Если совпало только написание, это отмечено. В CHD пока есть слова только на L, M, N, P и Š; ссылка открывает PDF тома сразу на нужной странице. Файл L–N большой (42 МБ), и первый раз он открывается не сразу. Если у слова есть тёзки (<i>pai-</i> A и B), показаны все. Для словаря Клукхорста (диссертация 2007 года) указана страница. Ссылка ведёт на сайт Лейденского университета, откуда его можно скачать.<span class="local"> Если подключить скачанный файл командой <code>python3 hittite.py kloekhorst ФАЙЛ</code>, словарь будет открываться сразу на нужной странице.</span></li>
<li><b>Переводы</b> взяты из критических изданий Майнцского портала, выпущенных под свободной лицензией: часть праздничных ритуалов, гадания, письма, законы. Язык – тот, на котором сделано издание: английский, немецкий или итальянский. Под найденным местом стоит перевод колона издания, в который входит клауза; ссылка открывает это место в издании. Для молитв, мифов, заговоров и договоров лицензия не указана, поэтому дана только ссылка на издание. У большинства текстов перевода нет; галочка «только места с переводом» в фильтрах оставит те, где он есть. С текстом корпуса перевод сопоставила программа.</li>
<li class="site"><b>Ограничения сайта.</b> Сайтом пользуются многие одновременно, поэтому слишком широкий или слишком долгий запрос он не выполняет: уточните запрос или уменьшите расстояние между словами. Один запрос по одному слову проходит всегда. В CSV попадает не больше {n} результатов. Программа, установленная на свой компьютер, ищет и выгружает без ограничений, а словарь Клукхорста открывает сразу на нужной странице. <a href="https://github.com/kudkuda/hittite-corpus#readme" target="_blank" rel="noopener">Как её установить</a>.</li></ul>`,
en: `<ul><li><b>Lemma</b> is the citation form: <code>pai-</code>, <code>halzai-</code>, <code>LUGAL</code>. Diacritics are optional: <code>hassu</code> finds <i>ḫaššu</i>. In the other fields they count if you type them: <code>SA</code> finds both <i>ŠA</i> and <i>ŠÀ</i>, <code>ŠA</code> finds only <i>ŠA</i>. <code>*</code> is any text, <code>?</code> one character.</li>
<li>For part of speech, case, number, person, gender, tense and verb form, determinative, heterogram, Akkadian preposition and plene you may tick several values: any of them will do. Different features apply together. Present, past, imperative, participle, infinitive, verbal noun and supine exclude each other, so they share one list. Medio-passive and imperfective combine with them: if ticked, they are required.</li>
<li><b>Form</b> is the word in bound transcription, as in the corpus: <code>*anzi</code>. The corpus writes <code>anta</code>, <code>tai</code>, <code>paizi</code>, but you may type <code>anda</code>, <code>dai</code>, <code>paizzi</code> too. <b>“Form in any spelling”</b> ignores double letters and the difference of <i>e</i> and <i>i</i>, <i>w</i> and <i>u</i>: <code>šipanti</code> also finds <i>ši-ip-pa-an-ti</i>. It may join different words, and it ignores diacritics. <b>Transliteration</b> goes sign by sign: <code>ši-pa-an-*</code>.</li>
<li>If you type capitals, case matters. This separates Sumerograms and Akkadograms.</li>
<li><b>Akkadian prepositions</b> (<i>ŠA, A-NA, I-NA, IŠ-TU, IT-TI, QA-DU, AŠ-ŠUM, PA-NI, ŠA-PAL, TA</i>) are always words of their own here, although the source sometimes joins them to the next word. Find the preposition with the Akkadogram field (<code>ŠA</code> or <code>sa</code>) or by lemma (<code>ANA</code> finds both <i>A-NA</i> and <i>ANA</i>). Find the word it governs with “With Akk. preposition”. A preposition counts as a word in distances and shares the place in the clause with its word.</li>
<li><b>Akkadian possessive suffixes</b> are always written in the same way in the tag, after <code>_</code>: <code>_PPRO.1SG.GEN</code> (<i>-IA</i>), <code>_PPRO.2SG.M.GEN</code> (<i>-KA</i>), <code>_PPRO.2SG.F.GEN</code> (<i>-KI</i>), <code>_PPRO.3SG.M.GEN</code> (<i>-ŠU, -ŠÚ, -SÚ</i>), <code>_PPRO.3SG.F.GEN</code> (<i>-ŠA</i>), <code>_PPRO.1PL.GEN</code> (<i>-NI</i>), <code>_PPRO.2PL.M.GEN</code> (<i>-KU-NU</i>), <code>_PPRO.3PL.M.GEN</code> (<i>-ŠU-NU</i>), <code>_PPRO.3PL.F.GEN</code> (<i>-ŠI-NA</i>). TLHdig writes the suffix in several ways or leaves it out; here it is brought to one form, and a missing suffix is added. Search with the whole tag, for example <code>*_PPRO.3SG.M.GEN*</code> or <code>*_PPRO.*</code>, or with the list “With Akk. possessive”. Words that TLHdig leaves without analysis have an automatic analysis of ours: the lemma and the suffix, no case; the word card says so. These words, and words with no selected analysis, appear on the levels of automatic analyses: switch them on under the number of hits. The list finds all levels at once. <i>UTU-ŠI</i> ‘My Sun’ counts as a word with <i>-IA</i>; <i>3-ŠU</i> ‘three times’, <i>EGIR-ŠU</i> ‘afterwards’ and <i>KASKAL-NI</i> do not.</li>
<li><b>Akkadogram</b> and <b>Sumerogram</b> look inside words: <code>LIM</code> finds <i>DINGIR-LIM</i>, and <code>*</code> finds a word with any Sumerogram or Akkadogram. Case does not matter there. A compound is one Sumerogram: <code>LUGAL</code> does not find <i>MUNUS.LUGAL</i>, <code>*LUGAL*</code> does.</li>
<li><b>Several words:</b> add a word and set the distance. 1 means adjacent. Lacunae do not count.</li>
<li><b>Clause boundaries</b> are shown by a bar. Clauses without a word found are pale. “Clauses not marked” means the corpus has no boundaries for that text, so all of it looks the same. With “restore missing clause boundaries” ticked, whatever lies beyond a restored boundary turns pale there too; the rest may still be several clauses. A dotted underline marks words wholly restored by the editors.</li>
<li><b>Cuneiform sign.</b> Type a reading (<code>an</code>, <code>KUR</code>) or the sign itself (<code>𒀭</code>): you get every word with this sign, whatever its reading. The arrow on the right opens a list of all the signs. So <code>an</code> finds <i>an</i>, <i>DINGIR</i> and the determinative <i>D</i>. A hyphen joins signs that follow each other: <code>na-at</code>. For one particular reading add the Transliteration field. “Frequencies” tell how often the sign has each reading. The signs come from the cuneiform lines in TLHdig. Those are themselves made from the transliteration, so they do not tell variant forms of a sign apart, and the shape you see depends on the font.</li>
<li><b>Restored boundaries.</b> TLHdig leaves some boundaries out. The program adds one before <i>nu</i>, <i>ta</i>, <i>šu</i>, before <i>takku</i> ‘if’, and before a word with a Wackernagel enclitic that stands right after a finite verb. Such a bar is dashed. To see and search only the boundaries of the corpus itself, untick “restore missing clause boundaries”. A boundary is added only if all candidate analyses agree with the rule; for <i>takku</i> one candidate as the conjunction is enough. A word with our own analysis goes by it. The rule also works in texts without clause marks. It finds only some of the boundaries there, so “in the middle” is not given for them and “within a clause” leaves them out.</li>
<li><b>Place in clause</b> is given if there is no lacuna between the word and the clause boundary. Boundaries missing in TLHdig can make it wrong. The only word of a clause is both first and last. “In the middle” means there are signs on both sides.</li>
<li><b>Enclitics.</b> Tick one or more in the panel: any of them will do. Ticking a group takes all of it, for example “Wackernagel” or “all objects” among the pronouns. “Another enclitic” builds a chain: <i>=wa(r) = pronoun = =kkan</i>. Choose on the right whether others may stand between. Wackernagel here means <i>=(m)a</i>, <i>=man</i>, <i>=wa(r)</i>, the pronouns, <i>=za</i> and the local particles. <i>=mu</i>, <i>=tta</i>, <i>=šmaš</i> are often annotated both as direct and as indirect object.</li>
<li><b>Plene</b> is a separate vowel sign next to a syllable with the same vowel: <i>ma-a-an</i>, <i>e-ep-zi</i>, <i>ki-i</i>. Beginning, inside and end go by the place of the sign in the written word with its enclitics: in <i>pa-ra-a-ma</i> it is inside. A word broken off right at that sign is found only by “any”. Not counted: <i>ša-an</i>, the glide in <i>i-ia</i>, and a sign restored in a lacuna.</li>
<li><b>Determinative</b> is looked for in the writing of the word, so no analysis is needed; “any determinative” finds every word that has one: <code>URU</code> finds <i><sup>URU</sup>ḫa-at-tu-ša</i> but not the word <i>URU</i> ‘town’ itself. <i>LÚ.MEŠ</i> is found both by LÚ and by MEŠ. Determinatives restored by the editors count too.</li>
<li><b>Heterogram</b>: the word is written with a Sumerogram or Akkadogram; the fields next to it say which one. “With a syllabic part” means there is syllabic writing too: <i>LUGAL-uš</i>, <i>LUGAL-ma</i>. “Phonetic writing only” is the opposite, a word with no heterogram: with the lemma <code>ḫaššu-</code> it finds <i>ḫa-aš-šu-uš</i>, but not <i>LUGAL-uš</i>. Determinatives and digits do not count: <i><sup>URU</sup>ḫa-at-tu-ša</i> is phonetic writing.</li>
<li><b>Levels of certainty</b> stand under the number of hits. “Analysis selected” means the corpus marks a matching reading; the files do not say whether a person checked it. Other words carry automatic candidates, marked “?”.</li>
<li><b>✎ Use updated glosses.</b> Checked, as it is at first, the page shows and searches all that we added to the analyses of TLHdig: our corrections and the analyses selected from the editions, the candidates copied to words without analysis, the uniform tags of possessive suffixes, the analyses of prepositions, the meanings of logograms from the glossary. The search, the statistics and the CSV go by them, such glosses are marked ✎, and the window of the word shows what TLHdig has there. Unchecked, the corpus is as TLHdig has it. The other option marked ✎, restored clause boundaries, is also an addition of ours.</li>
<li><b>Word language</b> (in the filters) is the language the corpus gives for the passage. If the analysis says otherwise, for example for a Luwian form in a Hittite text, the analysis counts.</li>
<li>The meanings under the words are in German. The annotation does not separate nouns from adjectives. The corpus has no syntactic annotation.</li>
<li>Point at a tag under a word to see what it means. Click a word to see all its readings and abbreviations. The explanations come from <a href="https://hethport.net/TLHdig/annotation_abkrz.php" target="_blank" rel="noopener">the TLHdig list</a>.</li>
<li><b>Dictionaries.</b> The window of a word links to the HFR glossary (Mainz) and to the page of the Chicago Hittite Dictionary (CHD). The glossary covers the festival rituals and has hardly any place names. Its lemmas are written differently, so the program picks the entry by spelling and meaning. If only the spelling agrees, it says so. So far the CHD has only the words in L, M, N, P and Š; the link opens the PDF of the volume at the right page. The file L–N is large (42 MB), so the first time takes a while. If a word has namesakes (<i>pai-</i> A and B), all are shown. For Kloekhorst’s dictionary (the thesis of 2007) the page is given. The link goes to Leiden University, where you can download it.<span class="local"> Connect the file with <code>python3 hittite.py kloekhorst FILE</code>, and the dictionary will open at the right page.</span></li>
<li><b>Translations</b> come from the critical editions of the Mainz portal that have a free licence: some of the festival rituals, divination, letters, the laws. They are in the language of the edition: English, German or Italian. Under a passage you see the translation of the colon of the edition that the clause belongs to; the link opens this place in the edition. Prayers, myths, incantation rituals and treaties state no licence, so there is only a link to the edition. Most texts have no translation; “only passages with a translation” in the filters keeps those that have one. The program matched the translations with the corpus.</li>
<li class="site"><b>Limits of the site.</b> Many people use the site at once, so it refuses a query that is too wide or takes too long: narrow it or make the distance between the words smaller. A query for one word always goes through. A CSV holds up to {n} hits. The program installed on your own computer searches and exports without limits, and opens Kloekhorst’s dictionary at the right page. <a href="https://github.com/kudkuda/hittite-corpus#readme" target="_blank" rel="noopener">How to install it</a>.</li></ul>`};

$("form").onsubmit = e => { e.preventDefault(); query = buildQuery(); page = 1; seed = 1 + Math.floor(Math.random() * 1e6); run(true); };
$("add").onclick = () => { readTerms(); terms.push({min: 1, max: 3}); drawTerms(); };
$("reset").onclick = () => { terms = [{}]; $("cth").value = $("doc").value = $("lang").value = ""; $("attested").checked = $("translated").checked = $("anyorder").checked = false; document.querySelectorAll("#genres input").forEach(e => { e.checked = false; }); drawTerms(); };
$("terms").onclick = e => {
  const d = e.target.dataset;
  if (d.addclit !== undefined) {
    e.stopPropagation();
    readTerms();
    const n = terms[d.addclit].ch.slots.push([]) - 1;
    drawTerms();
    document.querySelector(`.clit[data-i="${d.addclit}"][data-s="${n}"]`).open = true;
    return;
  }
  if (d.rmclit) {
    e.stopPropagation();
    readTerms();
    const [i, n] = d.rmclit.split(",");
    terms[i].ch.slots.splice(n, 1);
    if (terms[i].ch.slots.length < 2 && terms[i].ch.mode !== "whole") terms[i].ch.mode = "order";
    drawTerms();
    return;
  } const i = e.target.dataset.rm; if (i !== undefined) { readTerms(); terms.splice(+i, 1); drawTerms(); } };
$("terms").addEventListener("change", e => {
  const box = e.target.closest(".multi");
  if (box && box.matches(".pick")) {
    if (e.target.matches("[data-ss]")) { signPrefs.abc = !!e.target.value; fillPick(box); }
    if (e.target.matches("[data-sr]")) signPrefs.row = e.target.checked;
  } else if (box && box.matches(".clit")) {
    const g = e.target.dataset.g;
    if (g) inGroup(g).forEach(k => { box.querySelector(`input[value="${k}"]`).checked = e.target.checked; });
    cliticAny(box, e.target.value === "ANY");
    clitChanged(box);
  } else if (box) {
    const group = anyOf(box.dataset.m);
    if (group) {
      const [any, all] = group, tick = v => [...box.querySelectorAll("input")].find(x => x.value === v);
      if (e.target.value === any) all.forEach(v => { tick(v).checked = e.target.checked; });
      else if (all.includes(e.target.value)) tick(any).checked = all.every(v => tick(v).checked);
    }
    box.querySelector("summary span").textContent = multiText(box.dataset.m, [...box.querySelectorAll("input:checked")].map(x => x.value));
  }
});
function clitChanged(box) {
  cliticGroups(box);
  const on = cliticLeaves(box);
  box.querySelector("summary span").textContent = cliticText(on, lang, `${t("clitic")} ${+box.dataset.s + 1}`);
  const mode = document.querySelector(`[data-mode="${box.dataset.i}"]`);
  if (on.length) mode.parentElement.hidden = false;
}
// keep an open panel inside the window
document.addEventListener("toggle", e => {
  if (!e.target.matches || !e.target.matches(".multi[open]")) return;
  if (e.target.matches(".pick")) drawPick(e.target);
  const p = e.target.querySelector(".panel");
  p.style.left = "0";
  const over = p.getBoundingClientRect().right - document.documentElement.clientWidth + 8;
  if (over > 0) p.style.left = -over + "px";
}, true);
const closePanels = except => document.querySelectorAll(".multi[open]").forEach(d => { if (d !== except) d.open = false; });
document.addEventListener("click", e => {
  const box = e.target.closest(".multi");
  if (e.target.matches("[data-clear]")) {
    box.querySelectorAll("input").forEach(x => { x.checked = false; });
    if (box.matches(".clit")) clitChanged(box);
    else box.querySelector("summary span").textContent = t("any");
  }
  closePanels(box);
});
document.addEventListener("keydown", e => {
  const box = document.querySelector(".multi[open]");
  if (e.key === "Escape" && box) { box.open = false; box.querySelector("summary").focus(); }
});
$("levels").onchange = () => { const v = [...document.querySelectorAll("#levels input:checked")].map(e => +e.value); levels = v.length ? v : [1]; page = 1; $("stats").hidden = true; run(); };
$("pager").onclick = e => { if (e.target.dataset.p) { page = +e.target.dataset.p; run().then(() => $("status").scrollIntoView()); } };
$("order").onchange = $("context").onchange = () => { if (query && last) { page = 1; run(); } };
$("restore").onchange = () => { if (query && last) { query.restore = $("restore").checked; page = 1; run(); } };
$("ours").onchange = () => { if (query && last) { query.ours = $("ours").checked; page = 1; $("stats").hidden = true; run(); } };
$("cunei").onchange = $("gloss").onchange = $("showtr").onchange = () => { if (last) show(last); };
$("statsbtn").onclick = () => { $("stats").hidden ? stats() : ($("stats").hidden = true); };
$("csv").onclick = async () => {
  try {
    const r = await fetch("/api/export?q=" + encodeURIComponent(JSON.stringify({...query, levels: lv()})));
    if (!r.ok) throw new Error((await r.json()).error);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await r.blob()); a.download = "hittite.csv"; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  } catch (e) { fail(e); }
};
$("langbtn").onclick = () => { readTerms(); lang = lang === "ru" ? "en" : "ru"; localStorage.setItem("lang", lang); $("stats").hidden = true; drawAll(); };
$("helpbtn").onclick = () => { $("help").hidden = !$("help").hidden; };
$("dlgx").onclick = () => $("dlg").close();
$("dlg").onclick = e => { if (e.target === $("dlg")) $("dlg").close(); };
document.addEventListener("pointerover", e => tip(e.target.closest("[data-tag]")));
document.addEventListener("scroll", () => tip(null), true);
document.addEventListener("click", async e => {
  const w = e.target.closest("[data-w]"), d = e.target.closest("[data-doc]");
  if (w) showWord(store.get(+w.dataset.w));
  else if (d) {
    try {
      const r = await api("document", {id: +d.dataset.doc, restore: query.restore, ours: query.ours});
      $("dlgbody").innerHTML = `<h2>${esc(r.doc)}</h2><p class="mut">CTH ${r.cth} · ${esc(genre(r.genre))}</p>${editionsHTML(r.editions)}${linesHTML(r.lines, [], [], r.tr)}`;
      $("dlg").showModal(); $("dlg").scrollTop = 0;
    } catch (x) { fail(x); }
  }
});
fetch("/api/info").then(r => r.json()).then(i => { info = i; drawAll(); $("status").textContent = ""; });
