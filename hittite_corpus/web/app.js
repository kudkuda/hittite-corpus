"use strict";
const T = {
ru: {title:"Хеттский корпус с поиском: слова, формы, знаки", other:"English",
 word:"Слово", remove:"убрать", add:"+ ещё слово", within:"Искать в пределах", anyorder:"в любом порядке",
 clause:"клаузы", line:"строки", para:"абзаца", doc:"текста",
 filters:"Фильтры: жанр, номер CTH, табличка, язык", cth:"CTH", docname:"Табличка", lang:"Язык слова", attested:"без полностью восстановленных слов",
 search:"Искать", reset:"очистить", order:"Порядок", corpus:"по каталогу", random:"случайный", context:"Соседние строки", glosses:"показывать глоссы (значение и форма)",
 showtr:"показывать переводы", translated:"только места с переводом", trNote:"Перевод издания; колон {n}", edition:"Критическое издание на сайте HPM (перевод есть не у всех фрагментов)",
 also:"та же табличка в корпусе ещё раз", alsoSame:"текст и разбор те же", otherReading:"Другое чтение", otherAnalysis:"Другой разбор",
 stats:"Частоты", csv:"Скачать CSV", form:"Форма", lemma:"Лемма", pos:"Часть речи", translit:"Транслитерация", tag:"Тег целиком",
 case:"Падеж", number:"Число", gender:"Род", person:"Лицо", vform:"Время, форма глагола", sumPh:"LUGAL, * – любая", akkPh:"ŠA, * – любая", vOne:"Подойдёт любое из отмеченных", vAlso:"И при этом обязательно", det:"Детерминатив",
 sign:"Клинописный знак", pickSign:"выбрать знак из списка", filterSign:"отбор по чтению: an, kur, gur4", byFreq:"по частоте", byAbc:"по алфавиту", signRow:"несколько знаков подряд", kept:"знак сохранился", keptHint:"не считать знаки, восстановленные в скобках", cunei:"показывать клинопись", noSign:"такого чтения или знака нет", restore:"✎ восстанавливать пропущенные границы клауз", partClauses:"клаузы размечены частично", addedEdge:"граница клаузы: в TLHdig её нет, восстановлена программой", noClauses:"клаузы не размечены", clauseEdge:"граница клаузы", place:"Место в клаузе", prep:"С аккад. предлогом", poss:"С притяж. суффиксом", script:"Гетерограмма", anyDet:"любой детерминатив", akk:"Аккадограмма", sum:"Шумерограмма", ownTag:"нет в списке TLHdig, расшифровка наша", legend:"Сокращения", clitics:"Энклитики", clitic:"энклитика", addClitic:"+ ещё энклитика", chain:"цепочка", mode_has:"среди энклитик слова есть такая", mode_order:"в этом порядке, между ними могут быть другие", mode_adjacent:"именно подряд", mode_whole:"это вся цепочка, других нет", mode_any:"порядок не важен", loose:"не различать варианты написания", looseHint:"<i>pp</i> = <i>p</i>, <i>e</i> = <i>i</i>, <i>w</i> = <i>u</i>", qLoose:"Без галки форму нужно вводить так, как она записана в корпусе: <code>šipanti</code> не найдёт <i>ši-ip-pa-an-ti</i> (<code>šippanti</code>). Сглажены только привычки записи: вместо <code>anta</code>, <code>tai</code>, <code>paizi</code> корпуса можно вводить <code>anda</code>, <code>dai</code>, <code>paizzi</code>. С галкой не различаются двойные и одиночные буквы, <i>e</i> и <i>i</i>, <i>w</i> и <i>u</i>, а диакритика не учитывается. Так могут слиться и разные слова.", what:"что это значит", plene:"Plene", clear:"снять всё", dist:"расстояние от предыдущего слова: от", to:"до", any:"—",
 found:"Найдено", of:"из", page:"Страница", prev:"← назад", next:"вперёд →", none:"Ничего не найдено.", noneLevel:"С отмеченными уровнями ничего нет. Отметьте другие уровни ниже.", searching:"Ищу…", empty:"Заполните хотя бы одно поле у каждого слова.",
 l1:"разбор выбран", l2:"выбрано несколько, подходит часть", l3:"не выбран, но подходят все варианты", l4:"не выбран, подходит часть вариантов",
 clauseNote:"Границы клауз размечены только в {n} текстах из {m}: остальные в этом поиске не участвуют.",
 whole:"весь текст", by:"Группировать", forWord:"для слова", n:"Вхождений", d:"Текстов", ipm:"На 1000 слов", shown:"показаны первые {n} из {m}", multi:"Слово с несколькими подходящими разборами учтено в каждой строке.",
 byreading:"по чтениям знака", occ:"Считаются вхождения знака: в одном слове их может быть несколько", st_:"слоговое", st_x:"заглавными, без пометы в TLHdig", st_s:"шумерограмма", st_a:"аккадограмма", st_d:"детерминатив", st_n:"число", bylemma:"по лемме", byform:"по форме", bytranslit:"по написанию", bytag:"по разбору", bycltag:"по энклитикам", bygenre:"по жанру", bydoc:"по тексту", bylang:"по языку",
 chosen:"Разбор выбран в TLHdig", ours:"Разбор наш, не из TLHdig", oursDraft:"Разбор наш, не из TLHdig (черновик, не утверждён)", useOurs:"✎ разборы с нашими дополнениями", qOurs:"Глоссы взяты из TLHdig. С галкой (так по умолчанию) к ним добавлены наши: исправления и разборы для части слов, которые в TLHdig оставлены без разбора. Наши глоссы помечены ✎, по ним идут поиск, статистика и CSV; в окне слова по-прежнему видно, что стоит в TLHdig. Без галки показан только TLHdig.", qRestore:"В TLHdig часть границ клауз пропущена. С галкой (так по умолчанию) программа добавляет границу перед <i>nu</i>, <i>ta</i>, <i>šu</i>, перед <i>takku</i> «если» и перед словом с ваккернагелевской энклитикой, если сразу перед ним стоит финитный глагол. Такая черта пунктирная, поиск её учитывает. Без галки показаны и ищутся только границы TLHdig.", oursNone:"В TLHdig разбора нет", oursAuto:"Разбор наш, составлен автоматически: слово и притяжательный суффикс, падеж и энклитики не определены", oursTag:"Притяжательный суффикс в теге записан по нашему правилу", oursCopy:"В TLHdig у этого слова разбора нет. Кандидаты взяты у того же написания в других местах корпуса, выбор не сделан", oursCopyForm:"В TLHdig у этого слова разбора нет. Кандидаты взяты у других написаний той же словоформы, выбор не сделан", oursCopyNumeral:"В TLHdig у этого числительного разбора нет. Разбор взят у того же числа в других местах корпуса", oursCopyEnclitics:"В TLHdig у этого слова разбора нет. Кандидаты собраны из разборов того же слова без -pát и разборов этой энклитики в других местах корпуса, выбор не сделан", oursCopyDamaged:"Слово повреждено или восстановлено издателями", oursMark:"Гетерограмма помечена нами: в TLHdig эти заглавные стоят без пометы шумерограммы или аккадограммы", oursFix:"У нас есть разбор этого слова, которого нет в TLHdig: включите «✎ разборы с нашими дополнениями»", oursMarkDraft:"Гетерограмма помечена нами (черновик, не утверждён): в TLHdig эти заглавные стоят без пометы", auto_twin:"Лемма взята у того же написания с разбором в другом месте корпуса", auto_hfr:"Лемма взята из HFR-Glossar", auto_spelling:"Леммы нет ни в корпусе, ни в глоссарии: стоит написание", oursWas:"В TLHdig", auto:"Автоматические варианты, выбор не сделан", noan:"Разбора в TLHdig нет", ownGloss:"значение логограммы по HFR-Glossar: подставлено программой, в TLHdig его нет", derived:"форма восстановлена программой", cls:"тип", texts:"текстов",
 dicts:"Словари", noDict:"В словарях такой леммы не нашлось.", page_:"с. {n}", noPdf:"свой PDF можно подключить: см. README", otherMeaning:"написание то же, значение другое: проверьте", hfrOnly:"только праздничные ритуалы", volume:"том {v}", chdPage:"{v}, с. {n}", noHead:"статьи с таким заголовком нет в нашем указателе",
 foot:"Данные: {e}, CC BY 4.0. Слов: {w}, с разбором: {r}, из них разбор выбран: {s}.", footHfr:"Глоссарий: {g}, CC BY-SA 4.0.", footTr:"Переводы: {g}, CC BY-SA 4.0.",
 footPublic:"Корпус TLHdig составили G. Müller, D. Prechel, E. Rieken, D. Schwemer. Программа добавила от себя: границы клауз там, где они не размечены; связную запись слова (<i>appa</i> для <i>a-ap-pa</i>) там, где корпус её не даёт; разбивку клинописных строк на слова; разборы с пометой ✎, исправленные или дополненные нами. Сайт не сохраняет IP-адреса и не использует cookie. {g}", code:"Код программы и сообщения об ошибках",
 limit_rows:"Слишком много результатов. Уточните запрос или уменьшите расстояние между словами. Программа, установленная на свой компьютер, ищет без ограничений.", limit_time:"Запрос выполняется слишком долго. Уточните его. Программа, установленная на свой компьютер, ищет без ограничений.", limit_export:"На сайте можно скачать не больше {n} результатов. Уточните запрос или установите программу на свой компьютер.", limit_rate:"Слишком много запросов подряд. Подождите немного.", limit_busy:"Сайт сейчас занят. Повторите запрос через несколько секунд.", internal:"Ошибка в программе. Запрос не выполнен."},
en: {title:"Searchable Hittite corpus: words, forms, signs", other:"Русский",
 word:"Word", remove:"remove", add:"+ another word", within:"Search within", anyorder:"in any order",
 clause:"a clause", line:"a line", para:"a paragraph", doc:"a text",
 filters:"Filters: genre, CTH number, tablet, language", cth:"CTH", docname:"Tablet", lang:"Word language", attested:"skip fully restored words",
 search:"Search", reset:"clear", order:"Order", corpus:"catalogue", random:"random", context:"Extra lines", glosses:"show glosses (meaning and form)",
 showtr:"show translations", translated:"only passages with a translation", trNote:"Translation of the edition; colon {n}", edition:"Critical edition at HPM (some fragments have no translation)",
 also:"the same tablet once more in the corpus", alsoSame:"same text and analysis", otherReading:"Another reading", otherAnalysis:"Another analysis",
 stats:"Frequencies", csv:"Download CSV", form:"Form", lemma:"Lemma", pos:"Part of speech", translit:"Transliteration", tag:"Whole tag",
 case:"Case", number:"Number", gender:"Gender", person:"Person", vform:"Tense, verb form", sumPh:"LUGAL, * for any", akkPh:"ŠA, * for any", vOne:"Any of those ticked", vAlso:"And in addition", det:"Determinative",
 sign:"Cuneiform sign", pickSign:"choose a sign from the list", filterSign:"filter by reading: an, kur, gur4", byFreq:"by frequency", byAbc:"alphabetically", signRow:"several signs in a row", kept:"sign preserved", keptHint:"leave out signs restored in brackets", cunei:"show cuneiform", noSign:"no such reading or sign", restore:"✎ restore missing clause boundaries", partClauses:"clauses marked in part", addedEdge:"clause boundary: not in TLHdig, restored by this program", noClauses:"clauses not marked", clauseEdge:"clause boundary", place:"Place in clause", prep:"With Akk. preposition", poss:"With Akk. possessive", script:"Heterogram", anyDet:"any determinative", akk:"Akkadogram", sum:"Sumerogram", ownTag:"not in the TLHdig list, our explanation", legend:"Abbreviations", clitics:"Enclitics", clitic:"enclitic", addClitic:"+ another enclitic", chain:"chain", mode_has:"the word has it among its enclitics", mode_order:"in this order, others may stand between", mode_adjacent:"directly one after another", mode_whole:"this is the whole chain", mode_any:"in any order", loose:"ignore spelling variants", looseHint:"<i>pp</i> = <i>p</i>, <i>e</i> = <i>i</i>, <i>w</i> = <i>u</i>", qLoose:"Unchecked, the form must be as the corpus writes it: <code>šipanti</code> does not find <i>ši-ip-pa-an-ti</i> (<code>šippanti</code>). Only the habits of transcription are evened out: for <code>anta</code>, <code>tai</code>, <code>paizi</code> of the corpus you may type <code>anda</code>, <code>dai</code>, <code>paizzi</code>. Checked, single and double letters, <i>e</i> and <i>i</i>, <i>w</i> and <i>u</i> count as the same, and diacritics are ignored. This may join different words.", what:"what this means", plene:"Plene", clear:"clear", dist:"distance from the previous word: from", to:"to", any:"—",
 found:"Found", of:"of", page:"Page", prev:"← previous", next:"next →", none:"Nothing found.", noneLevel:"Nothing at the ticked levels. Tick other levels below.", searching:"Searching…", empty:"Fill in at least one field for every word.",
 l1:"analysis selected", l2:"several selected, some match", l3:"not selected, but all candidates match", l4:"not selected, some candidates match",
 clauseNote:"Clause boundaries are marked in {n} of {m} texts only: the others are left out of this search.",
 whole:"whole text", by:"Group", forWord:"for word", n:"Hits", d:"Texts", ipm:"Per 1000 words", shown:"first {n} of {m} shown", multi:"A word with several matching readings is counted in each row.",
 byreading:"by reading of the sign", occ:"Occurrences of the sign are counted: a word may have several", st_:"syllabic", st_x:"in capitals, kind not marked in TLHdig", st_s:"Sumerogram", st_a:"Akkadogram", st_d:"determinative", st_n:"number", bylemma:"by lemma", byform:"by form", bytranslit:"by spelling", bytag:"by analysis", bycltag:"by enclitics", bygenre:"by genre", bydoc:"by text", bylang:"by language",
 chosen:"Analysis selected in TLHdig", ours:"Our analysis, not from TLHdig", oursDraft:"Our analysis, not from TLHdig (a draft, not approved)", useOurs:"✎ use updated glosses", qOurs:"Glosses come from TLHdig. Checked (the default), the page adds our own on top of them: our corrections, and analyses for some of the words that TLHdig leaves unanalysed. Our glosses are marked ✎ and are used in the search, the statistics and the CSV; the word window still shows what TLHdig has. Unchecked, the page shows TLHdig alone.", qRestore:"TLHdig leaves some clause boundaries out. Checked (the default), the program adds one before <i>nu</i>, <i>ta</i>, <i>šu</i>, before <i>takku</i> ‘if’, and before a word with a Wackernagel enclitic that stands right after a finite verb. Such a bar is dashed, and the search goes by it. Unchecked, only the boundaries of TLHdig are shown and searched.", oursNone:"TLHdig has no analysis", oursAuto:"Our analysis, made automatically: the word and the possessive suffix; case and enclitics are not determined", oursTag:"The possessive suffix in the tag is written by our rule", oursCopy:"TLHdig has no analysis of this word. The candidates are those of the same spelling elsewhere in the corpus, none selected", oursCopyForm:"TLHdig has no analysis of this word. The candidates are those of other spellings of the same word form, none selected", oursCopyNumeral:"TLHdig has no analysis of this numeral. The analysis is that of the same number elsewhere in the corpus", oursCopyEnclitics:"TLHdig has no analysis of this word. The candidates are put together from the analyses of the same word without -pát and of this enclitic elsewhere in the corpus, none selected", oursCopyDamaged:"The word is damaged or restored by the editors", oursMark:"The logogram is marked by us: TLHdig has these capitals without the mark of a Sumerogram or Akkadogram", oursFix:"We have an analysis of this word that TLHdig does not have: check “✎ use updated glosses”", oursMarkDraft:"The logogram is marked by us (a draft, not approved): TLHdig has these capitals without the mark", auto_twin:"The lemma is that of the same spelling analysed elsewhere in the corpus", auto_hfr:"The lemma is from HFR-Glossar", auto_spelling:"Neither the corpus nor the glossary has a lemma: the spelling stands for it", oursWas:"TLHdig has", auto:"Automatic candidates, none selected", noan:"No analysis in TLHdig", ownGloss:"meaning of the logogram from the HFR glossary: added by this program, not in TLHdig", derived:"form restored by the program", cls:"class", texts:"texts",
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
const qmark = k => `<button type="button" class="q" data-q="${k}" aria-label="${t("what")}" aria-expanded="false">?</button>`;
// a small window with an explanation, next to the ? that opens it
function pop(btn) {
  const box = $("pop"), was = document.querySelector(".q[aria-expanded=true]");
  if (was) was.setAttribute("aria-expanded", "false");
  box.hidden = !btn || btn === was;
  if (box.hidden) return;
  btn.setAttribute("aria-expanded", "true");
  box.innerHTML = t(btn.dataset.q);
  const r = btn.getBoundingClientRect(), w = box.offsetWidth, h = box.offsetHeight;
  box.style.left = Math.max(8, Math.min(r.left, innerWidth - w - 8)) + scrollX + "px";
  box.style.top = (r.bottom + h + 8 > innerHeight && r.top - h - 6 > 0 ? r.top - h - 6 : r.bottom + 6) + scrollY + "px";
}
function drawTerms() {
  const field = (i, k, ph = "") => `<label>${t(k)}<input data-i="${i}" data-k="${k}" value="${esc(terms[i][k] || "")}" placeholder="${esc(ph)}" spellcheck="false"></label>`;
  const check = (i, k) => `<span class="opt"><label><input type="checkbox" data-i="${i}" data-k="${k}" ${terms[i][k] ? "checked" : ""}> ${t(k)} <small class="mut">${t(k + "Hint")}</small></label>${k === "loose" ? qmark("qLoose") : ""}</span>`;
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
  $("langbtn").textContent = t("other"); $("add").textContent = t("add");
  document.querySelectorAll("[data-t]").forEach(e => { e.textContent = t(e.dataset.t); });
  document.querySelectorAll("#form > .row .q").forEach(e => e.setAttribute("aria-label", t("what")));
  $("pop").hidden = true;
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
$("dlgx").onclick = () => $("dlg").close();
$("dlg").onclick = e => { if (e.target === $("dlg")) $("dlg").close(); };
document.addEventListener("pointerover", e => tip(e.target.closest("[data-tag]")));
document.addEventListener("click", e => { if (!e.target.closest("#pop")) pop(e.target.closest(".q")); });
document.addEventListener("keydown", e => { if (e.key === "Escape") pop(null); });
addEventListener("resize", () => pop(null));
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
