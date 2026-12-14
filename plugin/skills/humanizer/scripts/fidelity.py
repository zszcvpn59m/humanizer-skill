#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fidelity.py - two-directional content check for a rewrite.

Usage:
    fidelity.py BEFORE AFTER [--lang en|de|de-ch|auto] [--json]
    fidelity.py --inventory FILE [--lang en|de|de-ch|auto] [--json] [--max N]

Lists what the rewrite LOST (present in BEFORE, missing in AFTER) and what it
ADDED (new in AFTER): numbers with unit and sign, dates, times, citation keys,
URLs, DOIs, e-mail addresses, quoted strings, names and terms, acronyms and
placeholder markers.  It also compares hedge, certainty and negation counts,
the word-count ratio, the address form, the language variety, and whether
code blocks and tables are byte-identical.

Result line: "PASS (nothing lost or added)" or "REVIEW" with the list.
Exit status is 0 unless the script itself fails (unreadable file, bad
arguments), so a REVIEW result does not break a pipeline.

--inventory lists what ONE text asserts, for the fact audit that comes before
any edit: amounts of money, percentages, figures with units, other numbers,
dates and times, names, quotations, citations, links and addresses, and the
placeholders still open.  Items are grouped by kind with line numbers and a
short context; an item that occurs more than once is marked with its count.
Long groups are cut after --max items (default 12); --json has everything.
The inventory uses the same extractors as the comparison, so it shares their
limits: it lists what can be found by form.  It cannot find a commitment, an
anecdote or a claim without a number or a name in it; those are for the
reader of the text.

Python 3.9+, standard library only, no network access.

KNOWN LIMITATIONS
-----------------
 * This is a literal diff.  It cannot see a changed claim that keeps every
   number, name and hedge ("rose" -> "fell"), a moved qualifier, a changed
   ranking word, or a number that now refers to something else.  Read the
   rewrite against the original for meaning; this script only guards the
   items that are cheap to guard.
 * Numbers are compared by value and unit.  Locale rules:
     both "." and "," present  -> the last one is the decimal sign
     apostrophe or (thin/no-break) space between digit groups -> thousands
     only ","  English: thousands if groups of three ("1,234"), else decimal
               German/Swiss: decimal ("1,234" = 1.234)
     only "."  German (de): thousands if groups of three ("1.234" = 1234),
               else decimal;  English and Swiss: decimal ("1.234" = 1.234)
     several identical separators ("1.234.567", "1,234,567") -> thousands
   So "1.234" in a German text is read as 1234; a German technical text that
   means 1.234 with a decimal point is misread, consistently on both sides.
   An ordinary space is accepted as a thousands separator in German text only
   ("10 000").  Magnitude words are folded into the value ("1,84 Mio." =
   1840000; "3.5 million" = 3500000), so a rewrite from one to the other is
   reported as a format change, not a loss.
 * A unit is recorded only if it is on the built-in list (currency, percent,
   magnitude, common SI and time units).  "40 users" -> "40 employees" is
   not detected.  Number words two..twelve and the tens (zwei..zwölf) are
   mapped to values; "one"/"a"/"ein" are not, and larger number words are
   ignored.
 * Dates are compared as (year, month, day) with missing parts allowed, so
   "30.11.2026" and "30 November 2026" match.  Slash dates (3/4/2026) are
   kept as written because day/month order is ambiguous.  A bare month or
   weekday is not a date; in English it is still caught as a capitalised name.
 * Author-year citations are recognised in the forms "Name (2020)",
   "Name et al. (2020)", "(Name, 2020)", "(Name and Name 2020; Name 2021)".
   A capitalised word directly before a year in parentheses is taken as a
   citation even when it is not one.
 * Quoted strings are paired by glyph.  An unbalanced straight quote can
   mis-pair the rest of a paragraph.  Single straight quotes are ignored
   because they cannot be told from apostrophes.
 * Names and terms: English compares capitalised words that do not start a
   sentence (plus sentence-initial words seen capitalised elsewhere).  German
   capitalises every noun, so the German list is the difference in the noun
   set after crude stemming, reported under "check these": expect harmless
   entries whenever a sentence was rephrased.  Words in headings count only
   if they also occur capitalised in running text.
 * Hedge, certainty and negation counts are word-list counts, compared in
   total and per word.  They show direction (fewer hedges, more certainty);
   they cannot show which claim lost its hedge.
 * Address form uses pronoun counts (du/Sie; you, we, I).  German "Sie" at
   the start of a sentence is ambiguous with "sie" and is not counted;
   "Ihnen", "Ihr-" and mid-sentence "Sie" are.
 * Code blocks are fenced blocks only; tables are pipe tables only.
 * Inventory, names: English lists runs of capitalised words that do not
   start a sentence (a sentence-initial word joins a run only when a
   capitalised word follows it or when the word also occurs capitalised
   inside a sentence), plus acronyms; months and weekdays are left to the
   dates.  German capitalises every noun, so the German list is a proxy:
   acronyms, runs of two or more capitalised words inside a sentence, and
   names after Herr, Frau, Dr. or Prof.  A single-word name such as
   "Wiedikon" or "Peugeot" is therefore missed in German; the inventory says
   so in its output.  People, organisations and places are not told apart.
 * Inventory, numbers: a four-digit number from 1500 to 2100 without a unit
   is listed as a year under dates.  Numbers inside headings, tables and
   code are not listed; the inventory is about the running text.
