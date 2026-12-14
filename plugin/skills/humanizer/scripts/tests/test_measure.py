# -*- coding: utf-8 -*-
"""Tests for measure.py and textcore.py.

Run with:
    python3 -m unittest discover -s <path to>/scripts/tests
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import measure as M      # noqa: E402
import textcore as tc    # noqa: E402

LEX = M.load_lexicon()
NO_BANDS = {}


def analyse(text, lang, genre="web", bands=None):
    return M.analyze_text(text, lang=lang, genre=genre,
                          bands=NO_BANDS if bands is None else bands, lexicon=LEX)


def count(text, key, lang, genre="web"):
    f = analyse(text, lang, genre).features.get(key)
    return None if f is None else f["count"]


def matches(text, key, lang, genre="web"):
    return [s["match"] for s in analyse(text, lang, genre).features[key]["spans"]]


def sents(text, lang):
    return [s.text for s in tc.split_sentences(text, lang)]


FILLER_EN = ("The team met on Tuesday to review the plan for the next quarter. "
             "Anna brought the figures from the warehouse and Ben had the customer list. "
             "They went through each item slowly because two of the numbers did not agree. ") * 4
FILLER_DE = ("Das Team traf sich am Dienstag, um den Plan für das nächste Quartal zu prüfen. "
             "Anna brachte die Zahlen aus dem Lager mit, und Ben hatte die Kundenliste dabei. "
             "Sie gingen jede Position langsam durch, weil zwei Zahlen nicht stimmten. ") * 4


class SentenceSplitting(unittest.TestCase):

    def test_german_abbreviations_dates_ordinals(self):
        t = ("Wir liefern z. B. am 15. März 2024, d. h. vor Ostern. Das kostet ca. 1.234,56 Euro. "
             "Dr. Meier (vgl. S. 12) sagt: „Das geht!“ Danach folgte das 3. Quartal. "
             "Der Umsatz lag bei 5 Mio. Euro. Nr. 7 fehlt noch.")
        self.assertEqual(sents(t, "de"), [
            "Wir liefern z. B. am 15. März 2024, d. h. vor Ostern.",
            "Das kostet ca. 1.234,56 Euro.",
            "Dr. Meier (vgl. S. 12) sagt: „Das geht!“",
            "Danach folgte das 3. Quartal.",
            "Der Umsatz lag bei 5 Mio. Euro.",
            "Nr. 7 fehlt noch.",
        ])

    def test_german_number_at_sentence_end(self):
        self.assertEqual(sents("Wir erreichten Platz 3. Unser Team war zufrieden.", "de"),
                         ["Wir erreichten Platz 3.", "Unser Team war zufrieden."])
        self.assertEqual(sents("Das war 2020. Danach kam die Krise.", "de"),
                         ["Das war 2020.", "Danach kam die Krise."])

    def test_german_word_that_looks_like_abbreviation(self):
        # "Art." is an abbreviation only before a number
        self.assertEqual(sents("Das ist eine andere Art. Peter kam später.", "de"),
                         ["Das ist eine andere Art.", "Peter kam später."])
        self.assertEqual(sents("Siehe Art. 5 der Verordnung.", "de"),
                         ["Siehe Art. 5 der Verordnung."])

    def test_german_quotation_with_reporting_clause(self):
        self.assertEqual(sents("Er fragte: „Wirklich?“, und ging. Sie blieb.", "de"),
                         ["Er fragte: „Wirklich?“, und ging.", "Sie blieb."])

    def test_english_abbreviations_decimals(self):
        t = ("We tested it, e.g. on Jan. 5, with Dr. Smith et al. (2020). The answer is no. "
             "It cost $3.5 million vs. 4.1 in 2020. Then we stopped. See Fig. 3 for details. "
             "That is i.e. the plan.")
        self.assertEqual(sents(t, "en"), [
            "We tested it, e.g. on Jan. 5, with Dr. Smith et al. (2020).",
            "The answer is no.",
            "It cost $3.5 million vs. 4.1 in 2020.",
            "Then we stopped.",
            "See Fig. 3 for details.",
            "That is i.e. the plan.",
        ])

    def test_english_quotes_initials_ellipsis(self):
        t = ('"Why?" he asked. J. K. Rowling wrote it. The firm grew... and fell. '
             'Really? Yes! She said, "Stop." Then she left.')
        self.assertEqual(sents(t, "en"), [
            '"Why?" he asked.', "J. K. Rowling wrote it.", "The firm grew... and fell.",
            "Really?", "Yes!", 'She said, "Stop."', "Then she left.",
        ])

    def test_ellipsis_before_capital_splits(self):
        self.assertEqual(sents("We waited… Nothing happened.", "en"),
                         ["We waited…", "Nothing happened."])

    def test_signature_lines_are_fragments(self):
        t = "Kind regards,\nAnna Example\nHead of Sales"
        ss = tc.split_sentences(t, "en")
        self.assertEqual([s.text for s in ss], ["Kind regards,", "Anna Example", "Head of Sales"])
        self.assertTrue(all(not s.terminal for s in ss))

    def test_known_limit_capital_letter_at_sentence_end(self):
        # documented limitation: a sentence ending in a single capital letter
        # is not split, because the same shape is an initial
        self.assertEqual(len(sents("We chose plan B. Then we left.", "en")), 1)


class MarkupSeparation(unittest.TestCase):

    DOC = """# A Heading Here

