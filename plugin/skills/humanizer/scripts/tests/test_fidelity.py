# -*- coding: utf-8 -*-
"""Tests for fidelity.py.

Run with:
    python3 -m unittest discover -s <path to>/scripts/tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import fidelity as F     # noqa: E402


def keys(res, direction, cat):
    return [it["key"] for it in res[direction].get(cat, [])]


def surfaces(res, direction, cat):
    return [it["surface"] for it in res[direction].get(cat, [])]


EN_BEFORE = """# Quarterly Report

Revenue rose 12.5% to $1,234,567.89 in Q3 2026 (Smith et al., 2020; Jones, 2021), as shown
in [12]. Results may suggest that demand is likely robust. See https://example.com/report
and doi 10.1000/xyz123, or write to anna@example.com. The CEO said: "We will not cut prices."
It was not a bad quarter on 30 November 2026 at 14:30.

```python
x = 3.45
```

| a | b |
|---|---|
| 1 | 2 |

We could add three people in Berlin. Contact [Name] for details.
"""

EN_AFTER = """# Quarterly report

Revenue rose 12% to $1.2 million in Q3 2026 (Smith et al., 2020), as shown in [12]. Results
show that demand is robust. See https://example.com/report. The CEO said: "We won't cut
prices." It was a good quarter on November 30, 2026 at 2:30 pm, up from 2025.

```python
x = 3.4
```

| a | b |
|---|---|
| 1 | 2 |