"""

import argparse
import bisect
import json
import os
import re
import sys
from collections import Counter, OrderedDict
from decimal import Decimal, InvalidOperation

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import textcore as tc  # noqa: E402

I = re.I

# ---------------------------------------------------------------------------
# Numbers
# ---------------------------------------------------------------------------

_SEP = "\u00A0\u202F\u2009"            # no-break, narrow no-break, thin space
_NUM_BODY = r"\d+(?:[.,'\u2019" + _SEP + r"]\d+)*"
_NUM_BODY_DE = r"\d{1,3}(?: \d{3})+(?:,\d+)?|" + _NUM_BODY
_CUR_PRE = r"(?:US\$|CHF|EUR|USD|GBP|SFr\.?|Fr\.|[$\u20AC\u00A3])"
_MAG = (r"(?:Mio\.?|Mrd\.?|Tsd\.?|Millionen|Million|Milliarden|Milliarde|Billionen|Billion|"
        r"Tausend|millions?|billions?|trillions?|thousand|bn|mn)")
_UNIT = (r"(?:%|\u2030|Prozentpunkte?n?|Prozent|percentage points?|percent|per cent|pct|"
         r"\u00B0\s?[CF]|\u00B0|\u20AC|\$|\u00A3|CHF|EUR|USD|GBP|Franken|Fr\.|Rappen|Rp\.|Euros?|"
         r"Cents?|dollars?|pounds?|"
         r"km/h|km|cm|mm|m\u00B2|m2|m\u00B3|m3|kg|mg|\u00B5g|kWh|MWh|GWh|TWh|kW|MW|GW|kHz|MHz|"
         r"GHz|Hz|GB|MB|KB|kB|TB|ms|bps|bp|pp|"
         r"Jahr(?:e|en|es)?|years?|Monat(?:e|en|s)?|months?|Wochen?|weeks?|Tag(?:e|en|es)?|days?|"
         r"Stunden?|hours?|Minuten?|minutes?|Sekunden?|seconds?|Uhr|"
         r"Meter[n]?|Kilometer[n]?|Liter[n]?|Gramm|Kilogramm|Tonnen?|metres?|meters?|"
         r"kilometres?|kilometers?|miles?|litres?|liters?|"
         r"x|\u00D7|-fold|fold|-fach|fach|[mglh])")
_UNIT_NORM = {
    "%": "%", "prozent": "%", "percent": "%", "per cent": "%", "pct": "%",
    "prozentpunkt": "pp", "prozentpunkte": "pp", "prozentpunkten": "pp",
    "percentage point": "pp", "percentage points": "pp", "pp": "pp",
    "\u20AC": "EUR", "eur": "EUR", "euro": "EUR", "euros": "EUR",
    "$": "USD", "usd": "USD", "us$": "USD", "dollar": "USD", "dollars": "USD",
    "\u00A3": "GBP", "gbp": "GBP", "pound": "GBP", "pounds": "GBP",
    "chf": "CHF", "fr.": "CHF", "sfr": "CHF", "sfr.": "CHF", "franken": "CHF",
    "rappen": "Rp", "rp.": "Rp", "cent": "ct", "cents": "ct",
    "x": "x", "\u00D7": "x", "fold": "x", "-fold": "x", "fach": "x", "-fach": "x",
}
_TIME_UNITS = [
    (r"jahr\w*|years?", "year"), (r"monat\w*|months?", "month"), (r"wochen?|weeks?", "week"),
    (r"tag\w*|days?", "day"), (r"stunden?|hours?", "hour"), (r"minuten?|minutes?", "minute"),
    (r"sekunden?|seconds?", "second"), (r"meter[n]?|metres?|meters?", "m"),
    (r"kilometer[n]?|kilometres?|kilometers?", "km"), (r"liter[n]?|litres?|liters?", "l"),
    (r"tonnen?", "t"), (r"kilogramm", "kg"), (r"gramm", "g"), (r"miles?", "mile"),
]
_MAG_VALUE = {
    # German "Billion" is 10^12, English "billion" is 10^9
    "en": [(r"millions?|mn|mio\.?", 6), (r"billions?|bn", 9), (r"trillions?", 12),
           (r"thousand|tsd\.?", 3)],
    "de": [(r"mio\.?|millionen|million|mn", 6), (r"mrd\.?|milliarden|milliarde", 9),
           (r"billionen|billion|bn", 12), (r"tsd\.?|tausend|thousand", 3)],
}
NUMBER_WORDS = {
    "en": {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
           "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "twenty": 20, "thirty": 30,
           "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90},
    "de": {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8,
           "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12, "zwanzig": 20, "dreißig": 30,
           "dreissig": 30, "vierzig": 40, "fünfzig": 50, "sechzig": 60, "siebzig": 70,
           "achtzig": 80, "neunzig": 90},
}


def number_locale(lang, variety):
    if lang == "en":
        return "en"
    return "ch" if variety == "de-CH" else "de"


def parse_number(token, locale="en"):
    """Parse a number as written into a Decimal, or None.

    locale: 'en' (1,234.56), 'de' (1.234,56), 'ch' (1'234.56; decimal comma
    also accepted)."""
    t = token.strip()
    t = re.sub(r"['\u2019" + _SEP + r" ]", "", t)
    t = re.sub(r"\.(?:\u2013|-|\u2014)+$", "", t)          # "45.–" whole francs
    if not re.fullmatch(r"\d+(?:[.,]\d+)*", t):
        return None
    has_dot, has_comma = "." in t, "," in t
    if has_dot and has_comma:
        if t.rfind(".") > t.rfind(","):
            t = t.replace(",", "")
        else:
            t = t.replace(".", "").replace(",", ".")
    elif has_comma:
        if t.count(",") > 1:
            t = t.replace(",", "")
        elif locale == "en" and re.fullmatch(r"\d{1,3},\d{3}", t):
            t = t.replace(",", "")
        else:
            t = t.replace(",", ".")
    elif has_dot:
        if t.count(".") > 1:
            if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", t):
                t = t.replace(".", "")
            else:
                return None                        # 1.2.3: a version or section number
        elif locale == "de" and re.fullmatch(r"\d{1,3}\.\d{3}", t):
            t = t.replace(".", "")
    try:
        return Decimal(t)
    except InvalidOperation:
        return None


def _canon_decimal(d):
    d = d.normalize()
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s or "0"


def _norm_unit(u):
    if not u:
        return ""
    k = re.sub(r"\s+", " ", u.strip()).lower()
    if k in _UNIT_NORM:
        return _UNIT_NORM[k]
    if k.startswith("\u00B0"):
        return "\u00B0" + k[1:].strip().upper()
    for pat, name in _TIME_UNITS:
        if re.fullmatch(pat, k):
            return name
    return u.strip()


# ---------------------------------------------------------------------------
# Dates and times
# ---------------------------------------------------------------------------

_MONTHS = {}
for _i, _names in enumerate([
        "january januar jänner jan", "february februar feb", "march märz maerz mar mär",
        "april apr", "may mai", "june juni jun", "july juli jul", "august aug",
        "september sept sep", "october oktober oct okt", "november nov",
        "december dezember dec dez"], 1):
    for _n in _names.split():
        _MONTHS[_n] = _i
_MONTH_RE = (r"(?:January|February|March|April|May|June|July|August|September|October|November|"
             r"December|Januar|Jänner|Februar|März|Maerz|Mai|Juni|Juli|Oktober|Dezember|"
             r"Jan|Feb|Mar|Mär|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Okt|Nov|Dec|Dez)(?![^\W\d_])\.?")
DATE_RES = [
    ("iso", re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")),
    ("dmy_dots", re.compile(r"(?<![\d.])(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4}|\d{2})(?![\d.]\d|\d)")),
    ("dm_dots", re.compile(r"\b(?:am|vom|bis|zum|den|ab|seit|dem)\s(\d{1,2})\.(\d{1,2})\.(?!\d)")),
    ("slash", re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\d/])")),
    ("d_month_y", re.compile(r"(?<![\d.,])(\d{1,2})(?:\.|st|nd|rd|th)?\s+(" + _MONTH_RE +
                             r")(?:\s+(\d{4}))?(?!\d)")),
    ("month_d_y", re.compile(r"\b(" + _MONTH_RE + r")\s+(\d{1,2})(?:st|nd|rd|th)?"
                             r"(?:,?\s+(\d{4}))?(?![\d.,]*\d)")),
    ("month_y", re.compile(r"\b(" + _MONTH_RE + r")\s+(\d{4})\b")),
]
TIME_RES = {
    "en": [
        re.compile(r"(?<![\d.:])(\d{1,2})[:.](\d{2})\s?(a\.?m\.?|p\.?m\.?|AM\b|PM\b|h\b)"),
        re.compile(r"(?<![\d.:])(\d{1,2}):(\d{2})(?![\d:])()"),
        re.compile(r"(?<![\d.:,])(\d{1,2})()\s?(a\.m\.|p\.m\.|am\b|pm\b|AM\b|PM\b)"),
    ],
    "de": [
        re.compile(r"(?<![\d.:])(\d{1,2})[:.](\d{2})\s?(Uhr|h\b)"),
        re.compile(r"(?<![\d.:])(\d{1,2}):(\d{2})(?![\d:])()"),
        re.compile(r"(?<![\d.:,])(\d{1,2})()\s?(Uhr)\b"),
    ],
}


def _month_num(s):
    return _MONTHS.get(s.lower().rstrip("."))


# ---------------------------------------------------------------------------
# Citations, links, quotes
# ---------------------------------------------------------------------------

LATEX_CITE_RE = re.compile(
    r"\\(?:cite[a-zA-Z]*|autocite|parencite|textcite|footcite|nocite)\*?(?:\[[^\]]*\])*"
    r"\{([^}]*)\}")
LATEX_FOOTNOTE_RE = re.compile(r"\\footnote(?:mark|text)?\b")
PANDOC_GROUP_RE = re.compile(r"\[[^\]\n]*@[A-Za-z][^\]\n]*\]")
PANDOC_KEY_RE = re.compile(r"(?<![\w.])@([A-Za-z][\w:.+/-]*[\w])")
NUMERIC_CITE_RE = re.compile(r"\[(\d{1,3}(?:\s*[,;\u2013-]\s*\d{1,3})*)\](?!\()")
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]\s]+)\]")
SUPERSCRIPT_RE = re.compile(r"[\u00B9\u00B2\u00B3\u2070\u2074-\u2079]+|<sup>\s*(\d+)\s*</sup>")
_NAME = r"[A-ZÄÖÜ][\w'\u2019-]+"
NARRATIVE_CITE_RE = re.compile(
    r"\b(" + _NAME + r"(?:\s+(?:and|&|und)\s+" + _NAME + r"|\s+et\s+al\.?)?)\s+"
    r"\(((?:19|20)\d{2}[a-z]?)(?:[,;:]\s*[^()]*)?\)")
PAREN_RE = re.compile(r"\(([^()\n]*\b(?:19|20)\d{2}[a-z]?\b[^()\n]*)\)")
PAREN_PART_RE = re.compile(
    r"^\s*(?:see also |see |cf\. |e\.g\.,? |vgl\. |siehe auch |siehe |z\.\s?B\. )?"
    r"(" + _NAME + r"(?:(?:,\s+|\s+(?:and|&|und)\s+)" + _NAME + r")*(?:\s+et\s+al\.?)?),?\s+"
    r"((?:19|20)\d{2}[a-z]?)(?:\s*[,:]\s*(?:S\.|p\.|pp\.)?\s*[\d\u2013-]+(?:\s*f{1,2}\.)?)?\s*$")
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s\"<>)\]]+")
def _q(open_, close_, forbid, maxlen=400):
    """Quoted string that may run across a single line break (hard-wrapped
    text) but not across a blank line."""
    return re.compile(open_ + r"((?:[^" + forbid + r"\n]|\n(?!\s*\n)){2,%d}?)" % maxlen + close_)


QUOTE_RES = [
    _q('"', '"', '"'),
    _q("\u201C", "\u201D", "\u201C\u201D"),
    _q("\u201E", "[\u201C\u201D]", "\u201C\u201D\u201E"),
    _q(r"\u00AB\s?", r"\s?\u00BB", "\u00AB\u00BB"),
    _q("\u00BB", "\u00AB", "\u00AB\u00BB"),
    _q("\u201A", "[\u2018\u2019]", "\u2018\u2019\u201A", 200),
    _q("\u2039", "\u203A", "\u2039\u203A", 200),
]
def _guillemet_style(text):
    """'normal' for «…», 'reversed' for »…« (German book style), by the first
    guillemet in the text; None without guillemets."""
    a, b = text.find("\u00AB"), text.find("\u00BB")
    if a < 0 and b < 0:
        return None
    if a < 0:
        return "reversed"
    if b < 0:
        return "normal"
    return "normal" if a < b else "reversed"


ACRONYM_RE = re.compile(
    r"(?<![\w-])(?:[A-ZÄÖÜ]{2,}[0-9]*(?:[-/][A-Z0-9]+)*|[A-Z][0-9]+[A-Z0-9]*|"
    r"[A-Za-z]*[A-ZÄÖÜ][a-z]+[A-ZÄÖÜ][A-Za-z0-9]*|[a-z]+[A-Z]{2,}[A-Za-z0-9]*)(?![\w])")
INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")

# ---------------------------------------------------------------------------
# Modality, negation, address, spelling
# ---------------------------------------------------------------------------

def _wl(spec):
    """'label=regex' or a plain word -> (label, regex)"""
    out = []
    for item in spec:
        if "=" in item:
            label, pat = item.split("=", 1)
        else:
            label, pat = item, re.escape(item)
        out.append((label, pat))
    return out


HEDGES = {
    "en": _wl(["may", "might", "could", "suggest=suggests?|suggested|suggesting",
               "appear=appears?|appeared", "seem=seems?|seemed", "likely", "unlikely", "possibly",
               "possible", "perhaps", "probably", "presumably", "apparently", "approximately",
               "roughly", "tend to=tends? to|tended to", "indicate=indicates?|indicated",
               "potentially", "arguably", "generally", "usually", "typically", "often",
               "somewhat", "relatively", "at least", "up to", "estimate=estimated?|estimates",
               "in part", "partly", "about + number=about(?= \\d)", "around + number=around(?= \\d)",
               "nearly", "almost"]),
    "de": _wl(["könnte=könnten?", "dürfte=dürften?", "vermutlich", "möglicherweise",
               "scheint=scheint|scheinen|schien(?:en)?",
               "legt nahe=leg(?:t|en|te|ten)\\b[^.!?;]{0,60}?\\bnahe|nahelegt|nahelegen|"
               "naheliegend|nahe liegt|liegt nahe",
               "wahrscheinlich", "womöglich", "eventuell", "vielleicht", "offenbar", "anscheinend",
               "wohl", "etwa + Zahl=etwa(?= (?:\\d|die Hälfte|ein(?:e|en|em)? (?:Drittel|Viertel|"
               "Fünftel|Zehntel|Hälfte|Prozent)|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|"
               "elf|zwölf|zwanzig|dreissig|dreißig|vierzig|fünfzig|hundert|tausend|doppelt))",
               "ungefähr", "circa=circa|ca\\.", "rund + Zahl=rund(?= \\d)",
               "in der Regel", "tendenziell", "mutmaßlich=mutma(?:ß|ss)lich", "voraussichtlich",
               "deutet darauf hin=deute[nt]\\b[^.!?;]{0,40}?\\bdarauf hin|darauf hindeute[nt]",
               "mindestens", "bis zu", "teilweise", "zum Teil", "meist", "häufig", "oft", "fast",
               "nahezu", "knapp + Zahl=knapp(?= \\d)", "gut + Zahl=gut(?= \\d)"]),
}
CERTAINTY = {
    "en": _wl(["show=shows?|showed|shown", "prove=proves?|proved|proven",
               "demonstrate=demonstrates?|demonstrated", "establish=establish(?:es|ed)?",
               "confirm=confirms?|confirmed", "clearly", "certainly", "definitely", "undoubtedly",
               "always", "never", "must", "will", "all", "every", "only", "significantly"]),
    "de": _wl(["zeigt=zeigt|zeigen|zeigte[n]?", "beweist=beweist|beweisen|bewiesen",
               "belegt=belegt|belegen", "bestätigt=bestätigt|bestätigen", "eindeutig",
               "zweifellos", "sicher", "definitiv", "immer", "nie=nie|niemals", "muss=muss|müssen",
               "wird=wird|werden", "alle=(?<!vor )alle[nrms]?", "jede=jede[nrms]?", "nur",
               "signifikant=signifikant\\w*", "klar"]),
}
NEGATION = {
    "en": _wl(["not", "n't=\\w+n['’]t", "no", "never", "none", "neither", "nor", "without",
               "cannot", "nobody", "nothing"]),
    "de": _wl(["nicht", "kein=kein(?:e|en|em|er|es)?", "nie=nie|niemals", "nichts", "weder",
               "ohne", "niemand=niemand(?:en|em)?", "keinesfalls=keinesfalls|keineswegs"]),
}
_BR_STEMS = (r"organi|recogni|reali|optimi|prioriti|summari|emphasi|utili|minimi|maximi|"
             r"standardi|speciali|customi|characteri|generali|categori|apologi|critici|finali|"
             r"moderni|visuali|centrali|normali|authori|capitali|digitali|personali|analy")
_OUR = r"col|fav|behavi|lab|neighb|hon|hum|flav|harb|rum|vig"
BRITISH_RE = re.compile(
    r"\b(?:(?:" + _BR_STEMS + r")s(?:e|ed|es|ing|ation|ations)|(?:" + _OUR + r")our\w*|"
    r"centre\w*|theatre\w*|programmes?|catalogue\w*|defence|licence|"
    r"travell(?:ed|ing|ers?)|modell(?:ed|ing)|grey|whilst)\b", I)
AMERICAN_RE = re.compile(
    r"\b(?:(?:" + _BR_STEMS + r")z(?:e|ed|es|ing|ation|ations)|(?:" + _OUR + r")or(?:s|ed|ing|ful|able|ite|ites)?|"
    r"center\w*|theater\w*|catalog(?:s|ed)?|defense|"
    r"travel(?:ed|ing|ers?)|model(?:ed|ing)|gray)\b", I)

_EN_NOT_NAMES = frozenset("""I A An The This That These Those It He She We They You My Our Your
His Her Their Its I'd I'll I'm I've It's That's There's He's She's We're We've We'll We'd
They're They've They'll You're You've You'll Let's""".split())


