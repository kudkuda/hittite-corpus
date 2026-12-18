"use strict";
// Morphological tags: tag -> [Russian, English]. The English text of TAGS is the list
// "Abbreviations (Morphological Glossing)", https://hethport.net/TLHdig/annotation_abkrz.php; the Russian is ours.
const TAGS = {
 DN:["имя божества","divine name"],GN:["географическое название","geographical name"],PN:["личное имя","personal name"],
 SBST:["существительное","substantive"],ADJ:["прилагательное","adjective"],ADJG:["генитивное прилагательное","genitival adjective"],VB:["глагол","verb"],NUM:["числительное","numeral"],
 CNJ:["союз (без уточнения)","conjunction (unspecified)"],PREP:["предлог","preposition"],POSP:["послелог","postposition"],ADV:["наречие","adverb(ial)"],PREV:["преверб","preverb"],
 PRO:["местоимение (без уточнения)","pronoun (unspecified)"],DEM:["указательное местоимение (без уточнения)","demonstrative pronoun (unspecified)"],PTC:["частица (без уточнения)","particle (unspecified)"],
 INTJ:["междометие","interjection"],RLT:["релятор","relator"],
 NOM:["именительный падеж","nominative"],ACC:["винительный падеж","accusative"],"N/A":["именительный или винительный падеж","nominative/accusative"],VOC:["звательный падеж","vocative"],
 GEN:["родительный падеж","genitive"],GENunh:["родительный падеж без главного слова","genitive unheaded"],DAT:["дательный падеж","dative"],LOC:["местный падеж","locative"],"D/L":["дательно-местный падеж","dative/locative"],
 ALL:["аллатив","allative"],ABL:["аблатив","ablative"],INS:["инструменталис","instrumental"],ERG:["эргатив","ergative"],ESS:["эссив","essive"],OBL:["косвенный падеж","oblique"],
 INDCL:["неизменяемое","indeclinable"],UNIV:["универсальная форма","universal (form)"],
 PL:["множественное число","plural"],SG:["единственное число","singular"],COLL:["собирательное","collective"],
 M:["мужской род","masculine"],F:["женский род","feminine"],N:["средний род","neuter"],C:["общий род","common gender"],
 "1SG":["1-е лицо единственного числа","first person singular"],"2SG":["2-е лицо единственного числа","second person singular"],"3SG":["3-е лицо единственного числа","third person singular"],
 "1PL":["1-е лицо множественного числа","first person plural"],"2PL":["2-е лицо множественного числа","second person plural"],"3PL":["3-е лицо множественного числа","third person plural"],
 PRS:["настоящее-будущее время","present"],PST:["прошедшее время","past"],IMPF:["имперфектив","imperfective"],IMP:["повелительное наклонение","imperative"],
 MP:["медиопассив","medio-passive"],ACT:["актив","active"],PTCP:["причастие","participle"],VBN:["отглагольное имя","verbal noun"],SUP:["супин","supine"],
 DEM1:["указательное местоимение kā- «этот» (при говорящем)","demonstrative pronoun kā- (speaker reference)"],"DEM2/3":["указательное местоимение apā- «тот» (при адресате, анафорическое)","demonstrative pronoun apā- (addressee reference, anaphoric)"],
 DEM3:["указательное местоимение aši (3-е лицо, дальний дейксис, пренебрежительное)","demonstrative pronoun aši (3rd person reference, distal, pejorative)"],DEMadv:["указательное местоимение в роли наречия","demonstrative pronoun 1, 2 and 3 with adverbial function"],
 PPRO:["анафорическое местоимение, энклитика","anaphoric pronoun (enclitic, 3rd, 4th and 5th position of particle chain)"],PPROa:["ударное личное местоимение","accented personal pronoun"],POSS:["притяжательное местоимение, энклитика","enclitic possessive pronoun"],
 INT:["вопросительное местоимение","interrogative pronoun"],INTadv:["вопросительное наречие","interrogative adverbial"],INDFany:["неопределённое местоимение kuiški «кто-нибудь»","indefinite pronoun (kuiški)"],
 QUANall:["квантор «весь»: dapiya-, dapiyant-, ḫumant-","quantifier (dapiya-, dapiyant- and ḫumant-)"],QUANcar:["количественное числительное","cardinal numbers"],QUANdist:["разделительное числительное","distributive numbers"],
 QUANevr:["квантор kuišša «каждый»","quantifier (kuišša)"],QUANfrac:["дробь","fractions"],QUANmul:["кратное числительное","multiplicatives"],QUANord:["порядковое числительное","ordinals"],
 REL:["относительное местоимение","relative pronoun"],RELadv:["относительное местоимение в роли наречия","relative pronoun with adverbial function"],
 IRR:["частица ирреалиса man","irrealis particle (man)"],QUOT:["цитативная частица =wa(r)","quotative particle (-wa(r))"],REF1:["частица kāšā, указывает на говорящего","speaker reference particle (kāšā)"],REF2:["частица kāšma, kāšātta, указывает на адресата","addressee reference particle (kāšma, kāšātta)"],
 REFL:["рефлексивная частица =za","reflexive particle (-za)"],OBPst:["локальная частица =(a)šta, «через»","‘Ortsbezugspartikel’ -(a)šta ‘trans’"],OBPk:["локальная частица =kkan, «центр»","‘Ortsbezugspartikel’ -kkan ‘center’"],OBPs:["локальная частица =ššan, «на»","‘Ortsbezugspartikel’ -ššan ‘on’"],
 OBPp:["локальная частица =(a)pa, «к, назад»","‘Ortsbezugspartikel’ -(a)pa ‘to, back’"],OBPn:["локальная частица =(a)n, «в»","‘Ortsbezugspartikel’ -(a)n ‘in’"],
 CNJadd:["присоединительный союз =(y)a «и, также, даже»; аккадографические U, -MA","additive conjunction Hittite -(y)a ‘and, also, even’, Akkadographic U and -MA"],CNJctr:["противительный союз =(m)a","contrastive conjunction -(m)a (switch reference)"],CNJdisj:["разделительный союз =(k)ku; аккадографическое LŪ","disjunctive conjunction Hittite -(k)ku, Akkadographic LŪ"],
 CONNn:["связка предложений nu","sentence connector nu (same reference)"],CONNs:["связка предложений šu","sentence connector šu (same reference)"],CONNt:["связка предложений ta","sentence connector ta (same reference)"],
 FNL:["слоговая запись части основы","part of stem rendered syllabically"],STF:["форма основы","stemform"],UNM:["окончание не выписано (у логограмм)","unmarked (in logograms)"],ABBR:["сокращение","abbreviation"],
 STV:["статив","stative"],SPRO:["суффигированное местоимение","suffixed pronoun"]};
