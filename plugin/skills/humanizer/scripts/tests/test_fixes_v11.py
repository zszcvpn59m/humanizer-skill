# -*- coding: utf-8 -*-
"""Tests for the fixes made after the first blind test (version 1.1.0):
the skill's own markers, long template placeholders, placeholders in a
subject line, unchanged sentences, curly-apostrophe contractions, guillemet
pairing, number context, «etwa», German names, the Swiss ss list and the
meter's --spans option.

Run with:
    python3 -m unittest discover -s <path to>/scripts/tests
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import fidelity as F      # noqa: E402
import textcore as tc     # noqa: E402


def names_of(text, lang):
    res = F.inventory(text, lang)
    return [r["item"] for r in res["groups"]["names"]["items"]]


class Markers(unittest.TestCase):
    def test_strip_and_count(self):
        t = "The effect was large [author: which benchmark?]. Es stieg [Autor: welche Zahl?] stark."
        self.assertEqual(tc.count_markers(t), 2)
        self.assertEqual(tc.strip_markers(t), "The effect was large. Es stieg stark.")

    def test_citation_and_placeholder_are_not_markers(self):
        t = "As shown in [12] and by [Smith 2010], dear [Name]."
        self.assertEqual(tc.count_markers(t), 0)

    def test_markers_left_out_of_fidelity(self):
        before = "The results suggest a moderate effect."
        after = "The results suggest a moderate effect [author: roughly how large?]."
        res = F.check(before, after, "en")
        self.assertEqual(res["markers"]["after"], 1)
        self.assertEqual(res["modality"]["hedges"]["before"], res["modality"]["hedges"]["after"])
        self.assertNotIn("placeholders", res["added"])
        self.assertEqual(res["summary"]["result"], "PASS")


class Placeholders(unittest.TestCase):
    def test_long_template_instruction(self):
        t = ("[Briefly state the impact, e.g. production schedules have been pushed back and we "
             "are at risk of missing commitments to our own customers.]")
        self.assertTrue(tc.PLACEHOLDER_RE.search(t))

    def test_long_ordinary_bracket_is_not_a_placeholder(self):
        t = ("[see the discussion of the earlier estimates in the second chapter, where the method "
             "and its limits are set out at length]")
        self.assertIsNone(tc.PLACEHOLDER_RE.search(t))

    def test_subject_line_placeholders_in_inventory(self):
        t = ("Subject: Order [PO Number] overdue, date needed by [Date]\n\nDear [Name],\n\n"
             "Our order [PO Number] is late.\n")
        res = F.inventory(t, "en")
        items = [r["item"] for r in res["groups"]["placeholders"]["items"]]
        self.assertIn("[Date]", items)
        po = [r for r in res["groups"]["placeholders"]["items"] if r["item"] == "[PO Number]"][0]
        self.assertEqual(po["count"], 2)


class UnchangedSentences(unittest.TestCase):
    def test_counts_word_for_word_sentences(self):
        before = ("Revenue rose by 12 percent in the third quarter. Returns climbed from 8 to 11 "
                  "percent over the same period. The move slipped.")
        after = ("Revenue rose by 12 percent in the third quarter. More orders came back: returns "
                 "went from 8 to 11 percent. The move slipped.")
        u = F.check(before, after, "en")["unchanged_sentences"]
        self.assertEqual(u["kept"], 1)            # the three-word sentence does not count
        self.assertEqual(u["sentences_after"], 2)

    def test_quote_and_space_normalisation(self):
        before = "We said “never again”   in the report."
        after = 'We said "never again" in the report.'
        self.assertEqual(F.check(before, after, "en")["unchanged_sentences"]["kept"], 1)


class ListsAndQuotes(unittest.TestCase):
    def test_ordered_list_numbers_are_not_figures(self):
        before = "I need two things:\n\n1. A firm date.\n2. A short explanation.\n"
        after = "I need two things: a firm date and a short explanation.\n"
        res = F.check(before, after, "en")
        self.assertNotIn("numbers", res["lost"])

    def test_numbered_headings_are_not_figures(self):
        before = "**1. Revenue rose 12%.**\nText.\n\n## 2. Outlook\n\nIt grew 3 times.\n"
        after = "## Revenue\n\nRevenue rose 12%.\n\n## Outlook\n\nIt grew 3 times.\n"
        res = F.check(before, after, "en")
        self.assertNotIn("numbers", res["lost"])

    def test_hedge_inside_a_quotation_is_not_counted(self):
        before = 'An estimate or "as soon as possible" will not do.'
        after = 'An answer like "as soon as possible" will not do.'
        res = F.check(before, after, "en")
        self.assertNotIn("possible", res["modality"]["hedges"]["changed_words"])


class EnglishNames(unittest.TestCase):
    def test_curly_contractions_are_not_names(self):
        t = "Yesterday I’d hoped for rain, and I’ll say it went well with Eric and Nunu."
        found = names_of(t, "en")
        self.assertNotIn("I’d", found)
        self.assertNotIn("I’ll", found)


class Quotations(unittest.TestCase):
    def test_no_quote_between_two_guillemet_quotes(self):
        t = "Der Bund teilte RUAG in «RUAG International» und «RUAG MRO Schweiz» auf.\n"
        res = F.inventory(t, "de")
        quotes = [r["item"] for r in res["groups"]["quotes"]["items"]]
        self.assertEqual(sorted(quotes), ["«RUAG International»", "«RUAG MRO Schweiz»"])

    def test_reversed_guillemets_still_found(self):
        t = "Er nannte es »eine Wende« und blieb dabei.\n"
        res = F.inventory(t, "de")
        quotes = [r["item"] for r in res["groups"]["quotes"]["items"]]
        self.assertEqual(quotes, ["»eine Wende«"])


class Context(unittest.TestCase):
    def test_number_marked_as_whole_token(self):
        t = "Die Abrechnung 2019/20 wurde geprüft. Der Vertrag vom März 2018 regelt in Artikel 8 die Rechte.\n"
        res = F.inventory(t, "de")
        rows = {r["item"]: r["context"] for g in res["groups"].values() for r in g["items"]}
        self.assertIn("2019/{20}", rows.get("20", ""))
        self.assertIn("Artikel {8}", rows.get("8", ""))


class Etwa(unittest.TestCase):
    def test_exemplifying_etwa_is_no_hedge(self):
        before = "Subgruppen, etwa nach Alter oder Vorkenntnissen, wurden nicht untersucht."
        after = "Subgruppen nach Alter oder Vorkenntnissen wurden nicht untersucht."
        res = F.check(before, after, "de")
        self.assertEqual(res["modality"]["hedges"]["before"], 0)

    def test_etwa_before_number_is_a_hedge(self):
        before = "Der Anteil stieg auf etwa 20 Prozent."
        after = "Der Anteil stieg auf 20 Prozent."
        res = F.check(before, after, "de")
        self.assertEqual(res["modality"]["hedges"]["before"], 1)
        self.assertEqual(res["modality"]["hedges"]["after"], 0)


class GermanNames(unittest.TestCase):
    TEXT = ("Die Bilanzen sind seit dem Kollaps von Lehman Brothers stark gewachsen. "
            "Ein Sprecher von der Credit Suisse sieht das anders. In Japan kauft die Bank of Japan "
            "weiter Anleihen. Die Verringerung der Bilanzsummen dauert Jahre, und rund "
            "40 Milliarden Franken stehen zur Diskussion.\n")

    def test_names_found(self):
        found = names_of(self.TEXT, "de")
        for name in ("Lehman Brothers", "Credit Suisse", "Bank of Japan"):
            self.assertIn(name, found)

    def test_genitive_and_quantity_are_no_names(self):
        found = names_of(self.TEXT, "de")
        self.assertNotIn("Verringerung der Bilanzsummen", found)
        self.assertNotIn("Milliarden Franken", found)
        self.assertFalse(any(n.startswith("Kollaps") for n in found))

    def test_label_before_colon_opens_the_sentence(self):
        found = names_of("Titel: Globale Zentralbanken bereiten sich vor.\n", "de")
        self.assertNotIn("Globale Zentralbanken", found)


class SwissSpelling(unittest.TestCase):
    def test_aufschluss_is_not_a_swiss_form(self):
        self.assertIsNone(tc._SWISS_SS_RE.search("Das Ergebnis war aufschlussreich."))
        self.assertIsNotNone(tc._SWISS_SS_RE.search("Die Strasse ist gross."))


class MeterSpans(unittest.TestCase):
    def test_spans_without_number_and_marker_note(self):
        text = ("Revenue grew by twelve percent [author: against which quarter?]. "
                "Returns rose too, and the warehouse move slipped to the first quarter. ") * 6
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(text)
            path = fh.name
        try:
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "measure.py"), path,
                                "--genre", "report", "--spans"],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("marker(s) left out of the measurement", p.stdout)
            self.assertNotIn("bracketed placeholders", p.stdout.split("PLACES TO LOOK")[0])
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
