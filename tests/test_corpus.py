"""python3 -m unittest discover tests      (needs no downloaded corpus)"""
import contextlib
import io
import json
import os
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import unicodedata
import unittest
import urllib.error
import urllib.request
import zipfile
from types import SimpleNamespace
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hittite_corpus import build, corrections, dictionary, editions, writing  # noqa: E402
from hittite_corpus.clitics import chains, fits, kinds  # noqa: E402
from hittite_corpus.journal import Journal, describe, read, report, trouble  # noqa: E402
from hittite_corpus.morph import bound, features, form_query, lemma_keys, loose, parse_record, plene, readings, spelling  # noqa: E402
from hittite_corpus.parse import SIGNS, parse  # noqa: E402
from hittite_corpus.search import Corpus, Limits, QueryError, tablet_names  # noqa: E402
from hittite_corpus.server import Guard, make_server  # noqa: E402

HALZAI = "ḫalz=ai-@rufen@{ a → 3SG.PRS} { b → 2SG.IMP}@II.6@"
XML = """<?xml version="1.0" encoding="UTF-8"?><AOxml xmlns:AO="http://x/" ><AOHeader><docID>Test 1</docID></AOHeader>
<body><div1><text><AO:Manuscripts><AO:TxtPubl nr="€1">Test 1a</AO:TxtPubl></AO:Manuscripts>
<lb lnr="{€1} obv. 1" lg="Hit"/><clb id="1" lg="Hit"/>
<w trans="nu" mrp0sel=" 1" mrp1="nu@@CONNn@@">nu</w> <w trans="LUGALuš" mrp0sel="1a" mrp1="LUGAL@König@{ a → NOM.SG.C} { b → ACC.PL.C}@1@"><sGr>LUGAL</sGr>-uš</w>
<w trans="ḫalzai" mrp0sel="" mrp1="HALZ">ḫal-<del_in/>za-a-i</w>
<lb lnr="{€1} obv. 2" lg="Hit"/><w>x x<del_fin/></w> <clb id="2" lg="Hit"/><w trans="naš" mrp0sel=" 1b" mrp1="n=aš@@{ a → CONNn=PPRO.3SG.C.NOM} { b → CONNn=PPRO.3PL.C.ACC}@@">na-aš</w>
<w trans="ḫalzai" mrp0sel="1a" mrp1="HALZ">ḫal-za-a-i</w><note n="1" c="&lt;b&gt;"/></text></div1></body></AOxml>""".replace("HALZ", HALZAI)


EDITIONS = [dict(cth="1.1", url="https://x/p?xst=1", cite="A. Nonym", lang="de", kola=[[3, "Und der König ruft."], [4, "Er ruft."]],
                 lines=[["Test 1", "(Frg. 1) obv. 1", [[3, "nu" + "lugalus" + "halzai"]]], ["Test 1", "obv. 2", [[3, "xx"], [4, "nashalzai"]]]]),
            dict(cth="2", url="https://x/2", cite="B", tablets=["Test 1a", "KUB 1.1"])]


class Morph(unittest.TestCase):
    def test_selector(self):
        rd, sel = readings({1: HALZAI}, "1a ")
        self.assertTrue(sel)
        self.assertEqual([r.tag for r in rd], ["3SG.PRS"])
        rd, sel = readings({1: HALZAI}, "")
        self.assertFalse(sel)
        self.assertEqual(len(rd), 2)

    def test_clitic_choice(self):
        raw = "É@Haus@{a → NOM.SG} {b → ACC.SG}@28@ += aš@{ R → PPRO.3SG.C.NOM} { S → PPRO.3PL.C.ACC}@@"
        rd, _ = readings({1: raw}, "1bS")
        self.assertEqual([(r.tag, r.cltag) for r in rd], [("ACC.SG", "PPRO.3PL.C.ACC")])
        self.assertEqual(len(readings({1: raw}, "")[0]), 4)

    def test_shifted_tag_and_marks(self):
        base, _ = parse_record("② Ⓐ katta@unten@@ ADV@")
        self.assertEqual((base[0][1].lemma, base[0][1].tag), ("katta", "ADV"))
        self.assertIsNone(parse_record("①@@@@"))

    def test_connective_chain(self):
        r = readings({1: "nu=wa=za@@CONNn=QUOT=REFL@@"}, "1")[0][0]
        self.assertEqual((r.lemma, r.tag, r.cltag), ("nu", "CONNn", "QUOT=REFL"))
        self.assertLessEqual({"pos:CONN", "clitic:QUOT", "clitic:REFL"}, features(r))

    def test_features(self):
        def f(tag):
            return features(parse_record(f"a@b@{tag}@1@")[0][0][1])
        self.assertLessEqual({"pos:V", "person:3", "number:SG", "tense:PRS", "verbform:FIN"}, f("3SG.PRS"))
        self.assertLessEqual({"pos:V", "verbform:PTCP", "case:NOM", "gender:C"}, f("PTCP.NOM.SG.C"))
        self.assertLessEqual({"pos:NAME", "type:DN", "case:GEN", "writing:UNM"}, f("DN.GEN.SG(UNM)"))
        self.assertLessEqual({"pos:N", "case:D/L", "number:SG"}, f("…:D/L.SG"))
        self.assertNotIn("pos:V", f("NOM.SG.C"))
        self.assertNotIn("clitic:ANY", f("NOM.SG.C"))
        self.assertLessEqual({"clitic:ANY", "clitic:POSS", "case:D/L"}, f("…:D/L.SG_bei:ADV=POSS.3SG.D/L"))

    def test_bound(self):
        for t, f in {"ḫal-za-a-i": "ḫalzai", "da-a-i": "tai", "pa-iz-zi": "paizi", "ú-et": "wet", "LUGAL-uš": "LUGALuš",
                     "A-NA DINGIR-LIM-ia": "A-NA DINGIR-LIMia", "x-an": "%-an", "pí〈〈pí〉〉-an": "pian"}.items():
            self.assertEqual(bound(t), f)

    def test_form_query(self):
        for q, f in {"anda": "anta", "dai": "tai", "paizzi": "paizi", "awan": "auan", "uwanzi": "uanzi", "uezzi": "wezi",
                     "watar": "watar", "aniyanzi": "anianzi", "LUGALuš": "LUGALuš", "*anda?": "*anta?",
                     "āppa": "appa", "ēšzi": "ešzi", "kī": "ki", "kūn": "kun"}.items():   # the source writes no length
            self.assertEqual(form_query(q), f)

    def test_spelling_of_pasted_text(self):
        # ḫ may arrive as h with a separate breve, š as s with a separate caron
        self.assertEqual(spelling(unicodedata.normalize("NFD", "ḫaššu")), spelling("ḫaššu"))
        self.assertEqual(spelling(unicodedata.normalize("NFD", "ḪA")), "HA")

    def test_loose(self):
        for a, b in (("šipanti", "šippanti"), ("peran", "piran"), ("wezi", "uizi"), ("paizzi", "paizi")):
            self.assertEqual(loose(a), loose(b))
        self.assertNotEqual(loose("anta"), loose("anti"))
        self.assertEqual(loose("SIG₅anza"), "SIG5anza")

    def test_plene(self):
        for t in ("ma-a-an", "e-ep-zi", "ki-i", "da-a-i", "ku-u-uš", "pé-e-ra-an", "ú-uk", "SIG₅-a-an", "LUGAL-u-uš"):
            self.assertTrue(plene(t), t)
        for t in ("ša-an", "i-ia-an-zi", "LUGAL-i", "pa-iz-zi", "ku-i-ša", "A-NA", "ú-wa-an-zi", "ḫal-za-i", "a-pí-ia",
                  "ta a-ap"[:4], "É-a", "nu"):
            self.assertFalse(plene(t), t)

        def restored(body):
            return parse(f'<t><lb lnr="1"/><w>{body}</w></t>'.encode())[0].words[0]["plene"]
        for t, p in {"a-aš-šu-uš": 1, "e-ep-zi": 1, "ma-a-an": 2, "ki-i": 4, "pa-ra-a": 4, "pa-ra-a-ma": 2, "a-a": 5,
                     "pé-e-ra-a": 6, "a-a-an-da": 3, "-a-an": 2, "nu": 0}.items():
            self.assertEqual(plene(t), p, t)
        self.assertEqual(restored("pa-ra-a<del_in/>"), 8)
        self.assertEqual(restored("pa-ra-a-<del_in/>"), 2)
        self.assertEqual(restored("<del_fin/>a-an"), 8)
        self.assertEqual(restored("<del_in/>pa<del_fin/>-ra-a"), 4)
        self.assertEqual(restored("<d>UR<del_fin/>U</d>a-an"), 1)
        self.assertEqual(restored("a-aš-<del_in/>"), 1)
        self.assertTrue(restored("ma-a-<del_in/>an<del_fin/>"))
        self.assertFalse(restored("<d>D</d>ma-<del_in/>a<del_fin/>-an"))

    def test_clitic_kinds(self):
        self.assertEqual(kinds("PPRO.3SG.C.ACC"), {"ANY", "WACK", "PPRO", "PPRO:ACC", "PPRO:3SG.C.ACC"})
        self.assertEqual(kinds("PPRO.3SG.D/L"), {"ANY", "WACK", "PPRO", "PPRO:DAT", "PPRO:3SG.DAT"})
        self.assertLessEqual({"PPRO:1PL.ACC", "PPRO:1PL.DAT"}, kinds("PPRO.1PL.DAT/ACC"))
        self.assertEqual(kinds("POSS.3SG.ACC.SG.N"), {"ANY", "POSS", "POSS:3SG"})
        self.assertEqual(kinds("OPBk"), {"ANY", "WACK", "OBP", "OBPk"})
        self.assertEqual(kinds("CNJadd"), {"ANY", "CNJadd"})

    def test_clitic_chain(self):
        c, = chains("CONNn", "QUOT=PPRO.3SG.C.ACC=OBPk")

        def f(mode, *slots):
            return fits(c, [frozenset(s.split(",")) for s in slots], mode)
        self.assertTrue(f("order", "QUOT", "OBPk"))
        self.assertFalse(f("order", "OBPk", "QUOT"))
        self.assertTrue(f("any", "OBPk", "QUOT"))
        self.assertFalse(f("any", "OBPk", "OBPk"))
        self.assertFalse(f("adjacent", "QUOT", "OBPk"))
        self.assertTrue(f("adjacent", "PPRO:ACC", "OBPs,OBPk"))
        self.assertFalse(f("whole", "PPRO:ACC", "OBPk"))
        self.assertTrue(f("whole", "QUOT", "PPRO", "OBP"))
        self.assertEqual(list(chains("bei:ADV=POSS.3SG.D/L", "FOC")), [["POSS.3SG.D/L", "FOC"]])

    def test_lemma_keys(self):
        self.assertEqual(lemma_keys("pai-/pā-"), {"pai", "pa"})
        self.assertEqual(lemma_keys("iye/a-"), {"iye", "iya"})
        self.assertEqual(lemma_keys("ḫalz=ai-"), {"halzai"})