def _en_not_name(w):
    return w.replace("\u2019", "'") in _EN_NOT_NAMES


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------

class Items(object):
    """category -> canonical key -> list of {'surface', 'line'}"""

    def __init__(self):
        self.cats = OrderedDict()

    def add(self, cat, key, surface, line):
        self.cats.setdefault(cat, OrderedDict()).setdefault(key, []).append(
            {"surface": re.sub(r"\s+", " ", surface).strip(), "line": line})

    def get(self, cat):
        return self.cats.get(cat, OrderedDict())


class _Work(object):
    """A mutable copy of the text in which matched spans are blanked, so that
    later extractors do not see them again.  Length never changes."""

    def __init__(self, text):
        self.chars = list(text)
        self.text = text
        self.starts = [0]
        for m in re.finditer("\n", text):
            self.starts.append(m.end())

    def line(self, pos):
        return bisect.bisect_right(self.starts, pos)

    def current(self):
        return "".join(self.chars)

    def blank(self, a, b):
        for i in range(a, b):
            if self.chars[i] != "\n":
                self.chars[i] = " "


_LIST_MARKER_RE = re.compile(r"^(\s*)(\d{1,3}[.)])(?=\s)")
# a numbered heading or a bold numbered finding: "## 2. Returns", "**3. Returns rose.**"
_HEAD_NUMBER_RE = re.compile(r"^(\s*(?:#{1,6}\s+)?(?:\*\*|__))(\d{1,3}[.)])(?=\s)|^(\s*#{1,6}\s+)(\d{1,3}[.)])(?=\s)")


def _strip_blocks(text, doc):
    """Blank fenced code and tables (compared separately) and the numbers of
    ordered list items ("1." is structure, not a figure: a list rewritten
    as prose loses it legitimately); keep line numbers."""
    lines = text.split("\n")
    for b in doc.blocks:
        n = b.raw.count("\n") + 1
        if b.kind in ("code", "table"):
            for i in range(b.line - 1, min(len(lines), b.line - 1 + n)):
                lines[i] = ""
        elif b.kind == "list" and getattr(b, "ordered", False):
            for i in range(b.line - 1, min(len(lines), b.line - 1 + n)):
                lines[i] = _LIST_MARKER_RE.sub(lambda m: m.group(1) + " " * len(m.group(2)), lines[i])
        else:
            for i in range(b.line - 1, min(len(lines), b.line - 1 + n)):
                lines[i] = _HEAD_NUMBER_RE.sub(
                    lambda m: (m.group(1) or m.group(3)) + " " * len(m.group(2) or m.group(4)), lines[i])
    return "\n".join(lines)