Intro paragraph with a [link](https://example.com/a?b=1) and **bold** text and `code()`.

```python
moreover = "delve into the tapestry"
```

| col | val |
|-----|-----|
| delve | 1 |

> Quoted: we delve into the tapestry, honestly.

- **Cost:** it is low.
- second item without a label

*Resilience.* The servers are replicated.

---

Final paragraph. See www.example.org for more.
"""

    def test_blocks(self):
        d = tc.parse(self.DOC)
        kinds = [b.kind for b in d.blocks]
        self.assertEqual(kinds, ["heading", "para", "code", "table", "quote", "list", "list",
                                 "para", "rule", "para"])

    def test_code_table_quote_url_excluded_from_prose(self):
        d = tc.parse(self.DOC)
        prose = d.prose_text()
        self.assertNotIn("tapestry", prose)
        self.assertNotIn("example.com", prose)
        self.assertNotIn("example.org", prose)
        self.assertNotIn("code()", prose)
        self.assertNotIn("**", prose)
        self.assertIn("Intro paragraph with a link and bold text", prose)

    def test_formatting_features(self):
        A = analyse(self.DOC, "en")
        f = A.features
        self.assertEqual(f["headings"]["count"], 1)
        self.assertEqual(f["horizontal_rules"]["count"], 1)
        self.assertEqual(f["bold_leadin_items"]["count"], 2)      # "Cost:" and "Resilience."
        self.assertEqual(f["bold_spans"]["count"], 2)             # **bold** and **Cost:**
        self.assertEqual(f["lexicon_ai_total"]["count"], 0)       # nothing from code/table/quote
        self.assertEqual(f["intensifiers"]["count"], 0)
        self.assertAlmostEqual(f["list_line_share"]["value"], 2 / 11, places=3)

    def test_leadin_label_is_not_a_sentence(self):
        d = tc.parse("*Resilience.* The servers are replicated.")
        self.assertEqual(d.blocks[0].leadin_text, "Resilience.")
        self.assertEqual(d.blocks[0].text, "The servers are replicated.")

    def test_bold_line_is_heading_and_meta_lines(self):
        d = tc.parse("**MEMO**\n\n**To:** Board\n**Subject:** Plan\n\n**Recommendation**\n\nDo it.")
        self.assertEqual([b.kind for b in d.blocks], ["heading", "meta", "meta", "heading", "para"])

    def test_line_numbers_of_spans(self):
        text = "First paragraph.\n\nSecond one.\nHonestly, this is line four."
        f = analyse(text, "en").features["intensifiers"]
        self.assertEqual(f["spans"][0]["line"], 4)
        self.assertEqual(f["spans"][0]["match"], "Honestly")

    def test_gender_star_is_not_emphasis(self):
        d = tc.parse("Alle Kolleg*innen und Mitarbeiter*innen sind eingeladen.")
        self.assertIn("Kolleg*innen und Mitarbeiter*innen", d.blocks[0].text)

    def test_title_case_headings(self):
        doc = ("## Why the Cloud Makes Sense\n\ntext here.\n\n## Risks and how we manage them\n\n"
               "more text.\n\n## Our Plan\n\nend.")
        f = analyse(doc, "en").features["heading_title_case_share"]
        self.assertEqual(f["count"], 1)
        self.assertAlmostEqual(f["value"], 0.5)     # "Our Plan" is too short to judge

    def test_placeholders_and_emoji(self):
        t = "Dear [Name], see [12] and [the docs](http://x.y) and {{company}}. \U0001F680"
        A = analyse(t, "en")
        self.assertEqual(matches(t, "placeholders", "en"), ["[Name]", "{{company}}"])
        self.assertEqual(A.features["emoji"]["count"], 1)
        self.assertTrue(A.features["placeholders"]["act_on_sight"])


class LanguageAndVariety(unittest.TestCase):

    def test_language_vote(self):
        self.assertEqual(tc.detect_language("The plan is that we will not ship it on Friday.")["lang"], "en")
        self.assertEqual(tc.detect_language("Der Plan ist, dass wir es am Freitag nicht liefern.")["lang"], "de")

    def test_swiss_by_ss_spelling_and_chf(self):
        info = tc.detect_language("Die Massnahme kostet CHF 1'200 und ist gemäss Plan gross genug "
                                  "für die Strasse.")
        self.assertEqual(info["variety"], "de-CH")

    def test_swiss_by_guillemets_and_missing_eszett_needs_length(self):
        short = "Er sagte «ja» und ging."
        self.assertEqual(tc.detect_language(short)["variety"], "de")   # one cue is not enough
        long_text = (FILLER_DE * 3) + " Er sagte «ja» und ging."
        self.assertNotIn("ß", long_text)
        self.assertEqual(tc.detect_language(long_text)["variety"], "de-CH")

    def test_german_with_eszett_is_not_swiss(self):
        info = tc.detect_language("Die Maßnahme ist groß, und die Straße heißt anders. " + FILLER_DE)
        self.assertEqual(info["variety"], "de")

    def test_swiss_text_with_one_stray_eszett(self):
        t = ("Die Massnahme ist gross, die Strasse heisst anders, ausserdem regelmässig. "
             "Mit freundlichen Grüßen")
        self.assertEqual(tc.detect_language(t)["variety"], "de-CH")
        f = analyse(t, "de").features["swiss_eszett"]
        self.assertEqual(f["count"], 1)
        self.assertTrue(f["act_on_sight"])

    def test_forced_language(self):
        self.assertEqual(tc.detect_language("Der Plan ist gut.", forced="en")["lang"], "en")
        self.assertEqual(tc.detect_language("Der Plan ist gut.", forced="de-ch")["variety"], "de-CH")


class Triads(unittest.TestCase):

    def test_positive_english(self):
        self.assertEqual(matches("The server is old, slow and expensive.", "triads", "en"),
                         ["old, slow and expensive"])
        self.assertEqual(count("It is fast, cheap, and reliable.", "triads", "en"), 1)
        self.assertEqual(count("A fire, flood or theft could take out both copies.", "triads", "en"), 1)
        self.assertEqual(count("Three things matter: speed, quality and cost.", "triads", "en"), 1)
        self.assertEqual(count("We test on formal onboarding programs, specialized tooling teams, "
                               "or staggered support rotations.", "triads", "en"), 1)

    def test_negative_english(self):
        for t in ["We sell apples, pears, plums and cherries.",          # four items
                  "In 2020, sales and profits rose.",                     # opener + pair
                  "Last year, sales and profits rose.",
                  "Fortunately, sales and profits rose.",
                  "When he arrived, he sat down and ate.",                # clauses
                  "It costs $8,000 per year, depending on the provider and tier.",
                  "We launched two lines, extending our range and giving customers a choice.",
                  "Sales and profits rose.",                              # a pair
                  "We came, and we saw."]:
            self.assertEqual(count(t, "triads", "en"), 0, t)

    def test_documented_false_positive_apposition(self):
        # KNOWN FALSE POSITIVE (see measure.py header): an apposition has the
        # same shape as a list of three and cannot be told apart by pattern.
        self.assertEqual(count("My brother, a doctor and a father, said no.", "triads", "en"), 1)

    def test_documented_miss_list_inside_opening_phrase(self):
        # KNOWN MISS: without an Oxford comma, a list inside an opening phrase
        # is rejected together with "In 2020, sales and profits rose."
        self.assertEqual(count("To save money, time and effort, we automated it.", "triads", "en"), 0)

    def test_positive_german(self):
        self.assertEqual(matches("Wir bieten Preis, Qualität und Service.", "triads", "de"),
                         ["Preis, Qualität und Service"])
        self.assertEqual(count("Der Preis, die Qualität und der Service überzeugen.", "triads", "de"), 1)
        self.assertEqual(count("Am Montag, Dienstag und Mittwoch ist geschlossen.", "triads", "de"), 1)
        self.assertEqual(count("Das ist schnell, günstig und zuverlässig.", "triads", "de"), 1)

    def test_negative_german(self):
        for t in ["Wir wissen, dass Anna und Peter kommen.",             # subordinate clause
                  "Wir planen, Kosten und Zeit zu sparen.",               # infinitive group
                  "Das ist die Firma, die Kunden und Partner betreut.",   # relative clause
                  "Wenn es regnet, bleiben Kinder und Eltern zu Hause.",
                  "Wir liefern Äpfel, Birnen, Pflaumen und Kirschen."]:   # four items
            self.assertEqual(count(t, "triads", "de"), 0, t)

    def test_long_triads_are_reported_separately(self):
        t = "The move lowers risk, supports how we already work, and removes a maintenance burden."
        self.assertEqual(count(t, "triads", "en"), 0)
        self.assertEqual(count(t, "triads_long", "en"), 1)
        self.assertEqual(count("When it rains, the streets flood, the buses stop running early, "
                               "and people stay at home.", "triads_long", "en"), 1)
        self.assertEqual(count("If you call, we will answer the phone today, and we will help.",
                               "triads_long", "en"), 0)


class ContrastFamilyEnglish(unittest.TestCase):

    CASES = [
        ("contrast_not_but", "This is not a bug but a feature."),
        ("contrast_not_just_but", "It is not just a tool but a way of working."),
        ("contrast_not_just_but", "We not only ship faster but also break less."),
        ("contrast_its_not_its", "It's not cowardice, it's arithmetic."),
        ("contrast_its_not_its", "That's not failure. That's satiety."),
        ("contrast_its_not_its", "The cold open is not backstory; it is a tension deposit."),
        ("contrast_does_not_mean", "This does not mean the plan failed. It means the plan changed."),
        ("contrast_rather_than", "We focus on teams rather than individuals."),
        ("contrast_less_more", "It felt less like a meeting and more like a trial."),
        ("contrast_more_than_just", "A bike is more than a machine."),
        ("contrast_more_than_just", "This is more than just a tool."),
        ("contrast_not_tail", "It is a topology, not a genre."),
        ("contrast_no_no_just", "No meetings. No slides. Just code."),
        ("contrast_without_sacrificing", "You get speed without sacrificing quality."),
    ]

    def test_positive(self):
        for key, text in self.CASES:
            A = analyse(text, "en")
            self.assertEqual(A.features[key]["count"], 1, (key, text))
            self.assertEqual(A.features["contrast_total"]["count"], 1, (key, text))

    def test_negative(self):
        for text in ["I did not go, but he did.",                       # ordinary but-clause
                     "The server is more than a year old.",
                     "Less than 5% of users and more than half of admins agreed.",
                     "We ship on Monday, not Tuesday.",                  # correction with a date
                     "The total was 74, not 47.",                        # correction with a number
                     "They agreed, not least because of the price.",
                     "The plan is simple and cheap."]:
            self.assertEqual(count(text, "contrast_total", "en"), 0, text)

    def test_scope_qualifier_is_not_a_decorative_contrast(self):
        # The documented false positive of a loose judge (Bennett, claude-compare).
        # Rule: ", not only/just/merely X." with a quantifier in the main clause
        # is a scope qualifier and is listed separately, not counted.
        t = "It applies to all output tokens, not only thinking."
        A = analyse(t, "en")
        self.assertEqual(A.features["contrast_total"]["count"], 0)
        self.assertEqual(A.features["contrast_not_tail"]["count"], 0)
        ex = A.features["contrast_total"]["excluded_scope_qualifiers"]
        self.assertEqual(len(ex), 1)
        self.assertIn("not only thinking", ex[0]["match"])

    def test_tail_without_quantifier_is_counted(self):
        # The same tail shape without a scope word in the main clause cannot be
        # told from a decorative contrast and IS counted (labelled "by form").
        self.assertEqual(count("Pick a pace the team can hold in week ten, not just week one.",
                               "contrast_not_tail", "en"), 1)

    def test_documented_false_positive_plain_correction(self):
        # KNOWN FALSE POSITIVE: a plain two-sentence correction has the same
        # form as the reframe and is counted.
        self.assertEqual(count("The file is not large. It is stored on the server.",
                               "contrast_its_not_its", "en"), 1)

    def test_no_double_counting_across_subtypes(self):
        t = "It is not just a tool but a way of working."
        A = analyse(t, "en")
        self.assertEqual(A.features["contrast_not_but"]["count"], 0)
        self.assertEqual(A.features["contrast_total"]["count"], 1)


class ContrastFamilyGerman(unittest.TestCase):

    CASES = [
        ("contrast_nicht_sondern", "Der Fokus liegt nicht auf Umsatz, sondern auf Marge."),
        ("contrast_nicht_sondern", "Das ist kein Fehler, sondern Absicht."),
        ("contrast_nicht_nur_sondern", "Das spart nicht nur Zeit, sondern auch Geld."),
        ("contrast_mehr_als_nur", "Ein Velo ist mehr als nur ein Fortbewegungsmittel."),
        ("contrast_mehr_als_nur", "Das Projekt ist mehr als ein Experiment."),
        ("contrast_nicht_tail", "Wir verkaufen Lösungen, nicht Produkte."),
        ("contrast_statt", "Wir handeln, statt zu warten."),
        ("contrast_statt", "Anstatt zu klagen, haben wir geliefert."),
        ("contrast_es_ist_nicht_es_ist", "Das ist kein Zufall. Es ist Methode."),
        ("contrast_weniger_mehr", "Wir brauchen weniger Sitzungen und mehr Entscheide."),
        ("contrast_kein_kein_nur", "Keine Meetings. Keine Folien. Nur Code."),
        ("contrast_ohne_abstriche", "Das geht schneller, ohne Abstriche bei der Qualität."),
    ]

    def test_positive(self):
        for key, text in self.CASES:
            A = analyse(text, "de")
            self.assertEqual(A.features[key]["count"], 1, (key, text))
            self.assertEqual(A.features["contrast_total"]["count"], 1, (key, text))

    def test_negative(self):
        for text in ["Die Sitzung findet am Montag statt.",              # stattfinden
                     "Das dauert mehr als ein Jahr.",
                     "Er sagte, dass er das nicht gewusst habe.",
                     "Das stimmt, nicht wahr?",
                     "Wir liefern am Montag, nicht am Dienstag.",        # correction with a date
                     "Der Plan ist einfach und günstig."]:
            self.assertEqual(count(text, "contrast_total", "de"), 0, text)

    def test_sowohl_als_auch_is_separate(self):
        t = "Das gilt sowohl für Kunden als auch für Partner."
        A = analyse(t, "de")
        self.assertEqual(A.features["sowohl_als_auch"]["count"], 1)
        self.assertEqual(A.features["contrast_total"]["count"], 0)

    def test_scope_qualifier_german(self):
        t = "Das gilt für alle Mitarbeitenden, nicht nur für das Kader."
        A = analyse(t, "de")
        self.assertEqual(A.features["contrast_nicht_tail"]["count"], 0)
        self.assertEqual(len(A.features["contrast_total"]["excluded_scope_qualifiers"]), 1)

    def test_swiss_spelling_matches(self):
        self.assertEqual(count("Das spart nicht bloss Zeit, sondern auch Geld.",
                               "contrast_nicht_nur_sondern", "de"), 1)


class OtherFamilies(unittest.TestCase):

    def test_participial_rider_english(self):
        t = "Revenue grew by 12%, highlighting the strength of the brand."
        self.assertEqual(matches(t, "participial_rider", "en"), [", highlighting"])
        self.assertEqual(count(t, "participial_rider_significance", "en"), 1)
        self.assertEqual(count("We moved the servers last spring, keeping a small local backup.",
                               "participial_rider", "en"), 1)
        for neg in ["We met everyone, including the board.",
                    "Costs include licensing, power, cooling and staff time.",
                    "Yes, something changed.",
                    "According to the report, pricing improved."]:
            self.assertEqual(count(neg, "participial_rider", "en"), 0, neg)

    def test_participial_rider_german(self):
        self.assertEqual(count("Der Umsatz stieg um 12 %, was die Stärke der Marke unterstreicht.",
                               "participial_rider", "de"), 1)
        self.assertEqual(count("Die Kosten sanken deutlich, wodurch die Marge stieg.",
                               "participial_rider", "de"), 1)
        self.assertEqual(count("Der Umsatz stieg um 12 %, weil die Preise stiegen.",
                               "participial_rider", "de"), 0)

    def test_salience(self):
        self.assertEqual(count("This matters. It is worth noting that the key point is simple. "
                               "Importantly, it works.", "salience_flags", "en"), 4)
        self.assertEqual(count("We discussed legal matters of the estate. No matter what, we go.",
                               "salience_flags", "en"), 0)
        self.assertEqual(count("Das ist wichtig. Entscheidend ist der Preis. Es ist wichtig zu "
                               "beachten, dass der entscheidende Punkt fehlt.", "salience_flags", "de"), 4)
        self.assertEqual(count("Der Preis ist wichtig für uns.", "salience_flags", "de"), 0)

    def test_intensifiers(self):
        self.assertEqual(count("Honestly, the honest answer is that it is genuinely hard, frankly.",
                               "intensifiers", "en"), 4)
        self.assertEqual(count("She answered honest questions truthfully.", "intensifiers", "en"), 0)
        self.assertEqual(count("Ehrlich gesagt ist das tatsächlich wirklich wichtig.",
                               "intensifiers", "de"), 3)
        # inflected "tatsächlich" is an ordinary adjective; plain "wirklich" is not counted
        self.assertEqual(count("Die tatsächlichen Kosten sind höher. Ist das wirklich so?",
                               "intensifiers", "de"), 0)

    def test_signposts(self):
        self.assertEqual(count("Here's the thing. Let's break this down. Here is what happened.",
                               "signposts", "en"), 3)
        self.assertEqual(count("First, a definition. Here are the files.", "signposts", "en"), 0)
        self.assertEqual(count("Hier kommt die Automatisierung ins Spiel. Schauen wir uns das an.",
                               "signposts", "de"), 2)
        self.assertEqual(count("Wir schauen uns die Zahlen am Montag an.", "signposts", "de"), 0)

    def test_question_then_answer(self):
        self.assertEqual(count("The result? A mess.", "question_answer", "en"), 1)
        self.assertEqual(count("Why does this matter? Because costs double.", "question_answer", "en"), 1)
        self.assertEqual(count("Can you send it by Friday? I need it for the meeting.",
                               "question_answer", "en"), 0)      # addressed to the reader
        self.assertEqual(count("What happened? Who knew?", "question_answer", "en"), 0)
        self.assertEqual(count("Das Ergebnis? Ein Chaos.", "question_answer", "de"), 1)
        self.assertEqual(count("Können Sie mir das bis Freitag schicken? Ich brauche es dringend.",
                               "question_answer", "de"), 0)

    def test_colon_reveal(self):
        self.assertEqual(count("The result: chaos in every team.", "colon_reveal", "en"), 1)
        self.assertEqual(count("Here's the catch: it costs twice as much.", "colon_reveal", "en"), 1)
        self.assertEqual(count("Note: this applies to all teams.", "colon_reveal", "en"), 0)
        self.assertEqual(count("We need three things:", "colon_reveal", "en"), 0)
        self.assertEqual(count("Unterm Strich: Wir wachsen, aber langsamer.", "colon_reveal", "de"), 1)
        self.assertEqual(count("Hinweis: Das gilt für alle Teams.", "colon_reveal", "de"), 0)

    def test_summary_closer(self):
        A = analyse("We tested it for a month.\n\nIn conclusion, it works well for small teams.", "en")
        self.assertEqual(A.features["summary_closer"]["count"], 1)
        self.assertTrue(A.features["summary_closer"]["at_end"])
        A = analyse("Overall, the quarter was mixed.\n\nSales rose and costs rose faster than sales.", "en")
        self.assertEqual(A.features["summary_closer"]["count"], 1)
        self.assertFalse(A.features["summary_closer"]["at_end"])
        A = analyse("Text one is here.\n\n## Fazit\n\nZusammenfassend lässt sich sagen, dass es geht.", "de")
        self.assertEqual(A.features["summary_closer"]["count"], 2)       # heading and opener
        self.assertEqual(count("We tested it.\n\nIt works well overall for small teams.",
                               "summary_closer", "en"), 0)

    def test_short_closers(self):
        long_s = ("We spent three months testing the new system across four different teams and "
                  "two separate offices. ")
        self.assertEqual(count(long_s + "It works.", "short_closers", "en"), 1)
        self.assertEqual(count(long_s + "It works well enough for all of the teams we asked.",
                               "short_closers", "en"), 0)
        self.assertEqual(count(long_s + "We recommend three actions:", "short_closers", "en"), 0)
        self.assertEqual(count(long_s + "\n\n" + long_s + "\n\nThat is the real win.",
                               "short_closers", "en"), 1)       # one-line final paragraph

    def test_connectors(self):
        t = ("Moreover, it works. Furthermore, it is cheap. It is good. However much it costs, "
             "we pay. Overall cost is low. Instead of waiting, we left. However, we stayed.")
        A = analyse(t, "en")
        self.assertEqual([s["match"] for s in A.features["connector_openers"]["spans"]],
                         ["Moreover", "Furthermore", "However"])
        self.assertEqual(A.features["connector_runs"]["count"], 1)
        A = analyse("Zudem ist es günstig. Darüber hinaus spart es Zeit. Wir bleiben. "
                    "Dennoch bleibt ein Risiko.", "de")
        self.assertEqual(A.features["connector_openers"]["count"], 3)
        self.assertEqual(A.features["connector_runs"]["count"], 1)

    def test_connector_rate_per_100_sentences(self):
        t = FILLER_EN + "Moreover, it works."
        A = analyse(t, "en")
        self.assertAlmostEqual(A.features["connector_openers"]["value"], 100.0 / 13, places=2)
        self.assertEqual(A.features["connector_openers"]["unit"], "per_100_sent")

    def test_vague_attribution(self):
        self.assertEqual(count("Experts say the market will grow. Studies show a rise.",
                               "vague_attribution", "en"), 2)
        self.assertEqual(count("Studies show that it grows (Smith, 2020). Anna said it grew.",
                               "vague_attribution", "en"), 0)
        self.assertEqual(count("Experten betonen, dass der Markt wächst. Kritiker bemängeln die Kosten.",
                               "vague_attribution", "de"), 2)
        self.assertEqual(count("Die Expertin Anna Meier betont, dass der Markt wächst.",
                               "vague_attribution", "de"), 0)

    def test_chat_residue(self):
        t = "Great question! I hope this helps. Let me know if you'd like me to adjust the tone."
        A = analyse(t, "en")
        self.assertEqual(A.features["chat_residue"]["count"], 3)
        self.assertTrue(A.features["chat_residue"]["act_on_sight"])
        self.assertEqual(count("Certainly! Here is the revised draft.", "chat_residue", "en"), 2)
        self.assertEqual(count("As an AI language model, I cannot browse.", "chat_residue", "en"), 1)
        self.assertEqual(count("The answer was certainly yes.", "chat_residue", "en"), 0)
        self.assertEqual(count("Gerne! Ich hoffe, das hilft. Lass mich wissen, ob etwas fehlt.",
                               "chat_residue", "de"), 3)
        self.assertEqual(count("Gerne sende ich Ihnen die Unterlagen.", "chat_residue", "de"), 0)

    def test_let_me_know_depends_on_genre(self):
        t = "The file is attached. Let me know if Tuesday works."
        self.assertEqual(count(t, "chat_residue", "en", genre="email"), 0)
        self.assertEqual(count(t, "email_let_me_know", "en", genre="email"), 1)
        self.assertEqual(count(t, "chat_residue", "en", genre="web"), 1)

    def test_chat_residue_in_raw_url(self):
        t = "See [the source](https://example.com/a?utm_source=chatgpt.com) for details."
        self.assertEqual(count(t, "chat_residue", "en"), 1)

    def test_email_formulas(self):
        t = ("I hope this email finds you well. I am writing to ask about the invoice. Please do "
             "not hesitate to contact me. I look forward to your reply. Thank you for your time.")
        A = analyse(t, "en", genre="email")
        self.assertEqual(A.features["email_formulas"]["count"], 5)
        self.assertEqual(A.features["email_formulas"]["parts"]["finds_you_well"], 1)
        self.assertEqual(count("Thanks for the file. Can we meet on Tuesday?", "email_formulas",
                               "en", "email"), 0)
        t = ("Ich hoffe, diese E-Mail erreicht Sie gut. Zögern Sie nicht, mich zu kontaktieren. "
             "Für Rückfragen stehe ich gerne zur Verfügung.")
        self.assertEqual(count(t, "email_formulas", "de", "email"), 3)
        self.assertEqual(count("Zoegern Sie nicht, uns anzurufen.", "email_formulas", "de", "email"), 1)
        self.assertEqual(count("Danke für die Datei. Passt Dienstag?", "email_formulas", "de",
                               "email"), 0)

    def test_copula_avoidance(self):
        self.assertEqual(count("The hall serves as a meeting place and boasts a large stage.",
                               "copula_avoidance", "en"), 2)
        self.assertEqual(count("The hall is a meeting place and has a large stage.",
                               "copula_avoidance", "en"), 0)
        self.assertEqual(count("Das Gebäude fungiert als Treffpunkt und stellt ein Wahrzeichen dar.",
                               "copula_avoidance", "de"), 2)
        self.assertEqual(count("Das Gebäude ist ein Treffpunkt. Er stellt die Vase auf den Tisch.",
                               "copula_avoidance", "de"), 0)


class Lexicon(unittest.TestCase):

    def test_every_entry_has_the_required_fields(self):
        with open(os.path.join(SCRIPTS, "patterns.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertGreater(len(data["entries"]), 100)
        for e in data["entries"]:
            for field in ("id", "lang", "category", "sense_note", "era", "era_label", "source",
                          "grade"):
                self.assertIn(field, e, e.get("id"))
            self.assertIn(e["era_label"], ("2023-2024", "2025-2026", "2026-11"), e["id"])
            self.assertTrue("pattern" in e or "forms" in e, e["id"])
            self.assertIn(e["lang"], ("en", "de"))
            self.assertIn(e["grade"], ("A", "B", "C", "D", "E"))
        self.assertEqual(len(LEX["entries"]), len(data["entries"]))     # all compile

    def test_hits_and_technical_senses(self):
        t = "We delve into the rich tapestry of robust standard errors and leverage ratio rules."
        self.assertEqual(matches(t, "lexicon_ai_total", "en"), ["delve", "rich tapestry"])
        t = "The design is robust and we leverage it."
        self.assertEqual(matches(t, "lexicon_ai_total", "en"), ["robust", "leverage"])

    def test_german_lexa_entries_and_funding_sense(self):
        t = ("Zudem betonen Experten die Bedeutung von Transparenz. Das Projekt wird gefördert "
             "durch den Bund. Der Beton ist trocken.")
        self.assertEqual(matches(t, "lexicon_ai_total", "de"),
                         ["Zudem", "betonen", "Experten", "Bedeutung", "Transparenz"])

    def test_swiss_spelling_matches_eszett_entries(self):
        self.assertEqual(count("Die Massnahme ist massgeblich.", "lexicon_ai_total", "de"), 2)
        self.assertEqual(count("Die Maßnahme ist maßgeblich.", "lexicon_ai_total", "de"), 2)

    def test_clustering(self):
        para = "This pivotal and intricate framework showcases a meticulous approach."
        A = analyse(para + "\n\nThe cat sat on the mat.\n\nWe delve into it.", "en")
        self.assertEqual(A.features["lexicon_clustered_paragraphs"]["count"], 1)
        self.assertEqual(A.features["lexicon_clustered_paragraphs"]["spans"][0]["line"], 1)
        self.assertEqual(A.features["lexicon_ai_total"]["count"], 5)

    def test_inactive_entries_are_not_counted(self):
        self.assertEqual(count("Moreover, we actually went. However, it rained.",
                               "lexicon_ai_total", "en"), 0)

    def test_human_side_is_separate(self):
        A = analyse("It was very good and we said so, of course.", "en")
        self.assertEqual(A.features["lexicon_ai_total"]["count"], 0)
        self.assertGreaterEqual(A.features["lexicon_human_side"]["count"], 3)

    def test_missing_lexicon_is_tolerated(self):
        lex = M.load_lexicon(os.path.join(HERE, "does_not_exist.json"))
        A = M.analyze_text("We delve into it.", lang="en", genre="web", bands={}, lexicon=lex)
        self.assertEqual(A.features["lexicon_ai_total"]["count"], 0)
        self.assertTrue(any("patterns.json" in n for n in A.meta["notes"]))


class HumanSide(unittest.TestCase):

    def test_english(self):
        t = ("I don't think we'll make it, and that's fine. But we tried (really). "
             "And she said it was very good. Was it?")
        f = analyse(t, "en").features
        self.assertEqual(f["contractions"]["count"], 2)          # don't, we'll ("that's" noted apart)
        self.assertEqual(f["first_person"]["count"], 3)          # I, we('ll), we
        self.assertEqual(f["first_person"]["parts"], {"singular": 1, "plural": 2})
        self.assertEqual(f["very"]["count"], 1)
        self.assertEqual(f["paren_pairs"]["count"], 1)
        self.assertEqual(f["question_marks"]["count"], 1)
        self.assertEqual(f["initial_conjunctions"]["count"], 2)  # But, And
        self.assertEqual(f["reporting_verbs"]["count"], 1)

    def test_german(self):
        t = ("Das ist ja eigentlich schon klar, aber wir warten mal ab. Jedoch fehlt Geld. "
             "Wir bleiben, weil es regnet. Da es regnet, bleiben wir. Daher warten wir. "
             "Aber Anna sagte, das gehe. Und dann?")
        f = analyse(t, "de").features
        self.assertEqual(f["modal_particles"]["count"], 4)       # ja eigentlich schon mal
        self.assertEqual(f["aber_ratio"]["parts"], {"aber": 2, "jedoch_dennoch": 1, "allerdings": 0})
        self.assertAlmostEqual(f["aber_ratio"]["value"], 2.0)
        self.assertEqual(f["weil_ratio"]["parts"], {"weil": 1, "da_causal_approx": 1, "daher": 1})
        self.assertAlmostEqual(f["weil_ratio"]["value"], 0.5)
        self.assertEqual(f["initial_conjunctions"]["count"], 2)  # Aber, Und
        self.assertEqual(f["reporting_verbs"]["count"], 1)
        self.assertEqual(f["first_person"]["count"], 4)

    def test_numerals_and_names(self):
        f = analyse("In 2024 Anna Meier sold 40 bikes in Zurich. The shop grew by 12%.", "en").features
        self.assertEqual(f["numerals"]["count"], 3)
        self.assertEqual(f["name_density"]["count"], 3)          # Anna, Meier, Zurich
        f = analyse("Im Jahr 2024 verkaufte Anna Meier 40 Velos an die SBB.", "de").features
        self.assertEqual(f["name_density"]["count"], 2)          # "Anna Meier" run, SBB
        self.assertIn("proxy", f["name_density"]["label"])


class GermanSpecific(unittest.TestCase):

    def test_interference(self):
        t = ("In 2025 stieg der Umsatz—und zwar deutlich. In 2025 Haushalten fehlte Strom. "
             "Am Ende des Tages macht das Sinn. Peter's Auto ist neu. Geht's noch? "
             "Er sagte “Hallo”.")
        f = analyse(t, "de").features
        self.assertEqual(f["interference_in_year"]["count"], 1)
        self.assertEqual(f["interference_calques"]["count"], 1)       # not "macht Sinn"
        self.assertEqual(f["interference_genitive_apostrophe"]["count"], 1)
        self.assertEqual(f["interference_em_dash"]["count"], 1)
        self.assertEqual(f["em_dash_unspaced"]["count"], 1)
        self.assertEqual(f["interference_english_quotes"]["count"], 2)

    def test_german_quotes_are_not_english_quotes(self):
        f = analyse("Er sagte „Hallo“ und ging – ohne Gruss.", "de").features
        self.assertEqual(f["interference_english_quotes"]["count"], 0)
        self.assertEqual(f["en_dash_spaced"]["count"], 1)
        self.assertEqual(f["interference_em_dash"]["count"], 0)

    def test_title_case_heading_german(self):
        f = analyse("## Warum Die Cloud Sinnvoll Ist\n\nText.\n\n## Warum die Cloud sinnvoll ist\n\nText.",
                    "de").features
        self.assertEqual(f["interference_title_case_headings"]["count"], 1)

    def test_swiss_checks_only_in_swiss_text(self):
        swiss = "Die Massnahme an der Bahnhofstrasse kostet CHF 1'200. Er sagte „Ja“. " + FILLER_DE
        A = analyse(swiss, "de")
        self.assertEqual(A.meta["variety"], "de-CH")
        self.assertEqual(A.features["swiss_german_quotes"]["count"], 1)
        self.assertEqual(A.features["swiss_eszett"]["count"], 0)
        german = "Die Maßnahme kostet 1.200 Euro. " + FILLER_DE
        A = analyse(german, "de")
        self.assertEqual(A.meta["variety"], "de")
        self.assertNotIn("swiss_eszett", A.features)

    def test_opener_shares(self):
        t = ("Der Umsatz stieg. Der Gewinn fiel. Wir warten ab. Im März kommt der Bericht. " * 8)
        f = analyse(t, "de").features
        self.assertAlmostEqual(f["opener_article_pronoun_share"]["value"], 0.75)
        self.assertAlmostEqual(f["opener_repeat_share"]["value"], 8 / 31, places=3)


class RhythmAndPunctuation(unittest.TestCase):

    def test_sentence_statistics(self):
        t = "One two three four. " * 10 + "One two three four five six seven eight. " * 10
        f = analyse(t, "en").features
        self.assertEqual(f["sent_len_mean"]["value"], 6.0)
        self.assertAlmostEqual(f["sent_len_sd"]["value"], 2.0)
        self.assertAlmostEqual(f["sent_len_cv"]["value"], 1 / 3, places=4)
        self.assertEqual(f["sent_len_max"]["value"], 8)
        self.assertEqual(f["sent_len_near_mean_share"]["value"], 1.0)

    def test_lexical_diversity_orders_texts(self):
        repetitive = "the cat sat on the mat and the dog sat on the log. " * 20
        varied = FILLER_EN
        a = analyse(repetitive, "en").features
        b = analyse(varied, "en").features
        self.assertLess(a["lex_mattr"]["value"], b["lex_mattr"]["value"])
        self.assertIsNotNone(a["lex_mtld"]["value"])

    def test_mtld_is_length_robust(self):
        once = M.mtld([w.lower() for w in tc.alpha_words(FILLER_EN)])
        twice = M.mtld([w.lower() for w in tc.alpha_words(FILLER_EN + FILLER_EN)])
        self.assertLess(abs(once - twice) / once, 0.15)

    def test_punctuation_counts(self):
        t = ("We left—quickly — and came back – later; much later: at 14:30 (really). "
             "Why... so late?! Pages 10–20 were missing -- sadly.")
        f = analyse(t, "en").features
        self.assertEqual(f["em_dash"]["count"], 2)
        self.assertEqual(f["em_dash_unspaced"]["count"], 1)
        self.assertEqual(f["en_dash_spaced"]["count"], 1)
        self.assertEqual(f["dash_total"]["count"], 4)            # 2 em, 1 spaced en, 1 double hyphen
        self.assertEqual(f["semicolon"]["count"], 1)
        self.assertEqual(f["colon"]["count"], 1)                 # not the one in 14:30
        self.assertEqual(f["paren_pairs"]["count"], 1)
        self.assertEqual(f["question_marks"]["count"], 1)
        self.assertEqual(f["exclamation_marks"]["count"], 1)
        self.assertEqual(f["ellipses"]["count"], 1)

    def test_quote_style(self):
        self.assertEqual(analyse('He said "yes" and "no".', "en").features["quote_style"]["value"],
                         "straight")
        self.assertEqual(analyse("Er sagte «ja».", "de").features["quote_style"]["value"],
                         "guillemets_swiss_french")
        self.assertEqual(analyse("Er sagte „ja“.", "de").features["quote_style"]["value"],
                         "german_low_high")


class BandsAndAbstention(unittest.TestCase):

    BANDS = {"en": {"web": {
        "sent_len_cv": {"p10": 0.4, "p50": 0.5, "p90": 0.7, "n_docs": 10, "source": "test"},
        "semicolon": {"p10": 0.0, "p50": 0.0, "p90": 2.0, "n_docs": 10, "source": "test"},
        "em_dash": {"p10": 1.0, "p50": 2.0, "p90": 4.0, "n_docs": 10, "source": "test"},
        "colon": {"p10": None, "p50": None, "p90": None, "n_docs": 5, "source": "test", "ref": 3.0},
    }}}

    def test_status_values(self):
        t = FILLER_EN + "We left; we came; we saw; we went."
        A = analyse(t, "en", "web", bands=self.BANDS)
        f = A.features
        self.assertEqual(f["sent_len_cv"]["status"], "below")
        self.assertEqual(f["semicolon"]["status"], "above")
        self.assertEqual(f["em_dash"]["status"], "below")
        self.assertEqual(f["colon"]["status"], "no band")       # ref only
        self.assertEqual(f["triads"]["status"], "no band")
        self.assertEqual(M.band_status(0.5, self.BANDS["en"]["web"]["sent_len_cv"]), "in band")

    def test_missing_bands_are_tolerated(self):
        for bands in ({}, {"en": {}}, {"en": {"web": {}}}, {"en": {"web": {"semicolon": {}}}}):
            A = analyse(FILLER_EN, "en", "web", bands=bands)
            self.assertTrue(all(f["status"] == "no band" for f in A.features.values()))
        self.assertEqual(M.load_bands(os.path.join(HERE, "nope.json")), {})

    def test_shipped_bands_file_has_the_documented_structure(self):
        with open(os.path.join(SCRIPTS, "bands.json"), encoding="utf-8") as fh:
            bands = json.load(fh)
        meta = bands["_meta"]
        for field in ("schema", "band_rule", "fallbacks", "collected", "corpora", "gaps"):
            self.assertIn(field, meta)
        groups = [g for g in bands if g != "_meta"]
        self.assertEqual(sorted(groups), ["de", "de-CH", "en"])
        for group in groups:
            for genre, feats in bands[group].items():
                self.assertIn(genre, M.GENRES)
                corpus = meta["corpora"]["%s/%s" % (group, genre)]
                self.assertGreaterEqual(corpus["n_docs"], 20)          # never fewer than 20
                for field in ("words", "sources", "collected", "description"):
                    self.assertIn(field, corpus)
                for key, b in feats.items():
                    for field in ("p10", "p25", "p50", "p75", "p90", "n_docs"):
                        self.assertIn(field, b, (group, genre, key))
                    if b["p10"] is None:
                        self.assertIn("note", b, (group, genre, key))   # a blank says why
                        continue
                    self.assertGreaterEqual(b["n_docs"], 20, (group, genre, key))
                    self.assertLessEqual(b["p10"], b["p50"])
                    self.assertLessEqual(b["p50"], b["p90"])
                    for tier, t in b.get("by_length", {}).items():
                        self.assertIn(tier, ("150", "300", "600", "1000"))
                        self.assertGreaterEqual(t["n_docs"], 20)
        A = M.analyze_text(FILLER_EN, lang="en", genre="web", bands=bands, lexicon=LEX)
        self.assertIn(A.features["sent_len_cv"]["status"], ("in band", "below", "above"))
        # every band key is a real feature key of that language
        feats = {"en": set(A.features),
                 "de": set(M.analyze_text(FILLER_DE, lang="de-ch", genre="news", bands=bands,
                                          lexicon=LEX).features)}
        for group in groups:
            for genre, table in bands[group].items():
                for key in table:
                    self.assertIn(key, feats[group[:2]], (group, genre, key))

    def test_documented_false_positive_time_phrase_without_time_word(self):
        # KNOWN FALSE POSITIVE (measure.py header): an opening noun phrase used
        # as an adverbial is recognised only by common time words.
        self.assertEqual(count("Last spring, sales and profits rose.", "triads", "en"), 0)
        self.assertEqual(count("That spring, sales and profits rose.", "triads", "en"), 1)

    def test_swiss_falls_back_to_german_bands(self):
        bands = {"de": {"news": {"sent_len_cv": {"p10": 0.3, "p50": 0.4, "p90": 0.6,
                                                 "n_docs": 1, "source": "t"}}}}
        self.assertIsNotNone(M.band_for(bands, "de-CH", "de", "news", "sent_len_cv"))

    def test_short_text_abstains_from_rates(self):
        t = "Honestly, this matters. It is fast, cheap and good; really."
        A = analyse(t, "en", "web", bands=self.BANDS)
        self.assertTrue(A.meta["abstained"])
        f = A.features
        for key in ("sent_len_mean", "sent_len_cv", "lex_mtld", "semicolon", "triads",
                    "connector_openers", "opener_repeat_share", "first_person"):
            self.assertIsNone(f[key]["value"], key)
            self.assertEqual(f[key]["status"], "abstained", key)
        # pattern counts and spans are still reported
        self.assertEqual(f["intensifiers"]["count"], 1)
        self.assertEqual(f["triads"]["count"], 1)
        self.assertEqual(f["semicolon"]["count"], 1)
        self.assertEqual(f["salience_flags"]["spans"][0]["match"], "this matters")
        out = M.render(A)
        self.assertIn("Under 100 words", out)

    def test_at_100_words_rates_are_computed(self):
        t = " ".join(["word"] * 9 + ["end."]) * 10
        A = analyse(t, "en")
        self.assertEqual(A.meta["words"], 100)
        self.assertFalse(A.meta["abstained"])
        self.assertIsNotNone(A.features["sent_len_mean"]["value"])

    def test_rare_rates_marked_unstable_below_1000_words(self):
        t = FILLER_EN * 3 + "We left; we came."
        f = analyse(t, "en").features
        self.assertLess(f["semicolon"]["value"], 5)
        self.assertTrue(f["semicolon"]["unstable"])              # under 5 per 1,000, under 1,000 words
        self.assertFalse(f["first_person"]["unstable"] and f["first_person"]["value"] >= 5)
        self.assertFalse(f["first_person"]["value"] is None)
        long_text = (FILLER_EN * 7) + "We left; we came."
        g = analyse(long_text, "en").features
        self.assertGreater(analyse(long_text, "en").meta["words"], 1000)
        self.assertFalse(g["semicolon"]["unstable"])

    def test_no_overall_score_anywhere(self):
        A = analyse(FILLER_EN, "en")
        blob = json.dumps(A.to_json()).lower()
        self.assertNotIn('"score"', blob)
        self.assertNotIn("overall_score", blob)


class Compare(unittest.TestCase):

    BANDS = {"en": {"web": {
        "sent_len_cv": {"p10": 0.4, "p50": 0.5, "p90": 0.7, "n_docs": 10, "source": "test"},
        "dash_total": {"p10": 1.0, "p50": 2.0, "p90": 6.0, "n_docs": 10, "source": "test"},
    }}}

    def test_substitution_semicolons_after_dashes(self):
        before = FILLER_EN * 3 + ("We left \u2014 quickly, and came back later. "
                                  "Ben stayed \u2014 briefly, and then went home.")
        after = FILLER_EN * 3 + ("We left; quickly, and came back later. "
                                 "Ben stayed; briefly, and then went home.")
        B = analyse(before, "en", "web", bands=self.BANDS)
        A = analyse(after, "en", "web", bands=self.BANDS)
        c = M.compare(B, A)
        subs = {s["feature"]: s for s in c["substitution"]}
        self.assertIn("semicolon", subs)
        self.assertEqual(subs["semicolon"]["kind"], "substitution")
        self.assertIn("em_dash", subs["semicolon"]["fell"])
        self.assertIn("dash_total", c["left_band"])              # in band -> below
        self.assertIn("dash_total", c["zeroed"])
        out = M.render_compare(B, A, c)
        self.assertIn("SUBSTITUTION", out)
        self.assertTrue(out.rstrip().endswith(M.LIMITS_LINE))

    def test_one_occurrence_is_not_left_band_or_zeroed(self):
        before = FILLER_EN * 3 + "We left \u2014 quickly, and came back later."
        after = FILLER_EN * 3 + "We left quickly, and came back later."
        B = analyse(before, "en", "web", bands=self.BANDS)
        A = analyse(after, "en", "web", bands=self.BANDS)
        c = M.compare(B, A)
        self.assertNotIn("dash_total", c["left_band"])
        self.assertNotIn("dash_total", c["zeroed"])

    def test_overshoot(self):
        flat = "One two three four five six. " * 30                         # CV 0
        wild = ("Go. " + "One two three four five six seven eight nine ten eleven twelve "
                "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty "
                "more words here to make it long. ") * 12                    # CV near 0.9
        B = analyse(flat, "en", "web", bands=self.BANDS)
        A = analyse(wild, "en", "web", bands=self.BANDS)
        self.assertEqual(B.features["sent_len_cv"]["status"], "below")
        self.assertEqual(A.features["sent_len_cv"]["status"], "above")
        c = M.compare(B, A)
        self.assertIn("sent_len_cv", c["overshoot"])
        self.assertIn("OVERSHOOT", M.render_compare(B, A, c))

    def test_introduced_pattern_is_flagged(self):
        before = FILLER_EN
        after = FILLER_EN + "Honestly, it was fine. Frankly, it was good."
        c = M.compare(analyse(before, "en"), analyse(after, "en"))
        subs = {s["feature"]: s for s in c["substitution"]}
        self.assertEqual(subs["intensifiers"]["kind"], "introduced")

    def test_identical_texts_raise_no_flags(self):
        c = M.compare(analyse(FILLER_EN, "en"), analyse(FILLER_EN, "en"))
        self.assertEqual((c["overshoot"], c["substitution"], c["left_band"], c["zeroed"]),
                         ([], [], [], []))
        self.assertEqual(c["rows"]["sent_len_mean"]["delta"], 0)


class RegressionsFromSampleRuns(unittest.TestCase):
    """False positives seen when the script was run over 64 model-written
    samples, each fixed by a rule.  Kept so that the rules stay."""

    def test_triads_english(self):
        for t in ["Most studies, however, used short intervals and controlled stimuli.",
                  "Third, our backup and recovery setup is weak.",
                  "If you are busy, let me know and we'll sort it out.",
                  "They study in short, irregular sessions around work and family commitments.",
                  "I rarely tell people, specifically and at the moment it counts, what I see.",
                  "It runs $8,000 to $14,000 per year, depending on the provider and tier."]:
            self.assertEqual(count(t, "triads", "en"), 0, t)

    def test_triads_german(self):
        for t in ["Wir verschicken in die ganze Schweiz, sauber verpackt und fahrbereit eingestellt.",
                  "Ich hatte gehofft, danach stolz und erleichtert zu sein.",
                  "Haben Sie Fragen, schreiben oder rufen Sie uns an.",
                  "Studien, die auf Befragungen beruhen, berichten überwiegend von gleicher oder "
                  "höherer Produktivität.",
                  "Wenn du unsicher bist, schreib uns deine Körpergrösse und Schrittlänge."]:
            self.assertEqual(count(t, "triads", "de"), 0, t)

    def test_documented_false_positive_pair_inside_a_verb_phrase(self):
        # KNOWN FALSE POSITIVE: the second of two verb phrases contains a pair
        # ("measure [chain and cassette] wear"); by form this is "A, B and C".
        self.assertEqual(count("We check the frame, measure chain and cassette wear.",
                               "triads", "en"), 1)

    def test_long_triads_german(self):
        pos = ["Kapitel 5 fasst die Ergebnisse zusammen, zeigt die Grenzen der Arbeit auf und "
               "leitet daraus Empfehlungen ab.",
               "Das liegt an klaren Absprachen im Team, an ehrlichem Feedback und an Vertrauen."]
        neg = ["Plötzlich arbeiteten ganze Teams von zu Hause aus, oft ohne Vorbereitung und ohne "
               "klare Regeln.",
               "Im nächsten Kapitel werden die Grundlagen erläutert, insbesondere das Konzept der "
               "Produktivität und ihre Messung.",
               "Deshalb beschreiben wir jedes Rad ehrlich, mit vielen Fotos und allen Spuren."]
        for t in pos:
            self.assertEqual(count(t, "triads_long", "de") + count(t, "triads", "de"), 1, t)
        for t in neg:
            self.assertEqual(count(t, "triads_long", "de"), 0, t)

    def test_long_triads_english(self):
        self.assertEqual(count("The crowd was loud, the adrenaline was high, and I felt "
                               "invincible for about four miles.", "triads_long", "en"), 1)
        for t in ["Developers consider themselves as productive at home as in the office, or more "
                  "so, and point to fewer interruptions.",
                  "Many firms rely on informal, in-person coordination that grew up when the "
                  "company was small, and it is unclear how well that survives."]:
            self.assertEqual(count(t, "triads_long", "en"), 0, t)

    def test_not_but_followed_by_a_clause(self):
        self.assertEqual(count("This is not the whole story, but future studies should match "
                               "exposure.", "contrast_not_but", "en"), 0)
        self.assertEqual(count("The goal is not growth at any cost, but healthier growth.",
                               "contrast_not_but", "en"), 1)

    def test_rider_versus_list_item(self):
        for t in ["We checked whether product descriptions, sizing information or images were wrong.",
                  "The provider handles hardware replacement, operating system patches, and "
                  "physical security.",
                  "It means showing up consistently, staying patient, and helping people."]:
            self.assertEqual(count(t, "participial_rider", "en"), 0, t)
        self.assertEqual(count("We kept buying tired bikes, stripping them down and putting them "
                               "back together.", "participial_rider", "en"), 1)

    def test_colon_after_a_full_german_clause_is_ordinary(self):
        self.assertEqual(count("Die Verschiebung hat aber Folgen: Höhere Mengen kommen auf uns zu.",
                               "colon_reveal", "de"), 0)
        self.assertEqual(count("Der Aufbau ist wie folgt: Kapitel 2 klärt die Begriffe.",
                               "colon_reveal", "de"), 0)
        self.assertEqual(count("The plan is as follows: we start on Monday.", "colon_reveal", "en"), 0)
        self.assertEqual(count("That split matters: it tells us where growth comes from.",
                               "colon_reveal", "en"), 1)

    def test_darstellen_in_the_sense_of_present(self):
        self.assertEqual(count("Kapitel 3 stellt den Stand der Forschung dar.",
                               "copula_avoidance", "de"), 0)
        self.assertEqual(count("Das stellt ein Problem dar.", "copula_avoidance", "de"), 1)

    def test_short_last_line_in_email(self):
        t = ("We spent three months testing the new system across four teams.\n\n"
             "We will send the full report next week with all the numbers.\n\n"
             "Thanks for your patience.")
        self.assertEqual(count(t, "short_closers", "en", genre="email"), 0)
        self.assertEqual(count(t, "short_closers", "en", genre="web"), 1)

    def test_span_has_no_stray_punctuation_or_space(self):
        self.assertEqual(matches("It works. Importantly, it is cheap.", "salience_flags", "en"),
                         ["Importantly,"])
        self.assertEqual(matches("Wir handeln, statt zu warten.", "contrast_statt", "de"), ["statt"])

    def test_title_case_share_is_english_only(self):
        self.assertNotIn("heading_title_case_share", analyse("## Ein Titel Hier\n\nText.", "de").features)
        self.assertIn("heading_title_case_share", analyse("## A Title Here\n\nText.", "en").features)


class CommandLine(unittest.TestCase):

    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_text_report_ends_with_limits_line(self):
        path = self._write(FILLER_EN + "Honestly, it works; it really does.")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = M.main([path, "--lang", "en", "--genre", "web", "--spans", "2"])
        out = buf.getvalue().rstrip("\n")
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines()[-1], M.LIMITS_LINE)
        # the default report is the compact one
        for block in ("ACT ON SIGHT", "PLACES TO LOOK", "SPECIFICS", "OTHER FEATURES BY GROUP"):
            self.assertIn(block, out)
        self.assertLess(out.index("ACT ON SIGHT"), out.index("PLACES TO LOOK"))
        self.assertLess(out.index("PLACES TO LOOK"), out.index("SPECIFICS"))
        self.assertLess(out.index("SPECIFICS"), out.index("OTHER FEATURES BY GROUP"))
        self.assertNotIn("OUT OF BAND", out)
        self.assertNotIn("score:", out.lower())

    def test_full_report_prints_every_group(self):
        path = self._write(FILLER_EN + "Honestly, it works; it really does.")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = M.main([path, "--lang", "en", "--genre", "web", "--spans", "2", "--full"])
        out = buf.getvalue().rstrip("\n")
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines()[-1], M.LIMITS_LINE)
        self.assertIn("OUT OF BAND", out)
        self.assertLess(out.index("OUT OF BAND"), out.index("RHYTHM"))
        for title in ("PUNCTUATION", "RHETORICAL PATTERNS", "STRUCTURE AND CONTENT", "LEXICON",
                      "HUMAN-SIDE FEATURES"):
            self.assertIn(title, out)
        self.assertNotIn("score:", out.lower())
        compact = M.render(M.analyze_text(FILLER_EN * 3, lang="en", genre="web", lexicon=LEX))
        full = M.render_full(M.analyze_text(FILLER_EN * 3, lang="en", genre="web", lexicon=LEX))
        self.assertLess(len(compact.splitlines()), len(full.splitlines()))
        self.assertLess(len(compact.splitlines()), 60)

    def test_guessed_genre_gets_a_prominent_note(self):
        path = self._write("Dear Ms Smith,\n\n" + FILLER_EN + "\n\nKind regards,\nAnna Example")
        for extra in ([], ["--genre", "auto"]):
            buf = io.StringIO()
            with redirect_stdout(buf):
                M.main([path, "--lang", "en"] + extra)
            out = buf.getvalue()
            self.assertIn("GENRE GUESSED, NOT GIVEN: email", out)
            self.assertIn("pass --genre", out)
        buf = io.StringIO()
        with redirect_stdout(buf):
            M.main([path, "--lang", "en", "--genre", "email"])
        self.assertNotIn("GENRE GUESSED", buf.getvalue())
        # no cues at all: still a note, and no bands
        path = self._write(FILLER_EN)
        buf = io.StringIO()
        with redirect_stdout(buf):
            M.main([path, "--lang", "en"])
        self.assertIn("GENRE GUESSED, NOT GIVEN: no clear cues", buf.getvalue())

    def test_json_output_and_auto_detection(self):
        path = self._write("Sehr geehrte Frau Meier\n\n" + FILLER_DE +
                           "\n\nFreundliche Grüsse\nAnna Beispiel")
        res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "measure.py"), path, "--json"],
                             capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        data = json.loads(res.stdout.decode("utf-8"))
        self.assertEqual(data["lang"], "de")
        self.assertEqual(data["genre"], "email")
        self.assertIn("sent_len_cv", data["features"])
        self.assertEqual(data["limits"], M.LIMITS_LINE)
        for f in data["features"].values():
            for field in ("value", "unit", "count", "band", "status", "spans"):
                self.assertIn(field, f)

    def test_compare_cli_uses_variety_of_the_original(self):
        before = self._write("Die Massnahme an der Strasse ist gross. " + FILLER_DE)
        after = self._write("Die Maßnahme an der Straße ist groß. " + FILLER_DE)
        res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "measure.py"), after,
                              "--compare", before, "--json"], capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        data = json.loads(res.stdout.decode("utf-8"))
        self.assertEqual(data["after"]["variety"], "de-CH")
        self.assertEqual(data["after"]["features"]["swiss_eszett"]["count"], 3)
        self.assertEqual(data["before"]["features"]["swiss_eszett"]["count"], 0)

    def test_missing_file_fails_cleanly(self):
        res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "measure.py"),
                              os.path.join(HERE, "no_such_file.md")], capture_output=True)
        self.assertEqual(res.returncode, 2)

    def test_empty_file(self):
        path = self._write("")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = M.main([path])
        self.assertEqual(rc, 0)
        self.assertTrue(buf.getvalue().rstrip().endswith(M.LIMITS_LINE))


class CalibrationFixes(unittest.TestCase):
    """Regression tests for what the calibration run of November 2026 found
    when measure.py was run over 2,372 human reference texts."""

    @staticmethod
    def _band(lo, mid, hi, n=40, **extra):
        b = {"p10": lo, "p25": lo, "p50": mid, "p75": hi, "p90": hi, "n_docs": n}
        b.update(extra)
        return b

    # -- lexicon categories ------------------------------------------------
    def test_every_lexicon_category_is_a_feature_even_at_zero_hits(self):
        # a key that exists only when a word was found cannot be banded: the
        # percentiles would be taken over the documents with a hit
        for lang, text in (("en", "The dog sleeps in the garden. " * 30),
                           ("de", "Der Hund schläft im Garten. " * 30)):
            A = analyse(text, lang)
            cats = set(e["category"] + ("_high_frequency" if e.get("high_frequency") else "")
                       for e in LEX["entries"]
                       if e["lang"] == lang and e.get("side") == "ai" and e.get("active", True))
            self.assertTrue(cats)
            for cat in cats:
                f = A.features["lexicon_" + cat]
                self.assertEqual(f["count"], 0, cat)
                self.assertEqual(f["value"], 0.0, cat)
            self.assertEqual(set(A.features["lexicon_ai_total"]["parts"]), cats)

    # -- bands: length tiers -----------------------------------------------
    def test_band_tier_limits(self):
        self.assertEqual([M.band_tier(n) for n in (100, 211, 212, 423, 424, 774, 775, 1499, 1500,
                                                   20000)],
                         ["150", "150", "300", "300", "600", "600", "1000", "1000", "full", "full"])
        self.assertEqual(M.band_tier(None), "full")

    def test_short_text_is_set_against_the_band_for_its_length(self):
        entry = self._band(1.0, 2.0, 3.0, by_length={
            "300": self._band(0.0, 2.0, 9.0), "1000": self._band(0.5, 2.0, 4.0)})
        bands = {"en": {"web": {"semicolon": entry}}}
        b = M.band_for(bands, "en", "en", "web", "semicolon", 320)
        self.assertEqual((b["p90"], b["length_tier"]), (9.0, "300"))
        b = M.band_for(bands, "en", "en", "web", "semicolon", 150)      # no 150 tier: next longer
        self.assertEqual(b["length_tier"], "300")
        b = M.band_for(bands, "en", "en", "web", "semicolon", 700)      # no 600 tier: 1000
        self.assertEqual((b["p90"], b["length_tier"]), (4.0, "1000"))
        b = M.band_for(bands, "en", "en", "web", "semicolon", 5000)
        self.assertEqual((b["p90"], b["length_tier"]), (3.0, "full"))
        b = M.band_for(bands, "en", "en", "web", "semicolon")           # length unknown
        self.assertEqual(b["length_tier"], "full")
        self.assertNotIn("by_length", b)
        # one semicolon in about 250 words is 4 per 1,000: above the band of
        # long documents, inside the band for texts of this length
        text = FILLER_EN + "We left early; nobody minded. " + FILLER_EN
        A = analyse(text, "en", "web", bands=bands)
        self.assertLess(A.meta["words"], 424)
        self.assertEqual(A.features["semicolon"]["status"], "in band")
        self.assertEqual(A.features["semicolon"]["band"]["length_tier"], "300")
        self.assertEqual(A.meta["bands_used"][0]["length_tier"], "300")

    # -- bands: fallback order and the borrowed label -----------------------
    FB = {
        "_meta": {"fallbacks": {"genre": {"news": ["web"], "report": ["news", "academic"],
                                          "web": []}}},
        "de": {"email": {"semicolon": {"p10": 0.0, "p25": 0.0, "p50": 1.0, "p75": 2.0, "p90": 3.0,
                                       "n_docs": 50}},
               "news": {"semicolon": {"p10": 0.0, "p25": 0.0, "p50": 0.5, "p75": 1.0, "p90": 1.5,
                                      "n_docs": 50},
                        "colon": {"p10": 1.0, "p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0,
                                  "n_docs": 50}},
               "academic": {"colon": {"p10": 9.0, "p25": 9.0, "p50": 9.0, "p75": 9.0, "p90": 9.0,
                                      "n_docs": 50}}},
        "de-CH": {"report": {"semicolon": {"p10": 0.0, "p25": 0.0, "p50": 2.0, "p75": 3.0,
                                           "p90": 4.0, "n_docs": 30},
                             "headings": {"p10": None, "p25": None, "p50": None, "p75": None,
                                          "p90": None, "n_docs": 0, "note": "not calibrated: x"}},
                  "news": {"headings": {"p10": 0.0, "p25": 0.0, "p50": 1.0, "p75": 2.0,
                                        "p90": 3.0, "n_docs": 30}}},
    }

    def test_fallback_order(self):
        f = lambda variety, genre, key: M.band_for(self.FB, variety, "de", genre, key)  # noqa: E731
        own = f("de-CH", "report", "semicolon")
        self.assertEqual((own["band_source"], own["borrowed"]), ("de-CH/report", False))
        # 2. same genre in the base language
        b = f("de-CH", "email", "semicolon")
        self.assertEqual((b["band_source"], b["borrowed"]), ("de/email", True))
        # 3. fallback genres in the order given, variety before base language
        b = f("de-CH", "report", "colon")
        self.assertEqual((b["band_source"], b["borrowed"], b["p50"]), ("de/news", True, 3.0))
        b = f("de", "report", "semicolon")
        self.assertEqual((b["band_source"], b["borrowed"]), ("de/news", True))
        # a genre this _meta does not list uses the built-in order (e-mail -> web);
        # no genre, no band
        self.assertIsNone(f("de", "email", "colon"))
        self.assertIsNone(f("de", None, "semicolon"))
        self.assertIsNone(f("de", "web", "semicolon"))         # this _meta gives web no fallback

    def test_default_genre_fallback_without_meta(self):
        bands = {"en": {"web": {"colon": self._band(1.0, 2.0, 3.0)}}}
        for genre in ("news", "email"):                        # both list web first
            b = M.band_for(bands, "en", "en", genre, "colon")
            self.assertEqual((b["band_source"], b["borrowed"]), ("en/web", True))
        b = M.band_for(bands, "en", "en", "report", "colon")   # academic, then web
        self.assertEqual(b["band_source"], "en/web")
        self.assertIsNone(M.band_for({"en": {"email": bands["en"]["web"]}}, "en", "en",
                                     "academic", "colon"))     # academic never borrows e-mail

    def test_a_deliberate_blank_is_not_papered_over(self):
        # de-CH/report says "headings: not calibrated"; de-CH/news has a band
        b = M.band_for(self.FB, "de-CH", "de", "report", "headings")
        self.assertEqual(b["band_source"], "de-CH/report")
        self.assertEqual(M.band_status(5.0, b), "no band")

    def test_borrowed_band_is_labelled_in_json_and_text(self):
        text = FILLER_DE.replace("ß", "ss") + " Das war gross; die Strasse ist nass."
        A = M.analyze_text(text, lang="de-ch", genre="email", bands=self.FB, lexicon=LEX)
        f = A.features["semicolon"]
        self.assertIn(f["status"], ("in band", "above", "below"))
        self.assertTrue(f["band"]["borrowed"])
        self.assertEqual(f["band"]["band_source"], "de/email")
        self.assertEqual(A.meta["bands_used"], [{"source": "de/email", "borrowed": True,
                                                 "length_tier": "full", "features": 1}])
        self.assertTrue(any("BORROWED BAND from de/email" in n for n in A.meta["notes"]))
        data = json.loads(json.dumps(A.to_json()))
        self.assertTrue(data["features"]["semicolon"]["band"]["borrowed"])
        self.assertEqual(data["bands_used"][0]["source"], "de/email")
        report = M.render(A)
        self.assertIn("borrowed band: de/email", report)
        self.assertIn("BORROWED from de/email", report)
        self.assertIn(" *", report)
        # an own band carries no such label
        only_own = {"de-CH": {"report": {"semicolon": self.FB["de-CH"]["report"]["semicolon"]}}}
        own = M.analyze_text(text, lang="de-ch", genre="report", bands=only_own, lexicon=LEX)
        self.assertFalse(own.features["semicolon"]["band"]["borrowed"])
        self.assertNotIn("borrowed band:", M.render(own))
        self.assertNotIn("BORROWED", M.render(own))
        self.assertFalse(any("BORROWED" in n for n in own.meta["notes"]))

    def test_report_says_how_many_features_a_human_text_misses(self):
        bands = {"_meta": {"corpora": {"en/web": {"typical_out_of_band": {
                     "banded_features": 70, "mean_full_length": 7.2, "mean_300_words": 6.1}}}},
                 "en": {"web": {"semicolon": self._band(0.0, 1.0, 2.0)}}}
        A = analyse(FILLER_EN, "en", "web", bands=bands)
        self.assertEqual(A.meta["typical_out_of_band"]["of"], 70)
        self.assertEqual(A.meta["typical_out_of_band"]["mean"], 6.1)     # a short text
        self.assertIn("itself outside the band on about 6.1 of 70", M.render(A))
        long_text = analyse(FILLER_EN * 20, "en", "web", bands=bands)
        self.assertEqual(long_text.meta["typical_out_of_band"]["mean"], 7.2)
        self.assertNotIn("typical_out_of_band",
                         analyse(FILLER_EN, "en", "web", bands={"en": bands["en"]}).meta)

    def test_shipped_bands_swiss_email_borrows_from_german_email(self):
        bands = M.load_bands()
        b = M.band_for(bands, "de-CH", "de", "email", "sent_len_mean", 150)
        self.assertEqual((b["band_source"], b["borrowed"]), ("de/email", True))
        own = M.band_for(bands, "de-CH", "de", "report", "sent_len_mean", 400)
        self.assertEqual((own["band_source"], own["borrowed"], own["length_tier"]),
                         ("de-CH/report", False, "300"))
        news = M.band_for(bands, "en", "en", "news", "sent_len_mean", 5000)
        self.assertTrue(news["borrowed"])                      # no English news corpus
        # markup that the reference texts lost has a blank, not a band
        self.assertEqual(M.band_status(3.0, M.band_for(bands, "en", "en", "report", "bold_spans")),
                         "no band")

    # -- placeholders --------------------------------------------------------
    def test_citations_and_editorial_brackets_are_not_placeholders(self):
        for t, lang in (
                ("As shown before [Friedlander 2009], and [Arzberger et al. 2004; OECD 2007] agree.", "en"),
                ("The model [hixson2000] follows [Cru13], [Wag07, Ber13] and [RFC2119].", "en"),
                ('He wrote that "[i]n awarding such contracts" the plan [...] holds.', "en"),
                ("See [Nr. 36], the interval [0,T] and course [237.529].", "en"),
                ("Die gemeinsame[n] Grundlagen […] sind laut [DSG; SR 235.1] klar.", "de"),
                ("Das Zitat [sic] steht so im Original [Hervorhebung im Original].", "de")):
            self.assertEqual(matches(t, "placeholders", lang), [], t)

    def test_editorial_insertion_inside_a_quotation_is_not_a_placeholder(self):
        for t, lang in (
                ("He noted that “the record of the genus [Conus] still remains poorly known” today.", "en"),
                ('They looked into "allegations that [the then minister] made false statements" then.', "en"),
                ("Er schrieb, «dass die Anlage [im Kanton] nicht bewilligt» sei.", "de"),
                ("Sie sagte, „dass die Anlage [im Land] nicht genehmigt“ sei.", "de")):
            self.assertEqual(matches(t, "placeholders", lang), [], t)
        # a quotation that consists of a blank is still a blank
        self.assertEqual(matches('Our customers say: "[Customer quote]" and we agree.',
                                 "placeholders", "en"), ["[Customer quote]"])
        self.assertEqual(matches("He said “fine”. Then [Name] left.", "placeholders", "en"),
                         ["[Name]"])
        self.assertEqual(matches("Sie sagte „gut“. Dann ging [Name].", "placeholders", "de"),
                         ["[Name]"])

    def test_real_placeholders_are_still_found(self):
        t = ("Dear [Name], reply by [response deadline, e.g. Friday, 5 December]. "
             "Data from [N] teams support this [citation].")
        self.assertEqual(matches(t, "placeholders", "en"),
                         ["[Name]", "[response deadline, e.g. Friday, 5 December]", "[N]",
                          "[citation]"])
        t = ("Bestellung [Nr.] vom [Datum] sollte am [ursprünglicher Liefertermin] eintreffen. "
             "Seit [Jahr] sind wir [Anzahl] Leute.")
        self.assertEqual(matches(t, "placeholders", "de"),
                         ["[Nr.]", "[Datum]", "[ursprünglicher Liefertermin]", "[Jahr]", "[Anzahl]"])

    def test_documented_false_positive_citation_key_without_digit(self):
        # KNOWN FALSE POSITIVE: a bare citation key cannot be told from "[Company]"
        self.assertEqual(matches("We used the classifier [sklearn] here.", "placeholders", "en"),
                         ["[sklearn]"])

    # -- chat residue in e-mail ---------------------------------------------
    def test_email_conventions_are_not_chat_residue(self):
        t = "Here is the revised draft of the letter to the CPUC. Hope this helps."
        self.assertEqual(count(t, "chat_residue", "en", genre="email"), 0)
        self.assertEqual(count(t, "chat_residue", "en", genre="web"), 2)
        t = "Sure, Tuesday works for me. I will bring the contract."
        self.assertEqual(count(t, "chat_residue", "en", genre="email"), 0)
        self.assertEqual(count(t, "chat_residue", "en", genre="web"), 1)
        t = "Ich hoffe, das hilft dir. Bitte lass mich wissen, ob du Zeit hast."
        self.assertEqual(count(t, "chat_residue", "de", genre="email"), 0)
        self.assertEqual(count(t, "chat_residue", "de", genre="web"), 2)

    def test_announcing_the_text_itself_stays_residue_in_email(self):
        t = "Here is the revised version:\n\nDear Tom, the order is late."
        self.assertEqual(count(t, "chat_residue", "en", genre="email"), 1)
        t = "Hier ist die überarbeitete Fassung:\n\nLiebe Anna, die Lieferung ist verspätet."
        self.assertEqual(count(t, "chat_residue", "de", genre="email"), 1)
        self.assertEqual(count("As an AI language model, I cannot browse.", "chat_residue", "en",
                               genre="email"), 1)

    # -- e-mail formulas -----------------------------------------------------
    def test_sign_off_line_is_listed_but_not_counted(self):
        t = ("Dear Tom,\n\nI look forward to your reply. Please don't hesitate to call.\n\n"
             "Kind regards,\n\nAnna")
        f = analyse(t, "en", "email").features["email_formulas"]
        self.assertEqual(f["count"], 2)
        self.assertEqual(f["parts"]["best_regards (sign-off, not counted)"], 1)
        self.assertEqual(sorted(s["match"].lower() for s in f["spans"]),
                         ["don't hesitate", "look forward to"])

    # -- triads --------------------------------------------------------------
    def test_names_of_offices_are_not_triads(self):
        for t, lang in (
                ("Das Ministerium für Arbeit, Soziales und Integration führte die Prüfung durch.", "de"),
                ("Wie das Ministerium für Wirtschaft, Arbeit, Energie und Verkehr selbst ausführt, "
                 "fehlt der Nachweis.", "de"),
                ("The Department of Health, Education, and Welfare issued the rule.", "en"),
                ("The Committee on Energy, Commerce and Trade met on Monday.", "en")):
            self.assertEqual(count(t, "triads", lang), 0, t)
        self.assertEqual(count("Die Kosten für Versand, Prüfung und Wiedereinlagerung steigen.",
                               "triads", "de"), 1)
        self.assertEqual(count("Returns add handling, shipping and restocking costs.", "triads",
                               "en"), 1)

    def test_long_triads_english_subordinate_opener_is_not_an_item(self):
        for t in ("After the user follows these instructions, the map gains more color, and "
                  "individual dots become more visible.",
                  "If a single character were added to the text, its fingerprint would change, "
                  "and any end user would know immediately."):
            self.assertEqual(count(t, "triads_long", "en"), 0, t)
        self.assertEqual(count("We list every scratch and mark, give real measurements alongside "
                               "the size label, and say plainly what we replaced.",
                               "triads_long", "en"), 1)

    def test_long_triads_german_governing_clause_is_not_an_item(self):
        pairs = (
            "Die Steuerung dient dazu, operative Schwankungen unverzüglich zu bewältigen und "
            "gleichzeitig die Prozessleistung zu steigern.",
            "Zudem sind Fälle denkbar, in denen Wettbewerber unsere Patente angreifen oder in "
            "denen wir Patente verletzt sehen.",
            # four verbs in a row are a series, not a triad
            "Das Amt erarbeitet die Vorgaben, steuert und überwacht die Einhaltung der "
            "Vorschriften, erlässt die bundesrechtlichen Verfügungen und führt die Verfahren.",
            "Wir kaufen gebrauchte Rennvelos, bauen sie komplett auseinander, setzen sie neu auf "
            "und verkaufen sie online.")
        for t in pairs:
            self.assertEqual(count(t, "triads_long", "de"), 0, t)
        # reported speech: quotation, reporting verb and a second verb
        self.assertEqual(count("«Die Polizisten sind völlig überfordert», sagt Alexandra Kostenko "
                               "und klingt dabei ratlos.", "triads_long", "de"), 0)
        triads = (
            "Also fingen wir an, solche Velos zu kaufen, gründlich zu überholen und weiterzugeben.",
            "Er könnte ebenso auf die bloße Strukturierung des Lernens, auf zusätzliche Motivation "
            "oder auf die Nutzung eines digitalen Angebots zurückgehen.",
            "Lärm hemmt dringend notwendigen Streckenausbau, macht Anwohner von Bahnstrecken krank "
            "und verursacht hohe Kosten.",
            "Wir kaufen gebrauchte Rennvelos an, zerlegen sie bis auf den Rahmen und bauen sie "
            "neu auf.")
        for t in triads:
            self.assertEqual(count(t, "triads_long", "de"), 1, t)


if __name__ == "__main__":
    unittest.main()


class ChecksOfNovember2026(unittest.TestCase):
    """Checks added after the close reading of the 64 drafts.  Each has
    positive and negative cases; the negative cases are false positives that
    were read in the human reference texts."""

    # -- counted announcer ---------------------------------------------------
    def test_counted_announcer_english(self):
        for t in ("Three factors explain this. Cost is the first of them.",
                  "There are two reasons. One is cost and the other is time.",
                  "Two things stand out: cost and speed. We look at both below.",
                  "The paper makes three contributions. It provides evidence on teams.",
                  "We ask three questions: (1) how does the share of remote work relate to "
                  "delivery, (2) through which mechanisms, and (3) which practices moderate it? "
                  "To answer them we use data."):
            self.assertEqual(count(t, "counted_announcer", "en"), 1, t)
        f = analyse("Several limitations should be acknowledged. First, the sample was small.",
                    "en").features["counted_announcer"]
        self.assertEqual(f["parts"], {"counted": 0, "uncounted": 1})
        self.assertEqual(f["spans"][0]["match"], "Several limitations should be acknowledged.")

    def test_counted_announcer_english_negatives(self):
        for t in ("The three factors explain most of the variance. Cost is the largest.",
                  "These two points were raised before. We do not repeat them here.",
                  "The report then reviews the agency's three priorities. It ends with a summary.",
                  "We tested three of the options in May. The rest followed in June.",
                  "If there are several reasons, we list them in the appendix. Otherwise not.",
                  "In 2018 we introduced several new features, including wildcard certificates. "
                  "More are planned.",
                  "Two to three steps were enough. Nobody asked for more.",
                  "Do three factors explain this? We doubt it.",
                  # an announcer needs something to announce
                  "The meeting was short. Three factors explain this."):
            self.assertEqual(count(t, "counted_announcer", "en"), 0, t)

    def test_counted_announcer_german(self):
        for t in ("Drei Gründe sprechen dafür. Erstens ist es billiger.",
                  "Dafür gibt es zwei Ursachen: den Preis und die Lieferzeit. Beide sind bekannt.",
                  "Zwei Punkte sind wichtig. Der erste betrifft die Kosten.",
                  "Daraus ergeben sich zwei Teilfragen. Erstens: Welche Faktoren wirken?",
                  "Mehrere Einschränkungen sind zu beachten. Erstens ist die Stichprobe klein."):
            self.assertEqual(count(t, "counted_announcer", "de"), 1, t)
        for t in ("Der Rückstand der Tiroler blieb mit fünf Punkten konstant. Mehr geschah nicht.",
                  "Die drei Gründe sind bekannt. Wir wiederholen sie nicht.",
                  "Ich hoffe, dass wir diese wichtigen drei Punkte auch machen. Es wird schwer.",
                  "Wir haben zwei Karten gekauft. Das Konzert beginnt um acht.",
                  "Falls es mehrere Lösungen gibt, kann man mehrere angeben. Sonst genügt eine.",
                  "Der Zins stieg um drei Prozentpunkte. Das war zu erwarten.",
                  "Wir haben sechs aus sieben Punkten umgesetzt. Einer fehlt noch."):
            self.assertEqual(count(t, "counted_announcer", "de"), 0, t)

    # -- ordinal chain -------------------------------------------------------
    def test_ordinal_chain(self):
        t = ("Some limitations apply. First, the window was short. Second, the test measured "
             "recognition. Third, the sample was small. Finally, nobody was blinded.")
        f = analyse(t, "en").features["ordinal_chain"]
        self.assertEqual(f["count"], 1)
        self.assertEqual(f["parts"], {"chains": 1, "ordinals": 4})
        self.assertEqual(f["spans"][0]["match"], "First / Second / Third / Finally")
        self.assertEqual(count("Firstly we cleaned the data. Secondly we fitted the model.",
                               "ordinal_chain", "en"), 1)
        # two chains in two paragraphs
        two = ("First, a is true. Second, b is true.\n\nThe paper helps in two ways. "
               "First, it adds data. Second, it adds a method. Third, it adds a test.")
        self.assertEqual(count(two, "ordinal_chain", "en"), 2)

    def test_ordinal_chain_negatives(self):
        for t in ("First results arrived in May. Second homes are rare in this area.",
                  "First, we tried the old method. Then we gave up.",
                  "Finally, we stopped. The end came quickly.",
                  "The first quarter was strong. The second quarter was weak."):
            self.assertEqual(count(t, "ordinal_chain", "en"), 0, t)

    def test_ordinal_chain_german(self):
        self.assertEqual(count("Erstens fehlt das Geld. Zweitens fehlt die Zeit. Drittens fehlt "
                               "das Personal.", "ordinal_chain", "de"), 1)
        self.assertEqual(count("Zum einen ist es billig. Zum anderen ist es schnell.",
                               "ordinal_chain", "de"), 1)
        self.assertEqual(count("Das liegt zum einen am Preis, zum anderen am Tempo. Schließlich "
                               "kam der Tag.", "ordinal_chain", "de"), 0)
        self.assertEqual(count("Zum einen stimmt der Preis. Zuletzt war das 1996 der Fall.",
                               "ordinal_chain", "de"), 0)

    # -- ", which + verb" ----------------------------------------------------
    def test_which_rider(self):
        for t in ("The return rate rose faster than revenue, which means each customer "
                  "contributes less.",
                  "Costs rose for the third year in a row, which is why we recommend a review.",
                  "The app schedules each review itself, which strengthens the memory trace.",
                  "The servers are six years old, which could explain the failures."):
            self.assertEqual(count(t, "which_rider", "en"), 1, t)

    def test_which_rider_keeps_identifying_clauses_out(self):
        for t in ("We still use the old VPN in the office, which is slow.",
                  "We analysed the network with Gephi (Bastian 2009), which allows detailed "
                  "analysis.",
                  "The files were sent to ProQuest, which makes searchable editions of them.",
                  "The new app, which makes scheduling automatic, was used by all learners.",
                  "The bill funds a grant program, which would allow states to phase in costs.",
                  "It was late, which means trouble."):       # too short a main clause
            self.assertEqual(count(t, "which_rider", "en"), 0, t)
        self.assertNotIn("which_rider", analyse(FILLER_DE, "de").features)

    # -- short sentence at the head of a paragraph ---------------------------
    def test_short_head_share(self):
        short_head = ("Costs matter. The first quarter brought a long list of changes to the way "
                      "we buy materials from our suppliers. The second quarter then added a "
                      "further set of adjustments to prices and delivery terms across the board.")
        even = ("The first quarter brought a long list of changes to the way we buy materials. "
                "The second quarter then added a further set of adjustments to prices and terms. "
                "The third quarter confirmed that the new arrangement works for both sides.")
        two = "Costs matter. They rose by a third within a single year for no clear reason."
        long_two = (FILLER_EN.split(". ")[0] + ". " + FILLER_EN.split(". ")[1] + ".") * 1
        f = analyse("\n\n".join([short_head, even, even.replace("first", "fourth"), two]),
                    "en").features["short_head_share"]
        self.assertEqual(f["count"], 1)
        self.assertEqual(f["parts"], {"short_head": 1, "paragraphs_3plus": 3})
        self.assertAlmostEqual(f["value"], 1 / 3.0)
        self.assertEqual(f["spans"][0]["match"], "Costs matter.")
        # one qualifying paragraph is not enough for a share
        f = analyse("\n\n".join([short_head, two, long_two, long_two, long_two]),
                    "en").features["short_head_share"]
        self.assertIsNone(f["value"])
        self.assertEqual(f["count"], 1)
        f = analyse("\n\n".join([even, even.replace("first", "fourth"),
                                  even.replace("first", "fifth")]), "en").features[
            "short_head_share"]
        self.assertEqual((f["value"], f["count"]), (0.0, 0))

    # -- synthesis pivots and verdict labels ---------------------------------
    def test_synthesis_pivots_at_the_start_of_a_paragraph(self):
        for t, lang in (("Put simply, we sold more.", "en"), ("Taken together, the results hold.",
                                                              "en"),
                        ("In sum, the study shows an effect.", "en"), ("In short, it works.", "en"),
                        ("Overall, the quarter was good.", "en"),
                        ("Unterm Strich wachsen wir.", "de"), ("Kurz gesagt, es geht.", "de"),
                        ("Insgesamt war das Quartal gut.", "de"),
                        ("Zusammengefasst zeigt sich ein Effekt.", "de"),
                        ("Fazit: Es lohnt sich.", "de"),
                        ("Unser Gesamturteil: Das Quartal war solide.", "de")):
            f = analyse((FILLER_EN if lang == "en" else FILLER_DE) + "\n\n" + t, lang).features[
                "summary_closer"]
            self.assertEqual(f["count"], 1, t)
            self.assertEqual(f["spans"][0]["sub"], "paragraph")
            self.assertTrue(t.startswith(f["spans"][0]["match"]), t)   # listed with its span
        f = analyse(FILLER_EN + "\n\nPut simply, we sold more than in any earlier quarter.",
                    "en").features["summary_closer"]
        self.assertTrue(f["at_end"])

    def test_bottom_line_as_a_bold_label_is_a_summary_opener(self):
        f = analyse(FILLER_EN + "\n\n**The bottom line:** we grew, but it cost more.",
                    "en").features["summary_closer"]
        self.assertEqual(f["count"], 1)
        self.assertEqual((f["spans"][0]["sub"], f["spans"][0]["match"]), ("label", "The bottom line:"))
        # an ordinary bold label is not one
        self.assertEqual(count(FILLER_EN + "\n\n**Cost:** we grew, but it cost more.",
                               "summary_closer", "en"), 0)
        # a pivot inside a paragraph is not counted: in the reference texts that
        # only added "Taken together, these results ..." from human papers
        self.assertEqual(count("We ran the test twice. Taken together, the results hold.",
                               "summary_closer", "en"), 0)

    def test_verdict_label_before_a_colon(self):
        for t, lang in (("The upshot: we need more time to finish.", "en"),
                        ("The result: nobody came to the meeting.", "en"),
                        ("The short version: it works well enough.", "en"),
                        ("Unterm Strich: Wir wachsen weiter.", "de"),
                        ("Das Ergebnis: Niemand kam zum Termin.", "de"),
                        ("Die gute Nachricht: Es geht weiter.", "de"),
                        ("Was das für euch heißt: Wir bekommen drei Wochen mehr.", "de")):
            self.assertEqual(count(t, "colon_reveal", lang), 1, t)
        f = analyse("**Unterm Strich:** Wir wachsen weiter.", "de").features["colon_reveal"]
        self.assertEqual((f["count"], f["spans"][0]["sub"]), (1, "label"))
        self.assertEqual(count("**The upshot:** we need more time.", "colon_reveal", "en"), 1)
        self.assertEqual(count("**Kosten:** Wir zahlen mehr als im Vorjahr.", "colon_reveal", "de"),
                         0)

    def test_colon_reveal_false_positives_from_the_reference_texts(self):
        for t, lang in (('The vet\'s reply was pointed: "No problem, sell him."', "en"),
                        ("Our objectives were to: (1) assess the plan and (2) report on it.", "en"),
                        ("This is for two reasons: cost and speed both matter here.", "en"),
                        ("The Department of Education: This agency runs the scorecard.", "en"),
                        ("That list includes: corporations, doctors and artists.", "en"),
                        ('Die Presse schreibt: "Sehr gut gemacht und klug gedacht."', "de"),
                        ("Was die Tiere angeht: Es sind vor allem Tauben.", "de")):
            self.assertEqual(count(t, "colon_reveal", lang), 0, t)

    # -- evenness of list items ----------------------------------------------
    def test_list_item_evenness(self):
        even = ("Here is what I learned:\n\n"
                "1. Start slowly, because the first five kilometres decide the whole race.\n"
                "2. Train in the rain, because race day will not ask about the weather.\n"
                "3. Take the breaks, because a short rest makes the next hour faster.\n")
        f = analyse(even, "en").features["list_item_evenness"]
        self.assertEqual(f["count"], 1)
        self.assertLess(f["value"], 0.15)
        self.assertTrue(f["look"])
        self.assertEqual(f["status"], "no band")
        self.assertEqual(len(f["spans"][0]["items"]), 3)
        self.assertEqual(f["spans"][0]["sub"], "numbered")
        self.assertEqual(f["spans"][0]["line"], 3)
        uneven = ("- Start slowly, because the first five kilometres decide the whole race.\n"
                  "- Train.\n"
                  "- Take the breaks, because a short rest makes the next hour faster and the "
                  "one after it, and because nobody ever won a race by skipping the water.\n")
        f = analyse(uneven, "en").features["list_item_evenness"]
        self.assertGreater(f["value"], 0.15)
        self.assertFalse(f["look"])
        # too few items, or items that are only labels: no value
        for t in ("- one long item with clearly more than eight words in it\n"
                  "- another long item with clearly more than eight words in it\n",
                  "- apples\n- pears\n- plums\n- cherries\n"):
            f = analyse(t, "en").features["list_item_evenness"]
            self.assertIsNone(f["value"], t)
            self.assertFalse(f["look"])

    def test_list_item_evenness_numbered_blocks(self):
        # LinkedIn lessons: a bold numbered line, then a paragraph
        lesson = ("**%d. Lesson number %d comes first.**\n"
                  "I went out too fast because the crowd was loud and I felt great, and by "
                  "kilometre twelve I was paying for every second of it.\n")
        text = "I ran a race.\n\n" + "\n".join(lesson % (i, i) for i in (1, 2, 3, 4)) + \
               "\nNext up: a second race in the spring.\n\nWhat did you learn?\n"
        lists = M.find_lists(tc.parse(text))
        self.assertEqual(len(lists), 1)
        self.assertEqual(lists[0]["kind"], "numbered")
        self.assertEqual(len(lists[0]["items"]), 4)             # the closing lines are not item 4
        self.assertEqual(len(set(lists[0]["items"])), 1)
        self.assertTrue(analyse(text, "en").features["list_item_evenness"]["look"])

    # -- figure restatement --------------------------------------------------
    def test_figure_restatement(self):
        t = ("## Summary\n\nRevenue rose 12% in the third quarter. Returns went from 8% to 11%.\n\n"
             "## Findings\n\nRevenue grew by 12 percent, to CHF 1.84 million. The return rate is "
             "now 11%.\n\n## Outlook\n\nIf the 12 % growth holds, CHF 1.84 million is a floor.\n")
        f = analyse(t, "en", "report").features["figure_restatement"]
        self.assertEqual(f["count"], 1)
        self.assertEqual(f["spans"][0]["sub"], "12 %")
        self.assertEqual(f["spans"][0]["n"], 3)
        self.assertEqual(f["spans"][0]["lines"], [3, 7, 11])
        self.assertEqual(f["parts"], {"three_or_more": 1, "twice_or_more": 3})   # + 11%, CHF 1.84M
        self.assertEqual([s["n"] for s in f["spans"]], [3, 2, 2])
        # the same value with another unit is another figure
        t = "Revenue rose 12%. We hired 12 people. It took 12 weeks.\n" + FILLER_EN
        f = analyse(t, "en", "report").features["figure_restatement"]
        self.assertEqual((f["count"], f["parts"]["twice_or_more"]), (0, 0))
        # a heading counts, a table does not
        t = ("## Revenue up 12%\n\nRevenue rose 12%, which is 12 percent more than planned.\n\n"
             "| growth | 7% |\n|---|---|\n| again | 7% |\n| and again | 7% |\n\n" + FILLER_EN)
        f = analyse(t, "en", "report").features["figure_restatement"]
        self.assertEqual([(s["sub"], s["n"]) for s in f["spans"]], [("12 %", 3)])
        # German number format
        t = ("Der Umsatz stieg auf 1,84 Mio. Franken. Mit 1'840'000 Franken liegt er über Plan. "
             "Die 1,84 Millionen Franken sind ein Rekord. " + FILLER_DE)
        f = M.analyze_text(t, lang="de-ch", genre="report", bands={}, lexicon=LEX).features[
            "figure_restatement"]
        self.assertEqual((f["count"], f["spans"][0]["n"]), (1, 3))

    def test_several_figures_stated_twice_in_a_short_report(self):
        t = ("## Summary\n\nRevenue rose 12% to CHF 1.84 million. Returns went from 8% to 11% and "
             "acquisition cost rose 23%.\n\n## Findings\n\nRevenue reached CHF 1.84 million, up "
             "12%. The return rate went from 8% to 11%. Acquisition cost rose 23%.\n\n" + FILLER_EN)
        f = analyse(t, "en", "report").features["figure_restatement"]
        self.assertEqual((f["count"], f["parts"]["twice_or_more"]), (0, 5))
        self.assertTrue(f["look"])
        out = M.render(analyse(t, "en", "report"))
        self.assertIn("figures stated three times or more (figure_restatement)", out)
        self.assertIn("{12%} ×2: L3, L7", out)
        # not in web copy, and not when only one figure recurs
        self.assertFalse(analyse(t, "en", "web").features["figure_restatement"]["look"])
        t = "Revenue rose 12%. The 12% rise was planned.\n\n" + FILLER_EN
        self.assertFalse(analyse(t, "en", "report").features["figure_restatement"]["look"])

    # -- e-mail --------------------------------------------------------------
    def test_markdown_in_an_email_is_act_on_sight(self):
        mail = ("**Betreff:** Neuer Termin\n\nHallo zusammen\n\nwir treffen uns **morgen** um "
                "neun.\n\n## Agenda\n\n* Budget\n- Zeitplan\n1. Rollen\n\nKommt ihr alle?\n\n"
                "Viele Grüsse\nAnna\n")
        A = M.analyze_text(mail, lang="de", genre="email", bands={}, lexicon=LEX)
        f = A.features["email_markdown"]
        self.assertTrue(f["act_on_sight"])
        self.assertEqual(sorted(s["sub"] for s in f["spans"]),
                         ["bold", "bold_subject_label", "bullet", "heading"])
        self.assertEqual(f["spans"][0]["line"], 1)
        self.assertEqual(f["parts"]["hyphen_or_numbered_list_lines (plain text; not counted)"], 2)
        self.assertEqual(A.features["email_questions"]["count"], 1)
        self.assertEqual(A.features["email_questions"]["side"], "human")
        out = M.render(A)
        self.assertIn("markdown in a plain-text destination", out.split("PLACES TO LOOK")[0])
        self.assertIn("direct questions (question marks): 1", out)
        # the whole subject line in bold is still a subject label
        A = M.analyze_text("**Betreff: Neuer Termin**\n\nHallo Anna\n\nbis morgen.\n", lang="de",
                           genre="email", bands={}, lexicon=LEX)
        self.assertEqual([s["sub"] for s in A.features["email_markdown"]["spans"]],
                         ["bold_subject_label"])

    def test_plain_email_and_other_genres_have_no_markdown_finding(self):
        mail = ("Subject: New date\n\nHi all,\n\nthe deadline moves to 5 April.\n\n"
                "- please update your plans\n- tell me if that is a problem\n\nThanks,\nAnna\n")
        A = M.analyze_text(mail, lang="en", genre="email", bands={}, lexicon=LEX)
        self.assertEqual(A.features["email_markdown"]["count"], 0)
        self.assertEqual(A.features["email_questions"]["count"], 0)
        A = M.analyze_text("# Title\n\n**Bold** start. " + FILLER_EN, lang="en", genre="web",
                           bands={}, lexicon=LEX)
        self.assertNotIn("email_markdown", A.features)
        self.assertNotIn("email_questions", A.features)

    # -- quotation marks -----------------------------------------------------
    def test_quote_style_mixed(self):
        f = analyse('He said "yes" at first and then “no” a day later.', "en").features[
            "quote_style_mixed"]
        self.assertEqual(f["count"], 2)
        self.assertTrue(f["act_on_sight"])
        self.assertEqual(len(f["spans"]), 2)
        f = analyse("Sie sagte „ja“ und dann «nein».", "de").features[
            "quote_style_mixed"]
        self.assertEqual(f["count"], 2)
        out = M.render(analyse("Sie sagte „ja“ und dann «nein». " + FILLER_DE,
                               "de"))
        self.assertIn("more than one quotation-mark system", out.split("PLACES TO LOOK")[0])

    def test_one_quote_system_is_not_mixed(self):
        for t, lang in (('He said "yes" and then "no".', "en"),
                        ("“Yes,” he said, “but not today.”", "en"),
                        # «a» und «b» contains "» und «": not a second system
                        ("Die Kirche werde «wie alle zahlen» und geniesse «keine "
                         "Privilegien» mehr.", "de"),
                        ("Er nannte es »Bike« und später »Vehicle«.", "de"),
                        ("Sie sagte „ja“ und dann „nein“.", "de"),
                        ('The board is 5" wide and 7" long.', "en")):
            f = analyse(t, lang).features["quote_style_mixed"]
            self.assertEqual(f["count"], 0, t)
        self.assertEqual(count('Er sagte "ja" dazu und "nein" danach.',
                               "interference_straight_quotes", "de"), 2)
        self.assertEqual(count("Er sagte „ja“ dazu.", "interference_straight_quotes",
                               "de"), 0)

    # -- Swiss consistency hints ---------------------------------------------
    def test_variety_mix_hints(self):
        t = ("Die Server kosten geschätzt 25'000 bis 40'000 Euro. Wir rechnen mit 800 Euro pro "
             "Monat für den Betrieb. " + FILLER_DE)
        f = analyse(t, "de").features["variety_mix"]
        self.assertEqual(f["count"], 1)
        self.assertTrue(f["look"])
        self.assertFalse(f["act_on_sight"])                    # a query, never a fix
        self.assertEqual(f["parts"]["euro_beside_apostrophe_thousands"], 1)
        mail = ("Sehr geehrte Damen und Herren,\n\nwir bitten um einen Termin. " + FILLER_DE +
                "\n\nFreundliche Grüsse\n\nAnna Beispiel\n")
        f = M.analyze_text(mail, lang="de", genre="email", bands={}, lexicon=LEX).features[
            "variety_mix"]
        self.assertEqual(f["parts"]["salutation_comma_with_swiss_closing"], 1)
        self.assertEqual(sorted(s["sub"] for s in f["spans"]),
                         ["salutation_comma", "swiss_closing"])
        self.assertEqual([s["line"] for s in f["spans"]], [1, 5])

    def test_variety_mix_negatives(self):
        swiss = ("Guten Tag Frau Meier\n\nWir bitten um einen Termin. " + FILLER_DE +
                 "\n\nFreundliche Grüsse\nAnna Beispiel\n")
        german = ("Sehr geehrte Frau Meier,\n\nwir bitten um einen Termin. " + FILLER_DE +
                  "\n\nMit freundlichen Grüßen\nAnna Beispiel\n")
        ascii_mail = "Hallo Donato,\n\n" + FILLER_DE + "\n\nLiebe Gruesse,\nUlrike\n"
        for t in (swiss, german, ascii_mail,
                  "Das kostet 25.000 Euro im Jahr. " + FILLER_DE,       # euro, German format
                  "Das kostet 25'000 Franken im Jahr. " + FILLER_DE):   # Swiss format, francs
            f = M.analyze_text(t, lang="de", genre="email", bands={}, lexicon=LEX).features[
                "variety_mix"]
            self.assertEqual(f["count"], 0, t[:40])
            self.assertFalse(f["look"])
        self.assertNotIn("variety_mix", analyse(FILLER_EN, "en").features)

    # -- hedges about the text's own facts -----------------------------------
    def test_own_fact_hedge_is_act_on_sight_in_papers_and_reports(self):
        en = ("Third, despite randomisation (if it was carried out), selective motivation cannot "
              "be excluded. Retention was presumably measured with a single test. " + FILLER_EN)
        f = analyse(en, "en", "academic").features["own_fact_hedge"]
        self.assertEqual(f["count"], 2)
        self.assertTrue(f["act_on_sight"])
        self.assertEqual(f["parts"], {"study_fact": 2, "generic_qualifier": 0})
        de = ("Drittens kann trotz Randomisierung (sofern vorgenommen) eine selektive Motivation "
              "nicht ausgeschlossen werden. Zudem wurde die Behaltensleistung vermutlich mit "
              "einem bestimmten Test gemessen. " + FILLER_DE)
        f = analyse(de, "de", "academic").features["own_fact_hedge"]
        self.assertEqual((f["count"], f["act_on_sight"]), (2, True))
        out = M.render(analyse(de, "de", "academic"))
        self.assertIn("(sofern vorgenommen)", out.split("PLACES TO LOOK")[0])
        # not a paper or a report: listed, not raised
        f = analyse(en, "en", "web").features["own_fact_hedge"]
        self.assertEqual((f["count"], f["act_on_sight"], f["look"]), (2, False, False))

    def test_generic_qualifiers_are_listed_only(self):
        # all four hits in 2,372 human reference texts were of this kind
        t = ("There is little information on the diseases (if any) associated with the virus. "
             "This includes upgrades and backups (if applicable). " + FILLER_EN)
        f = analyse(t, "en", "academic").features["own_fact_hedge"]
        self.assertEqual(f["parts"], {"study_fact": 0, "generic_qualifier": 2})
        self.assertFalse(f["act_on_sight"])
        self.assertTrue(f["look"])
        self.assertEqual(f["sight_spans"], [])
        out = M.render(analyse(t, "en", "academic"))
        self.assertNotIn("(if any)", out.split("PLACES TO LOOK")[0])
        self.assertIn("(if any)", out.split("PLACES TO LOOK")[1])
        for t in ("If any of the steps fails, stop. " + FILLER_EN,
                  "Vermutlich kommt er morgen. Die Daten wurden im Mai erhoben. " + FILLER_DE):
            lang = "de" if "Vermutlich" in t else "en"
            self.assertEqual(analyse(t, lang, "academic").features["own_fact_hedge"]["count"], 0)

    # -- lexicon: eras and the current value words ---------------------------
    def test_value_words_and_high_frequency_entries(self):
        t = ("The findings offer practical and low-cost guidance. This is causing real problems, "
             "so we need a clear timeline and clear ownership. That split matters: it tells us "
             "how the team works. " + FILLER_EN)
        f = analyse(t, "en").features
        got = sorted(s["sub"] for s in f["lexicon_value_words_2026_11"]["spans"])
        self.assertEqual(got, ["en.how_x_works", "en.low_cost", "en.matters_verb", "en.practical"])
        hf = f["lexicon_value_words_2026_11_high_frequency"]
        self.assertEqual([s["sub"] for s in hf["spans"]], ["en.clear", "en.clear"])
        self.assertIn("[2026-11]", f["lexicon_value_words_2026_11"]["label"])
        self.assertTrue(f["lexicon_value_words_2026_11"]["current_era"])
        self.assertIn("[2023-2024]", f["lexicon_flourish_2023_2024"]["label"])
        self.assertFalse(f["lexicon_flourish_2023_2024"]["current_era"])
        de = ("Unterm Strich ist das deutlich teurer. Gleichzeitig hilft es, etwa im Vertrieb. "
              "Hinzu kommt ein klarer, sauberer und gezielter Plan mit ehrlichem Feedback. "
              + FILLER_DE)
        f = analyse(de, "de").features
        self.assertEqual(sorted(s["sub"] for s in f["lexicon_value_words_2026_11"]["spans"]),
                         ["de.ehrlich", "de.etwa_exempl", "de.gezielt", "de.gleichzeitig_initial",
                          "de.hinzu_kommt", "de.sauber", "de.unterm_strich"])
        self.assertEqual(sorted(s["sub"] for s in
                                f["lexicon_value_words_2026_11_high_frequency"]["spans"]),
                         ["de.deutlich", "de.klar"])
        self.assertIn("[2025-2026]", f["lexicon_adjectives_lexa"]["label"])

    def test_value_word_sense_exclusions(self):
        for t, lang in (
                ("The office handles ethics matters. These legal matters are complex. We refer "
                 "the matters of fact to the board.", "en"),
                ("Guards carry a radio. We carry out the test. Real estate is dear and the real "
                 "number is lower.", "en"),
                ("This paper examines how remote work affects teams and how much it costs.", "en"),
                ("Das kostet etwa 400 Franken und dauert etwa drei Wochen. Wir treffen uns "
                 "gleichzeitig. Er kommt hinzu.", "de")):
            f = analyse(t, lang).features["lexicon_value_words_2026_11"]
            self.assertEqual([s["match"] for s in f["spans"]], [], t)
        # entries checked on human text and found not to separate are documented, not counted
        ids = dict((e["id"], e) for e in LEX["entries"])
        self.assertFalse(ids["de.echt"]["active"])
        self.assertFalse(ids["de.tragen_abstrakt"]["active"])
        self.assertEqual(count("Ein echter Mensch trägt die Verantwortung.",
                               "lexicon_value_words_2026_11", "de"), 0)

    def test_no_word_is_counted_in_two_lexicon_entries(self):
        t = ("Looking ahead, what comes next suits us; it belongs here, protects us and relies "
             "heavily on what matters more than speed. The clearer path is clear.")
        spans = analyse(t, "en").features["lexicon_ai_total"]["spans"]
        got = sorted((s["sub"], s["match"]) for s in spans)
        self.assertEqual(got, [("en.belongs_protects", "belongs"), ("en.belongs_protects", "heavily"),
                               ("en.belongs_protects", "protects"), ("en.clear", "clear"),
                               ("en.clearer", "clearer"), ("en.looking_ahead", "Looking ahead"),
                               ("en.matters_more", "matters more than"), ("en.suits", "suits"),
                               ("en.what_comes_next", "what comes next")])

    # -- the shipped band file -----------------------------------------------
    def test_band_file_covers_the_new_features(self):
        with open(os.path.join(SCRIPTS, "bands.json"), encoding="utf-8") as fh:
            bands = json.load(fh)
        add = bands["_meta"]["additions"]
        self.assertEqual(add[0]["date"], "2026-11-30")
        for key in ("counted_announcer", "ordinal_chain", "which_rider", "short_head_share",
                    "figure_restatement", "lexicon_value_words_2026_11"):
            self.assertIn(key, add[0]["features_added"])
        for group, genre, keys in (
                ("en", "report", ("counted_announcer", "ordinal_chain", "which_rider",
                                  "short_head_share", "figure_restatement",
                                  "lexicon_value_words_2026_11",
                                  "lexicon_value_words_2026_11_high_frequency")),
                ("de", "academic", ("counted_announcer", "ordinal_chain", "short_head_share",
                                    "figure_restatement", "interference_straight_quotes",
                                    "lexicon_value_words_2026_11")),
                ("de-CH", "web", ("counted_announcer", "short_head_share",
                                  "lexicon_value_words_2026_11"))):
            for key in keys:
                b = bands[group][genre][key]
                self.assertIsNotNone(b["p10"], (group, genre, key))
                self.assertIn("by_length", b, (group, genre, key))       # length tiers
        for group in ("en", "de", "de-CH"):
            for genre, table in bands[group].items():
                for key in ("list_item_evenness", "quote_style_mixed", "own_fact_hedge"):
                    self.assertIsNone(table[key]["p10"], (group, genre, key))    # deliberate blank
                    self.assertIn("note", table[key])
                if genre not in ("report", "academic"):
                    self.assertIsNone(table["figure_restatement"]["p10"], (group, genre))
        self.assertNotIn("which_rider", bands["de"]["report"])            # English only
        # a banded new feature gets a status from the shipped file
        t = ("Several limitations apply. First, the window was short. Second, the sample was "
             "small. " + FILLER_EN * 3)
        A = M.analyze_text(t, lang="en", genre="academic", bands=bands, lexicon=LEX)
        self.assertIn(A.features["counted_announcer"]["status"], ("in band", "above"))
        self.assertEqual(A.features["list_item_evenness"]["status"], "no band")


class CompactCompare(unittest.TestCase):

    BANDS = {"en": {"web": {
        "which_rider": {"p10": 0.0, "p50": 0.0, "p90": 1.0, "n_docs": 30},
        "counted_announcer": {"p10": 0.0, "p50": 0.0, "p90": 1.0, "n_docs": 30},
        "name_density": {"p10": 5.0, "p50": 60.0, "p90": 150.0, "n_docs": 30},
    }}}

    def test_which_rider_for_a_participle_is_a_substitution(self):
        before = FILLER_EN + ("Returns rose faster than revenue, reducing the margin on every "
                              "order we shipped.")
        after = FILLER_EN + ("Returns rose faster than revenue, which reduces the margin on "
                             "every order we shipped.")
        B = analyse(before, "en", "web", bands=self.BANDS)
        A = analyse(after, "en", "web", bands=self.BANDS)
        c = M.compare(B, A)
        subs = dict((s["feature"], s) for s in c["substitution"])
        self.assertEqual(subs["which_rider"]["kind"], "substitution")
        self.assertIn("participial_rider", subs["which_rider"]["fell"])
        self.assertNotIn("which_rider", c["left_band"])      # one occurrence: no band flag
        out = M.render_compare(B, A, c)
        self.assertIn("SUBSTITUTION", out)
        self.assertIn("which + verb", out)
        self.assertTrue(out.rstrip().endswith(M.LIMITS_LINE))

    def test_new_features_can_overshoot_and_go_to_zero(self):
        bands = {"en": {"web": {"dash_total": {"p10": 1.0, "p50": 3.0, "p90": 6.0, "n_docs": 30},
                                "short_head_share": {"p10": 0.2, "p50": 0.4, "p90": 0.6,
                                                     "n_docs": 30}}}}
        even = ("The first quarter brought a long list of changes to the way we buy materials. "
                "The second quarter then added a further set of adjustments to prices and terms. "
                "The third quarter confirmed that the new arrangement works for both sides.")
        short = even.replace("The first quarter", "Costs matter. The first quarter")
        before = "\n\n".join([even, even, even]) + " We left – quickly – at noon."
        after = "\n\n".join([short, short, short]) + " We left quickly at noon."
        B = analyse(before, "en", "web", bands=bands)
        A = analyse(after, "en", "web", bands=bands)
        c = M.compare(B, A)
        self.assertIn("short_head_share", c["overshoot"])           # below -> above
        self.assertIn("dash_total", c["zeroed"])
        out = M.render_compare(B, A, c)
        self.assertIn("OVERSHOOT", out)
        self.assertIn("NOW ZERO", out)

    def test_longer_rewrite_gets_one_line(self):
        B = analyse(FILLER_EN, "en")
        A = analyse(FILLER_EN + "We added a few more words at the end of the text.", "en")
        c = M.compare(B, A)
        self.assertTrue(c["longer"]["longer"])
        out = M.render_compare(B, A, c)
        self.assertEqual(len([ln for ln in out.splitlines() if "LONGER than the original" in ln]), 1)
        c = M.compare(A, B)
        self.assertFalse(c["longer"]["longer"])
        self.assertNotIn("LONGER", M.render_compare(A, B, c))
        self.assertNotIn("LONGER", M.render_compare(B, B, M.compare(B, B)))

    def test_default_compare_is_compact_and_full_has_the_whole_table(self):
        before = FILLER_EN * 2 + "Honestly, it works; it really does."
        after = FILLER_EN * 2 + "It works."
        B = analyse(before, "en", "web", bands=self.BANDS)
        A = analyse(after, "en", "web", bands=self.BANDS)
        c = M.compare(B, A)
        compact = M.render_compare(B, A, c)
        full = M.render_compare(B, A, c, full=True)
        self.assertIn("CHANGED OR OUTSIDE THE BAND", compact)
        self.assertIn("NOT LISTED, BY GROUP", compact)
        self.assertNotIn("BEFORE / AFTER", compact)
        self.assertIn("BEFORE / AFTER", full)
        self.assertLess(len(compact.splitlines()), len(full.splitlines()))
        # what changed is in the compact table; the content proxies always are
        table = compact.split("CHANGED OR OUTSIDE THE BAND")[1].split("NOT LISTED")[0]
        self.assertIn("verdict and sincerity intensifiers", table)
        self.assertIn("semicolon", table)
        self.assertIn("capitalised names", table)
        self.assertNotIn("sentence length, mean", table)
        self.assertIn("sentence length, mean", full)

    def test_a_list_that_became_even_is_a_new_place_to_look(self):
        uneven = ("- Start slowly, because the first five kilometres decide the whole race.\n"
                  "- Train in every kind of weather you can find.\n"
                  "- Take the breaks, because a short rest makes the next hour faster and the "
                  "one after it, and nobody ever won a race by skipping the water.\n")
        even = ("- Start slowly, because the first five kilometres decide the whole race.\n"
                "- Train in the rain, because race day will not ask about the weather.\n"
                "- Take the breaks, because a short rest makes the next hour faster.\n")
        B, A = analyse(FILLER_EN + "\n\n" + uneven, "en"), analyse(FILLER_EN + "\n\n" + even, "en")
        c = M.compare(B, A)
        self.assertEqual(c["new_look"], ["list_item_evenness"])
        self.assertIn("NEW PLACE TO LOOK", M.render_compare(B, A, c))
        self.assertEqual(M.compare(A, A)["new_look"], [])

    def test_compare_cli_flags(self):
        def write(text):
            fd, path = tempfile.mkstemp(suffix=".md")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text)
            self.addCleanup(os.remove, path)
            return path
        before = write(FILLER_EN * 2 + "Honestly, it works; it really does.")
        after = write(FILLER_EN * 2 + "It works, and it has worked since the day we set it up.")
        for extra, want, absent in (([], "CHANGED OR OUTSIDE THE BAND", "BEFORE / AFTER"),
                                    (["--full"], "BEFORE / AFTER", "CHANGED OR OUTSIDE")):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = M.main([after, "--compare", before, "--lang", "en", "--genre", "web"] + extra)
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn(want, out)
            self.assertNotIn(absent, out)
            self.assertIn("LONGER than the original", out)
        res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "measure.py"), after,
                              "--compare", before, "--json", "--lang", "en", "--genre", "web"],
                             capture_output=True)
        data = json.loads(res.stdout.decode("utf-8"))
        self.assertTrue(data["longer"]["longer"])
        self.assertIn("new_look", data)
        self.assertIn("counted_announcer", data["deltas"])