We will add 3 people in Munich.
"""


class NumberParsing(unittest.TestCase):

    def test_english(self):
        p = F.parse_number
        self.assertEqual(p("1,234.56", "en"), Decimal("1234.56"))
        self.assertEqual(p("1,234", "en"), Decimal("1234"))
        self.assertEqual(p("1.234", "en"), Decimal("1.234"))
        self.assertEqual(p("1,234,567", "en"), Decimal("1234567"))
        self.assertEqual(p("3.5", "en"), Decimal("3.5"))
        self.assertEqual(p("2026", "en"), Decimal("2026"))

    def test_german(self):
        p = F.parse_number
        self.assertEqual(p("1.234,56", "de"), Decimal("1234.56"))
        self.assertEqual(p("1.234", "de"), Decimal("1234"))          # thousands point
        self.assertEqual(p("1,234", "de"), Decimal("1.234"))         # decimal comma
        self.assertEqual(p("1.234.567", "de"), Decimal("1234567"))
        self.assertEqual(p("0,5", "de"), Decimal("0.5"))
        self.assertEqual(p("3.5", "de"), Decimal("3.5"))             # not a group of three
        self.assertEqual(p("12 250", "de"), Decimal("12250"))
        self.assertEqual(p("12\u00A0250", "de"), Decimal("12250"))

    def test_swiss(self):
        p = F.parse_number
        self.assertEqual(p("1'234.56", "ch"), Decimal("1234.56"))
        self.assertEqual(p("1’234.56", "ch"), Decimal("1234.56"))
        self.assertEqual(p("1.234", "ch"), Decimal("1.234"))         # never a thousands point
        self.assertEqual(p("3,5", "ch"), Decimal("3.5"))             # federal style
        self.assertEqual(p("10'000", "ch"), Decimal("10000"))
        self.assertEqual(p("45.–", "ch"), Decimal("45"))        # whole francs

    def test_same_string_three_values(self):
        vals = {loc: F.parse_number("1.234", loc) for loc in ("en", "de", "ch")}
        self.assertEqual(vals, {"en": Decimal("1.234"), "de": Decimal("1234"),
                                "ch": Decimal("1.234")})

    def test_not_a_number(self):
        self.assertIsNone(F.parse_number("1.2.3", "en"))             # version number
        self.assertIsNone(F.parse_number("abc", "en"))

    def test_locale_follows_language_and_variety(self):
        self.assertEqual(F.number_locale("en", "en"), "en")
        self.assertEqual(F.number_locale("de", "de"), "de")
        self.assertEqual(F.number_locale("de", "de-CH"), "ch")


class RoundTrip(unittest.TestCase):

    def test_identical_text_passes(self):
        res = F.check(EN_BEFORE, EN_BEFORE)
        self.assertEqual(res["summary"]["result"], "PASS")
        self.assertEqual(res["lost"], {})
        self.assertEqual(res["added"], {})
        self.assertIn("PASS (nothing lost or added)", F.render(res, "a", "b"))

    def test_whitespace_reflow_passes(self):
        reflowed = EN_BEFORE.replace("as shown\nin [12]", "as shown in\n[12]")
        self.assertEqual(F.check(EN_BEFORE, reflowed)["summary"]["result"], "PASS")

    def test_lost_and_added_items(self):
        res = F.check(EN_BEFORE, EN_AFTER)
        self.assertEqual(res["summary"]["result"], "REVIEW")
        self.assertEqual(keys(res, "lost", "numbers"), ["12.5|%", "1234567.89|USD"])
        self.assertEqual(keys(res, "added", "numbers"), ["12|%", "1200000|USD", "2025"])
        self.assertEqual(keys(res, "lost", "citations"), ["cite:jones 2021"])
        self.assertNotIn("citations", res["added"])
        self.assertEqual(keys(res, "lost", "dois"), ["10.1000/xyz123"])
        self.assertEqual(keys(res, "lost", "emails"), ["anna@example.com"])
        self.assertNotIn("urls", res["lost"])
        self.assertEqual(keys(res, "lost", "quotes"), ["We will not cut prices."])
        self.assertEqual(keys(res, "added", "quotes"), ["We won't cut prices."])
        self.assertEqual(keys(res, "lost", "placeholders"), ["[Name]"])
        self.assertEqual(keys(res, "lost", "names"), ["Berlin"])
        self.assertEqual(keys(res, "added", "names"), ["Munich"])

    def test_same_value_in_other_notation_is_not_a_loss(self):
        res = F.check(EN_BEFORE, EN_AFTER)
        ch = res["format_changed"]
        self.assertEqual([c["key"] for c in ch["numbers"]], ["3"])           # three -> 3
        self.assertEqual([c["key"] for c in ch["dates"]], ["date:2026-11-30"])
        self.assertEqual([c["key"] for c in ch["times"]], ["time:14:30"])
        self.assertNotIn("dates", res["lost"])
        self.assertNotIn("times", res["lost"])

    def test_code_blocks_and_tables(self):
        res = F.check(EN_BEFORE, EN_AFTER)
        self.assertFalse(res["code_blocks"]["identical"])
        d = res["code_blocks"]["differences"][0]
        self.assertEqual((d["before"], d["after"]), ("x = 3.45", "x = 3.4"))
        self.assertTrue(res["tables"]["identical"])
        # numbers inside code and tables are not reported twice as prose numbers
        self.assertNotIn("3.45", keys(res, "lost", "numbers"))
        changed_table = EN_BEFORE.replace("| 1 | 2 |", "| 1 | 3 |")
        res = F.check(EN_BEFORE, changed_table)
        self.assertFalse(res["tables"]["identical"])
        self.assertEqual(res["summary"]["result"], "REVIEW")

    def test_hedges_certainty_negation(self):
        res = F.check(EN_BEFORE, EN_AFTER)
        h = res["modality"]["hedges"]
        self.assertEqual((h["before"], h["after"], h["direction"]), (4, 0, "fewer"))
        self.assertEqual(h["changed_words"]["may"], [1, 0])
        self.assertEqual(h["changed_words"]["suggest"], [1, 0])
        self.assertEqual(res["modality"]["certainty"]["direction"], "more")
        n = res["modality"]["negation"]
        # the second negation sits inside a quotation, which the quotation check covers
        self.assertEqual((n["before"], n["after"], n["direction"]), (1, 0, "fewer"))
        out = F.render(res, "before.md", "after.md")
        self.assertIn("check that no claim was strengthened", out)
        self.assertIn("REVIEW", out)

    def test_hedge_change_alone_is_reviewed(self):
        res = F.check("The data suggest that sales may recover.",
                      "The data show that sales will recover.")
        self.assertEqual(res["summary"]["result"], "REVIEW")
        self.assertEqual(res["summary"]["hard_differences"], 0)
        self.assertEqual(res["modality"]["hedges"]["direction"], "fewer")

    def test_word_ratio(self):
        res = F.check("one two three four five six seven eight nine ten.",
                      "one two three four five.")
        self.assertEqual(res["words"]["ratio"], 0.5)

    def test_sign_and_unit_are_part_of_the_number(self):
        res = F.check("Margin changed by -3 % to 40 km.", "Margin changed by 3 % to 40 kg.")
        self.assertEqual(keys(res, "lost", "numbers"), ["-3|%", "40|km"])
        self.assertEqual(keys(res, "added", "numbers"), ["3|%", "40|kg"])

    def test_multiplicity(self):
        res = F.check("We saw 5 errors and 5 warnings.", "We saw 5 errors.")
        self.assertEqual(keys(res, "lost", "numbers"), ["5"])
        self.assertEqual(res["lost"]["numbers"][0]["count_before"], 2)
        self.assertEqual(res["lost"]["numbers"][0]["count_after"], 1)

    def test_citation_forms(self):
        before = ("Smith (2020) and Lee and Park (2019) disagree (see Brown, 2018, p. 4; "
                  "Wu et al. 2021). Others agree [3, 4] \\cite{kim2022,roe2023}.[^1] "
                  "In March 2020 it changed.")
        res = F.check(before, "Nothing remains.")
        self.assertEqual(sorted(keys(res, "lost", "citations")), sorted([
            "cite:smith 2020", "cite:lee park 2019", "cite:brown 2018", "cite:wu et al 2021",
            "num:[3,4]", "cite:kim2022", "cite:roe2023"]))
        self.assertEqual(keys(res, "lost", "footnotes"), ["fn:1"])
        self.assertEqual(keys(res, "lost", "dates"), ["date:2020-3-?"])     # not a citation

    def test_added_url_and_number_are_flagged(self):
        res = F.check("We grew last year.", "We grew 14% last year, see https://example.org/x.")
        self.assertEqual(keys(res, "added", "numbers"), ["14|%"])
        self.assertEqual(keys(res, "added", "urls"), ["https://example.org/x"])
        self.assertEqual(res["summary"]["hard_differences"], 2)

    def test_address_form_english(self):
        res = F.check("We recommend the plan. We tested it.", "You should take the plan. It was tested.")
        self.assertTrue(res["address_form"]["changed"])

    def test_british_spelling_kept(self):
        res = F.check("The colour of the centre was organised.",
                      "The color of the center was organized.")
        self.assertIn("American spellings added to a British text", res["variety_check"]["issues"])
        res = F.check("The colour of the centre was organised.",
                      "The colour of the centre was well organised.")
        self.assertEqual(res["variety_check"]["issues"], [])

    def test_inline_code_is_locked(self):
        res = F.check("Run `pip install foo==1.2` first.", "Run `pip install foo` first.")
        self.assertEqual(keys(res, "lost", "inline_code"), ["pip install foo==1.2"])
        self.assertEqual(keys(res, "added", "inline_code"), ["pip install foo"])
        self.assertNotIn("numbers", res["lost"])                      # code is not prose


class German(unittest.TestCase):

    DE = ("Der Umsatz stieg 2025 um 12,5 % auf 1.234.567,89 Euro. Laut Müller (2021) könnte "
          "das vermutlich anhalten. Wir empfehlen Ihnen, am 30.11.2026 um 14.30 Uhr die "
          "Maßnahme zu prüfen. Er sagte: „Das reicht nicht.“")

    def test_identical_passes(self):
        res = F.check(self.DE, self.DE)
        self.assertEqual(res["summary"]["result"], "PASS")
        self.assertEqual(res["number_locale"], "de")

    def test_number_format_variants_have_the_same_value(self):
        after = self.DE.replace("1.234.567,89 Euro", "1 234 567,89 EUR").replace("12,5 %", "12,5 Prozent")
        res = F.check(self.DE, after)
        self.assertNotIn("numbers", res["lost"])
        self.assertNotIn("numbers", res["added"])
        self.assertEqual(sorted(c["key"] for c in res["format_changed"]["numbers"]),
                         ["12.5|%", "1234567.89|EUR"])

    def test_rounded_number_is_lost(self):
        res = F.check(self.DE, self.DE.replace("12,5 %", "12 %"))
        self.assertEqual(keys(res, "lost", "numbers"), ["12.5|%"])
        self.assertEqual(keys(res, "added", "numbers"), ["12|%"])

    def test_date_and_time_notation(self):
        after = self.DE.replace("30.11.2026", "30. November 2026").replace("14.30 Uhr", "14:30 Uhr")
        res = F.check(self.DE, after)
        self.assertNotIn("dates", res["lost"])
        self.assertNotIn("times", res["lost"])
        self.assertEqual(res["format_changed"]["dates"][0]["key"], "date:2026-11-30")

    def test_dehedging_and_quote_and_citation(self):
        after = (self.DE.replace("könnte das vermutlich anhalten", "wird das anhalten")
                 .replace("Laut Müller (2021)", "Laut Experten")
                 .replace("„Das reicht nicht.“", "„Das reicht.“"))
        res = F.check(self.DE, after)
        self.assertEqual(res["modality"]["hedges"]["direction"], "fewer")
        self.assertEqual(res["modality"]["hedges"]["changed_words"]["könnte"], [1, 0])
        # the dropped «nicht» is inside a quotation: the quotation check reports it
        self.assertEqual(res["modality"]["negation"]["direction"], "unchanged")
        self.assertEqual(keys(res, "lost", "citations"), ["cite:müller 2021"])
        self.assertEqual(keys(res, "lost", "quotes"), ["Das reicht nicht."])
        self.assertEqual(keys(res, "added", "quotes"), ["Das reicht."])

    def test_noun_set_difference_is_check_these(self):
        res = F.check("Der Kunde zahlt die Rechnung im Januar.",
                      "Der Kunde zahlt die Rechnungen für das Projekt im Januar.")
        # inflection (Rechnung/Rechnungen) is absorbed by stemming; the new noun is listed
        self.assertNotIn("nouns", res["lost"])
        self.assertEqual(keys(res, "added", "nouns"), ["projekt"])
        self.assertEqual(res["summary"]["hard_differences"], 0)
        self.assertEqual(res["summary"]["to_check"], 1)
        self.assertIn("CHECK THESE", F.render(res, "a", "b"))

    def test_address_form_du_sie(self):
        res = F.check("Wir danken Ihnen für Ihre Geduld und melden uns bei Ihnen.",
                      "Wir danken dir für deine Geduld und melden uns bei dir.")
        self.assertEqual(res["address_form"]["before"]["form"], "Sie")
        self.assertEqual(res["address_form"]["after"]["form"], "du")
        self.assertTrue(res["address_form"]["changed"])
        self.assertEqual(res["summary"]["result"], "REVIEW")

    def test_sie_as_she_is_not_formal_address(self):
        res = F.check("Sie kam spät. Dann ging sie.", "Sie kam spät. Dann ging sie nach Hause.")
        self.assertEqual(res["address_form"]["before"]["form"], "none")

    def test_german_number_words(self):
        res = F.check("Wir warten drei Wochen.", "Wir warten 3 Wochen.")
        self.assertNotIn("numbers", res["lost"])
        self.assertEqual(res["format_changed"]["numbers"][0]["key"], "3|week")
        res = F.check("Wir warten drei Wochen.", "Wir warten vier Wochen.")
        self.assertEqual(keys(res, "lost", "numbers"), ["3|week"])

    def test_magnitude_words(self):
        res = F.check("Der Umsatz lag bei CHF 1,84 Mio.", "Der Umsatz lag bei CHF 1'840'000.",
                      lang="de-ch")
        self.assertNotIn("numbers", res["lost"])
        res = F.check("Sales were $3.5 million.", "Sales were $3,500,000.")
        self.assertNotIn("numbers", res["lost"])
        res = F.check("Sales were $3.5 million.", "Sales were $3.5 billion.")
        self.assertEqual(keys(res, "lost", "numbers"), ["3500000|USD"])


class Swiss(unittest.TestCase):

    CH = ("Die Massnahme an der Bahnhofstrasse kostet CHF 1'234.50 und ist gemäss Plan gross "
          "genug. Er sagte: «Das ist gut.» Wir danken Ihnen für Ihre Geduld.")

    def test_variety_detected_and_locale(self):
        res = F.check(self.CH, self.CH)
        self.assertEqual(res["variety"], "de-CH")
        self.assertEqual(res["number_locale"], "ch")
        self.assertEqual(res["summary"]["result"], "PASS")

    def test_eszett_appearing_in_swiss_text(self):
        after = self.CH.replace("Massnahme", "Maßnahme").replace("gross", "groß")
        res = F.check(self.CH, after)
        self.assertEqual(res["variety"], "de-CH")                     # fixed by the original
        issues = " | ".join(res["variety_check"]["issues"])
        self.assertIn("ß appears in a Swiss text", issues)
        self.assertIn("Maßnahme", issues)
        self.assertEqual(res["summary"]["result"], "REVIEW")

    def test_quote_style_change(self):
        after = self.CH.replace("«Das ist gut.»", "„Das ist gut.“")
        res = F.check(self.CH, after)
        self.assertTrue(res["variety_check"]["quote_style_changed"])
        self.assertNotIn("quotes", res["lost"])                       # same words, other glyphs
        self.assertTrue(any("quotation marks appear in a Swiss text" in i
                            for i in res["variety_check"]["issues"]))

    def test_swiss_number_rewritten_in_german_format(self):
        after = self.CH.replace("1'234.50", "1.234,50")
        res = F.check(self.CH, after)
        self.assertNotIn("numbers", res["lost"])                      # same value
        self.assertEqual(res["format_changed"]["numbers"][0]["key"], "1234.5|CHF")

    def test_swiss_amount_changed(self):
        res = F.check(self.CH, self.CH.replace("1'234.50", "1'243.50"))
        self.assertEqual(keys(res, "lost", "numbers"), ["1234.5|CHF"])
        self.assertEqual(keys(res, "added", "numbers"), ["1243.5|CHF"])

    def test_german_text_turned_swiss_is_reported(self):
        de = "Die Maßnahme ist groß und die Straße ist lang. " * 3
        res = F.check(de, de.replace("ß", "ss"))
        self.assertTrue(any("replaced by ss" in i for i in res["variety_check"]["issues"]))


class CommandLine(unittest.TestCase):

    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        self.addCleanup(os.remove, path)
        return path

    def _run(self, *args):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "fidelity.py")] + list(args),
                              capture_output=True)

    def test_exit_status_zero_on_review_and_pass(self):
        b, a = self._write(EN_BEFORE), self._write(EN_AFTER)
        res = self._run(b, a)
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        out = res.stdout.decode("utf-8")
        self.assertIn("RESULT: REVIEW", out)
        self.assertIn("LOST", out)
        self.assertIn("ADDED", out)
        res = self._run(b, b)
        self.assertEqual(res.returncode, 0)
        self.assertIn("RESULT: PASS (nothing lost or added)", res.stdout.decode("utf-8"))

    def test_json(self):
        b, a = self._write(EN_BEFORE), self._write(EN_AFTER)
        res = self._run(b, a, "--json", "--lang", "en")
        self.assertEqual(res.returncode, 0)
        data = json.loads(res.stdout.decode("utf-8"))
        self.assertEqual(data["summary"]["result"], "REVIEW")
        for key in ("lost", "added", "format_changed", "modality", "words", "address_form",
                    "variety_check", "code_blocks", "tables"):
            self.assertIn(key, data)

    def test_script_failure_is_nonzero(self):
        res = self._run(os.path.join(HERE, "missing_a.md"), os.path.join(HERE, "missing_b.md"))
        self.assertEqual(res.returncode, 2)


INV_EN = """# Q3 report for the board