def extract(text, lang, variety):
    """Return (Items, stats, doc) for one text."""
    doc = tc.parse(text)
    items = Items()
    locale = number_locale(lang, variety)
    w = _Work(_strip_blocks(text, doc))

    def take(regex, fn, blank=True):
        cur = w.current()
        for m in regex.finditer(cur):
            if fn(m) is not False and blank:
                w.blank(m.start(), m.end())

    # --- citations in markup form
    def latex(m):
        for key in m.group(1).split(","):
            if key.strip():
                items.add("citations", "cite:" + key.strip(), m.group(0), w.line(m.start()))
    take(LATEX_CITE_RE, latex)
    take(LATEX_FOOTNOTE_RE, lambda m: items.add("footnotes", "latex-footnote", m.group(0),
                                                w.line(m.start())), blank=False)
    take(FOOTNOTE_REF_RE, lambda m: items.add("footnotes", "fn:" + m.group(1), m.group(0),
                                              w.line(m.start())))
    take(SUPERSCRIPT_RE, lambda m: items.add("footnotes", "sup:" + m.group(0), m.group(0),
                                             w.line(m.start())))

    def pandoc(m):
        for k in PANDOC_KEY_RE.finditer(m.group(0)):
            items.add("citations", "cite:" + k.group(1), m.group(0), w.line(m.start()))
    take(PANDOC_GROUP_RE, pandoc)

    # --- links
    def url(m):
        u = m.group(0).rstrip(".,;:!?")
        while u.endswith(")") and u.count("(") < u.count(")"):
            u = u[:-1]
        items.add("urls", u, u, w.line(m.start()))
    take(tc.URL_RE, url)
    take(DOI_RE, lambda m: items.add("dois", m.group(0).rstrip(".,;:").lower(),
                                     m.group(0).rstrip(".,;:"), w.line(m.start())))
    take(tc.EMAIL_RE, lambda m: items.add("emails", m.group(0).lower(), m.group(0),
                                          w.line(m.start())))

    # --- inline code (compared as a set; not blanked further than its span)
    take(INLINE_CODE_RE, lambda m: items.add("inline_code", m.group(2), m.group(0),
                                             w.line(m.start())))

    # --- placeholders and numeric citations
    take(tc.PLACEHOLDER_RE, lambda m: items.add("placeholders", m.group(0), m.group(0),
                                                w.line(m.start())))
    take(NUMERIC_CITE_RE, lambda m: items.add(
        "citations", "num:[" + re.sub(r"\s+", "", m.group(1)).replace("-", "\u2013") + "]",
        m.group(0), w.line(m.start())))

    # --- quoted strings (not blanked: their numbers and names still count)
    gstyle = _guillemet_style(text)
    for qre in QUOTE_RES:
        if (gstyle == "normal" and qre is QUOTE_RES[4]) or \
                (gstyle == "reversed" and qre is QUOTE_RES[3]):
            continue
        take(qre, lambda m: items.add("quotes", re.sub(r"\s+", " ", m.group(1)).strip(),
                                      m.group(0), w.line(m.start())), blank=False)

    # --- author-year citations
    def narrative(m):
        if _month_num(m.group(1).split()[0]):
            return False
        if m.group(1).split()[0] in _EN_NOT_NAMES or \
                m.group(1).split()[0].lower() in ("in", "since", "by", "from", "until", "im", "seit"):
            return False
        items.add("citations", _cite_key(m.group(1), m.group(2)), m.group(0), w.line(m.start()))
        return True
    take(NARRATIVE_CITE_RE, narrative)

    def paren(m):
        found = False
        for part in m.group(1).split(";"):
            pm = PAREN_PART_RE.match(part)
            if pm and not _month_num(pm.group(1).split()[0].rstrip(",")):
                items.add("citations", _cite_key(pm.group(1), pm.group(2)),
                          "(" + part.strip() + ")", w.line(m.start()))
                found = True
        return found
    take(PAREN_RE, paren)

    # --- dates
    def date(kind):
        def fn(m):
            g = m.groups()
            try:
                if kind == "iso":
                    key = (int(g[0]), int(g[1]), int(g[2]))
                elif kind == "dmy_dots":
                    d, mo, y = int(g[0]), int(g[1]), int(g[2])
                    if not (1 <= d <= 31 and 1 <= mo <= 12):
                        return False
                    key = (y + 2000 if y < 100 else y, mo, d)
                elif kind == "dm_dots":
                    d, mo = int(g[0]), int(g[1])
                    if not (1 <= d <= 31 and 1 <= mo <= 12):
                        return False
                    key = (None, mo, d)
                elif kind == "slash":
                    key = ("slash", g[0].lstrip("0"), g[1].lstrip("0"), g[2])
                elif kind == "d_month_y":
                    d = int(g[0])
                    mo = _month_num(g[1])
                    if not mo or not (1 <= d <= 31):
                        return False
                    key = (int(g[2]) if g[2] else None, mo, d)
                elif kind == "month_d_y":
                    mo = _month_num(g[0])
                    d = int(g[1])
                    if not mo or not (1 <= d <= 31):
                        return False
                    key = (int(g[2]) if g[2] else None, mo, d)
                else:
                    mo = _month_num(g[0])
                    if not mo:
                        return False
                    key = (int(g[1]), mo, None)
            except (TypeError, ValueError):
                return False
            items.add("dates", "date:" + "-".join("?" if k is None else str(k) for k in key),
                      m.group(0), w.line(m.start()))
            return True
        return fn
    for kind, dre in DATE_RES:
        take(dre, date(kind))

    def time_(m):
        h = int(m.group(1))
        mi = int(m.group(2)) if m.group(2) else 0
        suf = (m.group(3) or "").lower().replace(".", "")
        if h > 24 or mi > 59:
            return False
        if suf in ("pm",) and h < 12:
            h += 12
        if not m.group(3) and not m.group(2):
            return False
        items.add("times", "time:%02d:%02d" % (h, mi), m.group(0), w.line(m.start()))
        return True
    for tre in TIME_RES[lang]:
        take(tre, time_)

    # --- numbers
    body = _NUM_BODY_DE if locale in ("de", "ch") else _NUM_BODY
    num_re = re.compile(
        r"(?<![\w.,'\u2019])(?P<sign>(?:(?<![\w\d)])[-\u2212+]|(?<=\s)\u2013(?=\d))?)"
        r"(?P<pre>" + _CUR_PRE + r"\s?)?"
        r"(?P<sign2>[-\u2212+]?)"
        r"(?P<num>" + body + r")(?P<dash>\.(?:\u2013|\u2014|-{1,2}))?"
        r"(?:(?:\s|-)?(?P<mag>" + _MAG + r")(?![\w]))?"
        r"(?:\s?(?P<unit>" + _UNIT + r")(?![\w]))?")

    def number(m):
        val = parse_number(m.group("num"), locale)
        raw = m.group(0)
        if val is None:
            items.add("numbers", "id:" + m.group("num"), raw, w.line(m.start()))
            return True
        mag = m.group("mag")
        if mag:
            for pat, exp in _MAG_VALUE[lang]:
                if re.fullmatch(pat, mag.lower()):
                    val = val * (Decimal(10) ** exp)
                    break
        sign = m.group("sign") or m.group("sign2") or ""
        neg = sign in ("-", "\u2212", "\u2013")
        unit = _norm_unit(m.group("unit")) or _norm_unit((m.group("pre") or "").strip())
        if m.group("pre") and m.group("unit"):
            unit = _norm_unit(m.group("pre").strip())
        key = ("-" if neg else "") + _canon_decimal(val) + ("|" + unit if unit else "")
        items.add("numbers", key, raw, w.line(m.start()))
        return True
    take(num_re, number)

    # --- number words
    nw = NUMBER_WORDS[lang]
    nw_re = re.compile(r"(?<![\w-])(" + "|".join(sorted(nw, key=len, reverse=True)) +
                       r")(?![\w-])(?:\s(?P<unit>" + _UNIT + r")(?![\w]))?", I)

    def numword(m):
        unit = _norm_unit(m.group("unit")) if m.group("unit") and len(m.group("unit")) > 1 else ""
        key = str(nw[m.group(1).lower()]) + ("|" + unit if unit else "")
        items.add("numbers", key, m.group(0) + " (number word)", w.line(m.start()))
        return True
    take(nw_re, numword, blank=False)

    # --- acronyms (from the text with links, numbers and citations blanked)
    take(ACRONYM_RE, lambda m: items.add("acronyms", m.group(0), m.group(0), w.line(m.start())),
         blank=False)

    stats = OrderedDict()
    stats["code_blocks"] = [b.raw for b in doc.by_kind("code")]
    stats["tables"] = [b.raw for b in doc.by_kind("table")]
    stats["headings"] = [b.text for b in doc.by_kind("heading")]
    return items, stats, doc


def _cite_key(authors, year):
    a = re.sub(r"[,.]", " ", authors.lower())
    a = re.sub(r"\s+(?:and|&|und)\s+", " ", a)
    a = re.sub(r"\s+", " ", a).strip()
    return "cite:%s %s" % (a, year)


def _stem_de(w):
    w = w.lower().replace("ß", "ss")
    for suf in ("innen", "ern", "en", "es", "er", "e", "n", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:-len(suf)]
    return w


_TOKEN_NAME_RE = re.compile(r"[^\W\d_][^\W_]*(?:['\u2019-][^\W_]+)*")
_STRIP_CITES = re.compile(r"\([^()\n]*\b(?:19|20)\d{2}[a-z]?\b[^()\n]*\)")


def names(doc, lang):
    """Capitalised words in running text.  Returns (mid, initial): two dicts
    key -> list of {'surface','line'}; 'mid' are words that do not start a
    sentence, 'initial' are sentence-initial or heading words."""
    mid, initial = OrderedDict(), OrderedDict()

    def key_of(wd):
        if lang == "de":
            return _stem_de(wd)
        k = wd
        if k.endswith(("'s", "\u2019s")):
            k = k[:-2]
        return k

    for b in doc.blocks:
        if b.kind not in ("para", "list", "heading", "quote", "meta", "footnote") or not b.text:
            continue
        text = _STRIP_CITES.sub(lambda m: " " * len(m.group(0)), b.text)
        text = tc.PLACEHOLDER_RE.sub(lambda m: " " * len(m.group(0)), text)
        if b.kind in ("heading", "meta"):
            for m in _TOKEN_NAME_RE.finditer(text):
                wd = m.group(0)
                if wd[0].isupper() and len(wd) > 1:
                    initial.setdefault(key_of(wd), []).append(
                        {"surface": wd, "line": b.line_at(m.start())})
            continue
        for s in tc.split_sentences(text, lang):
            first = True
            for m in _TOKEN_NAME_RE.finditer(s.text):
                wd = m.group(0)
                is_first = first
                first = False
                if not wd[0].isupper() or len(wd) < 2:
                    continue
                if lang == "en" and _en_not_name(wd):
                    continue
                prev = s.text[max(0, m.start() - 2):m.start()]
                after_colon = prev.rstrip().endswith((":", "\u201E", "\u201C", "\u00AB", "\""))
                target = initial if (is_first or after_colon) else mid
                target.setdefault(key_of(wd), []).append(
                    {"surface": wd, "line": b.line_at(s.start + m.start())})
    return mid, initial


def _count_list(text, table):
    out = OrderedDict()
    for label, p in table:
        n = len(re.findall(r"(?<![\w-])(?:" + p + r")(?![\w-])", text, I))
        if n:
            out[label] = out.get(label, 0) + n
    return out


def modality(doc, lang):
    text = "\n".join(b.text for b in doc.blocks
                     if b.kind in ("para", "list", "heading", "quote", "footnote") and b.text)
    # words inside quotation marks are someone's wording, locked by the
    # quotation check: "as soon as possible" holds no hedge of the writer's
    for qre in QUOTE_RES:
        text = qre.sub(lambda m: " " * len(m.group(0)), text)
    res = OrderedDict()
    for name, table in (("hedges", HEDGES), ("certainty", CERTAINTY), ("negation", NEGATION)):
        res[name] = _count_list(text, table[lang])
    return res, text