class Files(unittest.TestCase):
    def test_parse(self):
        doc, ok = parse(XML.encode())
        self.assertTrue(ok)
        self.assertEqual(doc.name, "Test 1")
        self.assertEqual([w["form"] for w in doc.words], ["nu", "LUGALuš", "ḫalzai", "naš", "ḫalzai"])
        self.assertEqual([w["restored"] for w in doc.words], [0, 0, 1, 0, 0])
        self.assertNotEqual(doc.words[2]["clause"], doc.words[3]["clause"])
        # "[" left open at the end of a line (KBo 5.13 Vs. I 10′) does not make the next lines restored
        body = ('<lb lnr="1"/><w>na-an</w> <w><del_in/></w><lb lnr="2"/><w>na-an</w> <w>pa-it</w>'
                '<lb lnr="3"/><w>nu</w><lb lnr="4"/><w>e-eš-t<del_in/>a</w> <w>m<del_fin/>a-an</w> <w>nu</w>'
                '<lb lnr="5"/><w><del_in/>nu</w><lb lnr="6"/><w>pa-i<del_fin/>t</w> <w>nu</w>')
        doc, _ = parse(XML.replace(XML[XML.index("<lb"):XML.index("</text>")], body).encode())
        self.assertEqual([w["restored"] for w in doc.words], [0, 0, 0, 0, 1, 1, 0, 2, 1, 0])
        # the restoration is seen to go on into the next bracket: the line between is restored too
        # (KBo 24.116+ Rs. III 32); not if that line shows signs that are on the tablet
        for between, restored in (("<w>nu</w>", 2), ("<w><laes_in/>nu<laes_fin/></w>", 0), ("<w>x</w> <w>nu</w>", 0)):
            body = (f'<lb lnr="1"/><w>še-er</w> <w><del_in/>da-a-i</w><lb lnr="2"/>{between}'
                    '<lb lnr="3"/><w>zi-i<del_fin/>k-ke-ez-zi</w>')
            doc, _ = parse(XML.replace(XML[XML.index("<lb"):XML.index("</text>")], body).encode())
            self.assertEqual([w["restored"] for w in doc.words if w["form"] != "x"][-2:], [restored, 1], between)
        # "]" as the first sign of a later line is the lost left edge of that line
        body = '<lb lnr="1"/><w>na-an</w> <w><del_in/></w><lb lnr="2"/><w>nu</w><lb lnr="3"/><w><del_fin/>x</w> <w>nu</w>'
        doc, _ = parse(XML.replace(XML[XML.index("<lb"):XML.index("</text>")], body).encode())
        self.assertEqual(doc.words[1]["restored"], 0)
        # the text ends before any other bracket
        body = '<lb lnr="1"/><w>na-an</w> <w><del_in/></w><lb lnr="2"/><w>nu</w><lb lnr="3"/><w>nu</w>'
        doc, _ = parse(XML.replace(XML[XML.index("<lb"):XML.index("</text>")], body).encode())
        self.assertEqual([w["restored"] for w in doc.words], [0, 0, 0])
        self.assertEqual(len(doc.lines), 3)

    def places(self, body):
        doc, _ = parse(f'<t><lb lnr="1" lg="Hit"/>{body}</t>'.encode())
        return [(w["form"], w["place"]) for w in doc.words]

    def test_place(self):
        nu, an, pai = ('<w trans="%s">%s</w>' % (x, x) for x in ("nu", "an", "pai"))
        self.assertEqual(self.places(f"<clb/>{nu} {an} {pai}<clb/>{nu}<clb/>"),
                         [("nu", 1), ("an", 4), ("pai", 2), ("nu", 3)])
        # text before the first mark and after the last one: the edge is unknown
        self.assertEqual(self.places(f"{nu} {an}<clb/>{nu} {pai}"), [("nu", 0), ("an", 2), ("nu", 1), ("pai", 0)])

    def test_clause_mark(self):
        doc, _ = parse('<t><lb lnr="1" lg="Hit"/><clb/><gap c="…"/><w trans="nu">nu</w><gap c="…"/><clb/>'
                       '<lb lnr="2"/><w trans="an">an</w><gap t="line" c="x"/><w trans="nu">nu</w></t>'.encode())
        self.assertEqual([w["pre"].count("<wbr>") for w in doc.words], [1, 0, 0])
        self.assertTrue(doc.words[0]["pre"].startswith("<wbr>"))
        self.assertTrue(doc.lines[0][1].endswith("<wbr>"))

    def test_signs(self):
        doc, _ = parse('<t><lb lnr="1" lg="Hit"/><w><del_in/>na<del_fin/>-at</w> <w><d>D</d><sGr>LUGAL</sGr>-u<del_in/>š</w>'
                       ' <w>x<del_fin/>-an</w> <w><sGr>DINGIR</sGr><d>MEŠ</d></w></t>'.encode())
        # a sign broken in part, u[š, is there
        self.assertEqual([(w["cu"], w["cu_kept"]) for w in doc.words],
                         [("𒈾𒀜", "▒𒀜"), ("𒀭𒈗𒍑", "𒀭𒈗𒍑"), ("▒𒀭", "▒𒀭"), ("𒀭𒈨𒌍", "𒀭𒈨𒌍")])
        self.assertEqual([SIGNS.resolve(x) for x in ("an", "AN", "𒀭", "na-at", "hi", "ḫi", "gur4", "xyz")],
                         [["𒀭"], ["𒀭"], ["𒀭"], ["𒈾𒀜"], ["𒄭"], ["𒄭"], ["𒆸"], []])
        self.assertEqual(SIGNS.resolve("𒆪"), SIGNS.resolve("KU"))

    def test_sign_occurrences(self):
        doc, _ = parse('<t><lb lnr="1" lg="Hit"/><w><d>D</d>Na-an-na-aš</w> <w><sGr>DINGIR</sGr><d>MEŠ</d>-an</w>'
                       ' <w><num>2</num></w></t>'.encode())

        def occ(i, text):
            w = doc.words[i]
            return list(SIGNS.occurrences(w["cu"], w["sign_readings"], SIGNS.resolve(text)))
        self.assertEqual(occ(0, "an"), ["d:D", ":an"])
        self.assertEqual(occ(0, "na"), [":na", ":na"])
        self.assertEqual(occ(0, "an-na"), [":{D}-na", ":an-na"])
        self.assertEqual(occ(1, "𒀭"), ["s:DINGIR", ":an"])
        self.assertEqual(occ(1, "𒌍"), ["d:MEŠ"])
        self.assertEqual(occ(2, "1"), ["n:2"])

    def test_restored_boundaries(self):
        def w(form, tag, clitics="", lang=""):
            cl = f" += {clitics}" if clitics else ""
            return f'<w trans="{form}" mrp0sel=" 1" mrp1="{form}@x@{tag}@@{cl}">{form}</w>'
        nu = w("nu", "CONNn")
        an, pai, anma, ta = w("an", "ADV"), w("pai", "3SG.PRS"), w("anma", "ADV", "ma@CNJctr"), '<w trans="ta">ta</w>'
        prep = '<w trans="ANA LUGALma" mrp0sel=" 1" mrp1="LUGAL@x@D/L.SG@@ += ma@CNJctr@"><aGr>A-NA</aGr> <sGr>LUGAL</sGr>-ma</w>'

        def run(body):
            doc, _ = parse(f'<t><lb lnr="1" lg="Hit"/>{body}</t>'.encode())
            return [(x["form"], x["added"], x["place2"], x["clause2"] - x["clause"]) for x in doc.words]
        self.assertEqual(run(f"<clb/>{an} {pai} {nu} {pai}<clb/>"),
                         [("an", 0, 1, 0), ("pai", 0, 2, 0), ("nu", 1, 1, 1), ("pai", 0, 2, 1)])
        self.assertEqual([x[1] for x in run(f"<clb/>{an} {pai}<clb/>{nu} {pai}<clb/>")], [0] * 4)
        self.assertEqual([x[1] for x in run(f"<clb/>{an} {pai} {anma} {pai}<clb/>")], [0, 0, 1, 0])
        self.assertEqual([x[1] for x in run(f"<clb/>{an} {anma} {pai} {ta}<clb/>")], [0] * 4)
        # something is lost between the verb and the enclitic word: where the boundary stood is unknown
        self.assertEqual([x[1] for x in run(f'<clb/>{pai}<gap c="…"/>{anma} {pai}<clb/>')], [0] * 3)
        self.assertEqual([x[1:3] for x in run(f"<clb/>{an} {pai} {prep} {pai}<clb/>")],
                         [(0, 1), (0, 2), (1, 1), (0, 1), (0, 2)])

    def test_boundary_before_takku(self):
        # takku 'if' opens its clause: of 377 in the texts where the source marks clauses, 373 stand first and
        # 3 after the gloss wedge that goes with them. The laws have no marks at all.
        def w(form, *tags, sel=""):
            mrp = " ".join(f'mrp{i}="{t}"' for i, t in enumerate(tags, 1))
            return f'<w trans="{form}" mrp0sel="{sel}" {mrp}>{form}</w>'
        auto = ("takk=@gleichen@3SG.IMP@@", "takku@wenn@CNJ@@", "takku=@gleichen@2SG.IMP@@")
        takku, lu, pai, wedge = w("takku", *auto), w("LÚ", "LÚ@Mann@NOM.SG(UNM)@@", sel="1"), w("pai", "pai-@geben@3SG.PRS@@", sel="1"), "<w>𒀹</w>"
        verb = w("takkumi", "takku=@gleichen@1SG.PRS@@", sel="1")        # the editor chose the verb: no conjunction here

        def run(body, lg="Hit"):
            doc, _ = parse(f'<t><lb lnr="1" lg="{lg}"/>{body}</t>'.encode())
            return [(x["form"], x["added"], x["place2"] & 1, x["clause2"] - x["clause"]) for x in doc.words]
        self.assertEqual(run(f"{takku} {lu} {pai} {takku} {lu} {pai}"),          # no marks at all, as in the laws
                         [("takku", 1, 1, 1), ("LÚ", 0, 0, 1), ("pai", 0, 0, 1), ("takku", 1, 1, 2), ("LÚ", 0, 0, 2), ("pai", 0, 0, 2)])
        self.assertEqual([x[1] for x in run(f"<clb/>{takku} {lu} {pai}<clb/>{takku} {pai}<clb/>")], [0] * 5)     # marked in the source
        # the conjunction with enclitics, chosen by the editor
        kan = w("takkuwakan", "takku@wenn@CNJ@@ += wa=kan@QUOT=OBPk@", sel="1")
        self.assertEqual([x[1] for x in run(f"{lu} {pai} {kan} {pai}")], [0, 0, 1, 0])
        # the wedge before takku belongs to its clause: the boundary stands before the wedge, and only once
        self.assertEqual([x[1:] for x in run(f"{lu} {pai} {wedge} {takku} {lu}")],
                         [(0, 0, 0), (0, 0, 0), (1, 1, 1), (0, 0, 1), (0, 0, 1)])
        self.assertEqual([x[1] for x in run(f"<clb/>{lu} {pai}<clb/>{wedge} {takku} {lu}<clb/>")], [0] * 5)
        self.assertEqual([x[1] for x in run(f"{lu} {verb} {lu}")], [0] * 3)
        self.assertEqual([x[1] for x in run(f"{lu} {takku} {lu}", "Akk")], [0] * 3)                  # not a Hittite passage

    def test_boundaries_go_by_our_analyses(self):
        # šu-uš has no analysis in the source, or several candidates; the editor reads it as the connective
        # with a pronoun, and the clause begins there. The verb before an enclitic word may be ours as well.
        def w(form, *tags, sel=""):
            mrp = " ".join(f'mrp{i}="{t}"' for i, t in enumerate(tags, 1))
            return f'<w trans="{form}" mrp0sel="{sel}" {mrp}>{form}</w>'
        lu, pai, sus = w("LÚ", "LÚ@Mann@NOM.SG(UNM)@@", sel="1"), w("pai", "pai-@geben@3SG.PRS@@", sel="1"), w("šuš")
        das = w("dāš", "dā-@nehmen@3SG.PST@@", "dāš@x@NOM.SG.C@@")
        luma = w("LÚma", "LÚ@Mann@NOM.SG(UNM)@@ += ma@CNJctr@", sel="1")
        row = lambda word, was, new: corrections.Correction("ok", "f", "1", word, "", was, new, "")
        conn, verb = row("šuš", "", "šu@@CONNs@@ += uš@PPRO.3PL.C.ACC@"), row("dāš", "dā-@nehmen@3SG.PST", "dā-@nehmen@3SG.PST@@")

        def run(body, *ours):
            doc, _ = parse(f'<t><lb lnr="1" lg="Hit"/>{body}</t>'.encode(), ours=ours)
            self.assertEqual((len(doc.ours), doc.lost), (len(ours), []))
            return [x["added"] for x in doc.words]
        self.assertEqual(run(f"{lu} {pai} {sus} {pai}"), [0] * 4)
        self.assertEqual(run(f"{lu} {pai} {sus} {pai}", conn), [0, 0, 1, 0])
        self.assertEqual(run(f"{lu} {das} {luma} {pai}"), [0] * 4)               # a verb or a noun: not known
        self.assertEqual(run(f"{lu} {das} {luma} {pai}", verb), [0, 0, 1, 0])
        self.assertEqual(run(f"<clb/>{lu} {pai}<clb/>{sus} {pai}<clb/>", conn), [0] * 4)     # marked in the source
        doc, _ = parse(f'<t><lb lnr="1" lg="Hit"/>{lu}</t>'.encode(), ours=[conn])
        self.assertEqual((doc.ours, doc.lost), ({}, [conn]))                     # a row that fits no word is reported

    def test_place_lacuna(self):
        nu, pai = '<w trans="nu">nu</w>', '<w trans="pai">pai</w>'
        for gap in ('<w><del_in/></w><w><space c="3"/></w><w><del_fin/></w>', "<w><del_in/><del_fin/></w>",
                    '<gap c="…"/>', "<w><del_in/>…<del_fin/></w>", '<w><del_in/></w><lb lnr="2"/><w><del_fin/></w>'):
            self.assertEqual(self.places(f"<clb/>{gap}{nu} {pai}{gap}<clb/>"), [("nu", 0), ("pai", 0)], gap)
        self.assertEqual(self.places(f'<clb/>{nu}<w><del_in/><space c="3"/><del_fin/>-an</w><clb/>')[0], ("nu", 1))
        # blank space and erasures are not losses; a restored word is a word; x is a sign
        for ok in ('<w><space c="3"/></w>', '<gap c="(Rasur)"/>'):
            self.assertEqual(self.places(f"<clb/>{ok}{nu} {pai}{ok}<clb/>"), [("nu", 1), ("pai", 2)], ok)
        self.assertEqual(self.places(f'<clb/><w trans="nu"><del_in/>nu<del_fin/></w> {pai}<clb/>')[0], ("nu", 1))
        # n[a-aš at the end of a line, with the bracket still open
        torn = '<w trans="naš">n<del_in/>a-aš</w>'
        self.assertEqual(self.places(f'<clb/>{nu} {torn}<lb lnr="2"/><clb/><w trans="an">a<del_fin/>n</w> {pai}<clb/>'),
                         [("nu", 1), ("naš", 0), ("an", 0), ("pai", 2)])
        self.assertEqual(self.places(f"<clb/>{nu} {torn}<clb/>")[1], ("naš", 0))
        self.assertEqual(self.places(f"<clb/><w>x</w> {nu} {pai}<clb/>"), [("nu", 4), ("pai", 2)])

    def test_prepositions_do_not_depend_on_source(self):
        """Joined in the source, separate, or divided by the end of a line: the result is the same."""
        noun = '<sGr>LUGAL</sGr>-ma'
        joined = f'<w trans="A-NA LUGALma"><aGr>A-NA</aGr> {noun}</w>'
        apart = f'<w trans="A-NA"><aGr>A-N<del_in/>A</aGr><del_fin/></w> <w trans="LUGALma">{noun}</w>'
        lines = apart.replace("</w> <w", '</w><lb lnr="2" lg="Hit"/><w')
        res = []
        for x in (joined, apart, lines):
            doc, _ = parse(f'<t><lb lnr="1" lg="Hit"/><clb/>{x} <w trans="pai">pa-a-i</w><clb/></t>'.encode())
            res.append([(w["form"], w["place"], w["script"], w["logograms"], [r.lemma for r in w["readings"]])
                        for w in doc.words])
        self.assertEqual(res[0], [("A-NA", 1, 2, {("a", "A-NA")}, ["ANA"]),
                                  ("LUGALma", 1, 5, {("s", "LUGAL"), ("p", "ANA")}, []), ("pai", 2, 4, set(), [])])
        self.assertEqual(res[0], res[1])
        self.assertEqual(res[0], res[2])
        # a lacuna after the preposition: its word is lost
        doc, _ = parse(b'<t><lb lnr="1"/><w><aGr>INA</aGr></w> <w><del_in/>...<del_fin/></w> <gap c="lost"/><w>nu</w></t>')
        self.assertEqual(doc.words[-1]["logograms"], set())

    def test_preposition_markup(self):
        def s(body):
            return [(w["translit"], w["prep"]) for w in
                    parse(f'<t><lb lnr="1"/><w>{body}</w></t>'.encode())[0].words]
        self.assertEqual(s("<sGr>TA</sGr> <sGr>É</sGr>"), [("TA", True), ("É", False)])
        self.assertEqual(s("<sGr>A</sGr><aGr>-NA</aGr> <sGr>É</sGr>"), [("A-NA", True), ("É", False)])
        self.assertEqual(s("<aGr>A-NA˽PA-NI</aGr> <sGr>É</sGr>"), [("A-NA", True), ("PA-NI", True), ("É", False)])
        self.assertEqual([p for _, p in s("<aGr>ŠA-</aGr>")], [False])
        self.assertEqual([p for _, p in s("<aGr>PA-NI-ŠU</aGr>")], [False])
        self.assertEqual([p for _, p in s("ta")], [False])

    def test_script(self):
        def s(body):
            return parse(f'<t><lb lnr="1"/><w>{body}</w></t>'.encode())[0].words[0]["script"]
        self.assertEqual(s("<sGr>LUGAL</sGr>"), 1)
        self.assertEqual(s("<sGr>LUGAL</sGr>-uš"), 5)
        self.assertEqual(s("<sGr>DINGIR</sGr><aGr>-LIM</aGr>"), 3)
        self.assertEqual(s("<d>URU</d>ne-ri-ik"), 4)
        self.assertEqual(s("<num>2</num>"), 0)

    def test_malformed(self):
        doc, ok = parse(XML.replace("</text>", "").encode())
        self.assertFalse(ok)
        self.assertTrue(doc.repaired)
        self.assertEqual(len(doc.words), 5)
        doc, ok = parse(b"HBEGIN:oc_encryption_module")              # not a text at all
        self.assertEqual((ok, doc.repaired, doc.words), (False, False, []))

    def test_damaged_files_are_repaired(self):
        """The kinds of damage found in TLHdig Beta 0.4; each file must read as if it were whole."""
        def words(body):
            doc, ok = parse(f'<t><lb lnr="1" lg="Hit"/>{body}</t>'.encode())
            self.assertEqual((ok, doc.repaired), (False, True), body)
            return [(w["translit"], w["form"], w["script"]) for w in doc.words]
        whole = lambda body: [(w["translit"], w["form"], w["script"]) for w in parse(f'<t><lb lnr="1" lg="Hit"/>{body}</t>'.encode())[0].words]
        sig, nu = '<w trans="SIG₅" mrp0sel="1"><sGr>SIG₅</sGr></w>', "<w>nu</w>"
        # markup inside an attribute: the form is lost and is made from the signs; the analysis stays
        doc, _ = parse(('<t><lb lnr="1"/><w trans="SIG₅<kap c-"-ru ni" mrp0sel="1" mrp1="SIG₅@gut@NOM.SG@@"><sGr>SIG₅</sGr></w> ' + nu + "</t>").encode())
        self.assertEqual([(w["translit"], w["form"], [r.gloss for r in w["readings"]]) for w in doc.words], [("SIG₅", "", ["gut"]), ("nu", "", [])])
        self.assertEqual(words(f'<w trans="<parse" mrp0sel="???"><del_fin/><gap c="blank"/> <lb lnr="2"/>{nu}'), whole(f'<lb lnr="2"/>{nu}'))
        self.assertEqual(words('<w trans="a"><materlect c="<laes_in/>m<laes_fin/>"/>a</w>'), whole('<w trans="a"><materlect c="m"/>a</w>'))
        self.assertEqual(words(f'<w>a<note c="see &lt;x&gt;DA.BI</sGr>-&lt;/x&gt;"/></w> {nu}'), whole(f"<w>a</w> {nu}"))
        # a Sumerogram that is not closed must not make Sumerograms of the words after it
        self.assertEqual(words(f"<w><sGr>DA.BI-an</w> {nu} {sig}")[1:], whole(f"{nu} {sig}"))
        # a word that is not closed ends with its line
        doc, _ = parse(f'<t><lb lnr="1"/>{nu} <w><del_in/><del_fin/> <lb lnr="2"/>{nu}</t>'.encode())
        self.assertEqual(([w["line"] for w in doc.words], len(doc.lines)), ([0, 1], 2))
        # a closing tag with nothing to close: signs before it are a word, anything else is not
        self.assertEqual(words(f'{nu} <gap c="erasure"/>x-an-zi</w> {nu}'), whole(f'{nu} <w><gap c="erasure"/>x-an-zi</w> {nu}'))
        self.assertEqual(words(f'{nu}<gap c="blank"/></w> {nu}'), whole(f'{nu}<gap c="blank"/> {nu}'))
        self.assertEqual(words(f"<x>{nu} <x><del_in/></w> <w><del_fin/></x> {nu}"), whole(f"{nu} {nu}"))
        self.assertEqual(words("a < b"), [])
        # markup left in a value of a well-formed file
        doc, ok = parse('<t><lb lnr="1"/><w><materlect c="&lt;laes_in/&gt;MEŠ?&lt;laes_fin/&gt;"/>a</w></t>'.encode())
        self.assertEqual((ok, doc.words[0]["html"]), (True, "<sup>MEŠ?</sup>a"))