Subject: figures

Revenue rose 12% to CHF 1.84 million in the third quarter of 2026 (Smith et al., 2020), as
Anna Meier of Northwind Trading told the board on 30 November 2026 at 14:30. The return rate
went from 8% to 11%. "We will not cut prices," she said.

## Findings

1. Revenue grew by 12 percent, to CHF 1.84 million, with two new product lines.
2. The warehouse move to Basel is now planned for 15 January 2027 and will take six weeks.
3. Customer acquisition cost rose 23%; see https://example.com/q3 and doi 10.1000/xyz123.

| quarter | revenue |
|---|---|
| Q2 | 1.64 |

Write to anna@example.com or ask [Name]. The 12% figure excludes returns [3].
"""

INV_DE = """Sehr geehrte Frau Meier

Der Umsatz stieg im dritten Quartal um 12 % auf 1,84 Mio. Franken. Mit CHF 1'840'000 liegt er
über dem Plan. Herr Dr. Keller von der Zürcher Kantonalbank hat am 30.11.2026 bestätigt, dass
die Rückgabequote bei 11 Prozent liegt. Ein klassischer Rahmen Charakter hat, heisst es.
«Wir senken die Preise nicht», sagte er um 14.30 Uhr.

Freundliche Grüsse
"""


class Inventory(unittest.TestCase):

    def test_groups_and_repeats_english(self):
        res = F.inventory(INV_EN, lang="en")
        g = res["groups"]
        self.assertEqual(list(g), ["money", "percentages", "figures", "numbers", "dates", "names",
                                   "quotes", "citations", "links", "placeholders"])
        money = g["money"]["items"]
        self.assertEqual([(r["key"], r["count"], r["lines"]) for r in money],
                         [("1840000|CHF", 2, [5, 11])])
        self.assertEqual(g["money"]["n_repeated"], 1)
        pct = dict((r["key"], r) for r in g["percentages"]["items"])
        self.assertEqual(sorted(pct), ["11|%", "12|%", "23|%", "8|%"])
        self.assertEqual(pct["12|%"]["count"], 3)                  # 12%, 12 percent, 12%
        self.assertEqual(pct["12|%"]["lines"], [5, 11, 19])
        self.assertEqual(pct["8|%"]["count"], 1)
        self.assertIn("{12%}", pct["12|%"]["context"])
        self.assertEqual([r["key"] for r in g["figures"]["items"]], ["6|week"])
        dates = [r["key"] for r in g["dates"]["items"]]
        for key in ("year:2026", "date:2026-11-30", "time:14:30", "date:2027-1-15"):
            self.assertIn(key, dates)
        names = [r["item"] for r in g["names"]["items"]]
        for name in ("Anna Meier", "Northwind Trading", "Basel"):
            self.assertIn(name, names)
        self.assertNotIn("Revenue", names)                         # sentence-initial common word
        self.assertNotIn("November", names)                        # a date, not a name
        self.assertEqual([r["key"] for r in g["quotes"]["items"]], ["We will not cut prices,"])
        cites = [r["key"] for r in g["citations"]["items"]]
        self.assertIn("cite:smith et al 2020", cites)
        self.assertIn("num:[3]", cites)
        links = [r["key"] for r in g["links"]["items"]]
        self.assertEqual(sorted(links), ["10.1000/xyz123", "anna@example.com",
                                         "https://example.com/q3"])
        self.assertEqual([r["item"] for r in g["placeholders"]["items"]], ["[Name]"])
        self.assertEqual(res["totals"]["placeholders"], 1)
        self.assertGreaterEqual(res["totals"]["repeated"], 2)

    def test_list_markers_headings_and_tables_are_not_figures(self):
        res = F.inventory(INV_EN, lang="en")
        nums = [r["key"] for r in res["groups"]["numbers"]["items"]]
        self.assertEqual(nums, ["2"])                               # "two new product lines"
        self.assertNotIn("1.64", json.dumps(res))                   # table cell
        for r in res["groups"]["numbers"]["items"] + res["groups"]["dates"]["items"]:
            self.assertNotIn(1, r["lines"])                         # nothing from the heading

    def test_german_inventory_and_name_proxy(self):
        res = F.inventory(INV_DE, lang="auto")
        self.assertEqual(res["variety"], "de-CH")
        g = res["groups"]
        money = g["money"]["items"]
        self.assertEqual([(r["key"], r["count"]) for r in money], [("1840000|CHF", 2)])
        self.assertIn("1,84 Mio. Franken", money[0]["item"])
        self.assertIn("CHF 1'840'000", money[0]["item"])            # both notations are shown
        self.assertEqual(sorted(r["key"] for r in g["percentages"]["items"]), ["11|%", "12|%"])
        dates = [r["key"] for r in g["dates"]["items"]]
        self.assertIn("date:2026-11-30", dates)
        self.assertIn("time:14:30", dates)
        names = [r["item"] for r in g["names"]["items"]]
        self.assertIn("Frau Meier", names)
        self.assertTrue(any("Keller" in n for n in names))
        self.assertTrue(any("Kantonalbank" in n for n in names))
        self.assertNotIn("Rahmen Charakter", names)                 # two nouns, no name
        self.assertNotIn("CHF", names)
        self.assertEqual([r["key"] for r in g["quotes"]["items"]],
                         ["Wir senken die Preise nicht"])
        self.assertIn("proxy", res["note"])

    def test_empty_and_plain_text(self):
        res = F.inventory("", lang="en")
        self.assertEqual(res["totals"], {"items": 0, "repeated": 0, "placeholders": 0})
        res = F.inventory("We met and talked. It went well and we agreed to meet again.", lang="en")
        self.assertEqual(res["totals"]["items"], 0)
        out = F.render_inventory(res, "x.md")
        self.assertIn("None found: amounts of money", out)
        self.assertTrue(out.rstrip().endswith(F.INVENTORY_LIMITS))

    def test_render_marks_repeats_and_caps_long_groups(self):
        text = INV_EN + "\n" + " ".join("We counted %d widgets." % n for n in range(101, 131))
        res = F.inventory(text, lang="en")
        out = F.render_inventory(res, "x.md")
        self.assertIn("AMOUNTS OF MONEY (1; 1 more than once)", out)
        self.assertRegex(out, r"CHF 1\.84 million\s+×2\s+L5,11")
        self.assertRegex(out, r"12% / 12 percent\s+×3\s+L5,11,19")
        self.assertIn("… 19 more (use --max N or --json)", out)
        self.assertLess(len(out.splitlines()), 75)
        full = F.render_inventory(res, "x.md", max_items=0)
        self.assertNotIn("more (use --max", full)
        self.assertIn("130", full)
        self.assertEqual(len(res["groups"]["numbers"]["items"]), 31)      # JSON has everything

    def test_command_line(self):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(INV_EN)
        self.addCleanup(os.remove, path)
        run = lambda *a: subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "fidelity.py")] + list(a), capture_output=True)
        res = run("--inventory", path, "--lang", "en")
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        out = res.stdout.decode("utf-8")
        self.assertTrue(out.startswith("fidelity --inventory: "))
        for title in ("AMOUNTS OF MONEY", "PERCENTAGES", "DATES, YEARS AND TIMES", "NAMES",
                      "QUOTATIONS", "CITATIONS AND REFERENCES", "URLS, DOIS AND E-MAIL ADDRESSES",
                      "PLACEHOLDERS"):
            self.assertIn(title, out)
        res = run("--inventory", path, "--json")
        data = json.loads(res.stdout.decode("utf-8"))
        self.assertEqual(data["file"], path)
        self.assertEqual(data["groups"]["money"]["items"][0]["count"], 2)
        self.assertNotIn("_pos", json.dumps(data))
        # wrong use fails cleanly
        self.assertEqual(run("--inventory", path, path).returncode, 2)
        self.assertEqual(run(path).returncode, 2)
        self.assertEqual(run("--inventory", os.path.join(HERE, "missing.md")).returncode, 2)
        # the two-file comparison still works
        res = run(path, path)
        self.assertIn("RESULT: PASS", res.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