def address_form(text, lang, doc):
    out = OrderedDict()
    if lang == "de":
        du = len(re.findall(r"\b(?:du|dich|dir|dein\w*|euch|euer|eure\w*)\b", text, I))
        sie = len(re.findall(r"\b(?:Ihnen|Ihre[nrms]?|Ihr)\b", text))
        for b in doc.blocks:
            if b.kind in ("para", "list", "quote") and b.text:
                for st in tc.split_sentences(b.text, "de"):
                    toks = tc.alpha_words(st.text)
                    sie += sum(1 for t in toks[1:] if t == "Sie")
        out["du"] = du
        out["Sie"] = sie
        out["form"] = ("mixed" if du and sie and min(du, sie) * 3 >= max(du, sie)
                       else "du" if du > sie else "Sie" if sie > du else "none")
    else:
        toks = [re.split(r"['\u2019]", t)[0].lower() for t in tc.word_tokens(text)]
        out["you"] = sum(1 for t in toks if t in ("you", "your", "yours", "yourself"))
        out["we"] = sum(1 for t in toks if t in ("we", "us", "our", "ours", "ourselves"))
        out["I"] = sum(1 for t in toks if t in ("i", "me", "my", "mine", "myself"))
        out["form"] = "+".join(k for k in ("you", "we", "I") if out[k]) or "none"
    return out


def quote_style(text):
    q = OrderedDict()
    q["straight"] = text.count('"') // 2
    q["english_curly"] = len(re.findall(r"(?:^|[\s(\[])\u201C", text, re.M))
    q["german_low_high"] = text.count("\u201E")
    gstyle = _guillemet_style(text)
    q["guillemets"] = 0 if gstyle == "reversed" else \
        len(re.findall(r"\u00AB[^\u00AB\u00BB\n]{1,400}\u00BB", text))
    q["guillemets_reversed"] = 0 if gstyle == "normal" else \
        len(re.findall(r"\u00BB[^\u00AB\u00BB\n]{1,400}\u00AB", text))
    dom = max(q, key=lambda k: q[k]) if any(q.values()) else "none"
    return dom, q


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

HARD = ("numbers", "dates", "times", "citations", "footnotes", "urls", "dois", "emails",
        "quotes", "inline_code")
SOFT = ("acronyms", "placeholders")
LABELS = OrderedDict([
    ("numbers", "numbers (value | unit)"), ("dates", "dates"), ("times", "times"),
    ("citations", "citation keys"), ("footnotes", "footnote markers"), ("urls", "URLs"),
    ("dois", "DOIs"), ("emails", "e-mail addresses"), ("quotes", "quoted strings"),
    ("inline_code", "inline code"), ("acronyms", "acronyms"), ("placeholders", "placeholders"),
    ("names", "names and terms"), ("nouns", "nouns and names (German: check these)"),
])


def _diff_cat(before, after):
    """Multiset difference on canonical keys.  Returns lost, added, reformatted."""
    lost, added, changed = [], [], []
    for key, occ in before.items():
        nb, na = len(occ), len(after.get(key, ()))
        if na < nb:
            lost.append(OrderedDict([("key", key), ("surface", occ[0]["surface"]),
                                     ("lines", sorted(o["line"] for o in occ)),
                                     ("count_before", nb), ("count_after", na)]))
        elif na >= nb:
            sb = sorted(set(o["surface"] for o in occ))
            sa = sorted(set(o["surface"] for o in after[key]))
            if set(x.lower() for x in sb) != set(x.lower() for x in sa):
                changed.append(OrderedDict([("key", key), ("before", sb), ("after", sa),
                                            ("lines_after", sorted(o["line"] for o in after[key]))]))
    for key, occ in after.items():
        nb, na = len(before.get(key, ())), len(occ)
        if na > nb:
            added.append(OrderedDict([("key", key), ("surface", occ[0]["surface"]),
                                      ("lines", sorted(o["line"] for o in occ)),
                                      ("count_before", nb), ("count_after", na)]))
    return lost, added, changed


def _first_diff(a, b):
    la, lb = a.split("\n"), b.split("\n")
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else "<missing>"
        y = lb[i] if i < len(lb) else "<missing>"
        if x != y:
            return i + 1, x[:120], y[:120]
    return None


def _blocks_identical(before, after, what):
    res = OrderedDict([("kind", what), ("count_before", len(before)), ("count_after", len(after)),
                       ("identical", before == after), ("differences", [])])
    if before != after:
        for i in range(max(len(before), len(after))):
            a = before[i] if i < len(before) else None
            b = after[i] if i < len(after) else None
            if a == b:
                continue
            if a is None:
                res["differences"].append({"index": i + 1, "problem": "added in the rewrite"})
            elif b is None:
                res["differences"].append({"index": i + 1, "problem": "missing from the rewrite"})
            else:
                d = _first_diff(a, b)
                res["differences"].append({"index": i + 1, "problem": "changed",
                                           "line_in_block": d[0], "before": d[1], "after": d[2]})
    return res