// Tags that occur in the corpus but are missing from that list; both texts are ours.
const OWN_TAGS = {
 PNm:["мужское имя","male name"],PNf:["женское имя","female name"],ABS:["абсолютив (хурритский)","absolutive (Hurrian)"],FOC:["фокусная частица =pat","focus particle -pat"],NEG:["отрицание","negation"],INF:["инфинитив","infinitive"],
 HITT:["хеттская форма","Hittite form"],HURR:["хурритская форма","Hurrian form"],LUW:["лувийская форма","Luwian form"],PAL:["палайская форма","Palaic form"],HATT:["хаттская форма","Hattic form"],AKK:["аккадская форма","Akkadian form"],
 "A/I":["аблатив или инструменталис","ablative/instrumental"],"DAT/ACC":["дательный или винительный падеж","dative/accusative"],
 INDadv:["неопределённое местоимение в роли наречия","indefinite pronoun with adverbial function"],INDoth:["неопределённое местоимение damai- «другой»","indefinite pronoun (damai-)"],INDFevr:["квантор kuišša «каждый»","quantifier (kuišša)"],
 OBP:["локальная частица (без уточнения)","local particle (unspecified)"],CONNa:["связка предложений a- (лувийская, палайская)","sentence connector a- (Luwian, Palaic)"],
 "…":["падеж выражен аккадским предлогом перед словом","case expressed by the Akkadographic preposition before the word"]};
const TAG_PART = /[^\s.=|:_(){}→+?!]+/g;

// [Russian or English text, is it ours] or undefined
function tagInfo(tag, i) {
  const own = !Object.hasOwn(TAGS, tag);
  const x = own ? Object.hasOwn(OWN_TAGS, tag) && OWN_TAGS[tag] : TAGS[tag];
  return x ? [x[i], own] : undefined;
}
// [tag, text] for every known tag inside an analysis such as "PTCP.NOM.SG.C=CNJctr"
function tagParts(analysis) {
  return [...new Set(analysis.replace(/FNL\([^)]*\)/g, "FNL").match(TAG_PART) || [])].filter(x => tagInfo(x, 0));
}