class Image(unittest.TestCase):
    def test_dockerfile_copies_what_the_database_is_built_from(self):
        # the build stage lists its modules by name, so that other changes do not build the database again
        import re
        import subprocess
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = "import sys; from hittite_corpus import build, dictionary, editions; " \
               "print(' '.join(m.split('.')[-1] for m in sys.modules if m.startswith('hittite_corpus.')))"
        used = set(subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, check=True).stdout.split())
        stage = open(os.path.join(root, "Dockerfile"), encoding="utf-8").read().split("\nFROM ")[1]
        copied = set(re.findall(r"hittite_corpus/(\w+)\.py", stage))
        self.assertEqual(used - copied, set())
        self.assertNotIn("server", copied)
        self.assertNotIn("hittite_corpus hittite_corpus", stage)
        data = {f.rsplit(".", 1)[1] for f in os.listdir(os.path.join(root, "hittite_corpus")) if "." in f and not f.endswith(".py")}
        self.assertEqual({e for e in data if f"hittite_corpus/*.{e}" not in stage}, set())


class Dictionary(unittest.TestCase):
    ENTRIES = [["hit", "šip(p)a(n)t-, išpant- (II, I)", "libieren, weihen", "1"], ["hit", "išpant- gen. c.", "Nacht", "2"],
               ["sgr", "ŠÀ", "in", "3"], ["agr", "ŠA", "des/der", "4"], ["hit", "nu(t)- luw. gen. n.", "Zustimmung", "5"],
               ["sgr", "DINGIR, DINGIR-u-", "Gott, Göttin", "6"], ["hit", "parna- gen. c.", "Haus", "7"],
               ["DN", "10", "Wettergott", "8"], ["zhl", "10", "zehn", "9"], ["hit", "le/ingai- gen. c.", "Schwur, Eid", "10"],
               ["hit", "nu=kan", "CONNn=OBPk", "11"], ["hit", "ta", "CONNt", "12"]]

    def test_matching(self):
        m = dictionary.Matcher(self.ENTRIES)
        for args, want in ((("šipant=", "libieren", "3SG.PRS", "II.1"), [(1, 1)]),
                           (("išpant-", "Nacht", "NOM.SG.C", "5"), [(2, 1)]),
                           (("ŠA", "des/der", "PREP", ""), [(4, 1)]),
                           (("DINGIR-LIM", "Gott", "GEN.SG(UNM)", ""), [(6, 1)]),
                           (("link=ai-", "Eid", "NOM.SG.C", ""), [(10, 1)]),
                           (("parn=a-", "Teppich", "NOM.SG.C", ""), [(7, 0)]),       # only the spelling agrees
                           (("10", "Wettergott", "DN.NOM.SG(UNM)", ""), [(8, 1)]),
                           (("10", "zehn", "QUANcar", ""), [(9, 1)]),
                           (("nu", "", "CONNn", ""), []), (("ta", "", "CONNt", ""), [(12, 1)])):
            self.assertEqual(m.find(*args), want, args)

    def test_chd(self):
        pages = lambda *a: [(x[0], x[2]) for x in dictionary.chd(*a)]
        for lemma, tag, want in (("pai-/pā-", "3SG.PRS", [("P", 18)]), ("pai-/pe-/piya-", "3SG.PRS", [("P", 40)]),
                                 ("šak(k)-, šek(k)-", "3SG.PRS", [("Š", 21)]), ("le", "NEG", [("L–N", 55)]), ("meḫ=ur", "NOM.SG.N", [("L–N", 239)]),
                                 ("šara", "PREV", [("Š", 210)]),
                                 ("mem=al-", "ACC.SG.N", [("L–N", 267)]),
                                 ("šemen=a-", "NOM.SG.C", [("Š", 369)])):
            self.assertEqual(pages(lemma, tag), want, lemma)
        self.assertIn(("L–N", 254), pages("mem=išk-", "3SG.PRS.IMPF", "", "V"))          # under mema-
        self.assertTrue(dictionary.chd("le", "NEG")[0][3].endswith("chd_l-n.pdf#page=83"))
        self.assertEqual(dictionary.chd("šaxxx=a-", "NOM.SG.C"), [("Š", "", 0, dictionary.CHD + "s")])     # only the volume
        for lemma, tag in (("LUGAL", "NOM.SG"), ("ḫalz=ai-", "3SG.PRS"), ("muwatall=i-", "PNm.NOM.SG.C")):
            self.assertEqual(dictionary.chd(lemma, tag), [])

    def test_kloekhorst(self):
        find = lambda *a: [p for _, p in dictionary.kloekhorst(*a)]
        for lemma, tag, want in (("nepiš=a-", "D/L.SG", 697), ("kuiški", "INDFany.NOM.SG.C", 564), ("ḫalz=ai-", "3SG.PRS", 323), ("wātar", "NOM.SG.N", 1142),
                                 ("memi=a-", "NOM.SG.C", 665), ("mem=a/i-", "3SG.PRS", 663)):
            self.assertIn(want, find(lemma, tag), lemma)
        self.assertEqual(find("nu", "CONNn"), [702])                # not nū- and nūt-
        self.assertEqual(find("LUGAL", "NOM.SG"), [])
        self.assertEqual(find("muwatall=i-", "PNm.NOM.SG.C"), [])

    def test_register_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            for count, ok in ((1247, True), (1249, True), (1178, False)):
                pdf = os.path.join(d, f"{count}.pdf")
                with open(pdf, "wb") as f:
                    f.write(b"%PDF-1.6 <</Count 3>> <</Type/Pages/Count " + str(count).encode() + b">>")
                if ok:
                    dictionary.register_pdf(pdf, d)
                    self.assertEqual(dictionary.saved_pdf(d), {"path": pdf, "shift": count - 1247})
                else:
                    self.assertRaises(ValueError, dictionary.register_pdf, pdf, d)
        self.assertIsNone(dictionary.saved_pdf(d))

    def test_editions(self):
        for a, b in (("KUB 2.4, Vs. I 3′", "(Frg. 4) Vs. I 3′"), ("KBo 71.7 + KBo 41.189, 5′", "(Frg. 2+1) 5′"), ("obv. 4", "obv. 4")):
            self.assertEqual(editions.place(a), editions.place(b))
        # a word that the edition reads differently takes the kolon of its neighbours
        self.assertEqual(editions.align([[1, "numahhanlugalus"], [2, "pari"]], [(7, "nu"), (8, "xq"), (9, "lugalus"), (10, "pa"), (11, "ari")]),
                         [(7, 1), (8, 1), (9, 1), (10, 2), (11, 2)])

    def test_read_list(self):
        page = ("<p><span class='ivs' id='_E'>hit_eku(I)</span><b> <a href='glossar_suche.php?l=eku-&c=&b=trinken&g='>eku-/aku- (I)</a></b>"
                "   [x] ‚trinken‘</p>\n<p><span class='ivs' id='_A'>hit_a</span><b> <a href='glossar_suche.php?l=a'>a</a></b> (u. B.)</p>")
        self.assertEqual(dictionary.read_list(page, "hit"), [["hit", "eku-/aku- (I)", "trinken", "glossar_suche.php?l=eku-&c=&b=trinken&g="],
                                                             ["hit", "a", "(u. B.)", "glossar_suche.php?l=a"]])