def _norm_sentence(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201C", '"').replace("\u201D", '"')
    return re.sub(r"\s+", " ", s).strip()


def _sentences(doc, lang, min_words=4):
    out = []
    for b in doc.blocks:
        if b.kind in ("para", "list", "quote") and b.text:
            for st in tc.split_sentences(b.text, lang):
                if st.n_words >= min_words:
                    out.append(_norm_sentence(st.text))
    return out


def unchanged_sentences(bdoc, adoc, lang):
    """How many sentences of the rewrite (four words or more) are word for
    word sentences of the original."""
    before = set(_sentences(bdoc, lang))
    after = _sentences(adoc, lang)
    kept = sum(1 for s_ in after if s_ in before)
    return OrderedDict([("kept", kept), ("sentences_after", len(after)),
                        ("sentences_before", len(before)),
                        ("share", round(kept / len(after), 2) if after else None)])


def check(before_text, after_text, lang="auto"):
    """Compare two texts.  Returns an OrderedDict with everything."""
    markers = OrderedDict([("before", tc.count_markers(before_text)),
                           ("after", tc.count_markers(after_text))])
    before_text = tc.strip_markers(before_text)
    after_text = tc.strip_markers(after_text)
    forced = None if lang in (None, "auto") else lang.lower()
    bdoc0 = tc.parse(before_text)
    li = tc.detect_language(bdoc0.prose_text() or before_text, forced=forced)
    lang, variety = li["lang"], li["variety"]
    bi, bs, bdoc = extract(before_text, lang, variety)
    ai, as_, adoc = extract(after_text, lang, variety)

    res = OrderedDict()
    res["lang"] = lang
    res["variety"] = variety
    res["lang_evidence"] = li.get("evidence", [])
    res["number_locale"] = number_locale(lang, variety)
    lost, added, changed = OrderedDict(), OrderedDict(), OrderedDict()
    for cat in HARD + SOFT:
        l, a, c = _diff_cat(bi.get(cat), ai.get(cat))
        if l:
            lost[cat] = l
        if a:
            added[cat] = a
        if c and cat in ("numbers", "dates", "times"):
            changed[cat] = c

    # names / nouns
    bmid, binit = names(bdoc, lang)
    amid, ainit = names(adoc, lang)
    known = set(bmid) | set(amid)
    bset, aset = OrderedDict(bmid), OrderedDict(amid)
    for k, v in binit.items():
        if k in known:
            bset.setdefault(k, []).extend(v)
    for k, v in ainit.items():
        if k in known:
            aset.setdefault(k, []).extend(v)
    ncat = "nouns" if lang == "de" else "names"
    nl, na = [], []
    for k, occ in bset.items():
        if k not in aset:
            nl.append(OrderedDict([("key", k), ("surface", occ[0]["surface"]),
                                   ("lines", sorted(set(o["line"] for o in occ)))]))
    for k, occ in aset.items():
        if k not in bset:
            na.append(OrderedDict([("key", k), ("surface", occ[0]["surface"]),
                                   ("lines", sorted(set(o["line"] for o in occ)))]))
    if nl:
        lost[ncat] = nl
    if na:
        added[ncat] = na

    res["lost"] = lost
    res["added"] = added
    res["format_changed"] = changed

    # modality and negation
    bm, btext = modality(bdoc, lang)
    am, atext = modality(adoc, lang)
    mod = OrderedDict()
    for name in ("hedges", "certainty", "negation"):
        tb, ta = sum(bm[name].values()), sum(am[name].values())
        per = OrderedDict()
        for p in list(bm[name]) + [p for p in am[name] if p not in bm[name]]:
            x, y = bm[name].get(p, 0), am[name].get(p, 0)
            if x != y:
                per[p] = [x, y]
        direction = "unchanged" if tb == ta and not per else (
            "fewer" if ta < tb else "more" if ta > tb else "same total, different words")
        mod[name] = OrderedDict([("before", tb), ("after", ta), ("direction", direction),
                                 ("changed_words", per)])
    res["modality"] = mod

    wb, wa = tc.count_words(bdoc.prose_text()), tc.count_words(adoc.prose_text())
    res["words"] = OrderedDict([("before", wb), ("after", wa),
                                ("ratio", round(wa / wb, 3) if wb else None)])

    ab, aa = address_form(btext, lang, bdoc), address_form(atext, lang, adoc)
    res["address_form"] = OrderedDict([("before", ab), ("after", aa),
                                       ("changed", _address_changed(ab, aa, lang))])

    var = OrderedDict()
    qb, qbc = quote_style(before_text)
    qa, qac = quote_style(after_text)
    var["quote_style_before"] = qb
    var["quote_style_after"] = qa
    var["quote_style_changed"] = qb != qa and qb != "none" and qa != "none"
    var["quote_counts_before"] = qbc
    var["quote_counts_after"] = qac
    issues = []
    if lang == "de":
        ez_b = before_text.count("ß")
        ez_a = after_text.count("ß")
        var["eszett_before"] = ez_b
        var["eszett_after"] = ez_a
        if variety == "de-CH" and ez_a > ez_b:
            ws = sorted(set(re.findall(r"\w*ß\w*", after_text)))
            issues.append("ß appears in a Swiss text: " + ", ".join(ws[:8]))
        if variety == "de-CH" and after_text.count("\u201E") > before_text.count("\u201E"):
            issues.append("German \u201E\u2026\u201C quotation marks appear in a Swiss text")
        if variety == "de" and ez_b > 0 and ez_a == 0 and \
                tc.detect_swiss(after_text)["swiss_ss_forms"] > 0:
            issues.append("ß was replaced by ss (text was not Swiss)")
        em_b, em_a = before_text.count("\u2014"), after_text.count("\u2014")
        if em_a > em_b:
            issues.append("em dash glyph added (German uses a spaced en dash)")
    else:
        br_b, am_b = len(BRITISH_RE.findall(btext)), len(AMERICAN_RE.findall(btext))
        br_a, am_a = len(BRITISH_RE.findall(atext)), len(AMERICAN_RE.findall(atext))
        var["spelling_before"] = {"british": br_b, "american": am_b}
        var["spelling_after"] = {"british": br_a, "american": am_a}
        if br_b > am_b and am_a > am_b:
            issues.append("American spellings added to a British text")
        if am_b > br_b and br_a > br_b:
            issues.append("British spellings added to an American text")
    if var["quote_style_changed"]:
        issues.append("quotation-mark style changed: %s -> %s" % (qb, qa))
    var["issues"] = issues
    res["variety_check"] = var

    res["code_blocks"] = _blocks_identical(bs["code_blocks"], as_["code_blocks"], "code blocks")
    res["tables"] = _blocks_identical(bs["tables"], as_["tables"], "tables")
    res["headings"] = OrderedDict([("before", len(bs["headings"])), ("after", len(as_["headings"])),
                                   ("identical", bs["headings"] == as_["headings"])])
    res["unchanged_sentences"] = unchanged_sentences(bdoc, adoc, lang)
    res["markers"] = markers

    # verdict
    n_hard = sum(len(v) for k, v in lost.items() if k in HARD) + \
        sum(len(v) for k, v in added.items() if k in HARD)
    n_hard += (0 if res["code_blocks"]["identical"] else 1) + (0 if res["tables"]["identical"] else 1)
    n_soft = sum(len(v) for k, v in lost.items() if k not in HARD) + \
        sum(len(v) for k, v in added.items() if k not in HARD)
    n_notes = sum(1 for m_ in mod.values() if m_["direction"] != "unchanged") + \
        (1 if res["address_form"]["changed"] else 0) + len(issues)
    res["summary"] = OrderedDict([
        ("result", "PASS" if (n_hard + n_soft + n_notes) == 0 else "REVIEW"),
        ("hard_differences", n_hard), ("to_check", n_soft), ("notes", n_notes),
        ("format_changes", sum(len(v) for v in changed.values())),
    ])
    return res


# ---------------------------------------------------------------------------
# Inventory: what one text asserts
# ---------------------------------------------------------------------------

INVENTORY_KINDS = OrderedDict([
    ("money", "AMOUNTS OF MONEY"),
    ("percentages", "PERCENTAGES"),
    ("figures", "FIGURES WITH UNITS"),
    ("numbers", "OTHER NUMBERS (no unit recognised)"),
    ("dates", "DATES, YEARS AND TIMES"),
    ("names", "NAMES (people, organisations, places; by capitalisation)"),
    ("quotes", "QUOTATIONS"),
    ("citations", "CITATIONS AND REFERENCES"),
    ("links", "URLS, DOIS AND E-MAIL ADDRESSES"),
    ("placeholders", "PLACEHOLDERS (open slots: nothing is asserted there yet)"),
])
_MONEY_UNITS = frozenset(("CHF", "EUR", "USD", "GBP", "Rp", "ct"))
_PERCENT_UNITS = frozenset(("%", "pp", "\u2030"))
_NAME_JOIN = frozenset(("of", "de", "du", "la", "le", "van", "von", "der", "den", "di", "da",
                        "for", "für", "&"))
_CALENDAR_WORDS = frozenset("""monday tuesday wednesday thursday friday saturday sunday january
february march april may june july august september october november december montag dienstag
mittwoch donnerstag freitag samstag sonntag januar februar märz mai juni juli oktober
dezember""".split())
_DE_TITLES = ("Herr", "Herrn", "Frau", "Dr", "Prof")
# German genitive articles join two nouns, not the parts of a name
# ("Verringerung der Bilanzsummen"); "von" and "of" still join ("Bank of Japan")
_DE_GENITIVE_JOIN = frozenset(("der", "den", "des", "dem", "die", "das"))
_DE_NAME_SIGNALS = frozenset("""AG GmbH SA Ltd Inc Corp Co KG Holding Group Bank Brothers
Partners Capital Credit Suisse Swiss Re Life Insurance International Consulting Media Labs
Systems Technologies Pharma Airlines Airways Bulletin Times Post Journal Review""".split())
_DE_QUANTITY = frozenset("""Milliarde Milliarden Million Millionen Mio Mrd Tausend Hundert Prozent
Franken Euro Rappen Dollar Stunden Minuten Sekunden Tage Wochen Monate Jahre Kilometer Meter
Liter Tonnen Punkte Prozentpunkte""".split())
_PERIOD_RE = re.compile(r"^(?:Q[1-4]|H[12]|FY\d{2,4})$")      # reporting periods: listed as dates
_DE_NAME_ADJ = re.compile(r"^[A-ZÄÖÜ][a-zäöüß]+(?:ische[nrs]?|er)$|^Deutsche[nrs]?$|"
                          r"^Neue[nrs]?$|^Freie[nrs]?$")
_ORG_HEADS = frozenset("""University Bank Department Ministry Institute Office Board Bureau College
School Committee Court Republic Kingdom State City Federation Association Society Council House
Church Museum Chamber Journal Academy Agency Commission Faculty Union Center Centre Library
Secretary Director Minister Head""".split())
_NOT_NAME_ACRONYMS = frozenset(("CHF", "EUR", "USD", "GBP", "SFR", "AM", "PM", "OK", "PS", "NB"))
_DE_DETERMINERS = frozenset("""der die das den dem des ein eine einen einem einer eines kein keine
keinen keinem keiner mein meine meinen meinem unser unsere unseren unserem ihr ihre ihren ihrem
sein seine seinen seinem dein deine euer eure diese dieser dieses diesen diesem jede jeder jedes
jeden jedem alle allen viele vielen einige mehrere beide beiden im am zum zur vom beim ins ans
aufs""".split())
INVENTORY_LIMITS = ("Limits: the inventory lists what can be found by form (numbers, dates, "
                    "capitalised names, quotation marks, citations, links). It does not find "
                    "commitments, anecdotes or claims without a number or a name; read the text "
                    "for those.")


def _prose_only(text, doc):
    """The text with everything but paragraphs, list items, block quotes and
    footnotes blanked (headings, tables, code and header lines go), line
    numbers kept."""
    lines = text.split("\n")
    keep = [""] * len(lines)
    for b in doc.blocks:
        if b.kind in ("para", "list", "quote", "footnote"):
            for i in range(b.line - 1, min(len(lines), b.line + b.raw.count("\n"))):
                keep[i] = lines[i]
            if b.kind == "list" and b.ordered:
                # "3. Months four and five": the 3 is a list marker, not a figure
                keep[b.line - 1] = re.sub(r"^(\s*)(\d{1,3}[.)])",
                                          lambda m: m.group(1) + " " * len(m.group(2)),
                                          keep[b.line - 1])
    return "\n".join(keep)


def name_phrases(doc, lang):
    """Names in running text as (phrase, line) pairs, in order.  English:
    runs of capitalised words; German: a proxy (see KNOWN LIMITATIONS)."""
    mid, _initial = names(doc, lang)
    known = set(mid)
    starters = tc._STARTERS.get(lang, frozenset())
    out = []
    for b in doc.blocks:
        if b.kind not in ("para", "list", "quote", "footnote") or not b.text:
            continue
        text = _STRIP_CITES.sub(lambda m: " " * len(m.group(0)), b.text)
        text = tc.PLACEHOLDER_RE.sub(lambda m: " " * len(m.group(0)), text)
        for st in tc.split_sentences(text, lang):
            toks = list(_TOKEN_NAME_RE.finditer(st.text))
            i = 0
            while i < len(toks):
                w = toks[i].group(0)
                cap = w[0].isupper() and len(w) > 1
                if not cap or w.lower() in _CALENDAR_WORDS or w in _NOT_NAME_ACRONYMS or \
                        (lang == "en" and _en_not_name(w)) or \
                        (lang == "de" and w.lower() in _DE_DETERMINERS) or \
                        (i == 0 and w in starters) or _PERIOD_RE.match(w):
                    i += 1                         # "If Q4 brings ...": "If" opens the sentence
                    continue
                # extend the run over capitalised words (and "of", "von", "&" between them)
                j = i
                joins = []
                while j + 1 < len(toks):
                    gap = st.text[toks[j].end():toks[j + 1].start()]
                    nxt = toks[j + 1].group(0)
                    if gap in (" ", " & ") and nxt[0].isupper() and len(nxt) > 1 \
                            and nxt.lower() not in _CALENDAR_WORDS and not _PERIOD_RE.match(nxt):
                        j += 1
                    elif gap == " " and nxt.lower() in _NAME_JOIN \
                            and not (lang == "de" and nxt.lower() in _DE_GENITIVE_JOIN) \
                            and (nxt.lower() not in ("of", "for", "für")
                                 or (lang == "en" and toks[j].group(0) in _ORG_HEADS)
                                 or (lang == "de" and nxt.lower() == "of")) \
                            and j + 2 < len(toks) \
                            and st.text[toks[j + 1].end():toks[j + 2].start()] == " " \
                            and toks[j + 2].group(0)[0].isupper():
                        joins.append(j + 1)
                        j += 2
                    else:
                        break
                run = toks[i:j + 1]
                phrase = st.text[run[0].start():run[-1].end()]
                # a word right after a colon opens a sentence ("Titel: Globale ...")
                first = i == 0 or ":" in st.text[toks[i - 1].end():toks[i].start()]
                if lang == "en":
                    key = w[:-2] if w.endswith(("'s", "\u2019s")) else w
                    ok = (not first) or len(run) >= 2 or key in known
                    if first and len(run) >= 2 and run[0].group(0) in _EN_NOT_NAMES:
                        ok = False
                else:
                    titled = i > 0 and toks[i - 1].group(0) in _DE_TITLES
                    acronym = len(run) == 1 and w.isupper() and len(w) >= 2
                    # two nouns side by side are common in a German clause ("ein
                    # klassischer Rahmen Charakter hat"); after an article or an
                    # inflected adjective the run is not taken as a name
                    prev = toks[i - 1].group(0) if i > 0 else ""
                    after_det = prev.lower() in _DE_DETERMINERS or (
                        prev[:1].islower() and prev.lower().endswith(("er", "en", "em", "es")))
                    # ... unless it opens with a capitalised adjective, which German
                    # writes only inside a name ("der Zürcher Kantonalbank")
                    if after_det and len(run) >= 2 and _DE_NAME_ADJ.match(w):
                        after_det = False
                    ok = titled or acronym or (len(run) >= 2 and not first and not after_det)
                    # foreign name parts and joins mark a name even after an article
                    # ("der Credit Suisse", "die Bank of Japan", "des Credit Suisse Bulletin")
                    words = [t.group(0) for t in run]
                    if joins and not titled and joins[0] - i == 1 and \
                            toks[joins[0]].group(0).lower() not in ("of", "&") and \
                            words[0] not in _DE_NAME_SIGNALS:
                        # one common noun before "von": "Kollaps von Lehman Brothers"
                        i = joins[0] + 1
                        continue
                    signal = any(x in _DE_NAME_SIGNALS or any(
                        len(part) > 2 and not part.isupper() and any(ch.isupper() for ch in part[1:])
                        for part in x.split("-")) for x in words) or \
                        any(toks[k].group(0).lower() in ("of", "&") for k in joins)
                    if not ok and len(run) >= 2 and signal:
                        ok = True
                    if ok and not titled and run[0].group(0) in _DE_QUANTITY:
                        ok = False                 # "40 Milliarden Franken"
                    if not ok and joins:
                        # "Kollaps von Lehman Brothers": try again after the join
                        i = joins[0] + 1
                        continue
                    if w in _DE_TITLES and len(run) >= 2:
                        ok = True                  # "Frau Meier" at the start of a sentence
                if ok:
                    out.append((phrase, b.line_at(st.start + run[0].start())))
                i = j + 1
    return out


def _context(lines, line, surface, width=38):
    """The words around the first occurrence of surface on its line."""
    if not (0 < line <= len(lines)):
        return ""
    src = lines[line - 1]
    probe = surface.replace(" (number word)", "")
    m = re.search(r"(?<![\w])" + re.escape(probe) + r"(?![\w])", src) or \
        re.search(r"(?<![\w])" + re.escape(probe) + r"(?![\w])", src, re.I)
    pos = m.start() if m else src.find(probe)
    if pos < 0:
        pos = src.lower().find(probe.lower())
    if pos < 0:
        return re.sub(r"\s+", " ", src.strip())[:2 * width + 20]
    a, b = max(0, pos - width), min(len(src), pos + len(probe) + width)
    while a > 0 and not src[a - 1].isspace():
        a -= 1
    while b < len(src) and not src[b].isspace():
        b += 1
    out = src[a:pos] + "{" + src[pos:pos + len(probe)] + "}" + src[pos + len(probe):b]
    out = re.sub(r"\s+", " ", out).strip()
    return ("\u2026" if a > 0 else "") + out + ("\u2026" if b < len(src) else "")


def inventory(text, lang="auto"):
    """What one text asserts, grouped by kind.  Returns an OrderedDict with
    lang, variety, number_locale, words and groups (kind -> label, n_items,
    n_repeated, items); each item has item, key, count, lines, context."""
    forced = None if lang in (None, "auto") else lang.lower()
    text = tc.strip_markers(text)
    doc0 = tc.parse(text)
    li = tc.detect_language(doc0.prose_text() or text, forced=forced)
    lang, variety = li["lang"], li["variety"]
    prose = _prose_only(text, doc0)
    items, _stats, doc = extract(prose, lang, variety)
    lines = text.split("\n")
    groups = OrderedDict((k, OrderedDict()) for k in INVENTORY_KINDS)

    def put(kind, key, surface, line):
        g = groups[kind].setdefault(key, {"surfaces": [], "lines": [], "occ": []})
        if surface not in g["surfaces"]:
            g["surfaces"].append(surface)
        g["lines"].append(line)
        g["occ"].append((line, surface))

    for key, occ in items.get("numbers").items():
        unit = key.split("|", 1)[1] if "|" in key else ""
        val = key.split("|", 1)[0]
        for o in occ:
            if unit in _MONEY_UNITS:
                kind = "money"
            elif unit in _PERCENT_UNITS:
                kind = "percentages"
            elif unit:
                kind = "figures"
            elif re.fullmatch(r"(?:1[5-9]|20)\d{2}|2100", val) and "number word" not in o["surface"]:
                kind, key2 = "dates", "year:" + val
                put(kind, key2, o["surface"], o["line"])
                continue
            else:
                kind = "numbers"
            put(kind, key, o["surface"], o["line"])
    for cat in ("dates", "times"):
        for key, occ in items.get(cat).items():
            for o in occ:
                put("dates", key, o["surface"], o["line"])
    for key, occ in items.get("quotes").items():
        for o in occ:
            put("quotes", key, o["surface"], o["line"])
    for cat in ("citations", "footnotes"):
        for key, occ in items.get(cat).items():
            for o in occ:
                put("citations", key, o["surface"], o["line"])
    for cat in ("urls", "dois", "emails"):
        for key, occ in items.get(cat).items():
            for o in occ:
                put("links", key, o["surface"], o["line"])
    for key, occ in items.get("placeholders").items():
        for o in occ:
            put("placeholders", key, o["surface"], o["line"])
    # a subject line or a heading holds slots too ("Subject: Order [PO Number]")
    for b in doc0.blocks:
        if b.kind in ("meta", "heading") and b.raw:
            for m in tc.PLACEHOLDER_RE.finditer(b.raw):
                put("placeholders", m.group(0), m.group(0), b.line + b.raw.count("\n", 0, m.start()))
    phrases = name_phrases(doc, lang)
    in_phrase = set()
    for phrase, line in phrases:
        key = phrase[:-2] if phrase.endswith(("'s", "\u2019s")) else phrase
        put("names", key, key, line)
        in_phrase.update(key.split())
    for key, occ in items.get("acronyms").items():
        if _PERIOD_RE.match(key):
            for o in occ:
                put("dates", "period:" + key, o["surface"], o["line"])
            continue
        if key in in_phrase or key in groups["names"] or key.upper() in _NOT_NAME_ACRONYMS:
            continue
        for o in occ:
            put("names", key, o["surface"], o["line"])

    res = OrderedDict()
    res["lang"] = lang
    res["variety"] = variety
    res["lang_evidence"] = li.get("evidence", [])
    res["number_locale"] = number_locale(lang, variety)
    res["words"] = tc.count_words(doc0.prose_text())
    out_groups = OrderedDict()
    for kind, label in INVENTORY_KINDS.items():
        rows = []
        for key, g in groups[kind].items():
            lines_ = sorted(g["lines"])
            first_line, first_surface = min(g["occ"], key=lambda o: o[0])
            surface = " / ".join(s_.replace(" (number word)", "") for s_ in g["surfaces"][:3])
            probe = first_surface.replace(" (number word)", "")
            src = lines[first_line - 1] if 0 < first_line <= len(lines) else ""
            row = OrderedDict([("item", surface), ("key", key), ("count", len(lines_)),
                               ("lines", lines_),
                               ("context", _context(lines, first_line, first_surface)),
                               ("_pos", max(0, src.find(probe)))])
            if kind in ("money", "percentages", "figures", "numbers") and "|" in key or \
                    kind == "numbers":
                row["value"] = key.replace("|", " ")
            rows.append(row)
        rows.sort(key=lambda r: (r["lines"][0], r.pop("_pos"), r["item"]))
        out_groups[kind] = OrderedDict([
            ("label", label), ("n_items", len(rows)),
            ("n_repeated", sum(1 for r in rows if r["count"] > 1)), ("items", rows)])
    res["groups"] = out_groups
    res["totals"] = OrderedDict([
        ("items", sum(g["n_items"] for k, g in out_groups.items() if k != "placeholders")),
        ("repeated", sum(g["n_repeated"] for k, g in out_groups.items() if k != "placeholders")),
        ("placeholders", out_groups["placeholders"]["n_items"])])
    if lang == "de":
        res["note"] = ("German names are a proxy (acronyms, runs of capitalised words, names "
                       "after Herr/Frau/Dr./Prof.): single-word names of people, firms and "
                       "places are not listed. Read the text for them.")
    res["limits"] = INVENTORY_LIMITS
    return res


def render_inventory(res, name, max_items=12):
    out = []
    out.append("fidelity --inventory: %s" % name)
    out.append("language %s, number format %s (%s); %d words of prose" % (
        res["variety"], {"en": "1,234.56", "de": "1.234,56", "ch": "1'234.56"}[res["number_locale"]],
        "; ".join(res["lang_evidence"][:3]), res["words"]))
    t = res["totals"]
    out.append("WHAT THE TEXT ASSERTS: %d item(s), %d stated more than once, %d open placeholder(s). "
               "For the fact audit: which of these did the writer supply, and which are true?"
               % (t["items"], t["repeated"], t["placeholders"]))
    if res.get("note"):
        out.append("NOTE: " + res["note"])
    for kind, g in res["groups"].items():
        if not g["n_items"]:
            continue
        out.append("")
        out.append("%s (%d%s)" % (g["label"], g["n_items"],
                                  ("; %d more than once" % g["n_repeated"]) if g["n_repeated"]
                                  else ""))
        rows = g["items"][:max_items] if max_items and max_items > 0 else g["items"]
        w = min(34, max(len(r["item"]) for r in rows))
        for r in rows:
            item = r["item"] if len(r["item"]) <= 60 else r["item"][:57] + "\u2026"
            rep_ = ("\u00D7%d" % r["count"]) if r["count"] > 1 else ""
            ln = "L" + ",".join(str(x) for x in r["lines"][:5]) + ("\u2026" if len(r["lines"]) > 5
                                                                   else "")
            ctx = r["context"]
            if kind in ("quotes", "links", "placeholders") and len(r["item"]) > 30:
                ctx = ""                           # the item is its own context
            out.append(("  %-*s  %-3s %-10s %s" % (w, item, rep_, ln, ctx)).rstrip())
        if len(g["items"]) > len(rows):
            out.append("  \u2026 %d more (use --max N or --json)" % (len(g["items"]) - len(rows)))
    empty = [g["label"].split(" (")[0].lower() for g in res["groups"].values() if not g["n_items"]]
    if empty:
        out.append("")
        out.append("None found: " + "; ".join(empty) + ".")
    out.append("")
    out.append(res["limits"])
    return "\n".join(out)


def _address_changed(b, a, lang):
    if lang == "de":
        return b["form"] != a["form"] and "none" not in (b["form"], a["form"])
    out = []
    for k in ("you", "we", "I"):
        if (b[k] == 0) != (a[k] == 0):
            out.append(k)
    return bool(out)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def _fmt_item(cat, it):
    lines = ",".join(str(x) for x in it["lines"][:4])
    extra = ""
    if it.get("count_before") is not None and (it["count_before"] or it["count_after"]) and \
            max(it["count_before"], it["count_after"]) > 1:
        extra = " (%d\u2192%d\u00D7)" % (it["count_before"], it["count_after"])
    show = it["surface"]
    if cat == "numbers" and it["key"].split("|")[0].lstrip("-") != re.sub(r"[^\d]", "", show):
        show = "%s [= %s]" % (show, it["key"].replace("|", " "))
    return "%s%s  L%s" % (show if len(show) <= 90 else show[:87] + "\u2026", extra, lines)


def render(res, before_name, after_name):
    out = []
    s = res["summary"]
    out.append("fidelity: %s -> %s" % (before_name, after_name))
    out.append("language %s, number format %s (%s)" % (
        res["variety"], {"en": "1,234.56", "de": "1.234,56", "ch": "1'234.56"}[res["number_locale"]],
        "; ".join(res["lang_evidence"][:3])))
    if s["result"] == "PASS":
        out.append("RESULT: PASS (nothing lost or added)")
    else:
        out.append("RESULT: REVIEW \u2013 %d hard difference(s), %d to check, %d note(s)" % (
            s["hard_differences"], s["to_check"], s["notes"]))
    for title, group, lines_of in (("LOST (in the original, missing from the rewrite)", res["lost"],
                                    "original"),
                                   ("ADDED (in the rewrite, not in the original)", res["added"],
                                    "rewrite")):
        hard = [(c, v) for c, v in group.items() if c in HARD]
        if hard:
            out.append("")
            out.append(title + "; line numbers refer to the " + lines_of)
            for cat, its in hard:
                out.append("  %s:" % LABELS.get(cat, cat))
                for it in its[:40]:
                    out.append("    " + _fmt_item(cat, it))
                if len(its) > 40:
                    out.append("    \u2026 %d more (see --json)" % (len(its) - 40))
    for cat in ("code_blocks", "tables"):
        r = res[cat]
        if not r["identical"]:
            out.append("")
            out.append("%s NOT byte-identical (%d before, %d after)" % (
                r["kind"].upper(), r["count_before"], r["count_after"]))
            for d in r["differences"][:10]:
                if d["problem"] == "changed":
                    out.append("  #%d changed at its line %d:" % (d["index"], d["line_in_block"]))
                    out.append("    before: " + d["before"])
                    out.append("    after:  " + d["after"])
                else:
                    out.append("  #%d %s" % (d["index"], d["problem"]))
    soft = [(d, c, v) for d, g in (("lost", res["lost"]), ("added", res["added"]))
            for c, v in g.items() if c not in HARD]
    if soft:
        out.append("")
        out.append("CHECK THESE (often harmless: rephrasing changes the word set)")
        for d, cat, its in soft:
            words = ", ".join("%s (L%s)" % (it["surface"], it["lines"][0]) for it in its[:30])
            more = " \u2026 +%d" % (len(its) - 30) if len(its) > 30 else ""
            out.append("  %s %s: %s%s" % (LABELS.get(cat, cat), d, words, more))
    if res["format_changed"]:
        out.append("")
        out.append("SAME VALUE, DIFFERENT NOTATION (check against the language variety)")
        for cat, its in res["format_changed"].items():
            for it in its[:20]:
                out.append("  %s: %s -> %s  L%s" % (cat, " / ".join(it["before"]),
                                                    " / ".join(it["after"]),
                                                    ",".join(str(x) for x in it["lines_after"][:3])))
    out.append("")
    out.append("COUNTS")
    for name, label in (("hedges", "hedges"), ("certainty", "certainty and scope words"),
                        ("negation", "negations")):
        m = res["modality"][name]
        line = "  %-26s %d -> %d  %s" % (label, m["before"], m["after"], m["direction"])
        if m["changed_words"]:
            line += ": " + ", ".join("%s %d\u2192%d" % (k, v[0], v[1])
                                     for k, v in list(m["changed_words"].items())[:10])
        out.append(line)
    hb, ha = res["modality"]["hedges"], res["modality"]["certainty"]
    if hb["after"] < hb["before"] and ha["after"] >= ha["before"]:
        out.append("  NOTE: hedges fell and certainty words did not: check that no claim was "
                   "strengthened.")
    w = res["words"]
    ratio = w["ratio"]
    flag = ""
    if ratio is not None and ratio > 1.10:
        flag = "  (longer than the original)"
    elif ratio is not None and ratio < 0.60:
        flag = "  (much shorter: check for dropped content)"
    out.append("  %-26s %d -> %d  ratio %s%s" % ("words of prose", w["before"], w["after"],
                                                 "n/a" if ratio is None else "%.2f" % ratio, flag))
    a = res["address_form"]
    out.append("  %-26s %s -> %s%s" % ("address form", a["before"]["form"], a["after"]["form"],
                                       "  CHANGED" if a["changed"] else ""))
    v = res["variety_check"]
    out.append("  %-26s %s -> %s" % ("quotation marks", v["quote_style_before"],
                                     v["quote_style_after"]))
    for issue in v["issues"]:
        out.append("  VARIETY: " + issue)
    for cat in ("code_blocks", "tables"):
        r = res[cat]
        out.append("  %-26s %d -> %d  %s" % (r["kind"], r["count_before"], r["count_after"],
                                             "byte-identical" if r["identical"] else "DIFFERENT"))
    h = res["headings"]
    out.append("  %-26s %d -> %d  %s" % ("headings", h["before"], h["after"],
                                         "unchanged" if h["identical"] else "changed (information only)"))
    u = res.get("unchanged_sentences")
    if u and u["sentences_after"]:
        out.append("  %-26s %d of %d sentences of the rewrite are word for word the original's"
                   % ("unchanged sentences", u["kept"], u["sentences_after"]))
    mk = res.get("markers")
    if mk and mk["after"]:
        out.append("  %-26s %d [author: ...] marker(s) in the rewrite, left out of this check; "
                   "while one remains, the text is not ready to send" % ("markers", mk["after"]))
    out.append("")
    out.append("Limits: a literal diff of numbers, names, links, quotations and hedges. It does "
               "not check meaning; read the rewrite against the original.")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Check that a rewrite kept the content of the original, or list what one "
                    "text asserts (--inventory).")
    ap.add_argument("before", nargs="?", help="the original text")
    ap.add_argument("after", nargs="?", help="the rewrite")
    ap.add_argument("--inventory", metavar="FILE",
                    help="list what FILE asserts (figures, money, percentages, dates, names, "
                         "quotations, citations, links) for the fact audit")
    ap.add_argument("--max", type=int, default=12, metavar="N", dest="max_items",
                    help="with --inventory: items printed per group (default 12; 0 = all)")
    ap.add_argument("--lang", default="auto", choices=["en", "de", "de-ch", "auto"],
                    type=lambda s: s.lower())
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if args.inventory:
        if args.before or args.after:
            ap.error("--inventory takes one file; do not give BEFORE and AFTER as well")
        try:
            text = tc.read_text(args.inventory)
        except OSError as exc:
            sys.stderr.write("fidelity.py: cannot read input: %s\n" % exc)
            return 2
        res = inventory(text, lang=args.lang)
        if args.json:
            res = OrderedDict([("file", args.inventory)] + list(res.items()))
            sys.stdout.write(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
        else:
            sys.stdout.write(render_inventory(res, args.inventory, args.max_items) + "\n")
        return 0
    if not args.before or not args.after:
        ap.error("give BEFORE and AFTER, or --inventory FILE")
    try:
        before = tc.read_text(args.before)
        after = tc.read_text(args.after)
    except OSError as exc:
        sys.stderr.write("fidelity.py: cannot read input: %s\n" % exc)
        return 2
    res = check(before, after, lang=args.lang)
    if args.json:
        sys.stdout.write(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    else:
        sys.stdout.write(render(res, args.before, args.after) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