class Possessives(unittest.TestCase):
    """Akkadian possessive suffixes: found in the spelling, written in one way in the tag."""
    def test_spelling(self):
        from hittite_corpus.parse import possessive
        for text, before, logogram, want in (
                ("-ŠU", "s", "DUMU", ("ŠU", "DUMU-ŠU", True)), ("-ŠÚ", "s", "NUMUN", ("ŠU", "NUMUN-ŠÚ", True)),
                ("-SÚ-NU", "s", "É", ("ŠUNU", "É-SÚ-NU", True)), ("-KA-MA", "s", "ARAD", ("KA", "ARAD-KA", True)),
                ("A-BI-ŠU", "", "", ("ŠU", "A-BI-ŠU", True)), ("BE-LÍ-NI", "", "", ("NI", "BE-LÍ-NI", False)),
                ("PA-NI", "", "", ("NI", "PA-NI", False)), ("-NI", "s", "EGIR.KASKAL", ("NI", "EGIR.KASKAL-NI", False)),
                ("-NI", "s", "EN", ("NI", "EN-NI", True)), ("-ŠI", "s", "UTU", ("IA", "UTU-ŠI", True)),
                ("-ŠU", "n", "3", None), ("-ŠU", "", "", None), ("PA-A-ŠU", "", "", None), ("x-ŠU", "", "", None),
                ("ŠU", "s", "DUMU", None), ("-LIM", "s", "DINGIR", None), ("-ŠI", "s", "IGI", None)):
            self.assertEqual(possessive(text, before, logogram), want, (text, before))

    def test_tags(self):
        from hittite_corpus.morph import Reading, possessive_tags
        def tags(tag, *spelt):
            got, suffix = possessive_tags([Reading("x", "", tag, "", "", "", "")], *spelt)
            return got[0].tag, suffix
        for tag, spelt, want in (
                ("NOM.SG(UNM)_DEM2/3.GEN.SG", ("ŠU", True), ("NOM.SG(UNM)_PPRO.3SG.M.GEN", "ŠU")),
                ("NOM.SG(UNM)_PPRO.3SG.GEN", (), ("NOM.SG(UNM)_PPRO.3SG.M.GEN", "ŠU")),
                ("ACC.PL(UNM)_DEM2/3.GEN.SG.F", ("ŠA", True), ("ACC.PL(UNM)_PPRO.3SG.F.GEN", "ŠA")),
                ("D/L.SG_DEM2/2.GEN.PL", ("KUNU", True), ("D/L.SG_PPRO.2PL.M.GEN", "KUNU")),     # the spelling decides
                ("GEN.SG(UNM)_DEM2/3.GEN.P", (), ("GEN.SG(UNM)_PPRO.3PL.M.GEN", "ŠUNU")),
                ("VOC.SG_PPRO.1SG.GEN.SG", (), ("VOC.SG_PPRO.1SG.GEN", "IA")),
                ("VOC.SG(UNM)_ PPRO.1SG.GEN.SG", ("NI", False), ("VOC.SG(UNM)_PPRO.1PL.GEN", "NI")),
                ("POSP_PPRO.3SG.D/L", ("ŠU", True), ("POSP_PPRO.3SG.M.GEN", "ŠU")),
                ("NOM.SG(UNM)_PPRO.2SG.GEN_QUOT", ("KA", True), ("NOM.SG(UNM)_PPRO.2SG.M.GEN_QUOT", "KA")),
                ("…:D/L.SG", ("ŠU", True), ("…:D/L.SG_PPRO.3SG.M.GEN", "ŠU")),                   # the tag had no suffix
                ("ACC.SG(UNM)=POSS.3SG.ACC.SG.N", ("ŠU", True), ("ACC.SG(UNM)_PPRO.3SG.M.GEN", "ŠU")),
                ("…:D/L.SG", ("NI", False), ("…:D/L.SG", None)),                                 # KASKAL-NI
                ("ADV", ("ŠU", True), ("ADV", None)),                                             # EGIR-ŠU 'afterwards'
                ("3PL.PST", ("ŠU", True), ("3PL.PST", None)),
                ("DEM2/3.NOM.SG.C", (), ("DEM2/3.NOM.SG.C", None))):                              # apāš itself
            self.assertEqual(tags(tag, *spelt), want, tag)
        juniper = [Reading("BURĀŠU", "Wacholder", "ACC.SG(UNM)", "", "", "", "")]
        self.assertEqual(possessive_tags(juniper, "ŠU", True), (juniper, None))

    def test_word(self):
        xml = XML.replace("<w>x x<del_fin/></w>", "<w><sGr>DUMU.MUNUS</sGr><d>MEŠ</d><aGr>-ŠA</aGr></w> "
                          "<w><num>3</num><aGr>-ŠU</aGr></w> <w><aGr>A-BI-KA</aGr>-ma</w><del_fin/>")
        doc, _ = parse(xml.encode())
        got = {w["translit"]: [x[1] for x in w["logograms"] if x[0] == "x?"] for w in doc.words}
        self.assertEqual({k: v for k, v in got.items() if v}, {"DUMU.MUNUS-ŠA": [("ŠA", "DUMU.MUNUS-ŠA", True)],
                                                               "A-BI-KA-ma": [("KA", "A-BI-KA", True)]})


class PossessiveBuild(unittest.TestCase):
    """A word without analysis gets ours from the same spelling analysed elsewhere; the card says whose it is."""
    def test_build(self):
        import contextlib, sqlite3, tempfile, zipfile
        from hittite_corpus import build
        words = ('<w mrp0sel="1" mrp1="DUMU@Kind@NOM.SG(UNM)_DEM2/3.GEN.SG@@"><sGr>DUMU</sGr><aGr>-ŠU</aGr></w> '
                 '<w mrp0sel="???"><sGr>DUMU</sGr><aGr>-ŠU</aGr></w> <w mrp0sel="???"><num>3</num><aGr>-ŠU</aGr></w>')
        with tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(d + "/t.zip", "w") as z:
                z.writestr("TLHdig/CTH 1_XML_TLH/KBo 1.1.xml", XML.replace("<w>x x<del_fin/></w>", words + "<del_fin/>"))
            build.build(d + "/t.zip", d + "/c.sqlite", jobs=1)
            with contextlib.closing(sqlite3.connect(d + "/c.sqlite")) as db:
                sql = """SELECT w.translit, r.lemma, r.tag, w.{}, c.status FROM words w
                         JOIN links_all l ON l.word = w.id AND l.kind <> {} JOIN readings r ON r.id = l.reading
                         LEFT JOIN corrections c ON c.word = w.id WHERE w.translit LIKE '%ŠU' ORDER BY w.id"""
                got, source = (db.execute(sql.format(*x)).fetchall() for x in (("oselected", 1), ("selected", 2)))
        self.assertEqual(got, [("DUMU-ŠU", "DUMU", "NOM.SG(UNM)_PPRO.3SG.M.GEN", 1, "tag"),
                               ("DUMU-ŠU", "DUMU", "_PPRO.3SG.M.GEN", 0, "auto")])
        # without our additions the word is as TLHdig has it, and the word without analysis has none
        self.assertEqual(source, [("DUMU-ŠU", "DUMU", "NOM.SG(UNM)_DEM2/3.GEN.SG", 1, "tag")])

    def test_search_by_suffix(self):
        """Found: an analysis with the suffix is selected, or all candidates have it. Without our additions only
        what the tags of TLHdig say."""
        import tempfile, zipfile
        from hittite_corpus import build
        words = ('<w mrp0sel="1" mrp1="DUMU@Kind@NOM.SG(UNM)_DEM2/3.GEN.SG@@"><sGr>DUMU</sGr><aGr>-ŠU</aGr></w> '
                 '<w mrp0sel="???"><sGr>DUMU</sGr><aGr>-ŠU</aGr></w> '
                 '<w mrp0sel="" mrp1="EGIR@danach@ADV@@" mrp2="EGIR@hinter@POSP_DEM2/3.GEN.SG@@"><sGr>EGIR</sGr><aGr>-ŠU</aGr></w> '
                 '<w mrp0sel="2" mrp1="EGIR@danach@ADV@@" mrp2="EGIR@hinter@POSP_DEM2/3.GEN.SG@@"><sGr>EGIR</sGr><aGr>-ŠU</aGr></w>')
        with tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(d + "/t.zip", "w") as z:
                z.writestr("TLHdig/CTH 1_XML_TLH/KBo 1.1.xml", XML.replace("<w>x x<del_fin/></w>", words + "<del_fin/>"))
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(d + "/t.zip", d + "/c.sqlite", jobs=1)
            c = Corpus(d + "/c.sqlite")
            found = lambda ours: [[w["html"] for l in h["lines"] for w in l["words"] if w["id"] in h["ids"]][0][:4] + str(h["ids"][0])
                                  for h in c.search({"terms": [{"poss": ["ANY"]}], "ours": ours})["hits"]]
            ours, source = found(True), found(False)
        self.assertEqual(len(ours), 3)               # both DUMU-ŠU and the selected 'behind him'; not the open EGIR-ŠU
        self.assertEqual(len(source), 2)             # the DUMU-ŠU that TLHdig tags and the selected 'behind him'
        self.assertLess(set(source), set(ours))


class Corrections(unittest.TestCase):
    """Our analyses are laid over the corpus when the database is built (corrections.py)."""
    ROW = "{}\ttop/Test 1\tTest 1a, obv. 2\t{}\t{}\t{}\t{}\twhy\n"

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.tsv = os.path.join(cls.dir.name, "c.tsv")
        with open(cls.tsv, "w", encoding="utf-8") as f:
            f.write("# a comment\n" +
                    cls.ROW.format("ok", "ḫal-za-a-i", "", "ḫalz=ai-@rufen@3SG.PRS", "ḫalz=ai-@schreien@2SG.IMP@II.6@ += wa@QUOT@@") +
                    cls.ROW.format("ok", "na-aš", "", "", "x@y@ADV") +                 # the corpus has an analysis there
                    cls.ROW.format("ok", "ḫal-za-a-i", "2", "ḫalz=ai-@rufen@3SG.PRS", "x@y@ADV") +   # no second such word
                    cls.ROW.format("draft", "na-aš", "", "n=aš@@CONNn", "nu@@CONNn"))
        z, cls.db = os.path.join(cls.dir.name, "t.zip"), os.path.join(cls.dir.name, "t.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/Test 1.xml", XML)
        cls.out = io.StringIO()
        with contextlib.redirect_stdout(cls.out):
            build.build(z, cls.db, 1, corrected=corrections.read(cls.tsv))

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_read(self):
        self.assertEqual(len(corrections.read(self.tsv)["top/Test 1"]), 3)
        self.assertEqual(len(corrections.read(self.tsv, drafts=True)["top/Test 1"]), 4)
        self.assertEqual(corrections.read(os.path.join(self.dir.name, "none.tsv")), {})
        bad = os.path.join(self.dir.name, "bad.tsv")
        for row in (self.ROW.format("yes", "a", "", "", "x@y@ADV"), self.ROW.format("ok", "a", "", "", "@@")):
            with open(bad, "w", encoding="utf-8") as f:
                f.write(row)
            self.assertRaises(ValueError, corrections.read, bad)

    def test_the_real_file_can_be_read(self):
        corrections.read(drafts=True)

    def test_applied_and_shown(self):
        c = Corpus(self.db)
        hit = c.search({"terms": [{"gloss": "schreien"}], "ours": True})["hits"]
        self.assertEqual(len(hit), 1)                            # found as any analysis of the corpus is
        w = [w for l in hit[0]["lines"] for w in l["words"] if w["id"] in hit[0]["ids"]][0]
        self.assertEqual((w["form"], w["sel"], w["read"]), ("ḫalzai", 1, [["ḫalz=ai-", "schreien", "2SG.IMP", "wa", "QUOT", "II.6"]]))
        self.assertEqual(w["ours"], ["", [["ḫalz=ai-", "rufen", "3SG.PRS", ""]], "why"])
        self.assertEqual((w["edited"], w["fix"]), (True, False))
        others = [w["ours"] for l in hit[0]["lines"] for w in l["words"] if w["id"] not in hit[0]["ids"]]
        self.assertEqual(set(others), {None})
        self.assertEqual(c.search({"terms": [{"gloss": "rufen"}], "ours": True})["total"], 0)
        self.assertEqual(c.dictionaries(w["id"], ours=True)[0]["gloss"], "schreien")

    def test_without_the_switch_the_corpus_is_as_tlhdig_has_it(self):
        c = Corpus(self.db)
        self.assertEqual(c.search({"terms": [{"gloss": "schreien"}], "ours": False})["total"], 0)
        hit = c.search({"terms": [{"gloss": "rufen"}], "ours": False})["hits"]
        self.assertEqual(len(hit), 1)
        w = [w for l in hit[0]["lines"] for w in l["words"] if w["id"] in hit[0]["ids"]][0]
        self.assertFalse(w["edited"])
        self.assertEqual((w["read"], w["ours"], w["fix"]), ([["ḫalz=ai-", "rufen", "3SG.PRS", "", "", w["read"][0][5]]], None, True))
        self.assertEqual(c.dictionaries(w["id"], ours=False)[0]["gloss"], "rufen")
        self.assertEqual(c.stats({"terms": [{"gloss": "rufen"}], "by": "lemma", "ours": False})["total"], 1)
        self.assertEqual(c.stats({"terms": [{"gloss": "rufen"}], "by": "lemma", "ours": True})["total"], 0)
        self.assertIn("schreien", [r[1] for l in c.document(1)["lines"] for x in l["words"] for r in x["read"]])
        self.assertNotIn("schreien", [r[1] for l in c.document(1, ours=False)["lines"] for x in l["words"] for r in x["read"]])

    def test_rows_that_fit_no_word_are_reported(self):
        self.assertEqual(self.out.getvalue().count("a correction fits no word"), 2)
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(dict(db.execute("SELECT key, value FROM meta WHERE key LIKE 'corrections%'")),
                             {"corrections": "1", "corrections_lost": "2"})


class Marks(unittest.TestCase):
    """Logograms that the corpus leaves unmarked get our marks when the database is built (writing.py)."""
    ROW = "{}\ttop/M\t1\t{}\t{}\t{}\twhy\n"

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.tsv = os.path.join(cls.dir.name, "w.tsv")
        with open(cls.tsv, "w", encoding="utf-8") as f:
            f.write("# a comment\n" +
                    cls.ROW.format("ok", "LUGAL-uš", "2", "<sGr>LUGAL</sGr>-uš") +
                    cls.ROW.format("ok", "DINGIR-LIM", "", "<sGr>DINGIR</sGr><aGr>-LIM</aGr>") +
                    cls.ROW.format("ok", "A-NA É", "", "<aGr>A-NA</aGr> <sGr>É</sGr>") +
                    cls.ROW.format("ok", "ŠA ta-ba-ar-na", "", "<aGr>ŠA</aGr> ta-ba-ar-na") +
                    cls.ROW.format("ok", "LUGAL-uš", "3", "<sGr>LUGAL</sGr>-uš") +      # no third such word
                    cls.ROW.format("ok", "MUNUS", "", "<sGr>MUNUS</sGr>") +             # marked in the corpus already
                    cls.ROW.format("draft", "ḪAR-ši", "", "<sGr>ḪAR</sGr>-ši"))
        words = ["LUGAL-uš", "LU<del_in/>GAL-u<del_fin/>š", "<sGr>DINGIR</sGr>-LIM", "A-NA É", "<sGr>MUNUS</sGr>", "ḪAR-ši", "<d>URU</d>ne-ri-ik", "ŠA ta-ba-ar-na"]
        body = " ".join(f"<w>{w}</w>" for w in words)
        z, cls.db = os.path.join(cls.dir.name, "m.zip"), os.path.join(cls.dir.name, "m.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/M.xml", f'<t><lb lnr="1" lg="Hit"/>{body}</t>')
        cls.out = io.StringIO()
        with contextlib.redirect_stdout(cls.out):
            build.build(z, cls.db, 1, marks=writing.read(cls.tsv))

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_read(self):
        self.assertEqual(len(writing.read(self.tsv)["top/M"]), 6)
        self.assertEqual(len(writing.read(self.tsv, drafts=True)["top/M"]), 7)
        bad = os.path.join(self.dir.name, "bad.tsv")
        for row in (self.ROW.format("ok", "LUGAL-uš", "", "<sGr>LUGAL</sGr>-un"), self.ROW.format("ok", "ta", "", "ta"),
                    self.ROW.format("yes", "ŠA", "", "<aGr>ŠA</aGr>")):
            with open(bad, "w", encoding="utf-8") as f:
                f.write(row)
            self.assertRaises(ValueError, writing.read, bad)

    def test_the_real_file_can_be_read(self):
        self.assertTrue(writing.read(drafts=True))

    def test_marked_words_are_logograms(self):
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            words = db.execute("SELECT translit, script, html, (SELECT status || ':' || note FROM marks WHERE word = id) FROM words ORDER BY id").fetchall()
        self.assertEqual(words, [
            ("LUGAL-uš", 4, "LUGAL-uš", None),                                     # the first one has no row
            ("LUGAL-uš", 5, '<b class="s">LU</b>[<b class="s">GAL</b>-u]š', "ok:why"),
            ("DINGIR-LIM", 3, '<b class="s">DINGIR</b><b class="a">-LIM</b>', "ok:why"),
            ("A-NA", 2, '<b class="a">A-NA</b>', "ok:why"),                        # a preposition is a word of its own
            ("É", 1, '<b class="s">É</b>', "ok:why"),
            ("MUNUS", 1, '<b class="s">MUNUS</b>', None),
            ("ḪAR-ši", 4, "ḪAR-ši", None),                                         # a draft
            ("ne-ri-ik", 4, "<sup>URU</sup>ne-ri-ik", None),
            ("ŠA", 2, '<b class="a">ŠA</b>', "ok:why"),
            ("ta-ba-ar-na", 4, "ta-ba-ar-na", None)])                              # the note is on the preposition only

    def test_found_and_shown(self):
        c = Corpus(self.db)

        def find(**t):
            return sorted(r[0] for r in c.stats({"terms": [t], "by": "translit"})["rows"])
        self.assertEqual(find(script="syll"), ["LUGAL-uš", "ne-ri-ik", "ta-ba-ar-na", "ḪAR-ši"])
        self.assertEqual(find(prep="ŠA"), ["ta-ba-ar-na"])
        self.assertEqual(find(sum="LUGAL"), ["LUGAL-uš"])
        self.assertEqual(find(akk="LIM"), ["DINGIR-LIM"])
        self.assertEqual(find(prep="ANA"), ["É"])
        hit = c.search({"terms": [{"sum": "LUGAL"}]})["hits"][0]
        marks = [w["mark"] for l in hit["lines"] for w in l["words"]]
        self.assertEqual(marks, [None, ["", "why"], ["", "why"], ["", "why"], ["", "why"], None, None, None, ["", "why"], None])

    def test_rows_that_fit_no_word_are_reported(self):
        self.assertEqual(self.out.getvalue().count("a mark fits no word"), 2)
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(dict(db.execute("SELECT key, value FROM meta WHERE key LIKE 'marks%'")),
                             {"marks": "4", "marks_lost": "2"})


class LogogramMeanings(unittest.TestCase):
    """Words that the corpus leaves without analysis get the meaning of their logogram from the glossary."""
    def setUp(self):
        self.g = dictionary.Logograms([
            ["sgr", "DUMU.MUNUS, DUMU.MUNUS-la-", "Tochter", "a"], ["sgr", "DUMU.NÍTA-la-", "Sohn", "b"],
            ["sgr", "GUB", "stehen", "c"], ["sgr", "GÙB-la ADV", "links", "d"], ["sgr", "UTU", "Meine Sonne", "e"],
            ["sgr", "EGIR", "hinter", "f"], ["sgr", "EGIR-pa ADV", "zurück", "g"], ["sgr", "LÚ˽É.GAL", "Palastbediensteter", "h"],
            ["sgr", "LÚ, LÚ-(n)a-", "Mann", "i"], ["sgr", "LÚ-natar-", "Menschheit", "j"], ["sgr", "É", "Haus", "k"],
            ["agr", "ŠA", "des/der", "l"], ["agr", "QĀTAMMA", "ebenso", "m"], ["hit", "DUMU", "no logogram list", "n"]])

    def meanings(self, html):
        return [e[1] for e in self.g.find(html)]

    def test_possessive_and_damage(self):
        # KBo 22.2 obv. 17: the Akkadian suffix is not the preposition ŠA
        self.assertEqual(self.meanings('<b class="s">DUMU.MUNUS</b>⸢<sup>MEŠ</sup><b class="a">-ŠA</b>⸣'), ["Tochter"])
        self.assertEqual(self.meanings('<b class="s">DUMU.</b>⸢<b class="s">NITA</b>⸣<sup>MEŠ</sup><b class="a">-ŠA</b>'), ["Sohn"])
        self.assertEqual(self.g.find('<b class="s">DUMU.MUNUS</b>')[0][2], dictionary.HFR + "a")
        self.assertEqual(self.meanings('<b class="a">-ŠA</b>'), [])
        self.assertEqual(self.meanings('<b class="a">QA-TAM-MA</b>'), ["ebenso"])

    def test_signs_are_not_mixed(self):
        self.assertEqual(self.meanings('<b class="s">GUB</b>-ri'), ["stehen"])
        self.assertEqual(self.meanings('<b class="s">GÙB</b>-la'), ["links"])
        self.assertEqual(self.meanings('<b class="s">GÙB.BU</b>'), [])

    def test_endings(self):
        self.assertEqual(self.meanings('<b class="s">EGIR</b>-pa'), ["zurück"])
        self.assertEqual(self.meanings('<b class="s">EGIR</b>'), ["hinter"])
        self.assertEqual(self.meanings('<b class="s">LÚ</b>-na-tar'), ["Menschheit"])
        self.assertEqual(self.meanings('<b class="s">LÚ</b><sup>MEŠ</sup>-eš'), ["Mann"])

    def test_left_alone(self):
        for html in ('<sup>D</sup><b class="s">UTU</b>', '<sup>m</sup><b class="s">GUB</b>-<b class="s">LÚ</b>',
                     '<b class="s">É.</b>[', '<b class="s">x</b>', '<b class="s">LÚ.É.GAL</b>', 'pa-iz-zi'):
            self.assertEqual(self.meanings(html), [], html)


class Database(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        z, cls.db = os.path.join(cls.dir.name, "t.zip"), os.path.join(cls.dir.name, "t.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/CTH 291_XML_TLH/Test 1.xml", XML)
        out, sys.stdout = sys.stdout, open(os.devnull, "w")
        try:
            build.build(z, cls.db, 1, [["hit", "ḫalzai-/ḫalziya- (II, MP)", "rufen, schreien", "a?l=1&b=2"],
                                       ["sgr", "LUGAL, LUGAL-(š)u-", "König", "a?l=2"]], EDITIONS)
        finally:
            sys.stdout.close()
            sys.stdout = out
        cls.c = Corpus(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def count(self, *terms, **k):
        return self.c.search(dict(k, terms=list(terms), levels=[1, 2, 3, 4]))["counts"]

    def test_levels(self):
        self.assertEqual(self.count({"lemma": "halzai"}), {"1": 1, "2": 0, "3": 1, "4": 0})
        self.assertEqual(self.count({"feats": ["tense:PRS"]}), {"1": 1, "2": 0, "3": 0, "4": 1})

    def test_several_values(self):
        one = self.count({"feats": ["case:NOM"]})["1"], self.count({"feats": ["tense:PRS"]})["1"]
        self.assertEqual(self.count({"feats": [["case:NOM", "tense:PRS"]]})["1"], sum(one))
        # both readings of the undecided ḫalzai now match: level 3 instead of 4
        self.assertEqual(self.count({"feats": [["tense:PRS", "mood:IMP"]]}), {"1": 1, "2": 0, "3": 1, "4": 0})
        self.assertEqual(self.count({"feats": [["tense:PRS"], ["person:2"]]}), {"1": 0, "2": 0, "3": 0, "4": 0})

    def test_distance_and_unit(self):
        a, b = {"feats": ["pos:CONN"]}, {"lemma": "halzai-", "min": 1, "max": 1}
        self.assertEqual(sum(self.count(a, b, unit="clause").values()), 1)
        self.assertEqual(sum(self.count(a, dict(b, max=2), unit="clause").values()), 2)
        self.assertEqual(sum(self.count(dict(b), dict(a, min=1, max=1), unit="doc").values()), 1)
        self.assertEqual(sum(self.count(dict(b), dict(a, min=1, max=1), unit="clause", anyorder=True).values()), 1)

    def test_meaning(self):
        self.assertEqual(self.count({"gloss": "König"})["1"], 1)
        self.assertEqual(self.count({"gloss": "konig"})["1"], 1)                  # a part of the meaning, any case, no umlaut
        self.assertEqual(self.count({"gloss": "ruf"}), {"1": 1, "2": 0, "3": 1, "4": 0})
        # * and ? mean here what they mean in the other fields; % and _ are plain characters
        for gloss, n in {"k?nig": 1, "k*g": 1, "k??nig": 0, "r?f*n": 1, "k_nig": 0, "k%g": 0, "????????": 0}.items():
            self.assertEqual(self.count({"gloss": gloss})["1"], n, gloss)

    def test_form_case_and_wildcard(self):
        self.assertEqual(self.count({"form": "LUGAL*"})["1"], 1)
        self.assertEqual(self.count({"form": "Lugal*"})["1"], 0)
        self.assertEqual(self.count({"form": "h*i"})["1"], 2)

    def test_filters(self):
        self.assertEqual(self.count({"form": "nu"}, cth="290-292", genres=["law"])["1"], 1)
        self.assertEqual(self.count({"form": "nu"}, cth="1")["1"], 0)
        # the numbers as people type them
        for cth in ("291,", " ,291; ", "290 - 292", "290 – 292", "290—292", "CTH 291", "cth291-292", "292-290", "1, 291"):
            self.assertEqual(self.count({"form": "nu"}, cth=cth)["1"], 1, cth)
        self.assertEqual(self.count({"form": "nu"}, cth="1-290, 292")["1"], 0)
        self.assertEqual(self.count({"form": "nu"}, cth=" , ")["1"], 1)                # nothing asked for
        for cth in ("abc", "291-", "-291", "1.1", "291..292", "9" * 30):
            with self.assertRaises(QueryError, msg=cth):
                self.count({"form": "nu"}, cth=cth)

    def test_matching_reading_first(self):
        r = self.c.search({"terms": [{"feats": ["mood:IMP"]}], "levels": [4]})
        w = [w for l in r["hits"][0]["lines"] for w in l["words"] if w["id"] in r["hits"][0]["ids"]][0]
        self.assertEqual(w["read"][0][2], "2SG.IMP")

    def test_fitting_readings_of_a_word_are_looked_up(self):
        # A page of hits asks twenty times which readings of a word fit the query. Each time the lists of lemmas and
        # features of the whole corpus were read through: 1 s for a page instead of 20 ms
        for t in ({"lemma": "halzai"}, {"lemma": "ḫalzai-/ḫalziya-"}, {"lemma": "h*"}, {"feats": ["tense:PRS", ["case:NOM", "mood:IMP"]]},
                  {"clitics": {"slots": [["PPRO"]], "mode": "order"}}, {"lemma": "nu", "tag": "CONN*", "gloss": "ruf", "feats": ["pos:V"]}):
            cond, args = Corpus._reading_cond(t, one=True)
            db = self.c.connect()
            try:
                plan = [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + Corpus.FITTING + " AND ".join(cond), [1, *args])]
                self.assertFalse([p for p in plan if p.startswith("SCAN")], t)
                # the same readings as the conditions for the whole corpus give
                whole, wargs = Corpus._reading_cond(t)
                for w, in db.execute("SELECT id FROM words").fetchall():
                    self.assertEqual([r["id"] for r in db.execute(Corpus.FITTING + " AND ".join(cond), [w, *args])],
                                     [r["id"] for r in db.execute(Corpus.FITTING + " AND ".join(whole), [w, *wargs])], (t, w))
            finally:
                db.close()

    def test_word_properties(self):
        self.assertEqual(self.count({"place": "first"})["1"], 2)
        self.assertEqual(self.count({"script": "part"})["1"], 1)
        self.assertEqual(self.count({"script": "full"})["1"], 0)
        self.assertEqual(self.count({"feats": ["clitic:ANY"]})["1"], 1)
        with self.assertRaises(QueryError):
            self.count({"place": "1) OR 1"})

    def test_word_lang(self):
        R = lambda *tags: dict(lang="Hit", readings=[SimpleNamespace(tag=t) for t in tags])
        for tags, want in ((["LUW.NOM.SG.C"], "Luw"), (["LUW.NOM.SG.C", "NOM.SG.C"], "Hit"), (["HURR.ESS||HITT.D/L.SG"], "Hit"), ([], "Hit")):
            self.assertEqual(build.word_lang(R(*tags)), want, tags)

    def test_determinatives(self):
        z, db = os.path.join(self.dir.name, "d.zip"), os.path.join(self.dir.name, "d.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/CTH 1_XML_TLH/D.xml", '<t><lb lnr="1" lg="Hit"/><w trans="a"><d>L<del_in/>Ú.ME.EŠ</d>a</w> <w trans="b"><d>URU</d>b</w> '
                       '<w trans="c"><sGr>URU</sGr></w> <w trans="d"><d>M</d>d</w> <w trans="e"><d>m.D</d>e</w> <w trans="f"><d>URUDU</d>f</w></t>')
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(z, db, 1)
        find = lambda *d: [x["form"] for h in Corpus(db).search({"terms": [{"det": list(d)}]})["hits"] for l in h["lines"] for x in l["words"] if x["id"] in h["ids"]]
        for det, want in ((["LÚ"], ["a"]), (["MEŠ"], ["a"]), (["URU"], ["b"]), (["m"], ["d", "e"]), (["D", "URUDU"], ["e", "f"]), (["GIŠ"], [])):
            self.assertEqual(find(*det), want, det)
        self.assertEqual(find("ANY"), ["a", "b", "d", "e", "f"])
        self.assertEqual(find("ANY", "GIŠ"), find("ANY"))

    def test_logograms(self):
        ws = ["<aGr>ŠA</aGr> <sGr>LUGAL</sGr>", "<aGr>Š<del_in/>A</aGr><del_fin/>", "<aGr>I-NA</aGr> <sGr>ŠÀ</sGr>",
              "<aGr>A-NA˽PA-NI</aGr> <d>D</d><sGr>UTU</sGr><aGr>-ŠI</aGr>", "<aGr>A+NA</aGr>", "ša-a"]
        ws.append("da-a-i")
        names = ["ŠA šalug", "šA", "I-NA inašà", "A-NA˽PA-NI ana", "a+na", "šaa", ""]
        body = " ".join(f'<w trans="{n}">{w}</w>' for n, w in zip(names, ws))
        z, db = os.path.join(self.dir.name, "l.zip"), os.path.join(self.dir.name, "l.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/CTH 1_XML_TLH/L.xml", f'<t><lb lnr="1" lg="Hit"/>{body}</t>')
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(z, db, 1)

        def find(**t):
            return {r[0] for r in Corpus(db).stats({"terms": [t], "by": "form"})["rows"]}
        for q in ("ŠA", "sa", "SA", "ša"):
            self.assertEqual(find(akk=q), {"ŠA", "šA"}, q)
        self.assertEqual(find(form="tai"), {"tai"})           # no form in the source
        self.assertEqual(find(form="dai"), {"tai"})
        self.assertEqual(find(form="dae"), set())
        self.assertEqual(find(form="dae", loose=True), {"tai"})
        self.assertEqual(find(plene=["any"]), {"tai", "šaa"})
        self.assertEqual(find(plene=["last", "first"]), {"šaa"})
        self.assertEqual(find(plene=["middle"]), {"tai"})
        self.assertEqual(find(sum="ŠÀ"), {"inašà"})
        self.assertEqual(find(sum="ŠA"), set())
        self.assertEqual(find(sum="*"), find(script="sum"))
        self.assertEqual(find(akk="*"), find(script="akk"))
        self.assertTrue(find(sum="*") and find(akk="*"))
        self.assertEqual(find(akk="a-na"), {"A-NA", "a+na"})
        self.assertEqual(find(lemma="ana"), {"A-NA", "a+na"})
        self.assertEqual(find(akk="ši", sum="utu", prep="PĀNI"), {"ana"})
        self.assertEqual(find(prep="ŠA"), {"šalug", "inašà"})      # ŠA I-NA ŠÀ: both
        self.assertEqual(find(prep=["ŠA", "PĀNI"]), find(prep="ŠA") | find(prep="PĀNI"))
        self.assertEqual(find(prep=["ANY", "ŠA"]), find(prep="ANY"))
        self.assertEqual(find(script=["full", "part"]), find(script="any"))
        self.assertTrue(find(script="syll"))
        self.assertFalse(find(script="syll") & find(script="any"))
        self.assertIn("tai", find(script="syll"))
        self.assertEqual(find(script="syll", sum="*"), set())
        self.assertEqual(find(script=["syll", "any"]), find(script="syll") | find(script="any"))
        self.assertEqual(find(akk="š*"), {"ŠA", "šA", "ana"})
        self.assertEqual(find(translit="ŠA"), {"ŠA", "šA"})
        self.assertEqual(find(translit="*ŠÀ"), {"inašà"})
        self.assertEqual(find(translit="*SA"), {"ŠA", "šA", "inašà"})

    def test_wackernagel(self):
        tags = {"PPRO.3SG.C.NOM": 1, "QUOT=REFL": 1, "CNJctr": 1, "OBPst": 1, "CNJadd=OBPk": 1,
                "CNJadd": 0, "FOC": 0, "POSS.3SG.D/L.SG": 0}
        words = "".join(f'<w trans="w{i}" mrp0sel="1" mrp1="a@b@NOM.SG@1@ += x@{t}@@">w{i}</w> '
                        for i, t in enumerate(tags))
        z, db = os.path.join(self.dir.name, "w.zip"), os.path.join(self.dir.name, "w.sqlite")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("top/CTH 1_XML_TLH/W.xml", f'<t><lb lnr="1" lg="Hit"/>{words}</t>')
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(z, db, 1)
        r = Corpus(db).stats({"terms": [{"clitics": {"slots": [["WACK"]]}}], "by": "cltag"})
        self.assertEqual({x[0] for x in r["rows"]}, {t for t, ok in tags.items() if ok})

    def test_dictionaries(self):
        hit = self.c.search(dict(terms=[dict(form="ḫalzai")]))["hits"][0]["ids"][0]
        x, = self.c.dictionaries(hit)
        self.assertEqual((x["lemma"], x["hfr"][0][1], x["hfr"][0][2:]), ("ḫalz=ai-", "rufen, schreien", [dictionary.HFR + "a?l=1&b=2", 1]))
        self.assertEqual(self.c.dictionaries(10 ** 9), [])

    def test_translations(self):
        hits = self.c.search(dict(terms=[dict(form="ḫalzai")], levels=[1, 2, 3, 4], translated=True))["hits"]
        self.assertEqual({k["text"] for h in hits for k in h["tr"]}, {"Und der König ruft.", "Er ruft."})
        self.assertTrue(hits[0]["tr"][0]["url"].endswith("#clid3"))
        d = self.c.document(hits[0]["doc_id"])
        self.assertEqual([len(k["words"]) for k in d["tr"]], [3, 2])                # nu LUGAL-uš ḫalzai; naš ḫalzai
        self.assertEqual(d["editions"], [["2", "https://x/2", "B"]])
        rows = list(self.c.export(dict(terms=[dict(form="ḫalzai")], levels=[1])))
        self.assertEqual([rows[1][rows[0].index(k)] for k in ("translation", "edition")], ["Und der König ruft.", "A. Nonym"])

    def test_empty(self):
        with self.assertRaises(QueryError):
            self.count({})

    def other(self, name, files):
        """A database of its own: {file name, or folder/file name: body of the text}"""
        z, db = os.path.join(self.dir.name, name + ".zip"), os.path.join(self.dir.name, name + ".sqlite")
        with zipfile.ZipFile(z, "w") as f:
            for title, body in files.items():
                f.writestr("top/" + ("" if "/" in title else "CTH 1_XML_TLH/") + f"{title}.xml", f"<t>{body}</t>")
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(z, db, 1)
        return Corpus(db)

    def test_pasted_diacritics(self):
        nfd = lambda s: unicodedata.normalize("NFD", s)
        self.assertNotEqual(nfd("ḫal-za-a-i"), "ḫal-za-a-i")
        for t in ({"translit": "ḫal-za-a-i"}, {"form": "ḫalzai"}, {"lemma": "ḫalzai-"}, {"sum": "LUGAL"}):
            k, v = next(iter(t.items()))
            self.assertEqual(self.count({k: nfd(v)}), self.count(t), t)
            self.assertTrue(sum(self.count(t).values()), t)
        self.assertEqual(self.count({"form": "ḫalzāi"})["1"], 2)      # a long vowel, as scholars write the word
        c = self.other("nfd", {"N": '<lb lnr="1" lg="Hit"/><w><aGr>ḪA-AN</aGr></w> <w>ḫa-an</w> <w><aGr>ḪA-AṢ</aGr></w>'})
        for q in ("ḪA-*", nfd("ḪA-*"), "ḫa-*"):
            self.assertEqual(c.search({"terms": [{"akk": q}]})["total"], 2, q)
        self.assertEqual(c.search({"terms": [{"translit": nfd("ḫa-an")}]})["total"], 2)
        self.assertEqual(c.search({"terms": [{"translit": nfd("ḪA-AṢ")}]})["total"], 1)

    def test_lemma_as_the_corpus_writes_it(self):
        lemmas = ["pai-/pā-@gehen", "pai-/pe-/piya-@geben", "pā-@x", "iye/a-@machen", "dai-/te-/ti(ya)-@setzen", "ti(ya)-@treten", "ḫalz=ai-@rufen"]
        c = self.other("lemma", {"L": '<lb lnr="1" lg="Hit"/>' + " ".join(
            f'<w trans="w{i}" mrp0sel="1" mrp1="{x}@3SG.PRS@@">w{i}</w>' for i, x in enumerate(lemmas))})

        def find(lemma):
            return {r[0].split(" «")[0] for r in c.stats({"terms": [{"lemma": lemma}], "by": "lemma"})["rows"]}
        for lemma in lemmas:                              # the lemma copied from the results finds itself
            name = lemma.split("@")[0]
            self.assertIn(name, find(name), name)
        self.assertEqual(find("pai-/pā-"), {"pai-/pā-"})
        self.assertEqual(find("pai-/pa-"), {"pai-/pā-"})
        self.assertEqual(find("pai-"), {"pai-/pā-", "pai-/pe-/piya-"})
        self.assertEqual(find("pa"), {"pai-/pā-", "pā-"})
        self.assertEqual(find("iye/a-"), {"iye/a-"})
        self.assertEqual(find("iya"), {"iye/a-"})
        self.assertEqual(find("ti(ya)-"), {"dai-/te-/ti(ya)-", "ti(ya)-"})
        self.assertEqual(find("dai-/te-/ti(ya)-"), {"dai-/te-/ti(ya)-"})
        self.assertEqual(find("ḫalz=ai-"), {"ḫalz=ai-"})
        self.assertEqual(find("/"), set())

    def test_tablet_held_twice_is_found_once(self):
        ta = ' mrp0sel="1" mrp1="ta@@CONNt@@"'
        text = '<lb lnr="1" lg="Hit"/><w>nu</w> <w{}>ta</w> <w>šu</w> <lb lnr="2" lg="Hit"/><w>{}</w> <w>mi</w>'
        c = self.other("copies", {
            # the same text in two projects and under two numbers; one copy has an analysis
            "CTH 390_XML_TLH/A 1": text.format("", "ki"), "CTH 390_XML_HFR/A 1": text.format(ta, "ki"), "CTH 999_XML_TLH/A 1": text.format("", "ki"),
            # two readings of one tablet, and the lines are numbered differently
            "CTH 391_XML_TLH/A 2": text.format(ta, "ki"), "CTH 999_XML_TLH/A 2": text.format(ta, "ku").replace('lnr="', 'lnr="x'),
            # other tablets
            "CTH 500_XML_TLH/B 1": text.format("", "ki"), "CTH 501_XML_TLH/A 3": "<lb lnr='1'/><w>nu</w> <w>a</w> <w>nu</w>",
            "CTH 502_XML_TLH/A 3": "<lb lnr='1'/><w>nu</w> <w>i</w> <w>nu</w>"})
        self.assertEqual(c.info()["meta"]["copies"], "3")

        def find(form, **k):
            q = dict(k, terms=[{"form": form}], size=100)
            hits = c.search(q)["hits"]
            rows = list(c.export(q))
            self.assertEqual(len(hits), len(rows) - 1)
            self.assertEqual(len(hits), sum(r[1] for r in c.stats(dict(q, by="doc"))["rows"]))
            return [(h["doc"], h["cth"], h["project"], [(x["cth"], x["project"], x["kind"]) for x in h["also"]]) for h in hits], rows
        hits, rows = find("nu")
        self.assertEqual(hits, [("A 1", 390, "HFR", [(390, "TLH", "analysis"), (999, "TLH", "analysis")]),      # the analysed copy is shown
                                ("A 2", 391, "TLH", [(999, "TLH", "same")]),                                    # line 1 is the same in both
                                ("B 1", 500, "TLH", []), ("A 3", 501, "TLH", []), ("A 3", 501, "TLH", []),
                                ("A 3", 502, "TLH", []), ("A 3", 502, "TLH", [])])
        copies = rows[0].index("other copies")
        self.assertEqual([r[copies] for r in rows[1:4]], ["CTH 390 (TLH): other analysis; CTH 999 (TLH): other analysis", "CTH 999 (TLH)", ""])
        # a filter that leaves only the other copy: the tablet is still found, and its first copy is named
        self.assertEqual(find("nu", cth="999")[0], [("A 1", 999, "TLH", [(390, "TLH", "same"), (390, "HFR", "analysis")]),
                                                    ("A 2", 999, "TLH", [(391, "TLH", "same")])])
        self.assertEqual(c.search({"terms": [{"lemma": "ta"}], "size": 100})["total"], 2)
        # the copies read the word differently: both readings are shown, whichever has the word found
        for form, cth, other in (("ki", 391, "xku mi"), ("ku", 999, "ki mi")):
            hits, rows = find(form, doc="A 2")
            self.assertEqual([(h[1], [x[2] for x in h[3]]) for h in hits], [(cth, ["reading"])], form)
            self.assertEqual(rows[1][rows[0].index("other reading")], other.lstrip("x"))
            hit, = c.search({"terms": [{"form": form}], "doc": "A 2"})["hits"]
            self.assertEqual([[w["form"] for w in l["words"]] for l in hit["also"][0]["lines"]], [other.lstrip("x").split()])
            self.assertEqual(hit["also"][0]["ids"], [None])
        # the word found is marked in the other reading too, where it has it
        hit, = c.search({"terms": [{"form": "mi"}], "doc": "A 2"})["hits"]
        twin, = hit["also"][0]["ids"]
        self.assertEqual([w["form"] for l in hit["also"][0]["lines"] for w in l["words"] if w["id"] == twin], ["mi"])
        # two words in two copies: one hit
        self.assertEqual(c.search({"terms": [{"form": "nu"}, {"form": "šu", "min": 2, "max": 2}], "doc": "A 1, A 2"})["total"], 2)

    def test_fragment_and_its_join_are_one_tablet(self):
        # the source holds a fragment as "A 5" and once more inside the join "A 5+": the same words are one hit
        text = '<lb lnr="1" lg="Hit"/><w>nu</w> <w>ta</w> <w>šu</w> <lb lnr="2" lg="Hit"/><w>ki</w> <w>mi</w>{}'
        c = self.other("joins", {"CTH 390_XML_TLH/A 5": text.format(""), "CTH 390_XML_TLH/A 5+": text.format(" <w>ku</w>"),
                                 # A 6+ is another tablet than A 6: nothing in common
                                 "CTH 391_XML_TLH/A 6": text.format(""), "CTH 391_XML_TLH/A 6+": "<lb lnr='1'/><w>a</w> <w>i</w> <w>nu</w>"})
        self.assertEqual(c.info()["meta"]["copies"], "1")
        q = {"terms": [{"form": "ta"}], "size": 100}
        hits = c.search(q)["hits"]
        self.assertEqual([(h["doc"], [(x["doc"], x["kind"]) for x in h["also"]]) for h in hits],
                         [("A 5+", [("A 5", "same")]), ("A 6", [])])
        rows = list(c.export(q))
        self.assertEqual(rows[1][rows[0].index("other copies")], "A 5: CTH 390 (TLH)")
        self.assertEqual(c.search({"terms": [{"form": "nu"}], "size": 100})["total"], 3)
        self.assertEqual(c.search({"terms": [{"form": "ku"}], "size": 100})["total"], 1)       # only the join has it

    def test_tablet_filter(self):
        names = ["KUB 1.1+", "KUB 1.13", "KUB 41.1", "KUB 1.1a", "KBo 69.1", "Bo 69", "Bo 6903", "KBo 3.22", "KUB 3.22", "DBH 46_2.13"]
        c = self.other("tablets", {n: '<lb lnr="1" lg="Hit"/><w>nu</w>' for n in names})

        def find(doc):
            return sorted(h["doc"] for h in c.search({"terms": [{"form": "nu"}], "doc": doc, "size": 100})["hits"])
        for doc, want in {"KUB 1.1": ["KUB 1.1+"], "kub 1.1+": ["KUB 1.1+"], "KUB1.1": ["KUB 1.1+"], "KUB  1.1": ["KUB 1.1+"],
                          "KUB 1": ["KUB 1.1+", "KUB 1.13", "KUB 1.1a"], "KUB 1.1*": ["KUB 1.1+", "KUB 1.13", "KUB 1.1a"],
                          "Bo 69": ["Bo 69"], "Bo 69*": ["Bo 69", "Bo 6903"], "kbo 69": ["KBo 69.1"], "3.22": ["KBo 3.22", "KUB 3.22"],
                          "KBo 3.22, Bo 69; KUB 41.1": ["Bo 69", "KBo 3.22", "KUB 41.1"], "KBo 3.2": [], "K?o 3.22": ["KBo 3.22"],
                          "%": [], "k_o 3.22": [], "DBH 46": ["DBH 46_2.13"], "": sorted(names), " , ": sorted(names)}.items():
            self.assertEqual(find(doc), want, doc)
        self.assertIsNone(tablet_names(None))
        with self.assertRaises(QueryError):
            tablet_names(5)
        # many * and ? in a row are one "anything": with ".*.*.*.*.*.*.*" the answer took hours, and a public site stood still
        long = "kub 1.1 (" + "sumerisch-akkadisch-hethitisch; " * 3 + ")"
        for doc, want in {"*******1": True, "KUB *?*?*?*?*?*?*?*?*?~": False, "* * * * * * * * *~": False, "KUB ?*?.1 (*)": True,
                          "kub ??* ?*?~": False, "kub**?**(*)": True, "*?.1*, *******~": True}.items():
            started = time.monotonic()
            self.assertEqual(bool(tablet_names(doc).search(long)), want, doc)
            self.assertLess(time.monotonic() - started, 1, doc)
        self.assertEqual(find("K*?*o **3.2?"), ["KBo 3.22"])
        self.assertEqual(find("* * *"), sorted(names))
        for doc in ("*a*a*a*a*", ", ".join(["KUB *"] * 21)):          # nobody needs these, and they would still be slow
            with self.assertRaises(QueryError, msg=doc):
                tablet_names(doc)

    def far(self):
        """Two words 59 lines apart and two more next to each other."""
        lines = {1: "pa-a", 60: "ta-a", 70: "ki-i ku-u"}
        return self.other("far", {"F": "".join(f'<lb lnr="{i}" lg="Hit"/>' + "".join(f"<w>{w}</w> " for w in lines.get(i, "mi").split())
                                               for i in range(1, 81))})

    def test_all_words_found_are_shown(self):
        c = self.far()
        q = {"terms": [{"translit": "pa-a"}, {"translit": "ta-a", "min": 1, "max": 200}], "unit": "doc"}
        hit, = c.search(q)["hits"]
        labels = [l["label"] for l in hit["lines"]]
        shown = {w["id"] for l in hit["lines"] for w in l["words"]}
        self.assertLessEqual(set(hit["ids"]), shown)
        self.assertEqual(labels, ["1", "…", "60"])                      # not sixty lines of text
        self.assertEqual([l["label"] for l in c.search(dict(q, context=1))["hits"][0]["lines"]], ["1", "2", "…", "59", "60", "61"])
        near, = c.search({"terms": [{"translit": "pa-a"}, {"form": "mi", "min": 20, "max": 20}], "unit": "doc"})["hits"]
        self.assertEqual([l["label"] for l in near["lines"]], [str(i) for i in range(1, 22)])     # a short passage has no break
        one, = c.search({"terms": [{"translit": "ki-i"}, {"translit": "ku-u"}], "context": 2})["hits"]
        self.assertEqual([l["label"] for l in one["lines"]], ["68", "69", "70", "71", "72"])

    def test_export_context_has_all_words_found(self):
        c = self.far()
        head, row = c.export({"terms": [{"translit": "pa-a"}, {"translit": "ta-a", "min": 1, "max": 200}], "unit": "doc"})
        self.assertEqual(row[head.index("context")], "pa-a … ta-a")
        head, row = c.export({"terms": [{"translit": "ki-i"}, {"translit": "ku-u"}]})
        self.assertEqual(row[head.index("context")], "ki-i ku-u")
        # a line of 200 words: the word found and its neighbours, not the first words of the line
        long = self.other("long", {"L": '<lb lnr="1" lg="Hit"/>' + " ".join(f"<w>{'ta' if i == 150 else 'mi'}</w>" for i in range(200))})
        head, row = long.export({"terms": [{"form": "ta"}]})
        self.assertEqual(row[head.index("context")], "… " + "mi " * 40 + "ta" + " mi" * 40 + " …")
        head, row, *_ = long.export({"terms": [{"form": "mi"}]})
        self.assertEqual(row[head.index("context")], "mi" + " mi" * 40 + " …")
        # words in one clause, and in clauses that follow each other: no break
        rows = list(self.c.export({"terms": [{"form": "nu"}, {"form": "ḫalzai", "min": 1, "max": 5}], "unit": "doc", "levels": [1, 2, 3, 4]}))
        self.assertEqual([r[rows[0].index("context")] for r in rows[1:]], ["nu LUGAL-uš ḫal-za-a-i", "nu LUGAL-uš ḫal-za-a-i na-aš ḫal-za-a-i"])

    def test_any_order_gives_a_passage_once(self):
        word = {"form": "ḫalzai", "min": 1, "max": 9}
        q = {"terms": [word, word], "unit": "doc", "levels": [1, 2, 3, 4]}
        ordered = self.c.search(q)
        self.assertEqual(ordered["total"], 1)
        both = self.c.search(dict(q, anyorder=True))
        self.assertEqual(both["total"], 1)
        self.assertEqual(sorted(both["hits"][0]["ids"]), sorted(ordered["hits"][0]["ids"]))
        # the words still may stand in the other order
        self.assertEqual(self.c.search({"terms": [{"form": "ḫalzai"}, {"form": "nu", "min": 1, "max": 2}], "unit": "doc", "anyorder": True})["total"], 1)
        three = self.c.search({"terms": [{"form": "*a*"}, {"form": "*a*", "max": 9}, {"form": "*a*", "max": 9}], "unit": "doc", "anyorder": True, "size": 100})
        self.assertEqual(len({tuple(sorted(h["ids"])) for h in three["hits"]}), three["total"])

    def test_frequencies_of_a_wrong_query(self):
        for q in ({"terms": [{"form": "nothing"}], "by": "lemma", "term": 3}, {"terms": [{"form": "nu"}], "by": "form", "term": 1},
                  {"terms": [{"form": "nu"}], "by": "form", "term": -1}, {"terms": [{"form": "nu"}], "by": "x"}):
            with self.assertRaises(QueryError, msg=q):
                self.c.stats(q)
        with self.assertRaises(QueryError):
            self.c.search({"terms": [{"form": "nu"}], "lang": ["Hit"]})
        # an empty list of features is no condition
        self.assertEqual(self.c.stats({"terms": [{"form": "nu", "feats": [[]]}], "by": "lemma"})["rows"], [["nu", 1, 1]])
        # only the readings that fit the query are counted
        self.assertEqual(self.c.stats({"terms": [{"feats": ["mood:IMP"]}], "by": "tag", "levels": [1, 2, 3, 4]})["rows"], [["2SG.IMP", 1, 1]])

    def test_server(self):
        srv = make_server(self.db, 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            q = quote(json.dumps({"terms": [{"lemma": "nu"}]}))
            for path in ("/", "/app.js", "/tags.js", "/clitics.js", "/style.css", "/title.woff2", "/api/info", "/api/dictionaries?q=" + quote('{"word": 1}'), f"/api/search?q={q}", f"/api/export?q={q}"):
                with urllib.request.urlopen(base + path) as r:
                    self.assertEqual(r.status, 200)
            req = urllib.request.Request(base + "/api/info", headers={"Host": "example.com"})
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(req)
            e.exception.close()
            # a wrong query gets an answer, the connection is not dropped
            for path, bad in (("stats", {"terms": [{"form": "nothing"}], "by": "lemma", "term": 3}), ("search", {"terms": [{"form": "nu"}], "lang": ["Hit"]}),
                              ("search", {"terms": [{"form": "nu"}], "doc": 5}), ("search", {"terms": "nu"}), ("export", {"terms": []})):
                with self.assertRaises(urllib.error.HTTPError, msg=bad) as e:
                    urllib.request.urlopen(f"{base}/api/{path}?q=" + quote(json.dumps(bad)))
                self.assertEqual(e.exception.code, 400, bad)
                e.exception.close()
        finally:
            srv.shutdown()
            srv.server_close()

    def test_many_visitors_at_once(self):
        # the queue of connections that wait to be taken had 5 places: with 24 visitors at once some were turned away
        srv = make_server(self.db, 0)                 # it listens, and nobody takes the connections yet
        waiting = []
        try:
            for _ in range(40):
                s = socket.create_connection(srv.server_address, timeout=3)
                s.sendall(b"GET /api/info HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n")
                waiting.append(s)
        except OSError as e:
            self.fail(f"connection {len(waiting) + 1} of 40 was not taken: {e}")
        finally:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                for s in waiting:
                    self.assertTrue(s.recv(100).startswith(b"HTTP/1.0 200"))
            finally:
                for s in waiting:
                    s.close()
                srv.shutdown()
                srv.server_close()

    def test_limits(self):
        word = {"form": "*a*"}
        n = len(Corpus(self.db).hits({"terms": [word]}))
        self.assertGreater(n, 1)

        class Small(Limits):
            cells, export = 2 * n, 1                                  # just enough for one word
        c = Corpus(self.db, Small)
        self.assertEqual(len(c.hits({"terms": [word]})), n)
        chain = {"terms": [word, dict(word, max=9), dict(word, max=9)], "unit": "doc", "anyorder": True}
        self.assertGreater(len(Corpus(self.db).hits(chain)), n // 2)
        with self.assertRaisesRegex(QueryError, "limit:rows"):
            c.hits(chain)
        with self.assertRaisesRegex(QueryError, "limit:export"):
            list(c.export({"terms": [word]}))

        # on your own computer no query is refused, but the lists of hits kept in memory have a size too
        class Local(Corpus):
            KEPT = 3 * n
        c = Local(self.db)
        queries = [{"terms": [word], "doc": doc} for doc in ("", "*", "Test")]
        for q in queries:
            self.assertEqual(len(c.hits(q)), n)
        self.assertEqual(len(c.cache), 1)                             # a list is two numbers for a hit: one fits, two do not
        Local.KEPT = 4 * n
        for q in queries:
            c.hits(q)
        self.assertEqual(len(c.cache), 2)
        self.assertGreater(len(c.hits(chain)), n // 2)                # a list larger than all the room is still given, and kept
        self.assertEqual(len(c.cache), 1)

        class Slow(Limits):
            seconds, step = -1, 1                                     # no time at all
        c = Corpus(self.db, Slow)
        with self.assertRaisesRegex(sqlite3.OperationalError, "interrupted"):   # the server answers limit:time
            c.hits({"terms": [word]})
        self.assertGreater(int(c.info()["meta"]["words"]), 0)         # the start of the site is not a query

    def test_public_site(self):
        srv = make_server(self.db, 0, "example.org")
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        q = quote(json.dumps({"terms": [{"lemma": "nu"}]}))

        def get(path, address="1.1.1.1", host="example.org"):
            req = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}{path}", headers={"Host": host, "X-Forwarded-For": address})
            try:
                with urllib.request.urlopen(req) as r:
                    return r.status, r.read().decode()
            except urllib.error.HTTPError as e:
                with e:
                    return e.code, e.read().decode()
        try:
            self.assertEqual(get("/", host="evil.example")[0], 403)
            self.assertIn("Disallow: /api/", get("/robots.txt")[1])
            info = json.loads(get("/api/info")[1])
            self.assertTrue(info["public"])
            self.assertIsNone(info["kloekhorst"])
            self.assertEqual(get("/kloekhorst.pdf")[0], 404)
            self.assertEqual(get("/api/document?q=" + quote('{"id": 1e999}'))[0], 400)
            srv.RequestHandlerClass.guard.burst = 3
            srv.RequestHandlerClass.guard.rate = 1e-9
            got = [get(f"/api/search?q={q}", "9.9.9.9, 2.2.2.2")[0] for _ in range(4)]
            self.assertEqual(got, [200, 200, 200, 429])
            self.assertEqual(get(f"/api/search?q={q}", "8.8.8.8, 2.2.2.2")[0], 429)     # a forged address does not help
            self.assertEqual(get(f"/api/search?q={q}", "3.3.3.3")[0], 200)
            srv.RequestHandlerClass.guard.turns = threading.BoundedSemaphore(1)
            srv.RequestHandlerClass.guard.wait = .05
            with srv.RequestHandlerClass.guard.turns:
                self.assertEqual(get(f"/api/search?q={q}", "4.4.4.4"), (503, '{"error": "limit:busy"}'))
            self.assertEqual(get(f"/api/search?q={q}", "4.4.4.4")[0], 200)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_log_of_queries(self):
        def ask(path, q, address="5.6.7.8"):
            req = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}/api/{path}?q=" + quote(json.dumps(q)),
                                         headers={"Host": "example.org", "X-Forwarded-For": address, "User-Agent": "Secret"})
            try:
                with urllib.request.urlopen(req) as r:
                    return r.read().decode("utf-8-sig")
            except urllib.error.HTTPError as e:
                with e:
                    return e.read().decode()
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "log")
            srv = make_server(self.db, 0, "example.org", log=folder)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                nu = {"terms": [{"lemma": "nu", "form": "", "kept": False, "clitics": {"slots": [], "mode": "order"}}], "unit": "clause", "cth": ""}
                total = json.loads(ask("search", {**nu, "seed": 7, "page": 1}))["total"]
                ask("search", {**nu, "seed": 7, "page": 2, "order": "random"})              # the same query
                ask("search", {**nu, "seed": 8, "page": 1})
                ask("stats", {**nu, "by": "lemma"})
                ask("export", nu)
                ask("search", {"terms": []})
                ask("signs", {"text": "nu"})
                ask("document", {"id": 1})
                ask("dictionaries", {"word": 1})
                ask("document", {"id": "x"})                                                # the page sends no such query
                corpus = srv.RequestHandlerClass.corpus
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    corpus.search = lambda q: 1 / 0                                         # a mistake of the program
                    self.assertEqual(ask("search", {**nu, "seed": 9}), '{"error": "internal"}')
                    corpus.search = lambda q: (_ for _ in ()).throw(sqlite3.DatabaseError("disk"))
                    self.assertEqual(ask("search", {**nu, "seed": 10}), '{"error": "database: disk"}')
                    corpus.search = lambda q: (_ for _ in ()).throw(sqlite3.OperationalError("interrupted"))
                    self.assertEqual(ask("search", {**nu, "seed": 7, "page": 3}), '{"error": "limit:time"}')
                    del corpus.search
                self.assertIn("ZeroDivisionError", err.getvalue())                          # the whole of it for docker compose logs
                srv.RequestHandlerClass.guard.burst = 0                                     # refused, not written
                self.assertIn("limit:rate", ask("search", nu, "6.6.6.6"))
            finally:
                srv.shutdown()
                srv.server_close()
            log = list(read(folder))
            self.assertEqual([x["kind"] for x in log], ["search", "search", "search", "stats", "export", "search", "document",
                                                        "dictionary", "document", "search", "search", "search"])
            self.assertEqual(log[0]["hits"], total)
            self.assertEqual(log[0]["q"], {"terms": [{"lemma": "nu"}], "unit": "clause", "seed": 7, "page": 1})
            self.assertEqual(log[5]["error"], "1–5 words")
            self.assertNotIn("fault", log[5])
            self.assertTrue("q" not in log[6] and "q" not in log[7] and log[6]["ms"] >= 0)  # which text it was is not written
            self.assertEqual(log[8]["q"], {"id": "x"})                                      # unless it failed
            self.assertRegex(log[8]["fault"], r"^ValueError: .* \(server\.py:\d+ answer\)$")
            self.assertRegex(log[9]["fault"], r"^ZeroDivisionError: division by zero \(server\.py:\d+ answer\)$")  # the last place in the program
            self.assertEqual(log[9]["error"], "internal")
            self.assertEqual([trouble(x) for x in log], [None] * 5 + ["query", None, None, "odd", "fault", "fault", "limit"])
            name, = os.listdir(folder)
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            for secret in ("5.6.7.8", "6.6.6.6", "127.0.0.1", "Secret"):
                self.assertNotIn(secret, text)
            out = "\n".join(report(folder))
            self.assertIn("queries: 5\n", out)                                              # the third page of a query is not one
            self.assertIn("texts opened: 2, словарей / dictionary entries: 1", out)
            self.assertIn("fault 2, возможный сбой / possible fault 1, лимит / limit 1, в запросе / in the query 1\n  limit:time 1", out)
            self.assertRegex(out, r"faults: time, what happened, query\n\S+ \S+  DatabaseError: disk \(.*\)  search lemma=nu \| unit=clause\n"
                                  r"\S+ \S+  ZeroDivisionError: division by zero \(.*\)  search lemma=nu")
            self.assertRegex(out, r"slowest: time, duration, outcome, query\n\S+ \S+ +\d+\.\d s +")
            self.assertIn("     4  lemma=nu | unit=clause", out)
        srv = make_server(self.db, 0, "example.org")                                        # without the log
        srv.server_close()
        self.assertIsNone(srv.RequestHandlerClass.journal)

    def test_log_does_not_stop_the_site(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()) as err:
            j = Journal(tmp)
            j.write("search", {"terms": [{"form": "a" * 5000}]}, 1)
            j.write("search", {"terms": [{"form": "\ud800\x1b[31m\x9b"}]}, 1)               # half a character, commands to the terminal
            deep = []
            for _ in range(100_000):
                deep = [deep]
            j.write("search", {"terms": deep}, 1)
            self.assertIn("not written", err.getvalue())
            path = os.path.join(tmp, os.listdir(tmp)[0])
            with open(path, "a", encoding="utf-8") as f:
                f.write('{"time": "2026-1\n')                                               # cut off
            self.assertEqual(["q" in x for x in read(tmp)], [False, True])
            self.assertTrue(all(line.replace("\n", "").isprintable() for line in report(tmp)))
            j.largest = 10
            j.write("search", {}, 1)
            self.assertEqual(len(list(read(tmp))), 2)
            self.assertIn("full", err.getvalue())
            Journal(path).write("search", {}, 1)                                            # a file, not a folder
        self.assertEqual(describe({"terms": [{"lemma": "nu"}, {"feats": ["case:NOM", "case:ACC"], "min": 1, "kept": True}], "seed": 5, "lang": "Hit"}),
                         "lemma=nu + feats=case:NOM,case:ACC min=1 kept | lang=Hit")

    def test_guard(self):
        g = Guard()
        g.burst, g.rate = 2, 1e-9
        self.assertEqual([g.admit(x) for x in ("2001:db8::1", "2001:db8::2", "2001:db8::3", "2001:db8:0:1::1")], [True, True, False, True])


class Transfer(unittest.TestCase):
    """Words that TLHdig leaves without analysis get candidates (parse.transfer)."""

    def test_transfer(self):
        """A word without analysis gets the candidates of the same spelling analysed elsewhere (parse.transfer)."""
        from hittite_corpus.parse import spellings
        udu = 'mrp1="UDU@Schaf@{ a → ACC.SG(UNM)} { b → ACC.PL(UNM)}@@"'
        dat = 'mrp1="UDU@Schaf@{ a → …:D/L.SG} { b → …:D/L.PL}@@"'
        head = XML.split("<lb ")[0] + '<lb lnr="{€1} obv. 1" lg="Hit"/>'
        tail = "</text></div1></body></AOxml>"
        one = head + f"""<w trans="UDU" mrp0sel="1a" {udu}><sGr>UDU</sGr></w> <w trans="UDU" {udu}><sGr>UDU</sGr></w>
<w trans="ANA UDU" {dat}><aGr>A-NA</aGr> <sGr>UDU</sGr></w> <w trans="nu" mrp0sel=" 1" mrp1="nu@@CONNn@@">nu</w>""" + tail
        two = head + """<w trans="UDU"><sGr>UDU</sGr></w> <w trans="ANA UDU"><aGr>A-NA</aGr> <sGr>UDU</sGr></w>
<w trans="GU₄"><sGr>GU₄</sGr></w> <w trans="UDU"><sGr>UD[U</sGr></w> <w>nu</w> <w lg="Akk"><sGr>UDU</sGr></w>""" + tail
        one = one.replace(tail, """ <w trans="nu" mrp0sel=" 1" mrp1="nu@@CONNn@@" mrp2="nu@@PAL.CONNn@@">nu</w>
<w trans="UDU" mrp0sel="1" mrp1="UDU@Schaf@NOM.SG(UNM)@@"><sGr>UDU</sGr></w>""" + tail)
        seen = spellings(parse(one.encode("utf-8"))[0].stream)
        self.assertEqual(seen[("UDU", "Hit", False), tuple(readings({1: udu[6:-1]}, "")[0])], 2)   # selected or not
        with tempfile.TemporaryDirectory() as d:     # the table has all the candidates of a spelling, wherever given
            with zipfile.ZipFile(d + "/t.zip", "w") as z:
                z.writestr("top/CTH 1_XML_x/One.xml", one)
            table = build.spelling_table(d + "/t.zip", ["top/CTH 1_XML_x/One.xml"], 1)
        self.assertEqual([r.tag for r in table["nu", "Hit", False]], ["CONNn", "PAL.CONNn"])
        w = parse(two.encode("utf-8"), table=table)[0].words
        self.assertEqual([[r.tag for r in x["readings"]] for x in w],
                         [["ACC.SG(UNM)", "ACC.PL(UNM)", "NOM.SG(UNM)"], ["PREP"], ["…:D/L.SG", "…:D/L.PL"], [], [],
                          ["CONNn"], []])                                # no Palaic nu: the text has no Palaic
        pal = parse(two.replace("<w>nu</w>", '<w>nu</w> <w lg="Pal">ti</w>').encode("utf-8"), table=table)[0].words
        self.assertEqual([r.tag for r in pal[5]["readings"]], ["CONNn", "PAL.CONNn"])
        only = {("nu", "Hit", False): table["nu", "Hit", False][1:]}     # nothing but the foreign analysis: it stays
        self.assertEqual([r.tag for r in parse(two.encode("utf-8"), table=only)[0].words[5]["readings"]], ["PAL.CONNn"])
        self.assertEqual([x.get("copied") for x in w], ["spelling", None, "spelling", None, None, "spelling", None])
        self.assertFalse(any(x["selected"] for x in w if x.get("copied")))
        self.assertEqual(corrections.first(w[0]), "")                    # for a correction TLHdig still has nothing
        # another spelling of the same word form, and numerals
        from hittite_corpus.parse import normal
        self.assertEqual(len({normal(t) for t in ("a-na", "a+na", "ana")}), 1)
        self.assertEqual(normal("Ḫa-at-ti"), normal("ḫa-at-ti"))
        self.assertEqual(normal("A-ri-in-na"), normal("a-ri-in-na"))
        self.assertEqual(normal("ka₄-du"), normal("qa-du"))
        self.assertNotEqual(normal("LUGAL-uš"), normal("lugal-uš"))
        self.assertNotEqual(normal("A-aš"), normal("a-aš"))
        self.assertEqual(normal("𒀹"), "")
        three = head + """<w trans="ḫatti" mrp1="ḫatt=i-@Ḫatti@GN.D/L.SG@@">ḫa-at-ti</w>
<w trans="1" mrp0sel=" 1" mrp1="1@ein@QUANcar@@"><num>1</num></w> <w>Ḫa-at-ti</w> <w>𒀹</w>
<w lg="Akk"><num>1</num></w> <w><num>77</num></w> <w>ḫa-at-tu</w>""" + tail
        doc = parse(three.encode("utf-8"))[0]
        w = parse(three.encode("utf-8"), table={k: c for (k, c), n in spellings(doc.stream).items()})[0].words
        self.assertEqual([x.get("copied") for x in w], [None, None, "form", None, "numeral", "numeral", None])
        self.assertEqual([[(r.gloss, r.tag) for r in x["readings"]] for x in w[2:6]],
                         [[("Ḫatti", "GN.D/L.SG")], [], [("ein", "QUANcar")], [("77", "QUANcar")]])
        # damaged but legible words, marks of the edition, and words with a chain of enclitics
        from hittite_corpus.parse import chain_table, clean
        self.assertEqual(clean("1/2"), "½")
        apel = 'mrp1="apa-@er@DEM2/3.GEN.SG@@"'
        four = head + "".join(f"""<w trans="apel" {apel}>a-pé-el</w> <w trans="x{i}" mrp1="x{i}@x@ADV@@">ta-{i}</w>
<w trans="x{i}pat" mrp1="x{i}@x@ADV@@ += pat@FOC@@">ta-{i}-pát</w> <w trans="x{i}wa" mrp1="x{i}@x@ADV@@ += wa@QUOT@@">ta-{i}-wa</w> <w trans="x{i}aš" mrp1="x{i}@x@ADV@@ += aš@PPRO.3SG.C.NOM@@">ta-{i}-aš</w>
""" for i in "abcde") + """<w>a-pé-el-pát</w> <w>a-pé-el-wa</w> <w>a-pé-<del_in/>el<del_fin/></w> <w>a-pé-el(-)</w>
<w><del_in/>a-pé-el<del_fin/></w> <w><del_in/><gap c="…"/><del_fin/>-pé-el</w> <w>a-pé-x</w>""" + tail
        doc = parse(four.encode("utf-8"))[0]
        table = {k: c for (k, c), n in spellings(doc.stream).items()}
        tails = chain_table(table)
        self.assertEqual(tails, {"pát": [("pat", "FOC")]})               # no -wa: often a part of the stem
        w = parse(four.encode("utf-8"), table=table, chains_=tails)[0].words[-7:]
        self.assertEqual([x.get("copied") for x in w], ["enclitics", None, "spelling,damaged", None,     # no a-pé-el(-)
                                                        "spelling,damaged", None, None])
        self.assertEqual([(r.lemma, r.tag, r.clitics, r.cltag) for r in w[0]["readings"]], [("apa-", "DEM2/3.GEN.SG", "pat", "FOC")])
        with tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(d + "/t.zip", "w") as z:
                z.writestr("top/CTH 1_XML_x/One.xml", one)
                z.writestr("top/CTH 1_XML_x/Two.xml", two)
            with contextlib.redirect_stdout(io.StringIO()):
                build.build(d + "/t.zip", d + "/c.sqlite", jobs=1)
            with contextlib.closing(sqlite3.connect(d + "/c.sqlite")) as db:
                self.assertEqual(db.execute("SELECT value FROM meta WHERE key = 'copied'").fetchone(), ("3",))
                self.assertEqual(db.execute("SELECT count(*), sum(w.oselected), sum(w.onread), sum(w.nread) FROM corrections c "
                                            "JOIN words w ON w.id = c.word WHERE c.status = 'copy'").fetchone(), (3, 0, 6, 0))


if __name__ == "__main__":
    unittest.main()
