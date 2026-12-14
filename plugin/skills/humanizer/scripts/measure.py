#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""measure.py - deterministic style meter for the humanizer skill.

Usage:
    measure.py FILE [--lang en|de|de-ch|auto] [--genre academic|report|email|web|news|auto]
                    [--compare BEFORE_FILE] [--full] [--json] [--spans N]

Reads plain text or Markdown (FILE may be "-" for standard input), separates
markup from prose and reports each feature as a rate per 1,000 words, a rate
per 100 sentences, a share or a ratio, with the exact places where a pattern
was found.  Each value is set against the human band for the language and
genre in bands.json.  With --compare, FILE is the rewrite and BEFORE_FILE the
original; language, variety and genre are then taken from the original.
--lang also accepts de-ch to force the Swiss variety.

The default text report is short:
    header              language, genre, size; a note when the genre was guessed
    ACT ON SIGHT        residue that needs no band: placeholders, chat residue,
                        mixed quotation marks, study-fact hedges in a paper or
                        report, markdown in an e-mail, German and Swiss
                        typography
    PLACES TO LOOK      style and lexicon features outside the human band, with
                        spans, and the scale line (how many features a human
                        reference text of this kind misses); then checks without
                        a band that fired (even list items, Swiss consistency
                        hints); then word lists of older and other models; then,
                        on one line each, register, markup and human-side
                        features outside the band
    SPECIFICS           names, numerals, parentheses: thin specifics are a
                        question for the writer, not a style edit
    E-MAIL              (e-mail genre) direct questions and courtesy formulas
    OTHER FEATURES      one line per group: how many features are in band, how
                        many have no band, which of those are present
--full prints every feature of every group.  --json is always complete.

There is deliberately no overall score.  Python 3.9+, standard library only,
no network access.  Files: textcore.py (parsing, language, sentences),
patterns.json (dated word lists), bands.json (human ranges).

KNOWN LIMITATIONS
-----------------
General
 * Every pattern here is also an ordinary human device.  A hit is a place to
   look at, never evidence of authorship.  The meter sees form, not function:
   it cannot tell a decorative contrast from a necessary one, or an aphorism
   from a short sentence that carries content.  Apply the deletion test to a
   span before changing it.
 * Rule-based checks catch stock chatbot prose and little of current-model or
   already edited text.  Passing is a floor.
 * Bands in bands.json were measured with this script on human texts written
   before 2022 (calibration run of 30 November 2026; corpora, sizes and gaps
   are listed in bands.json under _meta).  They are only as broad as those
   texts: English reports are almost all government reports, English e-mail
   is one company around 2001, German academic prose is student theses,
   German e-mail is private and university mail.  A band says where those
   writers sit, not where every competent writer sits.
 * Each text is set against the band for its own length (150, 300, 600 or
   1,000 words, or documents at full length from 1,500 words on), because
   rare features scatter far more in short texts.  The length bands were
   made by cutting the reference documents to their opening words.
 * Where a language/genre has no band of its own, the band of the nearest
   calibrated cell is used and every output says so ("borrowed band"):
   Swiss German e-mail borrows from German e-mail, news from web texts.
   Markup features (bold, lists and headings outside web and e-mail text)
   have a deliberate blank: the reference texts lost their markup when they
   were collected.  A blank is never filled by borrowing.
 * Being outside a band is ordinary: with 74 to 83 banded features, a human
   text of the reference set is outside on five to eight of them.  Only a
   handful of features separate current Claude drafts from the reference
   texts at all; see the calibration report before treating a status as a
   reason to rewrite.
 * Below 100 words of prose no rate, ratio or distribution statistic is
   computed; only pattern counts and spans are reported.  Below 1,000 words
   any rate under about 5 per 1,000 words is marked unstable ("~"): at that
   length it can be off by half or more.
 * Word counts: headings, lead-in labels, block quotes, code, tables, URLs
   and e-mail header lines are not prose words.  List items are prose words.
   Sentence statistics use only units that end in . ! ? or : ; greeting
   lines, sign-offs, signatures and unpunctuated list items are "fragments".
   Other tools count differently, so compare values only with bands that were
   computed by this script.
 * Markdown, sentence splitting, language and Swiss detection have their own
   limits; see textcore.py.
 * Genre detection uses a few surface cues (salutation and sign-off, citations
   and section names, report vocabulary and amounts, hashtags and calls to
   action).  "news" is never detected automatically.  Without clear cues the
   genre stays undetermined and no bands are applied; pass --genre.

Per feature
 * triads: "A, B and C" with items of one to four words.  Lists inside the
   name of an office ("Ministerium für Arbeit, Soziales und Integration",
   "Department of Health, Education, and Welfare") are skipped.  The first item is
   not delimited on its left, so its extent in the span is a guess.
   Known false positives: an apposition ("my brother, a doctor and a father,
   said"); a pair inside the second of two verb phrases ("we check the frame,
   measure chain and cassette wear"); a sentence-initial noun phrase used as
   an adverbial when it has no common time word ("That spring, sales and
   profits rose").  Known misses: without an Oxford comma, a list inside an
   opening phrase ("To save money, time and effort, ..."); items longer than
   four words (some of those are found by triads_long).  German: a relative
   clause that opens with der/die/das is rejected only when the last item has
   no determiner; a list whose first item is a noun and whose second ends in
   a verb or adjective is rejected as not parallel.
 * triads_long is loose by design, reported separately and NOISY.  English:
   "..., B, and C" with an Oxford comma, B of three to ten words; a sentence
   that opens with a subordinate clause is skipped.  German: "A, B und C"
   where B and C open in parallel (two finite verbs of the same form, two
   zu-infinitives, or the same preposition) and A is itself an item (it has
   the zu-infinitive or the preposition too; a run of four verbs is a
   series).  Read by eye in the calibration run: about 7 in 10 hits in human
   English and about 5 in 10 in human German are real lists of three (the
   rest are appositions, clause sequences, reported speech); in Claude
   drafts about 9 in 10.  Use the spans, not the rate.
 * contrast family: matched by form.  "X is not A. It is B." is counted even
   when it is a plain correction.  "not X, but Y" with a comma is counted
   only when Y is a phrase, not a clause.  The clipped tail ", not Y." is NOT
   counted when it is a scope qualifier ("It applies to all output tokens,
   not only thinking."): the rule is "not only/just/merely" in the tail plus
   a quantifier such as all, every, both, also in the main clause; these are
   listed under excluded_scope_qualifiers.  Tails with a number, weekday or
   month ("on Monday, not Tuesday") are treated as factual corrections and
   not counted.  Any other tail of that shape is counted, so a factual "we
   use Postgres, not MySQL." still appears; the report labels the family "by
   form".  German "nicht X, sondern Y" is the standard corrective
   construction and is counted in full.  "sowohl ... als auch" is reported
   on its own and is not part of the contrast total.
 * rather than / statt: every occurrence is counted; the tell is the rate.
   "less X ... more Y" also matches a plain comparison of two quantities.
 * participial rider (English): comma + optional adverb + lower-case -ing
   word that is followed by more words.  Common -ing nouns and prepositions
   are excluded by list, and an -ing word that opens a list item is skipped;
   an unlisted -ing noun after a comma is a false positive, and a participle
   without a preceding comma is missed.  German ", was ... zeigt" also
   matches an indirect question ("Wir sehen, was das zeigt").
 * salience flags, intensifiers, signposts, vague attribution, chat residue,
   e-mail formulas, copula avoidance: closed phrase lists; new wordings are
   missed.  German "tatsächlich" is counted wherever it is used as an adverb,
   including uses that mean "in fact"; "wirklich" only before a listed
   adjective or verb.  German "stellt ... dar" is counted only with an
   indefinite predicate ("stellt ein Problem dar"), "dient als" always.
 * chat residue: "Let me know if" counts as residue except in the e-mail
   genre, where it is reported as a human convention.  Opening words such as
   "Certainly!" or "Gerne!" count only at the start of the first two blocks
   and not in e-mail, where "Sure," and "Great," open ordinary replies.  In
   e-mail "Hope this helps" is not counted either, and "Here is the revised
   draft" only when it announces the text itself (the clause ends in a
   colon).
 * e-mail formulas: stock courtesy phrases in the body.  A sign-off line
   ("Kind regards,") is listed under parts but not counted: one closing is
   the convention, and the reference mails lost theirs with the signature.
 * placeholders: square brackets, {{...}}, XX, TBD, TODO.  Not counted:
   brackets with a year or "et al." or a citation key with a digit,
   [sic], [...], references such as [Nr. 36], intervals such as [0,T], a
   bracket attached to a word ("[i]n") and an insertion inside a quotation.
   A bare citation label without a digit ("[sklearn]") and an anonymised
   "XX" are still counted: in the reference texts about one academic
   document in seven still shows such a false hit, so read the span first.
 * question-then-answer: a question of at most ten words, directly followed
   by a statement in the same paragraph.  Questions of five or more words
   are skipped when they contain a first- or second-person pronoun (a real
   question to the reader).  A genuine question without such a pronoun is a
   false positive.
 * colon reveal: a lead-in at the start of a sentence that begins with a
   determiner, "Here" or a summary word; at most six words in English and at
   most three in German, where a colon after a full clause is ordinary.
   Label lines ("Note: ...") and list announcements ("as follows:") are
   excluded by list.  See also the checks of November 2026 below.
 * summary openers and closing headings are counted anywhere in the text; the
   field at_end says whether the text ends on one.  A "Conclusion" heading is
   conventional in papers.
 * short closers: a last sentence of at most six words after one of fifteen
   or more, or a one-sentence last paragraph of at most eight words (not in
   the e-mail genre).  This is a shape, not a judgement.
 * connector openers: fixed lists (English: the 32 linking adverbials used
   for the provisional bands; German: the 17 connectors counted in the news
   baseline).  "However" and "Overall" count only when a comma follows.
 * lexicon: entries in patterns.json are dated and graded; several are
   ordinary words whose technical sense is given in sense_note and is only
   partly excluded by pattern.  Separable German verbs are matched within
   one clause.  Hits inside block quotes, code and tables are not counted.
 * first person, contractions, particles, aber/jedoch and weil/da are token
   counts.  Causal "da" is approximated by "Da" at the start of a sentence or
   "da" after a comma.  German modal particles are an upper bound (temporal
   "schon", adverbial "eben" and "doch" are included).
 * capitalised-name density: English counts capitalised words that do not
   start a sentence, so words in a Title Case phrase count too; German
   cannot separate names from nouns without a tagger, so the German value is
   a proxy (acronyms, capitalised runs of two or more words, names after
   Herr/Frau/Dr./Prof.) and is labelled so.
 * opener_article_pronoun_share is a rough proxy for subject-first word
   order: fronted objects also start with an article, and subjects that are
   bare nouns or names are missed.
 * English interference in German: "in 2025" is not flagged when a
   capitalised word follows ("in 2025 Haushalten").  "Sinn machen" is
   deliberately not on the calque list.  The genitive apostrophe is flagged
   only before a capitalised noun.
 * Title Case detection (English) needs at least two words of four or more
   letters after the first word; shorter headings are left out of the share.
   German headings are checked for capitalised function words instead.
 * lex_mtld uses lower-cased surface forms; German inflection and
   compounding raise it, so compare German values only with German values.
 * --compare: "substitution" means that a watched pattern rose in count and
   rate while one of the habits it usually replaces fell; "rose" means it
   rose with no such fall.  Both are prompts to look, since a rewrite that
   is shorter raises rates without adding anything.  "overshoot" and "left
   band" need a band; "now zero" is reported without one.  "new place to
   look" is a check without a band (list evenness, Swiss consistency) that
   fires in the rewrite and did not in the original.  The default table
   shows flagged rows, rows whose status changed or is outside the band,
   pattern counts that changed and the three content proxies; --full shows
   every row.  A rewrite that is longer than the original gets one line.

Checks added on 30 November 2026 (from the close reading of 64 drafts; each
was read on the human reference texts before it got a band)
 * counted announcer: a clause of at most 14 words with a number from two to
   twelve (or "several", "a number of", "multiple"; «mehrere», «einige») in
   front of a noun from a closed list of abstract plurals (reasons, factors,
   steps ...; Gründe, Punkte, Fragen ...), ending within six words of that
   noun or at a colon.  Not counted: a definite phrase ("the three factors",
   "its two aims"), a question, a conditional opener, a clause that already
   names its items ("several features, including ..."), the last sentence
   of a text, and in German «Punkte» as a score.  Read by eye: 24 of 26
   human English hits and about 9 in 10 human German hits announce a list;
   the misses are plain statements with a count in them ("I made several
   changes."), and announcers with other nouns are not found.
 * ordinal chain: First / Second / Third / Finally (and Firstly ...; "The
   first ... The second ..."; Erstens / Zweitens / Drittens; Zum einen / Zum
   anderen) at the start of sentences, at most twelve sentences apart, in
   rising order; "First", "Second" need a comma or colon.  A chain needs two
   members; "Finally" or «Schließlich» only closes a chain.  The count is
   the number of chains.  Ordinals inside a sentence ("first ..., second
   ...") and "(1) ... (2)" are not chains.  Papers use one chain for
   limitations by convention; a second chain in the same section is the
   habit.
 * which rider (English, by form): ", which" plus a verb from a closed list
   of consequence and evaluation verbs (means, makes, suggests, leads to,
   is why, would explain ...), when the clause runs to the end of the
   sentence.  Skipped: an antecedent that was just named (a bracket or a
   capitalised word in front of the comma) and a clause that is closed by a
   second comma and a verb.  30 of 30 human hits read after the last fix
   were consequence or comment tails; a relative clause that only describes
   can still slip in with "makes", "enables" or "gives", and tails with
   other verbs are missed.
 * short_head_share: paragraphs of three or more sentences whose first
   sentence has at most nine words and at most 60% of the paragraph's mean
   sentence length, as a share of all paragraphs of three or more sentences
   (no share under two such paragraphs).  A shape: the short opener may be
   a label ("Several limitations apply.") or a plain statement.
 * summary openers: tried at the start of a paragraph and on a bold or
   italic lead-in label ("**The bottom line:** ...").  A pivot that opens a
   later sentence of a paragraph is not counted: on the reference texts
   that only added "Taken together, these results ..." from human papers.
 * colon reveal also takes a verdict label that the parser detached as a
   bold lead-in ("**Unterm Strich:**"), from a closed list, and German «Was
   ...:» lead-ins of up to six words.  Not counted since November 2026: a
   colon followed by quoted speech or by the first item of a list, a lead-in
   that ends in "includes", "are", "to" and the like, a counted announcer,
   and a Title Case label ("The Department of Education: ...").  That
   raised the share of real reveals among human hits from 13 of 26 to 16 of
   17 in English and from 19 of 26 to about 9 in 10 in German.
 * list_item_evenness: coefficient of variation of the item lengths (words)
   of each bulleted list and each run of numbered blocks with at least three
   items averaging at least eight words; the lowest value is reported with
   its list.  No band (the reference texts lost their lists).  Under about
   0.15 it is marked as a place to look.  Of the human web texts that kept a
   qualifying list, 19 of 61 English and 6 of 46 German ones have a list
   under 0.15 (drafts with lists: 17 of 28), so this is a hint about one
   list, not about the text.  A run of numbered headings
   with body paragraphs counts as a list; the last item takes as many
   following paragraphs as the longest earlier item.
 * figure_restatement: figures (value plus unit, normalised as fidelity.py
   does: "12%", "12 percent" and "12 %" are one figure) that the text
   states three times or more.  Headings count, tables and code do not.  It
   cannot tell one fact stated three times from three facts with the same
   value ("10 percent" of three different things), and durations ("three
   years") count like any other figure.  Banded for reports and academic
   texts only.  The spans also list figures stated twice (parts:
   twice_or_more); in a report or paper under 1,500 words, three or more of
   those are marked as a place to look, because the count of three is
   rarely reached in 500 words: all eight quarterly summaries among the
   drafts state three to five figures twice, against 3-4% of human reports
   cut to the same length.
 * e-mail genre: email_markdown lists bold, headings, asterisk or plus
   bullets and a bold subject label; hyphen and numbered lists read as
   plain text and are listed under parts, not counted.  email_questions is
   the number of question marks, a human-side count.  Both exist only when
   the genre is e-mail.
 * quote_style_mixed: complete pairs of double marks of more than one system
   (straight, English curly, German low-high, guillemets in either
   direction).  Single marks are ignored.  The first guillemet of the text
   decides which guillemet system it uses.  About 2% of the human reference
   texts are mixed (mostly straight beside typographic marks from pasted
   text); it is still worth fixing at sight.  German straight double quotes
   are counted on their own (interference_straight_quotes); they are the
   norm in the reference news and report texts, so that count is a banded
   description and never "act on sight".
 * variety_mix (German): euro amounts in a text that also has 25'000-style
   numbers, and a comma after the salutation together with a «... Grüsse»
   closing.  Hints to query, never to convert: a Swiss news text may report
   a euro amount, and many Swiss writers set the comma.
 * own_fact_hedge: two closed lists.  study_fact ("(if it was carried out)",
   "presumably measured", «(sofern vorgenommen)», «vermutlich ... gemessen»)
   is act on sight when the genre is academic or report; none occurred in
   2,372 human reference texts.  generic_qualifier ("(if any)", "(if
   applicable)", «(sofern vorhanden)») is listed only: all four hits in the
   human texts were ordinary qualifiers.
 * lexicon eras: every category is labelled with the era_label of its
   entries (2023-2024, 2025-2026, 2026-11).  The 2023-2024 list and the
   German LexA lists describe older and other models; they stay counted
   because a text may come from such a model and because the human band
   shows when a text is unusual.  value_words_2026_11 holds ordinary words
   that the four Claude models of November 2026 overuse; entries marked
   high_frequency (clear, deutlich, klar) are counted in
   lexicon_value_words_2026_11_high_frequency.  The list was drawn from the
   same 64 drafts it was then measured on, so its separation is in-sample.
"""

import argparse
import json
import math
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import textcore as tc  # noqa: E402
import fidelity as fid  # noqa: E402  (number extraction for figure_restatement)

LIMITS_LINE = ("Limits: passing these checks is a floor, not a verdict about authorship, "
               "and no detector result is implied.")
MIN_WORDS_DIST = 100       # below this: counts and spans only
UNSTABLE_WORDS = 1000      # below this, rare rates are marked unstable
UNSTABLE_RATE = 5.0        # "rare" = under about 5 per 1,000 words
GENRES = ("academic", "report", "email", "web", "news")

I = re.I
M = re.M


def _de(p):
    """German patterns: accept Swiss ss wherever the pattern has ß."""
    return p.replace("ß", "(?:ß|ss)")


def rx(p, flags=0, de=False):
    return re.compile(_de(p) if de else p, flags)


# ---------------------------------------------------------------------------
# Regex families.  Each family: language -> list of (subkey, regex, scope)
# scope 'b' = searched in the whole block, 's' = searched per sentence.
# ---------------------------------------------------------------------------

_EN_NUMNOUN = (r"year|decade|century|dozen|hundred|thousand|million|billion|third|quarter|"
               r"half|week|month|day|hour|minute|few|couple|handful|little|bit|decades|"
               r"years|centuries|second|fraction")
_DE_NUMNOUN = (r"Jahr|Jahrzehnt|Jahrhundert|Dutzend|Drittel|Viertel|Hälfte|Million|Milliarde|"
               r"Monat|Woche|Tag|Stunde|Minute|paar")

CONTRAST = {
    "en": [
        ("not_just_but", rx(r"\b(?:not|n['’]t)\s+(?:just|only|merely|simply)\b[^.!?;]{1,100}?"
                            r"\bbut\b(?:\s+also)?", I), "b"),
        ("its_not_its", rx(
            r"(?:\b(?:is|are|was|were)\s+not|\b(?:is|are|was|were)n['’]t|\b\w+['’](?:s|re)\s+not)"
            r"\s+[^.!?;]{1,60}?\s*[,;.!?—–]\s*"
            r"(?:it|this|that|they|these|those|we|you|he|she)"
            r"(?:\s+(?:is|are|was|were)|['’](?:s|re))\s+(?!not\b)", I), "b"),
        ("does_not_mean", rx(r"\b(?:does|do|did)(?:\s+not|n['’]t)\s+mean\b[^.!?]{1,100}[.;,]\s*"
                             r"(?:It|This|That|They)\s+means?\b"), "b"),
        ("not_but", rx(r"\b(?:not|n['’]t)\s+(?!only\b|just\b|merely\b|simply\b)"
                       r"(?:(?!\bbut\b)[^.!?;:,]){2,60},?\s+but\s+(?!also\b)"
                       r"(?!(?:i|he|she|it|we|they|you|there|this|that|these|those|then|still|"
                       r"now|if|when|for|in|on|at|with|by|after|before)\b)", I), "b"),
        ("rather_than", rx(r"\brather than\b", I), "b"),
        ("less_more", rx(r"\bless\s+(?!than\b)(?:(?!\bmore\b)[^.!?;]){1,50}?"
                         r"(?:,|\s+and|\s+than|\s+but)\s+more\s+(?!than\b)", I), "b"),
        ("more_than_just", rx(
            r"\bmore than (?:just|merely|simply)\b|"
            r"\b(?:is|are|was|were|be|been|become|becomes|became|['’]s)\s+(?:far\s+|much\s+)?"
            r"more than\s+(?:a|an|the)\s+(?!(?:" + _EN_NUMNOUN + r")\b)\w+", I), "b"),
        ("no_no_just", rx(
            r"\bNo\s+[^.!?,]{1,40}[.!?]\s+No\s+[^.!?,]{1,40}[.!?](?:\s+(?:Just|Only|Simply)\s+"
            r"[^.!?]{1,60}[.!?])?|"
            r"\b[Nn]o\s+[\w' -]{1,30},\s+no\s+[\w' -]{1,30}(?:,|\s+—|\s+–|\.)\s+"
            r"(?:[Jj]ust|[Oo]nly)\b"), "b"),
        ("without_sacrificing", rx(
            r"\bwithout\s+(?:sacrificing|losing|compromising|giving up|requiring|"
            r"the need (?:for|to)|having to)\b", I), "b"),
        ("not_tail", rx(r",\s+not\s+((?:[\w'’-]+\s+){0,5}[\w'’-]+)[.!?][\"'”’)]*$"),
         "s"),
    ],
    "de": [
        ("nicht_nur_sondern", rx(
            r"\bnicht\s+(?:nur|bloß|allein|lediglich|ausschließlich)\b[^.!?]{1,140}?"
            r"\bsondern\b(?:\s+auch)?", I, de=True), "b"),
        ("es_ist_nicht_es_ist", rx(
            r"\b(?:ist|sind|war|waren)\s+(?:nicht|kein(?:e|en|er)?)\s+[^.!?;]{1,60}?"
            r"[,;.!?–]\s+(?:es|das|sie|dies)\s+(?:ist|sind|war|waren)\s+(?!nicht\b|kein)",
            I), "b"),
        ("nicht_sondern", rx(
            r"\b(?:nicht|kein(?:e|en|em|er|es)?)\s+(?!nur\b|bloß\b|allein\b|lediglich\b)"
            r"(?:(?!\bsondern\b)[^.!?;]){1,100}?,\s*sondern\b(?!\s+auch)", I, de=True), "b"),
        ("mehr_als_nur", rx(
            r"\b[Mm]ehr als (?:nur|bloß|lediglich)\b|"
            r"\b(?:ist|sind|war|waren|wird|werden)\s+(?:weit\s+|viel\s+|längst\s+)?mehr als\s+"
            r"(?:ein|eine|einen|der|die|das)\s+(?!(?:" + _DE_NUMNOUN + r")\w*\b)\w+", 0, de=True),
         "b"),
        ("statt", rx(r"\b(?:an)?statt\b(?=\s+(?!und\b|oder\b)\w)|"
                     r"\banstelle\s+(?:von|der|des)\b", I), "b"),
        ("weniger_mehr", rx(r"\bweniger\s+(?!als\b)(?:(?!\bmehr\b)[^.!?;]){1,50}?"
                            r"(?:,|\s+und|\s+dafür)\s+mehr\s+(?!als\b)", I), "b"),
        ("kein_kein_nur", rx(r"\bKein(?:e|en)?\s+[^.!?,]{1,40}[.!?]\s+Kein(?:e|en)?\s+"
                             r"[^.!?,]{1,40}[.!?]"), "b"),
        ("ohne_abstriche", rx(
            r"\bohne\s+(?:dabei\s+)?(?:Abstriche|Kompromisse|Einbußen)\b|"
            r"\bohne\s+(?:dabei\s+)?(?:auf\s+)?[^,.;!?]{1,40}?\s+"
            r"(?:zu\s+(?:verzichten|opfern|verlieren)|einzubüßen)\b", 0, de=True), "b"),
        ("nicht_tail", rx(r",\s+nicht\s+((?:[\w-]+\s+){0,4}[\w-]+)[.!?][\"“”«»)]*$"),
         "s"),
    ],
}
SOWOHL_RE = rx(r"\b[Ss]owohl\b[^.!?]{1,120}?\b(?:als|wie)\s+auch\b")

_TAIL_SKIP = {
    "en": rx(r"^(?:least|including|counting|to\s+mention|yet|anymore|any\s+more|really|at\s+all|"
             r"even|necessarily|always|surprisingly|unlike|that|because|since|if|when|as|"
             r"so|too|quite|exactly|entirely|only\s+(?:because|when|if))\b", I),
    "de": rx(r"^(?:zuletzt|wahr|mehr|einmal|zu\s+vergessen|etwa|unbedingt|immer|ganz|so|wie|"
             r"dass|weil|wenn|aber|zwingend|notwendigerweise)\b", I),
}
_TAIL_FINITE = {
    "en": rx(r"\b(?:is|are|was|were|do|does|did|have|has|had|will|would|can|could|should|"
             r"may|might|must)\b", I),
    "de": rx(r"\b(?:ist|sind|war|waren|hat|haben|hatte|hatten|wird|werden|wurde|kann|können|"
             r"muss|müssen|soll|sollen|will|wollen|darf|dürfen|gibt|geht|kommt|macht|bleibt|"
             r"sei|wäre|hätte)\b", I),
}
_TAIL_SCOPE_WORD = {
    "en": rx(r"^(?:only|just|merely|simply|solely|exclusively)\b", I),
    "de": rx(r"^(?:nur|bloß|bloss|allein|lediglich|ausschließlich|ausschliesslich)\b", I),
}
_QUANTIFIER = {
    "en": rx(r"\b(?:all|every|each|any|both|entire|whole|also|including|as well|everyone|"
             r"everything|throughout|across|always|anywhere|everywhere)\b", I),
    "de": rx(r"\b(?:alle[nrms]?|jede[nrms]?|sämtliche[nrms]?|auch|gesamte[nrms]?|ganze[nrms]?|"
             r"beide[nrms]?|überall|immer|stets|generell)\b", I),
}
_CALENDAR = rx(
    r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|"
    r"april|june|july|august|september|october|november|december|montag|dienstag|mittwoch|"
    r"donnerstag|freitag|samstag|sonntag|januar|februar|märz|juni|juli|oktober|dezember)\b", I)

_ING_STOP = frozenset("""including according during regarding concerning following depending
excluding barring pending notwithstanding nothing something anything everything morning
evening thing king ring spring string bring sing wing building meeting training marketing
engineering pricing funding housing clothing ceiling wedding painting banking shipping
testing monitoring learning teaching writing reading planning accounting licensing cooling
heating lighting packaging manufacturing programming computing networking hosting
advertising branding staffing onboarding mentoring reporting timing setting feeling
meaning understanding beginning ending opening offering finding warning drawing saving
rating ranking listing booking parking cycling running swimming cooking interesting
exciting surprising amazing existing remaining missing outstanding ongoing upcoming
incoming outgoing underlying overwhelming promising challenging demanding leading
growing increasing decreasing rising falling emerging developing working living being
willing sibling darling shilling sterling""".split())
_ING_SIGNIF = frozenset("""highlighting underscoring emphasizing emphasising reflecting ensuring
showcasing demonstrating illustrating signaling signalling reinforcing fostering enabling
making allowing creating resulting contributing cementing marking paving solidifying
underlining revealing suggesting indicating offering providing driving positioning
transforming shaping bridging strengthening enhancing proving turning giving leaving""".split())
_RIDER_OBJ = frozenset("""it them us him her me you that what how why whether which who both all
one two three more less most many much several each every no not up out off down back
away""".split())
RIDER_EN = rx(r",\s+(?:(?:thereby|thus|often|further|in turn|\w+ly)\s+)?([a-z]+ing)\b"
              r"(?!\s*(?:,|\band\b|\bor\b|[.!?;:)]|$))")
RIDER_DE = [
    rx(r",\s+was\s+(?:[^\s,.!?;]+\s+){0,10}?(?:unterstreicht|zeigt|verdeutlicht|belegt|beweist|"
       r"hervorhebt|betont|widerspiegelt|bedeutet|macht|ermöglicht|erleichtert|erschwert|"
       r"führt|beiträgt|stärkt|fördert|sicherstellt|gewährleistet|schafft|sorgt|erhöht|senkt|"
       r"verbessert|unterstreichen|zeigen|verdeutlichen)\b", 0, de=True),
    rx(r",\s+(?:wodurch|womit)\b"),
    rx(r",\s+und\s+(?:unterstreicht|zeigt|verdeutlicht|belegt)\s+damit\b"),
]

SALIENCE = {
    "en": [
        rx(r"\b(?:this|that|it|which|what|distinction|difference|detail|interaction|point|part|"
           r"context|order|timing|nuance|question)\s+(?:really\s+|actually\s+|still\s+|also\s+)?"
           r"matters?\b(?!\s+(?:of|to\s+(?:be|the)))", I),
        rx(r"\bmatters?\s+(?:because|more\b|most\b|here\b)", I),
        rx(r"\b(?:why|what)\s+(?:\w+\s+){1,3}?matters\b", I),
        rx(r"\bit(?:['’]s| is) (?:worth|important|crucial|essential|critical|vital) (?:to )?"
           r"(?:noting|note|mentioning|mention|remembering|remember|emphasi[sz]ing|emphasi[sz]e|"
           r"pointing out|point out|highlighting|highlight|understand|recogni[sz]e|"
           r"keep in mind|stress|stressing)\b", I),
        rx(r"\bworth (?:noting|mentioning|remembering|emphasi[sz]ing|pointing out|highlighting|"
           r"knowing|internali[sz]ing|pausing on|a closer look|a moment)\b", I),
        rx(r"(?:^|(?<=[.!?]\s)|(?<=\n))(?:Importantly|Crucially|Notably|Significantly|Critically),"),
        rx(r"\bthe (?:key|main|crucial|critical|important|real|central|essential|bigger|broader) "
           r"(?:point|takeaway|thing|insight|lesson|question|issue|takeaways)"
           r"(?: here)?(?: is|:)", I),
        rx(r"\b(?:keep|bear) in mind that\b|\bit bears (?:repeating|mentioning|noting)\b|"
           r"\bdeserves (?:a moment|attention|emphasis|a closer look|special mention)\b|"
           r"\bcannot be overstated\b|\bcan(?:['’]t|not) stress (?:this )?enough\b", I),
        rx(r"\bplay(?:s|ed|ing)? an? (?:crucial|key|vital|pivotal|important|critical|central|"
           r"essential|significant) role\b", I),
    ],
    "de": [
        rx(r"\bDas ist (?:wichtig|entscheidend|zentral|relevant|bemerkenswert|der entscheidende|"
           r"der springende)\b"),
        rx(r"(?:^|(?<=[.!?]\s)|(?<=\n))(?:Entscheidend|Wichtig|Zentral|Bemerkenswert|Wesentlich)"
           r"(?:\s+dabei)?\s+(?:ist|bleibt|sind|war)\b"),
        rx(r"\b[Ee]s ist (?:wichtig|entscheidend|wesentlich|erwähnenswert|unerlässlich|"
           r"bemerkenswert)(?:,| zu (?:beachten|betonen|erwähnen|verstehen|wissen))"),
        rx(r"\b[Dd]er (?:entscheidende|springende|zentrale|wichtigste|wesentliche) Punkt\b"),
        rx(r"(?:^|(?<=[.!?]\s)|(?<=\n))(?:Wichtig|Entscheidend|Bemerkenswert|Wichtig zu wissen)"
           r"(?:\s+dabei)?:"),
        rx(r"\bspiel(?:t|en|te|ten) (?:dabei |hierbei |hier )?eine (?:entscheidende|zentrale|"
           r"wichtige|wesentliche|maßgebliche|tragende|große|bedeutende|Schlüssel-?)\s*[Rr]olle\b",
           0, de=True),
        rx(r"\bnicht zu unterschätzen\b|\bvon (?:entscheidender|zentraler|großer|besonderer|"
           r"enormer) Bedeutung\b|\bworauf es (?:wirklich )?ankommt\b|\bDarauf kommt es an\b|"
           r"\b[Dd]as zeigt,? wie wichtig\b|\bgilt es zu beachten\b", 0, de=True),
    ],
}

INTENSIFIERS = {
    "en": [
        rx(r"\b(?:honestly|genuinely|frankly|truly|candidly)\b", I),
        rx(r"\bthe honest (?:answer|truth|framing|summary|take|caveat|assessment|version|"
           r"reality)\b|\bhonest caveat\b", I),
        rx(r"\bto be (?:honest|frank|candid|clear|fair)\b|\blet(?:['’]s| us| me) be "
           r"(?:honest|clear|real|frank)\b|\bquite frankly\b|\bin all honesty\b", I),
        rx(r"\b(?:that['’]s|that is|which is) (?:exactly |precisely )?the (?:whole )?point\b|"
           r"\bthe truth is\b|\bthe reality is\b|\bmake no mistake\b|\bthe fact is\b", I),
    ],
    "de": [
        rx(r"\behrlich gesagt\b|\bum ehrlich zu sein\b|\boffen gesagt\b|\bganz ehrlich\b|"
           r"\b[Dd]ie ehrliche Antwort\b|\bHand aufs Herz\b|\bum es klar zu sagen\b|"
           r"\bseien wir ehrlich\b", I),
        rx(r"\btatsächlich\b(?!\w)", I),
        rx(r"\bwirklich\s+(?:wichtig|entscheidend|zählt|zählen|relevant|sinnvoll|hilfreich|"
           r"wertvoll|nötig|notwendig|besonders|einzigartig|überzeugend|beeindruckend|gut|"
           r"ankommt|etwas|einen Unterschied)\b|\bwas wirklich\b|\bworauf es wirklich\b", I),
        rx(r"\bDie Wahrheit ist\b|\bFakt ist\b|\bgenau (?:das|darum) geht es\b|"
           r"\bGenau das ist der Punkt\b", I),
    ],
}

SIGNPOSTS = {
    "en": [
        rx(r"\bhere(?:['’]s| is| are) (?:the thing|the part|the catch|the kicker|what|why|how|"
           r"where|the deal|the problem|the twist|the reality|the truth|the structure)\b", I),
        rx(r"\blet(?:['’]s| us| me) (?:break (?:this|it|that) down|dive (?:in|into)|dig in|"
           r"unpack|take a (?:closer )?look|explore|walk through|start with|look at)\b", I),
        rx(r"\bthe short answer\b|\bthink about what that means\b|\blet that sink in\b|"
           r"\bso what does (?:this|that|it) (?:all )?mean\b|\bbut here(?:['’]s| is)\b", I),
        rx(r"\bthe (?:trap|catch|twist|kicker|irony|upshot|punchline) (?:here )?is\b", I),
        rx(r"\bin this (?:post|article|guide|piece|section|essay),? (?:we|I)(?:['’]ll| will)\b",
           I),
    ],
    "de": [
        rx(r"\bkomm(?:t|en)\b[^.!?]{0,60}?\bins Spiel\b|\bins Spiel komm(?:t|en)\b", I),
        rx(r"\bSchauen wir uns\b|\bWerfen wir einen Blick\b|\b[Tt]auchen wir (?:tiefer )?ein\b|"
           r"\bLass(?:t|en Sie)? uns\b[^.!?]{0,40}?\b(?:eintauchen|anschauen|ansehen|"
           r"betrachten|aufschlüsseln|durchgehen)\b|\bSehen wir uns\b[^.!?]{0,30}\ban\b"),
        rx(r"\bDie kurze Antwort\b|\bDer Haken(?: dabei| daran)?(?: ist|:)|\bHier ist,? was\b|"
           r"\bHier ist der Punkt\b|\bDie Sache ist die\b|\bDoch der Reihe nach\b|"
           r"\bDie Krux\b|\bDer Clou\b"),
        rx(r"\bIn diesem (?:Artikel|Beitrag|Text|Abschnitt|Blogbeitrag) (?:erfahren|erfährst|"
           r"zeigen|schauen|sehen|werfen|beleuchten|gehen)\b"),
    ],
}

VAGUE_ATTR = {
    "en": [
        rx(r"\b(?:experts|researchers|scientists|analysts|critics|observers|commentators|studies|"
           r"research|reports|surveys|industry (?:experts|reports|observers|analysts|insiders)|"
           r"(?:recent|several|numerous|many|some) (?:studies|reports|surveys|experts|analysts|"
           r"observers|critics))\s+(?:say|says|show|shows|suggest|suggests|argue|argues|believe|"
           r"note|agree|have shown|has shown|indicate|indicates|point out|warn|emphasi[sz]e|"
           r"highlight|claim|estimate|found|have found|has found|contend|caution|predict)\b", I),
        rx(r"\bit is (?:widely|generally|commonly|often) (?:believed|accepted|recogni[sz]ed|"
           r"acknowledged|known|said|argued|assumed)\b", I),
        rx(r"\baccording to (?:experts|studies|research|analysts|reports|industry sources|"
           r"some estimates|many)\b|\ba growing body of (?:research|evidence)\b", I),
    ],
    "de": [
        rx(r"\b(?:Experten|Expertinnen und Experten|Fachleute|Forscher|Forschende|"
           r"Wissenschaftler|Kritiker|Beobachter|Studien|Untersuchungen|Analysten|Umfragen|"
           r"Branchenkenner|Branchenexperten)\s+(?:betonen|sagen|zeigen|warnen|bemängeln|sehen|"
           r"meinen|glauben|gehen davon aus|weisen darauf hin|sind sich einig|belegen|"
           r"legen nahe|heben hervor|kritisieren|schätzen|raten|empfehlen|fordern|erwarten)\b"),
        rx(r"\b(?:[Ll]aut|[Nn]ach Ansicht von|[Nn]ach Einschätzung von|[Nn]ach Meinung von) "
           r"(?:Experten|Fachleuten|Studien|Kritikern|Beobachtern|Branchenkennern)\b"),
        rx(r"\b[Ee]s (?:ist|gilt als) (?:allgemein |weithin )(?:bekannt|anerkannt|unbestritten)\b"),
    ],
}
_HAS_CITATION = rx(r"\([^)]*\b(?:19|20)\d{2}[a-z]?\b[^)]*\)|\[\d+(?:\s*[,–-]\s*\d+)*\]|"
                   r"\bet al\.|\\cite")

CHAT_RESIDUE = {
    "en": [
        rx(r"\bGreat question\b|\bGood question\b", I),
        rx(r"\b(?:I )?hope (?:this|that) helps\b", I),
        rx(r"\bas an AI\b(?: language model| assistant)?|\bas a (?:large )?language model\b", I),
        rx(r"\b(?:let me know|feel free to (?:ask|reach out)) if you(?:['’]d| would)? "
           r"(?:like|want|need) (?:me to|any (?:changes|adjustments|tweaks|revisions|edits)|"
           r"a different|another|further (?:changes|adjustments|refinements))", I),
        rx(r"\bWould you like me to\b|\bI(?:['’]d| would) be happy to (?:help|adjust|revise|"
           r"expand|tailor|refine|rewrite)\b|\bI can (?:also )?(?:adjust|tailor|shorten|expand|"
           r"rewrite|refine) (?:this|it|the)\b|\bFeel free to (?:adjust|modify|customi[sz]e|"
           r"tweak|adapt)\b", I),
        rx(r"\bHere(?:['’]s| is) (?:a|an|the|your) (?:revised|updated|polished|rewritten|draft|"
           r"refined|improved|shorter|concise|humanized)\b", I),
        rx(r"\bas of my (?:last |latest )?(?:knowledge )?(?:update|cutoff|cut-off|training)\b|"
           r"\bI (?:do not|don['’]t|cannot|can['’]t) (?:have access to|browse|access) "
           r"(?:real-time|the internet|current)\b", I),
    ],
    "de": [
        rx(r"\bIch hoffe,? (?:das|dies) hilft\b|\bLass(?:en Sie)? (?:es )?mich wissen\b|"
           r"\bGute Frage\b", I),
        rx(r"\b[Aa]ls KI\b|\bals KI-(?:Modell|Sprachmodell|Assistent)\b|\bals Sprachmodell\b"),
        rx(r"\bHier ist (?:der|die|das|ein|eine|dein|deine|Ihr|Ihre) (?:überarbeitete[rs]?|"
           r"angepasste[rs]?|gekürzte[rs]?|Entwurf|Vorschlag|Version)\b"),
        rx(r"\b(?:Soll|Möchtest du,? dass|Möchten Sie,? dass) ich\b[^.!?]{0,80}?"
           r"\b(?:anpasse[n]?|kürze[n]?|umformuliere[n]?|ergänze[n]?|erweitere[n]?|ändere[n]?|"
           r"überarbeite[n]?)\b"),
        rx(r"\bWenn (?:du möchtest|Sie möchten|du magst|gewünscht),? (?:kann|passe|formuliere) "
           r"ich\b|\b(?:Gib|Sag) (?:mir )?(?:gern |gerne )?Bescheid,? (?:wenn|falls)\b|"
           r"\bIch helfe (?:dir|Ihnen) gern\b|\bStand meines (?:Wissens|Trainings)\b"),
    ],
}
CHAT_OPENERS = {   # only at the very start of the first two prose blocks
    "en": rx(r"^\s*(?:Certainly|Of course|Absolutely|Sure(?: thing)?|Great|Sounds good)[!,.]"),
    "de": rx(r"^\s*(?:Gerne|Sehr gerne|Klar|Natürlich|Selbstverständlich|Na klar|Super)[!,.]"),
}
CHAT_EMAIL_OK = {       # not residue in the e-mail genre (see chat_ok in analyze_text)
    "en": rx(r"hope (?:this|that) helps|^Here(?:['’]s| is)\b", I),
    "de": rx(r"hoffe,? (?:das|dies) hilft|Lass(?:en Sie)? (?:es )?mich wissen|^Hier ist\b", I),
}
CHAT_EMAIL_HERE = {"en": rx(r"Here(?:['’]s| is)\b", I), "de": rx(r"Hier ist\b", I)}
CHAT_GENERIC_LMK = {
    "en": rx(r"\blet me know if\b", I),
    "de": rx(r"\bgib mir Bescheid\b|\bmeld(?:e|en Sie) (?:dich|sich) gern(?:e)?,? (?:wenn|falls)\b", I),
}
CHAT_RAW = rx(r"utm_source=(?:chatgpt|openai|claude)[\w.]*|\boai_citation\b|turn\d+search\d+|"
              r"contentReference\[|:contentReference", I)

EMAIL_FORMULAS = {
    "en": [
        ("finds_you_well", rx(r"\bfinds? you (?:well|in good (?:health|spirits))\b", I)),
        ("writing_to", rx(r"\bI(?: am|['’]m) (?:writing|reaching out) (?:to|regarding|about|"
                          r"in regard|with regard|because|concerning)\b|\bI wanted to "
                          r"(?:reach out|follow up|touch base)\b", I)),
        ("hesitate", rx(r"\b(?:do not|don['’]t) hesitate\b", I)),
        ("look_forward", rx(r"\blook(?:ing)? forward to\b", I)),
        ("thank_you_for_your", rx(r"\bthank you (?:in advance )?for your (?:time|understanding|"
                                  r"attention|patience|consideration|cooperation|continued|"
                                  r"prompt)\b", I)),
        ("hope_well", rx(r"\bI hope (?:you(?: are|['’]re) (?:doing |keeping )?well|all is well|"
                         r"you had a (?:great|good|nice|wonderful|lovely))\b", I)),
        ("convenience", rx(r"\bat your earliest convenience\b|\bplease feel free to\b|"
                           r"\bshould you have any (?:further )?(?:questions|concerns|queries)\b",
                           I)),
        ("best_regards", rx(r"^\s*(?:Best|Kind|Warm) regards,?\s*$", I | M)),
    ],
    "de": [
        ("hoffe_erreicht", rx(r"\bich hoffe,? (?:diese|meine) (?:E-Mail|Mail|Nachricht|Zeilen) "
                              r"(?:erreicht|erreichen|findet|finden) (?:Sie|dich|euch)\b", I)),
        ("hoffe_gut", rx(r"\bich hoffe,? (?:es geht (?:Ihnen|dir|euch) gut|(?:Sie|du|ihr) "
                         r"(?:hatten|hattest|hattet) )", I)),
        ("zoegern", rx(r"\bz(?:ö|oe)ger(?:n Sie|e|t) (?:bitte )?nicht\b", I)),
        ("zur_verfuegung", rx(
            r"\b(?:stehe|stehen) (?:ich |wir )?(?:Ihnen |dir |euch )?"
            r"(?:(?:jederzeit|gerne?|selbstverständlich|natürlich|weiterhin) ){0,3}zur Verfügung\b|"
            r"\b[Ff]ür (?:Rück)?[Ff]ragen (?:stehe|stehen)\b")),
        ("bei_fragen", rx(r"\bBei (?:Rück)?[Ff]ragen\b")),
        ("schreibe_ihnen", rx(r"\bich schreibe (?:Ihnen|dir|euch)\b|\bich wende mich (?:heute )?"
                              r"(?:an|mit)\b|\bich melde mich (?:bei (?:Ihnen|dir|euch) )?"
                              r"(?:bezüglich|wegen|aufgrund)\b", I)),
        ("dank_zeit", rx(r"\b(?:Vielen|Herzlichen|Besten) Dank (?:im Voraus )?für (?:Ihre|deine|"
                         r"eure|Ihr|dein|euer) (?:Zeit|Geduld|Mühe|Aufmerksamkeit|Verständnis|"
                         r"Unterstützung)\b|\bDanke für Ihr Verständnis\b", I)),
        ("freue_rueckmeldung", rx(
            r"\b(?:ich freue|wir freuen) (?:mich|uns) (?:sehr )?auf (?:Ihre|deine|eure) "
            r"(?:Rückmeldung|Antwort|Nachricht)\b|\büber eine (?:kurze )?Rückmeldung "
            r"(?:würde|würden) (?:ich|wir) (?:mich|uns) (?:sehr )?freuen\b", I)),
        ("wohlauf", rx(r"\bwohlauf\b", I)),
    ],
}
EMAIL_SIGNOFF = frozenset(["best_regards"])
EMAIL_LMK = {
    "en": rx(r"\blet (?:me|us) know\b", I),
    "de": rx(r"\b(?:gib|geben Sie|gebt) (?:mir|uns) (?:bitte )?(?:kurz )?Bescheid\b|"
             r"\bmeld(?:e dich|en Sie sich|et euch)\b", I),
}

COPULA = {
    "en": rx(r"\b(?:serv(?:es|ed|e|ing)|stand(?:s|ing)?|stood|function(?:s|ed|ing)?) as "
             r"(?:a|an|the|one)\b|\bboast(?:s|ed|ing)?\b|\bfeatures an?\b|\brepresents an?\b", I),
    "de": rx(r"\bfungier(?:t|en|te|ten)\b[^.!?;,]{0,40}?\bals\b|"
             r"\bals\s+[^.!?;,]{1,40}?\bfungier(?:t|en)\b|"
             r"\bstell(?:t|en|te|ten)\s+(?:\w+\s+){0,3}?(?:k?eine?n?|k?einen)\s+[^.!?;,]{1,60}?\bdar\b|"
             r"\b(?:k?eine?n?|k?einen)\s+[^.!?;,]{1,50}?\bdarstell(?:t|en|te|ten)\b|"
             r"\bdien(?:t|en|te|ten)\b[^.!?;,]{0,25}?\bals\b", I),
}

SUMMARY_OPENER = {
    "en": rx(r"^(?:In conclusion|In summary|In short|In sum|In closing|In the end|In essence|"
             r"Overall|Ultimately|To sum up|To summari[sz]e|To conclude|To wrap up|All in all|"
             r"All told|At the end of the day|The bottom line|Bottom line|Taken together|"
             r"Looking ahead|Going forward|In a nutshell|Put simply|Simply put)\b"),
    "de": rx(r"^(?:Fazit|Zusammenfassend|Zusammengefasst|Insgesamt|Abschließend|Unterm Strich|"
             r"Unter dem Strich|Kurz gesagt|Kurzum|Letztlich|Letztendlich|Schlussendlich|"
             r"Alles in allem|Summa summarum|Am Ende|Im Ergebnis|(?:Unser |Das |Mein )?"
             r"Gesamturteil)\b", 0, de=True),
}
# A verdict label in front of a colon that the bold-label parser has already
# detached from the paragraph ("**Unterm Strich:** Wir wachsen ...").
VERDICT_LABEL = {
    "en": rx(r"^(?:The |Our |My )?(?:upshot|result|short version|bottom line|good news|"
             r"bad news|takeaway|verdict|catch|net effect|real question|punchline|lesson|"
             r"honest answer|short answer|point)\s*:?$", I),
    "de": rx(r"^(?:Unterm Strich|Unter dem Strich|Kurz gesagt|Im Klartext|"
             r"(?:Das |Unser |Mein )?(?:Ergebnis|Fazit|Gesamturteil|Urteil)|"
             r"Die (?:gute|schlechte|kurze) (?:Nachricht|Antwort|Fassung|Version)|"
             r"Der (?:Haken|Clou|Punkt)|Die Folge|Die Konsequenz|Die Lehre)\s*:?$", I),
}
CLOSER_HEADING = {
    "en": rx(r"^(?:\d+[.)]?\s*)?(?:Conclusions?|Final thoughts|Closing thoughts|Key takeaways|"
             r"Takeaways|Wrapping up|Summary|In summary|The bottom line|Bottom line|To sum up|"
             r"Looking ahead|What['’]s next)\b", I),
    "de": rx(r"^(?:\d+[.)]?\s*)?(?:Fazit|Zusammenfassung|Schlussgedanken|Schlusswort|Ausblick|"
             r"Schlussfolgerung(?:en)?|Das Wichtigste in Kürze|Kernaussagen|"
             r"Auf den Punkt gebracht)\b", I),
}

CONNECTORS = {
    # English: the linking-adverbial list used for the provisional human bands.
    "en": ["however", "moreover", "furthermore", "additionally", "in addition", "therefore",
           "thus", "hence", "consequently", "nevertheless", "nonetheless", "overall",
           "similarly", "indeed", "instead", "meanwhile", "for example", "for instance",
           "in contrast", "on the other hand", "as a result", "in fact", "specifically",
           "ultimately", "notably", "importantly", "accordingly", "likewise", "conversely",
           "in conclusion", "in summary", "finally"],
    # German: the connector openers counted in the news and e-mail baselines.
    "de": ["zudem", "außerdem", "ausserdem", "darüber hinaus", "zusätzlich", "ferner", "somit",
           "daher", "deshalb", "dennoch", "jedoch", "allerdings", "insgesamt", "letztlich",
           "schließlich", "schliesslich", "gleichzeitig", "dadurch", "trotzdem"],
}
INITIAL_CONJ = {"en": {"and", "but", "so", "yet", "or"},
                "de": {"und", "aber", "doch", "denn"}}

REPORTING = {
    "en": rx(r"\b(?:said|says|say|told|wrote|writes|asked|replied|added)\b", I),
    "de": rx(r"\b(?:sagte[n]?|sagt|sagen|schrieb(?:en)?|schreibt|meinte[n]?|meint|erklärte[n]?|"
             r"erklärt|heißt es|hieß es)\b|\bteilt(?:e|en)?\b[^.!?;]{0,60}?\bmit\b", I, de=True),
}
CONTRACTION_RE = rx(r"\b[^\W\d_]+(?:n['’]t|['’](?:m|re|ve|ll|d))\b", I)
CONTRACTION_S_RE = rx(r"\b(?:it|that|there|here|what|he|she|let|who|where|how)['’]s\b", I)
FIRST_SG = {"en": {"i", "me", "my", "mine", "myself"},
            "de": {"ich", "mich", "mir", "mein", "meine", "meinen", "meinem", "meiner", "meines"}}
FIRST_PL = {"en": {"we", "us", "our", "ours", "ourselves"},
            "de": {"wir", "uns", "unser", "unsere", "unseren", "unserem", "unserer", "unseres"}}
PARTICLES_DE = ("ja", "doch", "eben", "halt", "wohl", "mal", "eigentlich", "schon")
ART_PRON_DE = frozenset("""der die das den dem des ein eine einer einem einen er sie es wir ich
ihr du man dies diese dieser dieses diesem diesen mein meine unser unsere sein seine ihre
jede jeder jedes alle viele einige manche beide kein keine""".split())

CALQUES_DE = rx(
    r"\bam Ende des Tages\b|"
    r"\bauf (?:einer )?(?:täglicher|täglichen|regelmäßiger|regelmäßigen|wöchentlicher|"
    r"wöchentlichen|monatlicher|monatlichen|jährlicher|jährlichen) Basis\b|"
    r"\badressier(?:t|en|te|ten) (?:das|die|dieses|diese|ein|eine|den|unsere|Ihre)\b|"
    r"\b(?:Problem|Thema|Frage|Herausforderung|Bedenken)\w* (?:zu )?adressier\w+|"
    r"\b(?:findet|erreicht) (?:Sie|dich|euch) (?:gut|wohlauf)\b|"
    r"\b[Dd]as ist,? warum\b|"
    r"\bmach(?:t|en) (?:einen|den) (?:großen |echten |entscheidenden )?Unterschied\b|"
    r"\bin (?:keiner|einer) Weise,? Form oder\b", I, de=True)
IN_YEAR_DE = rx(r"\b[Ii]n ((?:19|20)\d{2})\b(?![.,]\d)(?!\s+[A-ZÄÖÜ][a-zäöüß])")
GENITIVE_APOS_DE = rx(r"\b(?!(?:Geht|Gibt|Wie|Wenn|Ist|War|Hat|Mach|Nimm|Sag|Ob|Was|So|Wo)['’]s)"
                      r"[A-ZÄÖÜ][a-zäöüß]{2,}['’]s\b(?=\s+[A-ZÄÖÜ])")
EN_OPEN_QUOTE_RE = rx(r"(?:^|[\s(\[])“(?=\w)|”")
DE_FUNC_TITLECASE = frozenset("""Und Oder Für Mit Von Der Die Das Den Dem Des Ein Eine Im In Auf
Zu Zum Zur Bei Ist Sind Wie Was Warum Wir Nicht Auch Aus Nach Über Unter Um An Am Als Wird
Werden Hat Haben Kann Können Mehr Ohne Durch Gegen Vor Bis Wenn Weil Dass Aber""".split())

PLACEHOLDER_RE = tc.PLACEHOLDER_RE
EMOJI_RE = rx("[\U0001F300-\U0001FAFF\U0001F1E6-\U0001F1FF\u2600-\u27BF\u2B50\u2B55"
              "\u2705\u274C\u2B06\u2B07\u27A1\u2194-\u21AA\u23E9-\u23FA]")

LABEL_WORDS = frozenset("""note example tip warning source figure table subject re to from date ps
hinweis beispiel quelle betreff tipp achtung stand anmerkung p.s update nb caution info
definition todo frage antwort question answer step schritt option variante""".split())
# Square brackets that are not placeholders in human text (calibration run,
# November 2026: 1,004 of 1,004 "placeholder" hits in the English academic
# reference texts were citation pointers).
_PH_YEAR = rx(r"(?<![\d.,])(?:1[5-9]|20)\d{2}[a-z]?(?![\d.,]\d)")
_PH_KEY = rx(r"^[A-Za-z][\w+.&-]*\d[\w.-]*$")          # [hixson2000] [Cru13] [RFC2119]
_PH_REF = rx(r"^(?:Nr|No|S|p|pp|Abs|Art|Kap|ch|sec|fig|Abb|Tab|vol|Bd|Rz|Rn|Ziff)\.?\s*\d|^§|"
             r"\bSR\s+\d|^\d[\d.,;:\s\u2013-]*[A-Za-z]?$|"
             r"^[-+]?\w{1,3}\s*[,;]\s*[-+]?\w{1,3}$", I)
_PH_EDITORIAL = ("sic", "citation needed", "emphasis added", "emphasis mine",
                 "emphasis in original", "my emphasis", "hervorhebung im original",
                 "hervorhebung durch", "hervorhebung d.", "anm. d.", "anmerkung d")


def _inside_quotation(text, pos):
    """Is position pos inside a quotation that opened earlier in the block?"""
    head = text[:pos]
    if head.count('"') % 2 == 1:
        return True
    pairs = [("\u201c", "\u201d"), ("\u201e", "\u201c")]
    g = re.search("[\u00ab\u00bb]", text)
    if g:                                          # «...» or »...«: the first one opens
        pairs.append(("\u00ab", "\u00bb") if g.group(0) == "\u00ab" else ("\u00bb", "\u00ab"))
    for op, cl in pairs:
        a = head.rfind(op)
        if a >= 0 and head.rfind(cl) < a and cl in text[pos:]:
            return True
    return False


def _placeholder_ok(block, m):
    """False for a bracket that is a citation, an editorial mark, a
    reference or an interval rather than a blank to fill in."""
    s = m.group(0)
    if not s.startswith("[") or s.startswith("[["):
        return True
    inner = s[1:-1].strip()
    if not inner.strip(".\u2026 " + tc.PLACEHOLDER_CHAR):
        return False                               # [...] […] or a removed URL
    text = block.text
    before = text[m.start() - 1] if m.start() > 0 else " "
    after = text[m.end()] if m.end() < len(text) else " "
    if before.isalnum() or (after.isalpha() and len(inner) <= 3):
        return False                               # "[i]n", "gemeinsame[n]", "items[:n]"
    if _inside_quotation(text, m.start()) and before not in "\"\u201c\u201e\u00ab\u00bb\u2018'":
        return False                               # an editor's insertion in quoted words
    low = inner.lower()
    if low.startswith(_PH_EDITORIAL):
        return False                               # [sic], [emphasis added]
    if _PH_YEAR.search(inner) or re.search(r"\bet al\b", inner):
        return False                               # [Smith 2010], [Lee et al.]
    if all(_PH_KEY.match(part) for part in re.split(r"\s*[,;]\s*", inner)):
        return False                               # citation keys
    if _PH_REF.search(inner):
        return False                               # [Nr. 36], [0,T], [235.1]
    return True


# ---------------------------------------------------------------------------
# Checks added on 30 November 2026 (close reading of the 64 drafts)
# ---------------------------------------------------------------------------

# counted announcer: "Three factors explain this." / «Drei Gründe sprechen dafür.»
_ANN_NUM = {
    "en": r"(?:two|three|four|five|six|seven|eight|nine|ten|[2-9]|1[0-2])",
    "de": r"(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|[2-9]|1[0-2])",
}
# announcers without a number ("Several limitations should be acknowledged.")
_ANN_VAGUE = {
    "en": r"(?:several|a number of|multiple)",
    "de": r"(?:mehrere|einige)",
}
_ANN_NOUN = {
    "en": (r"reasons|factors|things|points|steps|ways|lessons|questions|issues|problems|options|"
           r"limitations|contributions|findings|changes|areas|aspects|elements|parts|types|kinds|"
           r"categories|conditions|considerations|caveats|risks|advantages|benefits|drawbacks|"
           r"implications|conclusions|observations|features|principles|goals|aims|objectives|"
           r"priorities|measures|actions|recommendations|criteria|causes|explanations|"
           r"mechanisms|developments|trends|themes|patterns|differences|constraints|challenges|"
           r"hypotheses|takeaways|approaches|strategies|scenarios|possibilities|alternatives|"
           r"components|dimensions|stages|phases|arguments|objections|concerns|shortcomings|"
           r"strengths|weaknesses|insights|rules|requirements|tasks|topics|forces|drivers|"
           r"obstacles|barriers|ideas|mistakes|tips|habits|signs|purposes|assumptions|"
           r"consequences|outcomes|implications|caveats|remarks|comments|proposals|"
           r"suggestions|answers|respects|grounds|fronts|directions|threads|strands"),
    "de": (r"gründe|ursachen|punkte|faktoren|dinge|aspekte|fragen|ziele|schritte|lektionen|"
           r"erkenntnisse|einschränkungen|bedingungen|optionen|varianten|möglichkeiten|"
           r"maßnahmen|vorteile|nachteile|risiken|beiträge|befunde|entwicklungen|probleme|"
           r"themen|bereiche|ebenen|annahmen|hypothesen|kriterien|empfehlungen|prioritäten|"
           r"lehren|beobachtungen|folgerungen|schlüsse|phasen|stufen|arten|typen|kategorien|"
           r"argumente|einwände|herausforderungen|handlungsfelder|szenarien|ansätze|wege|"
           r"sachen|voraussetzungen|anforderungen|aufgaben|stärken|schwächen|limitationen|"
           r"grenzen|konsequenzen|folgen|säulen|bausteine|elemente|komponenten|dimensionen|"
           r"felder|regeln|tipps|fehler|überlegungen|thesen|forderungen|vorschläge|"
           r"alternativen|lösungen|hinweise|neuerungen|änderungen|trends|unterschiede|"
           r"hinsichten|richtungen|stränge|anmerkungen|bemerkungen|antworten"),
}
_ANN_DEFINITE = {
    "en": frozenset("""the these those both all its their our his her my your which other same
first last next previous past of than only another every each least most nearly almost about
over under some any no or to second third fourth""".split()),
    "de": frozenset("""der die das den dem des diese diesen dieser diesem beide beiden alle allen
ersten letzten nächsten seine seinen ihre ihren unsere unseren meine meinen jene jenen dessen
deren anderen andere als nur etwa rund knapp mindestens höchstens über unter fast kein keine
keinen aus zweiten dritten vierten oder bis""".split()),
}
# German compounds: only with a head that keeps the noun abstract ("Teilfragen",
# "Hauptgründe"); an open prefix would let in "Prozentpunkte", "Radwege", "Karten"
_ANN_PREFIX_DE = (r"haupt|teil|kern|einzel|schlüssel|forschungs|leit|grund|unter|erfolgs|"
                  r"einfluss|risiko|kritik|diskussions|handlungs|themen|problem|arbeits|"
                  r"zwischen|schwer|gesichts|ausgangs|lern|eck|stand|kosten|qualitäts")
ANNOUNCER_RE = {
    "en": rx(r"(?<![\w.,:'’-])(" + _ANN_NUM["en"] + "|" + _ANN_VAGUE["en"] + r")\s+"
             r"((?:[\w'’-]+\s+){0,2}?)(" + _ANN_NOUN["en"] + r")\b(?!-)", I),
    "de": rx(r"(?<![\w.,:'’-])(" + _ANN_NUM["de"] + "|" + _ANN_VAGUE["de"] + r")\s+"
             r"((?:[\w-]+\s+){0,2}?)"
             r"((?:" + _ANN_PREFIX_DE + r")?(?:" + _ANN_NOUN["de"] + r")n?)\b(?!-)", I, de=True),
}
ANNOUNCER_MAX_WORDS = 14       # an announcer is a short sentence ...
ANNOUNCER_MAX_AFTER = 6        # ... that ends soon after the counted noun
_ANN_SUBORD = {
    "en": frozenset("if when whenever although though while because since unless once".split()),
    "de": frozenset("""falls wenn ob da weil obwohl während nachdem bevor sobald sofern
solange""".split()),
}
_ANN_INLINE = {
    "en": rx(r"\s*,?\s*(?:including|such as|like|namely|e\.g\.|i\.e\.)", I),
    "de": rx(r"\s*,?\s*(?:wie|darunter|etwa|nämlich|z\.\s?B\.|beispielsweise|zum Beispiel)\b", I),
}
_ANN_VAGUE_RE = {"en": rx(r"^" + _ANN_VAGUE["en"] + r"$", I),
                 "de": rx(r"^" + _ANN_VAGUE["de"] + r"$", I)}
# "Punkte" as a score: league tables and marks, not points of an argument
_ANN_SCORE_DE = rx(r"\b(?:Rückstand|Vorsprung|Tabelle|Tabellen\w+|Zähler[n]?|Rang|Spieltag|Sieg|"
                   r"Siege[n]?|Remis|Niederlage[n]?|Liga|Meister\w*|Note[n]?|ECTS|Prozent)\b|"
                   r"\d:\d")

# ordinal chain: First / Second / Third / Finally; Erstens / Zweitens; Zum einen / Zum anderen
_ORD_END = 99
ORDINAL_OPENER = {
    "en": [
        (rx(r"^(?:First(?:ly)?|First of all|In the first place)(?=\s*[,:])|^Firstly\b|"
            r"^The first\b(?!\s+(?:time|half|quarter|year|day|week|month|step is|thing)\b)"), 1),
        (rx(r"^Second(?:ly)?(?=\s*[,:])|^Secondly\b|^The second\b(?!\s+(?:half|quarter|time)\b)"),
         2),
        (rx(r"^Third(?:ly)?(?=\s*[,:])|^Thirdly\b|^The third\b(?!\s+quarter\b)"), 3),
        (rx(r"^Fourth(?:ly)?(?=\s*[,:])|^Fourthly\b|^The fourth\b(?!\s+quarter\b)"), 4),
        (rx(r"^Fifth(?:ly)?(?=\s*[,:])|^The fifth\b"), 5),
        (rx(r"^Sixth(?:ly)?(?=\s*[,:])|^The sixth\b"), 6),
        (rx(r"^(?:Finally|Lastly|Last)(?=\s*[,:])|^The (?:last|final)\b(?!\s+(?:time|year|"
            r"quarter|day|week|month|decade|few)\b)"), _ORD_END),
    ],
    "de": [
        (rx(r"^Erstens\b|^Zum einen\b|^Zum Ersten\b"), 1),
        (rx(r"^Zweitens\b|^Zum anderen\b|^Zum Zweiten\b"), 2),
        (rx(r"^Drittens\b|^Zum Dritten\b"), 3),
        (rx(r"^Viertens\b"), 4),
        (rx(r"^Fünftens\b"), 5),
        (rx(r"^Sechstens\b"), 6),
        (rx(r"^(?:Schließlich|Letztens)\b", 0, de=True), _ORD_END),
    ],
}
ORDINAL_MAX_GAP = 12           # sentences between two members of one chain

# ", which + verb" tail that appends a consequence or an evaluation (English).
# Matched by form: a closed verb list and a clause that runs to the end of the
# sentence.  A relative clause that only identifies ("the VPN, which is slow")
# is kept out as far as the verb list allows.
_WHICH_VERBS = (
    r"means|meant|makes|made|explains|explained|suggests|suggested|indicates|indicated|"
    r"implies|implied|highlights|highlighted|underscores|underscored|underlines|reflects|"
    r"illustrates|demonstrates|confirms|points to|pointed to|leads to|led to|results in|"
    r"resulted in|allowed|allows (?:us|them|it|for)|enables|enabled|gives|helps|helped|keeps|"
    r"kept|leaves|left|puts|raises|raised|reduces|reduced|increases|increased|limits|limited|"
    r"matters|adds to|added to|saves|saved|strengthens|weakens|undermines|complicates|"
    r"simplifies|ensures|prevents|prevented|forces|forced|risks|speaks to|accounts for|"
    r"translates (?:in)?to|amounts to|comes (?:down )?to|works out|adds up|pushes|pushed|"
    r"slows|slowed|frees|freed|hurts|hurt|threatens|narrows|widens|compounds|erodes|masks|"
    r"distorts|offsets|justifies|warrants|deserves|proves|proved|signals|signalled|signaled|"
    r"offers")
_WHICH_MODAL_VERBS = (
    r"mean|make|explain|suggest|imply|leave|reduce|increase|limit|help|risk|undermine|weaken|"
    r"strengthen|complicate|simplify|justify|warrant|matter|account for|translate (?:in)?to|"
    r"amount to|free|hurt|threaten|signal")
WHICH_RIDER_RE = rx(
    r",\s+which\s+(?:(?:in turn|also|then|often|alone|itself|again|still|only|at least|"
    r"\w+ly)\s+)?(?:(?:is|was)\s+(?:(?:partly|exactly|precisely|also|probably|presumably|"
    r"largely|perhaps)\s+)?(?:why|because|the reason|a sign|an indication|evidence|"
    r"consistent with|in line with|worth|no (?:small|surprise)|"
    r"(?:a|an)\s+(?:\w+\s+)?(?:sign|signal|reminder|problem|concern|risk|reason|"
    r"advantage|benefit|limitation|weakness|strength|improvement|increase|decrease|result|"
    r"mistake|shame|pity|relief|start|step|change|difference))\b|"
    r"(?:(?:would|could|may|might|should|can|will|did|does)\s+(?:not\s+)?(?:\w+ly\s+)?"
    r"(?:" + _WHICH_MODAL_VERBS + r")\b)|"
    r"(?:" + _WHICH_VERBS + r")\b)", I)
_WHICH_MAIN_VERB = rx(r"^\s*(?:is|are|was|were|has|have|had|will|would|can|could|may|might|must|"
                      r"should|do|does|did|[a-z]+ed)\b")
# an antecedent that was just named ("... (ISS), which", "... ProQuest, which") makes the
# clause a description of that thing, not a comment on the sentence
_WHICH_NAMED_ANTECEDENT = rx(r"(?:[)\]]|\b[A-Z][\w&.-]*)\s*$")

# hedges about facts the author of a paper or report must know
# Two classes.  "study_fact": a hedge on a step of the author's own work ("(if it was
# carried out)", "presumably measured"); none occurred in 2,372 human reference texts.
# "generic_qualifier": "(if any)", "(if applicable)"; these are ordinary qualifiers in
# human text (4 hits in 2,372 texts, none about the author's own facts), so they are listed
# and never raised to "act on sight".
OWN_FACT_HEDGE = {
    "en": [
        ("study_fact", rx(
            r"\(if (?:it|this|one|they|that) (?:was|were|is|are) (?:carried out|conducted|"
            r"performed|done|used|applied|measured|collected|recorded|reported|undertaken)\)|"
            r"\(if (?:carried out|conducted|performed|undertaken|measured|recorded)\)|"
            r"\bpresumably\s+(?:(?:was|were|been|be)\s+)?(?:measured|used|conducted|"
            r"collected|assessed|carried out|performed|recorded|administered|recruited|"
            r"assigned|randomi[sz]ed)\b|"
            r"\b(?:was|were)\s+presumably\s+(?:measured|used|conducted|collected|assessed|"
            r"carried out|performed|recorded|administered|recruited|assigned|randomi[sz]ed)\b",
            I)),
        ("generic_qualifier", rx(
            r"\((?:if any|if applicable|where relevant|where applicable|if relevant|"
            r"if available|if known|if used|if applied)\)", I)),
    ],
    "de": [
        ("study_fact", rx(
            r"\((?:sofern|falls|soweit|wenn)\s+(?:überhaupt\s+)?(?:vorgenommen|erfolgt|"
            r"durchgeführt|erhoben|gemessen|angewendet|eingesetzt)\)|"
            r"\bvermutlich\b[^.!?;:()]{0,80}?\b(?:gemessen|erhoben|durchgeführt|erfasst|"
            r"eingesetzt|verwendet|rekrutiert|randomisiert|zugeteilt)\b", I)),
        ("generic_qualifier", rx(
            r"\((?:sofern|falls|soweit|wenn)\s+(?:überhaupt\s+)?(?:vorhanden|zutreffend|"
            r"relevant|bekannt|verfügbar|gegeben|nötig|erforderlich)\)", I)),
    ],
}

# e-mail: markdown that would arrive as literal characters in a plain-text mail
EMAIL_MD = [
    ("bold_subject_label", rx(r"^\s*(?:\*\*|__)\s*(?:Subject|Betreff|Re|AW)\b\s*:?\s*"
                              r"(?:(?:\*\*|__)|[^*_\n]*(?:\*\*|__))", I)),
    ("heading", rx(r"^\s{0,3}#{1,6}\s+\S")),
    ("bold", rx(r"(\*\*|__)(?!\s)[^*_\n]+?(?<!\s)\1")),
    ("bullet", rx(r"^\s*[*+]\s+\S")),
]

# quotation-mark systems (double marks only; single marks cannot be told from
# apostrophes).  Each: (name, regex for one complete pair)
QUOTE_SYSTEMS = [
    ("straight \"…\"", rx(r'(?<![\w=])"(?=\S)[^"\n]{1,300}?(?<=\S)"(?!\w)')),
    ("English “…”", rx(r"(?:^|(?<=[\s(\[—–]))“[^“”„\n]{1,300}?”", M)),
    ("German „…“", rx(r"„[^„“”\n]{1,300}?[“”]")),
    ("guillemets «…»", rx(r"«[^«»\n]{1,300}»")),
    ("reversed guillemets »…«", rx(r"»[^«»\n]{1,300}«")),
]
_GUILLEMET_NAMES = ("guillemets «…»", "reversed guillemets »…«")

# Swiss consistency hints (query the writer; do not convert)
EURO_AMOUNT_RE = rx(r"(?:€|\bEUR\b)\s?\d[\d'’.,  ]*|\d[\d'’.,  ]*\s?"
                    r"(?:(?:Mio\.?|Mrd\.?|Millionen|Milliarden|Tausend)\s+)?(?:€|EUR\b|Euros?\b)")
APOS_THOUSANDS_RE = rx(r"(?<![\w'’])\d{1,3}(?:['’]\d{3})+(?!\d)")
SWISS_CLOSING_RE = rx(r"^\s*(?:Mit\s+)?(?:[Ff]reundliche[nr]?|[Bb]este[nr]?|[Hh]erzliche[nr]?|"
                      r"[Ll]iebe[nr]?|[Vv]iele)\s+Grüsse[n]?\b", M)
SALUTATION_COMMA_RE = rx(r"^\s*(?:Sehr geehrte[rs]?|Liebe[rs]?|Hallo|Guten (?:Tag|Morgen|Abend)|"
                         r"Grüezi|Hoi|Geschätzte[rs]?)\b(?!\s+Gr[uü])[^\n]{0,60}?,\s*$", M)

# era labels of patterns.json (entry field era_label)
LEX_CURRENT_ERA = "2026-11"
LEX_ERA_NOTE = {
    "2023-2024": "words of 2023-2024 chat models; almost absent from current Claude drafts and "
                 "ordinary in human government and academic prose. A band status here says the "
                 "text is unusual for its kind, not that it is recent machine text",
    "2025-2026": "habits of 2025 to mid-2026 models and of other vendors' models (German: one "
                 "small GPT model continuing news articles); they describe other and older models",
    "2026-11": "measured on the four Claude models of November 2026; ordinary words, so read "
               "the density of the group, never a single hit",
}

LIST_EVEN_LOOK = 0.15          # coefficient of variation below which a list is "a place to look"
LIST_MIN_ITEMS = 3
LIST_MIN_MEAN_WORDS = 8
RESTATE_MIN = 3                # a figure stated this many times or more
# In a short report, several figures stated twice are the same habit: at the
# drafts' length 3-4% of human reports state two or more figures twice, and
# all eight quarterly summaries among the drafts state three to five twice.
RESTATE_LOOK_TWICE = 3
RESTATE_LOOK_WORDS = 1500
SHORT_HEAD_MAX_WORDS = 9
SHORT_HEAD_MAX_RATIO = 0.6

_ANN_MID_STOP = {
    "en": frozenset("""of the and or to in for with a an that which is are was were per times
more than these those its their our two three four five six seven eight nine ten""".split()),
    "de": frozenset("""der die das den dem des und oder bis von für mit in im zu ist sind war je
pro mal als dieser diese aus zwei drei vier fünf sechs sieben acht neun zehn""".split()),
}

COLON_LEAD = {
    "en": rx(r"^(?:The|This|That|Here(?:['’]s| is)?|One|My|Our|Its|Their|What|And|But|So|In short|"
             r"Put simply|Translation|Bottom line|Result|Net effect|Upshot|Verdict|Meaning)\b"),
    "de": rx(r"^(?:Der|Die|Das|Hier|Ein|Eine|Mein|Unser|Kurz gesagt|Kurz|Heißt|Das heißt|"
             r"Anders gesagt|Ergebnis|Fazit|Mit anderen Worten|Und|Aber|Doch|Sprich|Sein|Ihr|Was|"
             r"Unterm Strich|Bedeutet|Soll heißen|Im Klartext|Konkret)\b", 0, de=True),
}
# what follows the colon is not a payoff: quoted speech or the first item of a list
_COLON_NOT_PAYOFF = rx(r"^(?:[\"“„«»‚‘]|\(?(?:\d{1,2}|[a-zA-Z]|[ivx]{1,4})[.)]\s|[•\u2013\u2014*-]\s)")
_COLON_LIST_LEAD = {
    "en": rx(r"\b(?:includes?|including|are|were|to|thus|follows|following|e\.g\.|example|"
             r"examples)\s*$", I),
    "de": rx(r"\b(?:sind|waren|umfasst|umfassen|gehören|zählen|lauten|lautet|schreibt|"
             r"schrieb|sagt|sagte|heißt es|fest|weiter|Beispiele?|angeht|betrifft|anbelangt)"
             r"\s*$", I, de=True),
}
SECOND_PERSON = {
    "en": rx(r"\b(?:you|your|yours|we|us|i|me)\b", I),
    "de": rx(r"\b(?:du|dich|dir|dein\w*|ihr|euch|euer\w*|Sie|Ihnen|Ihre?\w*|wir|uns|ich|mir|"
             r"mich)\b"),
}

# clause signals: a list item that contains one of these is a clause, not an item
_CLAUSE_SIG = {
    "en": frozenset("""i he she it we they you who whom which that when if because although
though while where whereas since unless until is are was were be been has have had will
would can could should may might must do does did not but so then however there this""".split()),
    "de": frozenset("""ich er sie es wir ihr man dass weil wenn ob als wie was wer wo obwohl
während nachdem bevor falls sobald damit ist sind war waren hat haben hatte wird werden
wurde kann können muss müssen soll sollen will wollen nicht aber doch denn sondern zu um
sich dies welche welcher welches deren dessen uns mir dir mich dich euch ihnen ihm
ihn""".split()),
}
_INTRO = {
    "en": frozenset("""in on at for after before when if as while since during with without by
from to however moreover furthermore because although though unless until once given
despite under over through throughout across among within beyond besides instead
whether whereas""".split()),
    # German: a sentence-initial prepositional phrase takes no comma, so only
    # subordinators mark an opener that is not a list item
    "de": frozenset("""wenn als weil da obwohl während nachdem bevor falls sobald um ob dass
wie wer was seit bis indem sofern soweit solange""".split()),
}
_TEMPORAL = {
    "en": frozenset("""year years month months week weeks day days today yesterday tomorrow now
then later recently currently meanwhile afterwards last next this""".split()),
    "de": frozenset("""jahr jahren jahres monat monaten woche wochen tag tagen heute gestern morgen
inzwischen derzeit aktuell zuletzt später letztes letzten nächstes nächsten dieses
diesen""".split()),
}
# a list of subject areas inside the name of an office is a name, not a triad
_INSTITUTION = {
    "en": rx(r"\b(?:Department|Ministry|Minister|Secretary|Office|Committee|Subcommittee|Bureau|"
             r"Institute|Institutes|Center|Centre|School|Faculty|Agency|Commission|Board|"
             r"Council|Division|Directorate)\s+(?:of|for|on)\s+[^.;:()]*$"),
    "de": rx(r"\b(?:Ministerium|Bundesministerium|Staatsministerium|Bundesamt|Landesamt|Amt|"
             r"Departement|Senatsverwaltung|Ministerin|Minister|Senatorin|Senator|Ausschuss|"
             r"Institut|Zentrum|Kommission|Direktion|Staatssekretariat|Referat|Dezernat|"
             r"Fakultät|Lehrstuhl|Professur|Fachbereich|Behörde|Gesellschaft|Verband)\s+"
             r"(?:für|der|des)\s+[^.;:()]*$"),
}
_DET_DE = frozenset("""der die das den dem des ein eine einen einem einer eines mein meine
unser unsere sein seine ihr ihre kein keine dein deine deinen deinem euer eure diese dieser
dieses diesen diesem jede jeder jedes""".split())
_COORD = {"en": rx(r"\b(and|or)\b", I), "de": rx(r"\b(und|oder|sowie)\b", I)}
_WORD_RE = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*")


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def excerpt(text, start, end, ctx=28, maxlen=120):
    a = max(0, start - ctx)
    b = min(len(text), end + ctx)
    while a > 0 and a < start and not text[a - 1].isspace():
        a += 1
    while b < len(text) and b > end and not text[b].isspace():
        b -= 1
    if end - start > maxlen:
        mid = text[start:start + maxlen - 1] + "…"
        s = text[a:start] + "{" + mid + "}"
    else:
        s = text[a:start] + "{" + text[start:end] + "}" + text[end:b]
    s = re.sub(r"\s+", " ", s).strip()
    return ("…" if a > 0 else "") + s + ("…" if b < len(text) else "")


def mkspan(block, start, end, sub=None):
    while end > start and block.text[end - 1].isspace():
        end -= 1
    d = {"line": block.line_at(start), "match": re.sub(r"\s+", " ", block.text[start:end]).strip(),
         "text": excerpt(block.text, start, end)}
    if sub:
        d["sub"] = sub
    d["_k"] = (id(block), start, end)
    return d


def dedupe(spans):
    """Drop spans that overlap an earlier span in the same block."""
    kept = []
    seen = {}
    for s in spans:
        bid, a, b = s["_k"]
        clash = False
        for (a2, b2) in seen.get(bid, ()):
            if a < b2 and a2 < b:
                clash = True
                break
        if not clash:
            seen.setdefault(bid, []).append((a, b))
            kept.append(s)
    return kept


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def pstdev(xs):
    if len(xs) < 2:
        return None
    mu = sum(xs) / len(xs)
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))


def mtld(tokens, threshold=0.72):
    """Measure of Textual Lexical Diversity (McCarthy & Jarvis), mean of the
    forward and backward pass.  Tokens are lower-cased surface forms."""
    def one(toks):
        factors = 0.0
        types = set()
        count = 0
        for t in toks:
            count += 1
            types.add(t)
            if len(types) / count <= threshold:
                factors += 1
                types = set()
                count = 0
        if count:
            ttr = len(types) / count
            factors += (1 - ttr) / (1 - threshold)
        return len(toks) / factors if factors > 0 else None
    f = one(tokens)
    b = one(tokens[::-1])
    if f is None or b is None:
        return None
    return (f + b) / 2.0


def mattr(tokens, window=50):
    if len(tokens) < window:
        return None
    counts = {}
    for t in tokens[:window]:
        counts[t] = counts.get(t, 0) + 1
    total = len(counts) / window
    n = 1
    for i in range(window, len(tokens)):
        old = tokens[i - window]
        counts[old] -= 1
        if counts[old] == 0:
            del counts[old]
        new = tokens[i]
        counts[new] = counts.get(new, 0) + 1
        total += len(counts) / window
        n += 1
    return total / n


# ---------------------------------------------------------------------------
# Lists of three
# ---------------------------------------------------------------------------

def _words(s):
    return _WORD_RE.findall(s)


_PREP = {
    "en": frozenset("""of in on at for with to by from as like such including especially
particularly notably plus per via than about into onto over under between among against
during through around across within without after before behind beyond near toward towards
upon along amid despite except inside outside since until throughout versus""".split()),
    "de": frozenset("""in im am an auf aus bei mit nach von vom zu zum zur für über unter durch
ohne gegen bis wie etwa beispielsweise insbesondere inklusive pro per als seit vor
zwischen neben""".split()),
}
_EN_DETS = frozenset("""the a an our their its his her your my this that these those some any
each every more less""".split())
# a comma-delimited stretch that is an aside or an opener, never a list item
_ASIDE = frozenset("""however though therefore moreover furthermore instead then too also indeed
thus hence in turn for example for instance of course in fact in particular first second
third fourth finally lastly next additionally similarly overall today now here yes no well
still otherwise meanwhile jedoch allerdings dagegen hingegen zum beispiel etwa nämlich
übrigens erstens zweitens drittens zudem außerdem ausserdem schließlich schliesslich
zunächst dann heute hier ja nein kurz insgesamt""".split())
_SUBJ_PRON = frozenset("i we you he she it they this that there everyone nobody".split())
_SUBORD = frozenset("""which who whom that when if because although though while where whereas
but so dass weil wenn ob obwohl während was wer wo die der das den dem""".split())


def _item_ok(words, lang, maxw=4):
    """Can this comma-delimited stretch be one item of a short list?"""
    if not (1 <= len(words) <= maxw):
        return False
    lows = [w.lower() for w in words]
    if any(w in _CLAUSE_SIG[lang] for w in lows):
        return False
    if all(w[0].isdigit() for w in words):
        return False
    prep = _PREP[lang]
    if lows[0] in prep:
        return False                       # a prepositional phrase, not an item
    if lang == "en" and len(lows) >= 2 and lows[0].endswith("ing") and \
            (lows[1] in prep or lows[1] in _EN_DETS):
        return False                       # ", depending on the provider and tier"
    if len(lows) >= 3 and any(w in prep and w not in ("of", "von") for w in lows[1:]):
        return False
    return True


def _segments(sent):
    """Split a sentence at commas and stronger breaks.  Each segment is
    (start, end, comma_before): comma_before says that the delimiter in
    front of it is a plain comma (the only delimiter that chains list items)."""
    segs = []
    pos = 0
    comma = False
    for m in re.finditer(r",(?!\d)|(?<!\d):(?!\d)|:(?=\s)|[;\u2014\u2013()]|\s-\s", sent):
        segs.append((pos, m.start(), comma))
        comma = m.group(0) == ","
        pos = m.end()
    segs.append((pos, len(sent), comma))
    return segs


def find_triads(sent, lang, long_items=False):
    """Offsets (start, end) of lists of exactly three items in one sentence.

    Default: "A, B and C" / "A, B, and C" with items of one to four words
    (noun and adjective triads).  long_items=True (English only): the looser
    "..., B, and C" where B is a phrase of three to ten words."""
    if long_items:
        return _find_triads_long_en(sent)
    out = []
    segs = _segments(sent)
    coord = _COORD[lang]
    maxw = 4
    for k in range(1, len(segs)):
        s, e, comma_before = segs[k]
        if not comma_before:
            continue
        seg = sent[s:e]
        m = coord.search(seg)
        if not m:
            continue
        b_same = _words(seg[:m.start()])
        after = seg[m.end():]
        cwords = _words(after)
        if not cwords:
            continue
        c0 = re.split(r"['\u2019]", cwords[0].lower())[0]
        if c0 in _CLAUSE_SIG[lang] or c0 in _PREP[lang]:
            continue                           # "..., let me know and we'll ..."
        oxford = not b_same                    # ", and C"
        if not oxford and not _item_ok(b_same, lang, maxw):
            continue
        if lang == "en" and b_same and len(b_same) >= 2 and b_same[0].lower().endswith("ing") \
                and cwords[0].lower().endswith("ing"):
            continue                           # ", extending our range and giving ..."
        # whole comma-delimited items in front of segment k
        j = k - 1
        mids = 0
        bwords = b_same
        while j >= 1 and segs[j][2]:
            w = _words(sent[segs[j][0]:segs[j][1]])
            if not _item_ok(w, lang, maxw):
                break
            if mids == 0 and oxford:
                bwords = w
            mids += 1
            j -= 1
        if oxford and mids == 0:
            continue                           # "A, and C" is a pair
        head = j
        hs, he, _cb = segs[head]
        hwords = _words(sent[hs:he])
        if not hwords:
            continue
        first = hwords[0].lower()
        head_counts = True
        if len(hwords) <= 3 and all(w.lower() in _ASIDE for w in hwords):
            head_counts = False                # "..., however, B and C" / "Third, B and C"
        elif head == 0 and first in _INTRO[lang]:
            # "In 2020, sales and profits rose": the opener is not an item.
            # With an Oxford comma and a long opener the list is inside it
            # ("In tests on Linux, macOS, and Windows, ...").
            head_counts = oxford and len(hwords) > maxw
        elif head == 0 and len(hwords) <= maxw and (
                any(w.lower() in _TEMPORAL[lang] or w[0].isdigit() for w in hwords)
                or (lang == "en" and len(hwords) == 1 and first.endswith("ly"))):
            head_counts = False                # "Last year, ..." / "Fortunately, ..."
        n_items = mids + (0 if oxford else 1) + 1 + (1 if head_counts else 0)
        if n_items != 3:
            continue
        if lang == "de":
            if bwords and bwords[0].lower() in ("der", "die", "das", "den", "dem", "des") \
                    and cwords[0].lower() not in _DET_DE:
                continue                       # probably a relative clause
            if re.search(r"^\s*(?:\S+\s+){0,4}?zu\s+\w+n\b", after) \
                    or re.search(r"^\s*(?:\S+\s+){0,3}?\w+zu\w+e[lr]?n\b", after):
                continue                       # "..., Kosten und Zeit zu sparen"
            if bwords and len(bwords) >= 3 and bwords[0][0].islower() \
                    and bwords[0].lower() not in _DET_DE \
                    and any(w.lower() in _DET_DE or w.lower() in _PREP["de"] for w in bwords[1:]):
                continue                       # verb + object: a clause, see triads_long
            if head_counts and bwords and hwords[-1][0].isupper() != bwords[-1][0].isupper():
                continue                       # noun next to verb/adjective: not parallel
                                               # ("in die ganze Schweiz, sauber verpackt und ...")
        nb = max(1, min(len(bwords), maxw))
        if head_counts:
            a0 = hs + _tail_start(sent[hs:he], nb)
        else:
            a0 = segs[head + 1][0]
        if _INSTITUTION[lang].search(sent[max(0, hs - 2):s]):
            continue                           # "Ministerium für Arbeit, Soziales und Integration"
        cend = s + m.end() + _span_of_words(after, nb)
        out.append((a0 + _lead_ws(sent, a0), cend))
    return out


_SUBORD_OPEN_EN = frozenset("""after although as because before if once since though unless until
when whenever whereas while given""".split())


def _find_triads_long_en(sent):
    out = []
    segs = _segments(sent)
    for k in range(2, len(segs)):
        s, e, comma_before = segs[k]
        if not comma_before or not segs[k - 1][2]:
            continue                           # need ", B, and C"
        seg = sent[s:e]
        m = re.match(r"\s*(?:and|or)\s+", seg, re.I)
        if not m:
            continue
        bw = _words(sent[segs[k - 1][0]:segs[k - 1][1]])
        if not (3 <= len(bw) <= 10) or bw[0].lower() in _SUBORD:
            continue
        hw = _words(sent[segs[k - 2][0]:segs[k - 2][1]])
        if len(hw) < 2:
            continue
        if k - 2 == 0 and hw[0].lower() in _INTRO["en"] and len(hw) <= 4:
            continue
        if k - 2 == 0 and hw[0].lower() in _SUBORD_OPEN_EN:
            continue                           # "After the user follows ..., the map gains ..., and ..."
        if segs[k - 2][2]:                      # a comma in front of the first phrase
            pw = _words(sent[segs[k - 3][0]:segs[k - 3][1]])
            if not (k - 3 == 0 and pw and pw[0].lower() in _INTRO["en"]):
                continue                       # four or more phrases, or unclear
        cw = _words(seg[m.end():])
        if len(cw) < 2:
            continue
        if bw[0].lower() in ("or", "and", "nor"):
            continue
        if bw[0].lower() in _PREP["en"] and cw[0].lower() != bw[0].lower():
            continue                           # ", with fewer ties ..., and research ..."
        if re.split(r"['\u2019]", cw[0].lower())[0] in _SUBJ_PRON and \
                bw[0].lower() not in _EN_DETS and bw[0].lower() not in _SUBJ_PRON \
                and not bw[0][0].isupper():
            continue                           # "..., noun phrase, and it is unclear ..."
        a0 = segs[k - 2][0]
        cend = s + m.end() + _span_of_words(seg[m.end():], 6)
        out.append((a0 + _lead_ws(sent, a0), cend))
    return out


def _lead_ws(s, pos):
    n = 0
    while pos + n < len(s) and s[pos + n].isspace():
        n += 1
    return n


def _tail_start(seg, maxw):
    """Offset in seg where its last maxw words start."""
    ms = list(_WORD_RE.finditer(seg))
    if not ms:
        return 0
    return ms[max(0, len(ms) - maxw)].start()


def _span_of_words(s, maxw):
    """Length of the prefix of s that covers its first maxw words (stopping
    at punctuation)."""
    end = 0
    count = 0
    for m in _WORD_RE.finditer(s):
        if re.search(r"[.,;:!?()—–]", s[end:m.start()]):
            break
        end = m.end()
        count += 1
        if count >= maxw:
            break
    return end


_DE_CONTRACTED = {"am": "an", "im": "in", "ins": "in", "beim": "bei", "zum": "zu", "zur": "zu",
                  "vom": "von", "aufs": "auf"}


_ZU_INF = r"\bzu\s+\w+n\b|\b\w+zu\w+n\b"


def _parallel_de(b0, c0, btext, ctext):
    """Do the second and third stretch open in parallel?  Returns the kind
    of parallelism ('prep', 'zu', 'verb') or None: the same preposition
    twice, two zu-infinitives, or two finite verbs of the same form
    (-t ... -t, -en ... -en)."""
    b, c = b0.lower(), c0.lower()
    if b in _PREP["de"] or b in _DE_CONTRACTED:
        return "prep" if _DE_CONTRACTED.get(b, b) == _DE_CONTRACTED.get(c, c) else None
    if re.search(_ZU_INF, btext) and re.search(_ZU_INF, ctext):
        return "zu"
    if b in _ASIDE or c in _ASIDE or c in _PREP["de"]:
        return None
    for end in ("t", "en", "te", "ten"):
        if b.endswith(end) and c.endswith(end) and len(b) > 3 and len(c) > 3:
            return "verb"
    return None


def find_triads_long_de(sent):
    """German phrase triads: 'A, B und C' where B has 3-10 words and B and C
    open in parallel (two finite verbs of the same form, two zu-infinitives
    or the same preposition).  Looser than find_triads; reported separately."""
    out = []
    parts = [(m.start(), m.end()) for m in re.finditer(r"[^,;:\u2013()]+", sent)]
    for k in range(1, len(parts)):
        s, e = parts[k]
        if sent[parts[k - 1][1]:s].strip() != ",":
            continue
        seg = sent[s:e]
        m = re.search(r"\s(und|oder|sowie)\s", seg)
        if not m:
            continue
        btext, ctext = seg[:m.start()], seg[m.end():]
        bw, cw = _words(btext), _words(ctext)
        if not (3 <= len(bw) <= 10) or not cw:
            continue
        if not bw[0][0].islower() or not cw[0][0].islower():
            continue
        if bw[0].lower() in _CLAUSE_SIG["de"] or bw[0].lower() in _INTRO["de"] \
                or bw[0].lower() in _DET_DE or cw[0].lower() in _CLAUSE_SIG["de"] \
                or cw[0].lower() in _DET_DE:
            continue
        par = _parallel_de(bw[0], cw[0], btext, ctext)
        if not par:
            continue
        htext = sent[parts[k - 1][0]:parts[k - 1][1]]
        if re.search(r"[\"\u201c\u201d\u201e\u00ab\u00bb]", htext + btext):
            continue                           # '"...", sagt X und fügt an': reported speech
        hw = _words(htext)
        if len(hw) < 3:
            continue
        # The stretch in front must be the first ITEM, not the clause that
        # governs a pair (calibration run: half the hits in human text were
        # "X dient dazu, A zu tun und B zu tun" and the like).
        if par == "zu" and not re.search(_ZU_INF, htext):
            continue
        if par == "prep":
            p0 = _DE_CONTRACTED.get(bw[0].lower(), bw[0].lower())
            if not any(_DE_CONTRACTED.get(w.lower(), w.lower()) == p0 for w in hw):
                continue
        if par == "verb" and k - 1 >= 1 and hw[0][0].islower() \
                and sent[parts[k - 2][1]:parts[k - 1][0]].strip() == "," \
                and _parallel_de(hw[0], bw[0], htext, btext) == "verb":
            continue                           # a series of four or more verbs
        if k - 1 == 0 and hw[0].lower() in _INTRO["de"]:
            continue
        if k - 1 >= 1 and (hw[0].lower() in _SUBORD or hw[0].lower() in _INTRO["de"]
                           or hw[0].lower() in _CLAUSE_SIG["de"]):
            continue                           # "..., die X auswerten, zeichnen ein Bild und ..."
        out.append((parts[k - 1][0] + _lead_ws(sent, parts[k - 1][0]),
                    s + m.end() + _span_of_words(ctext, 8)))
    return out


# ---------------------------------------------------------------------------
# Lexicon (patterns.json) and bands (bands.json)
# ---------------------------------------------------------------------------

def load_lexicon(path=None):
    path = path or os.path.join(HERE, "patterns.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        return {"entries": [], "error": "patterns.json not usable: %s" % exc}
    out = []
    for e in data.get("entries", []):
        try:
            if "forms" in e:
                body = "|".join(re.escape(f) for f in sorted(e["forms"], key=len, reverse=True))
            else:
                body = e["pattern"]
            if e.get("lang") == "de":
                body = _de(body)
            flags = 0 if e.get("case_sensitive") else re.I
            e = dict(e)
            e["_re"] = re.compile(r"(?<![\w-])(?:" + body + r")(?![\w-])", flags)
            out.append(e)
        except (re.error, KeyError):
            continue
    return {"entries": out, "error": None}


def load_bands(path=None):
    path = path or os.path.join(HERE, "bands.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


# Length tiers.  A rate measured on 300 words scatters far more than the same
# rate on 3,000 words, so a band computed on long documents calls most short
# human texts "out of band".  bands.json therefore carries, per feature, the
# band of the reference documents at their natural length plus bands of the
# same documents cut to 150, 300, 600 and 1,000 words ("by_length").  A text
# is set against the tier nearest to its own length (limits are the geometric
# midpoints); from 1,500 words on, against the natural-length band.
BAND_TIERS = ((150, 212), (300, 424), (600, 775), (1000, 1500))

# Where a language/genre cell has no band of its own the band of the nearest
# cell is BORROWED and labelled so in every output.  Order: the same genre in
# the base language (de-CH -> de), then the fallback genres below, each first
# in the variety, then in the base language.  bands.json may override the
# genre order under _meta.fallbacks.genre.  The order below is the nearest
# genre first, measured in the calibration run as two-way coverage (how many
# documents of one genre fall inside the bands of the other).  A text whose
# genre is not determined gets no band at all.
GENRE_FALLBACK = {"news": ("web", "academic", "report"), "report": ("academic", "web", "news"),
                  "academic": ("report", "web"), "web": ("news", "email", "academic"),
                  "email": ("web",)}


def band_tier(n_words):
    """Name of the length tier for a text of n_words words ('full' = none)."""
    if isinstance(n_words, (int, float)):
        for tier, limit in BAND_TIERS:
            if n_words < limit:
                return str(tier)
    return "full"


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _pick_length(entry, n_words):
    """Choose the length tier of one band entry.  Returns a flat band dict
    (no 'by_length') with 'length_tier' set."""
    flat = OrderedDict((k, v) for k, v in entry.items() if k != "by_length")
    flat["length_tier"] = "full"
    by = entry.get("by_length")
    want = band_tier(n_words)
    if want == "full" or not isinstance(by, dict):
        return flat
    names = [str(t) for t, _l in BAND_TIERS]
    for name in names[names.index(want):]:          # the wanted tier, else the next longer one
        b = by.get(name)
        if isinstance(b, dict) and _is_num(b.get("p10")) and _is_num(b.get("p90")):
            flat.update(b)
            flat["length_tier"] = name
            return flat
    return flat


def _fallback_genres(bands, genre):
    meta = bands.get("_meta") if isinstance(bands, dict) else None
    fb = meta.get("fallbacks") if isinstance(meta, dict) else None
    order = fb.get("genre") if isinstance(fb, dict) else None
    if isinstance(order, dict) and isinstance(order.get(genre), (list, tuple)):
        return [g for g in order[genre] if isinstance(g, str)]
    return list(GENRE_FALLBACK.get(genre, ()))


def band_for(bands, variety, lang, genre, key, n_words=None):
    """Band entry for one feature, or None.

    The first cell in the fallback order that has an entry for the feature
    wins, also when that entry is a deliberate blank (p10/p90 null: "not
    calibrated"), so a blank is never papered over with a borrowed band.
    The returned dict is flat: p10..p90, n_docs, 'length_tier', 'band_source'
    ("de/report") and 'borrowed' (True when band_source is not the text's
    own variety and genre)."""
    if not isinstance(bands, dict) or not genre:
        return None
    cells = []
    for g in [genre] + _fallback_genres(bands, genre):
        for lg in (variety, lang):
            if lg and (lg, g) not in cells:
                cells.append((lg, g))
    for lg, g in cells:
        table = bands.get(lg)
        feats = table.get(g) if isinstance(table, dict) else None
        entry = feats.get(key) if isinstance(feats, dict) else None
        if isinstance(entry, dict):
            band = _pick_length(entry, n_words)
            band["band_source"] = "%s/%s" % (lg, g)
            band["borrowed"] = (lg, g) != (variety or lang, genre)
            return band
    return None


def band_status(value, band):
    if band is None or value is None:
        return "no band"
    lo, hi = band.get("p10"), band.get("p90")
    if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
        return "no band"
    if value < lo - 1e-9:
        return "below"
    if value > hi + 1e-9:
        return "above"
    return "in band"


# ---------------------------------------------------------------------------
# Genre detection (cheap surface cues; the user's word always wins)
# ---------------------------------------------------------------------------

def detect_genre(doc, lang):
    text = doc.text
    head = "\n".join(doc.lines[:8])
    tail = "\n".join(doc.lines[-10:])
    score = dict.fromkeys(GENRES, 0.0)
    cues = {g: [] for g in GENRES}

    def hit(g, pts, why):
        score[g] += pts
        cues[g].append(why)

    if re.search(r"^\s*(?:Dear|Hi|Hello|Hey|Good (?:morning|afternoon))\b[^\n]{0,60}[,:]?\s*$|"
                 r"^\s*(?:Sehr geehrte[rs]?|Liebe[rs]?|Hallo|Guten (?:Tag|Morgen|Abend)|Grüezi|"
                 r"Hoi|Servus|Moin)\b[^\n]{0,60}[,!]?\s*$", head, M):
        hit("email", 2, "salutation line")
    if re.search(r"^\s*(?:\*\*)?(?:Subject|Betreff)\s*(?:\*\*)?:", head, M | I):
        hit("email", 1.5, "subject line")
    if re.search(r"^\s*(?:Best regards|Kind regards|Warm regards|Regards|Best|Thanks|Thank you|"
                 r"Cheers|Sincerely|Yours sincerely|Mit freundlichen Gr(?:ü|ue)(?:ß|ss)en|"
                 r"Freundliche Gr(?:ü|ue)(?:ß|ss)e|Viele Gr(?:ü|ue)(?:ß|ss)e|Beste Gr(?:ü|ue)(?:ß|ss)e|"
                 r"Liebe Gr(?:ü|ue)(?:ß|ss)e|Herzliche Gr(?:ü|ue)(?:ß|ss)e|LG|MfG|Gruss|Gruß)"
                 r"\s*[,!]?\s*$", tail, M):
        hit("email", 2, "sign-off line")
    ncite = len(re.findall(r"\([A-ZÄÖÜ][^()]{1,60}?,? (?:19|20)\d{2}[a-z]?\)|\[\d+\]|"
                           r"\bet al\.", text))
    if ncite >= 2:
        hit("academic", 2, "%d citations" % ncite)
    if re.search(r"^\s*#{0,4}\s*(?:\d+\.?\s*)?(?:Abstract|Introduction|Related Work|Methods?|"
                 r"Methodology|Results|Discussion|References|Einleitung|Methode[n]?|Methodik|"
                 r"Ergebnisse|Diskussion|Literatur(?:verzeichnis)?|Forschungsstand|"
                 r"Theoretischer Hintergrund)\s*$", text, M | I):
        hit("academic", 2, "paper section heading")
    if re.search(r"\b(?:the remainder of (?:the|this) (?:paper|article)|this thesis|"
                 r"(?:Seminar|Bachelor|Master|Abschluss|Haus|Doktor)arbeit|Aufbau der Arbeit|"
                 r"Forschungslage|Forschungslücke|im (?:nächsten|folgenden) Kapitel|"
                 r"prior (?:work|research)|literature review)\b", text, I):
        hit("academic", 1.5, "thesis or paper vocabulary")
    if re.search(r"\b(?:this (?:paper|study|article) |we (?:propose|hypothesi[sz]e|examine)|"
                 r"in dieser (?:Arbeit|Studie)|der vorliegende (?:Beitrag|Artikel)|"
                 r"die vorliegende (?:Arbeit|Studie)|Forschungsfrage|research question)", text, I):
        hit("academic", 1.5, "paper self-reference")
    if re.search(r"\b(?:Executive Summary|Management Summary|Recommendations?|Empfehlung(?:en)?|"
                 r"Ausgangslage|Key (?:findings|figures)|Kennzahlen|Next steps|Nächste Schritte|"
                 r"Quartalsbericht|Q[1-4]\b|KPI|Memo\b|MEMO\b)", text):
        hit("report", 2, "report vocabulary")
    if re.search(r"^\s*(?:\*\*)?(?:To|From|An|Von)\s*(?:\*\*)?:", head, M) and \
            re.search(r"\bMEMO\b|\bMemo\b", head):
        hit("report", 1.5, "memo header")
        score["email"] -= 1
    ncur = len(re.findall(r"(?:[$€£]|CHF|EUR|USD)\s?\d|\d\s?(?:%|Prozent|percent)", text))
    if ncur >= 3:
        hit("report", 1, "%d amounts or percentages" % ncur)
    if re.search(r"#\w{3,}\s+#\w{3,}", text):
        hit("web", 2, "hashtags")
    if EMOJI_RE.search(text):
        hit("web", 1, "emoji")
    if re.search(r"\b(?:sign up|get started|learn more|subscribe|book (?:a|your)|try it|"
                 r"contact us|get in touch|shop now|order now|Jetzt (?:\w+ ){0,2}(?:buchen|"
                 r"entdecken|testen|anmelden|bestellen|anfragen|kontaktieren)|"
                 r"kontaktieren Sie uns|Mehr erfahren|About us|Über uns)\b", text, I):
        hit("web", 2, "call to action or site section")
    if re.search(r"\b(?:blog post|in this post|this post)\b", text, I):
        hit("web", 1, "blog self-reference")
    best = max(GENRES, key=lambda g: score[g])
    if score[best] < 2:
        return None, "no clear cues"
    return best, "; ".join(cues[best])


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------



class Analysis(object):
    def __init__(self):
        self.meta = OrderedDict()
        self.features = OrderedDict()

    def add(self, key, group, label, unit, value=None, count=None, spans=None, side="neutral",
            note=None, kind="pattern", sight=False, parts=None):
        f = OrderedDict()
        f["group"] = group
        f["label"] = label
        f["unit"] = unit
        f["side"] = side
        f["kind"] = kind            # 'pattern' (count-based) | 'dist' (distribution statistic)
        f["value"] = value
        f["count"] = count
        if parts is not None:
            f["parts"] = parts
        f["band"] = None
        f["status"] = "no band"
        f["unstable"] = False
        f["act_on_sight"] = bool(sight)
        if note:
            f["note"] = note
        f["spans"] = spans or []
        self.features[key] = f
        return f

    def to_json(self):
        out = OrderedDict(self.meta)
        feats = OrderedDict()
        for k, f in self.features.items():
            g = OrderedDict(f)
            for field in ("spans", "sight_spans"):
                if field in f:
                    g[field] = [{kk: vv for kk, vv in s.items() if not kk.startswith("_")}
                                for s in f[field]]
            feats[k] = g
        out["features"] = feats
        out["limits"] = LIMITS_LINE
        return out


def analyze_text(text, lang="auto", genre="auto", bands=None, lexicon=None, langinfo=None,
                 name=""):
    """Analyse one text.  Returns an Analysis."""
    A = Analysis()
    doc = tc.parse(text)
    forced = None if lang in (None, "auto") else lang.lower()
    if langinfo is None:
        langinfo = tc.detect_language(doc.prose_text() or text, forced=forced)
    lang = langinfo["lang"]
    variety = langinfo["variety"]
    if bands is None:
        bands = load_bands()
    if lexicon is None:
        lexicon = load_lexicon()

    if genre in (None, "auto"):
        g, why = detect_genre(doc, lang)
        genre_source = "auto (%s)" % why
        genre = g
    else:
        genre_source = "given"

    prose = doc.prose_blocks()
    paras = [b for b in prose if b.kind == "para"]
    items = [b for b in prose if b.kind == "list"]
    headings = doc.by_kind("heading")

    units = []          # (block, Sentence) for all sentence units in prose
    stat = []           # (block, Sentence) for complete sentences (terminal punctuation)
    by_block = []
    for b in prose:
        ss = tc.split_sentences(b.text, lang)
        by_block.append((b, ss))
        for s in ss:
            units.append((b, s))
            if s.terminal:
                stat.append((b, s))
    n_words = sum(tc.count_words(b.text) for b in prose)
    n_sent = len(stat)
    n_frag = len(units) - len(stat)
    short = n_words < MIN_WORDS_DIST

    A.meta["file"] = name
    A.meta["lang"] = lang
    A.meta["variety"] = variety
    A.meta["lang_confidence"] = langinfo.get("confidence")
    A.meta["lang_evidence"] = langinfo.get("evidence", [])
    A.meta["genre"] = genre
    A.meta["genre_source"] = genre_source
    A.meta["words"] = n_words
    A.meta["sentences"] = n_sent
    A.meta["fragments"] = n_frag
    A.meta["paragraphs"] = len(paras)
    A.meta["abstained"] = short
    A.meta["notes"] = []
    if short:
        A.meta["notes"].append(
            "Under %d words of prose: rates, ratios and distribution statistics are not "
            "computed; pattern counts and spans only." % MIN_WORDS_DIST)
    if lexicon.get("error"):
        A.meta["notes"].append(lexicon["error"])
    if not bands:
        A.meta["notes"].append("bands.json not found or unreadable: no bands applied.")

    def per1k(c):
        return None if short or not n_words else 1000.0 * c / n_words

    def per100s(c):
        return None if short or not n_sent else 100.0 * c / n_sent

    def pat(key, group, label, spans, side="ai", note=None, sight=False, count=None, parts=None):
        c = len(spans) if count is None else count
        return A.add(key, group, label, "per_1k", per1k(c), c, spans, side, note,
                     sight=sight, parts=parts)

    def scan_b(regex, sub=None, blocks=None, filt=None):
        out = []
        for b in (prose if blocks is None else blocks):
            for m in regex.finditer(b.text):
                if filt is not None and not filt(b, m):
                    continue
                out.append(mkspan(b, m.start(), m.end(), sub))
        return out

    def scan_s(regex, sub=None, filt=None):
        out = []
        for b, s in units:
            for m in regex.finditer(s.text):
                if filt is not None and not filt(b, s, m):
                    continue
                out.append(mkspan(b, s.start + m.start(), s.start + m.end(), sub))
        return out

    # ----------------------------------------------------------- rhythm
    lens = [s.n_words for _b, s in stat]
    plens = [tc.count_words(b.text) for b in paras]
    alpha = [w for b in prose for w in tc.alpha_words(b.text)]
    low = [w.lower() for w in alpha]

    def dist(key, label, unit, value, side="neutral", note=None, count=None):
        v = None if short else value
        return A.add(key, "rhythm", label, unit, v, count, None, side, note, kind="dist")

    mu = mean(lens)
    sd = pstdev(lens)
    dist("sent_len_mean", "sentence length, mean", "words", mu)
    dist("sent_len_sd", "sentence length, SD", "words", sd, "human")
    dist("sent_len_cv", "sentence length, CV", "ratio",
         (sd / mu) if (sd is not None and mu) else None, "human")
    dist("sent_len_max", "longest sentence", "words", max(lens) if lens else None, "human")
    dist("sent_len_near_mean_share", "sentences within ±3 words of the mean", "share",
         (sum(1 for x in lens if abs(x - mu) <= 3) / len(lens)) if lens else None, "ai")
    pmu = mean(plens)
    psd = pstdev(plens)
    dist("para_len_mean", "paragraph length, mean", "words", pmu)
    dist("para_len_cv", "paragraph length, CV", "ratio",
         (psd / pmu) if (psd is not None and pmu) else None, "human",
         note=None if len(plens) >= 4 else "fewer than 4 paragraphs")
    dist("word_len_mean", "word length, mean", "letters",
         mean([len(w.replace("-", "").replace("'", "").replace("’", "")) for w in alpha]),
         "ai")
    dist("lex_mtld", "lexical diversity, MTLD", "index", mtld(low) if len(low) >= 100 else None,
         "ai", note="length-robust; lower-cased surface forms")
    dist("lex_mattr", "lexical diversity, moving-average TTR (window 50)", "ratio", mattr(low),
         "ai")
    # sentence openers
    firsts = []
    for b, ss in by_block:
        for s in ss:
            if s.terminal:
                w = tc.alpha_words(s.text)
                firsts.append(w[0].lower() if w else "")
    rep = sum(1 for i in range(1, len(firsts)) if firsts[i] and firsts[i] == firsts[i - 1])
    dist("opener_repeat_share", "same opening word as the sentence before",
         "share", (rep / (len(firsts) - 1)) if len(firsts) > 1 else None, "human", count=rep)
    # short sentence at the head of a paragraph (the "label sentence")
    sh_paras, sh_spans = 0, []
    for b, ss in by_block:
        ts = [s for s in ss if s.terminal]
        if b.kind != "para" or len(ts) < 3 or not ss[0].terminal:
            continue
        sh_paras += 1
        pm = sum(s.n_words for s in ts) / float(len(ts))
        if ss[0].n_words <= SHORT_HEAD_MAX_WORDS and ss[0].n_words <= SHORT_HEAD_MAX_RATIO * pm:
            sh_spans.append(mkspan(b, ss[0].start, ss[0].end))
    f = dist("short_head_share", "paragraphs that open on a short sentence", "share",
             (len(sh_spans) / float(sh_paras)) if sh_paras >= 2 else None, "ai",
             count=len(sh_spans),
             note="of %d paragraph(s) with three or more sentences; short = at most %d words "
                  "and at most %d%% of the paragraph's mean sentence length%s"
                  % (sh_paras, SHORT_HEAD_MAX_WORDS, int(100 * SHORT_HEAD_MAX_RATIO),
                     "" if sh_paras >= 2 else "; no share under two such paragraphs"))
    f["spans"] = sh_spans
    f["parts"] = OrderedDict([("short_head", len(sh_spans)), ("paragraphs_3plus", sh_paras)])

    # ------------------------------------------------------ punctuation
    def count_re(regex, blocks=None):
        return scan_b(regex, blocks=blocks)

    em_all = count_re(rx(r"—"))
    em_un = count_re(rx(r"(?<=\S)—(?=\S)"))
    en_sp = count_re(rx(r"(?<=\s)–(?=\s)"))
    dash_other = count_re(rx(r"(?<!\d)–(?!\s)|(?<!\s)–(?!\d)|(?<=\s)-(?=\s)|(?<!-)--(?!-)"))
    P = "punctuation"
    pat("em_dash", P, "em dash (—)", em_all, "ai",
        note="a version signature more than an authorship signal")
    pat("em_dash_unspaced", P, "em dash, unspaced", em_un, "ai")
    pat("en_dash_spaced", P, "spaced en dash ( – )", en_sp, "neutral")
    pat("dash_total", P, "dashes, all forms", dedupe(em_all + en_sp + dash_other), "neutral",
        note="em dash, en dash not between digits, spaced hyphen, double hyphen")
    pat("semicolon", P, "semicolon", count_re(rx(r";")), "ai",
        note="rises when dashes are removed by reflex")
    pat("colon", P, "colon", count_re(rx(r"(?<!\d):(?!\d)|(?<=\d):(?=\s)")), "neutral")
    n_par = sum(min(b.text.count("("), b.text.count(")")) for b in prose)
    pat("paren_pairs", P, "parenthesis pairs", [], "human", count=n_par)
    pat("question_marks", P, "question marks", count_re(rx(r"\?")), "human")
    pat("exclamation_marks", P, "exclamation marks", count_re(rx(r"!")), "human")
    pat("ellipses", P, "ellipses", count_re(rx(r"\.{3,}|…")), "neutral")
    ptext = "\n".join(b.text for b in prose)
    q = OrderedDict()
    q["straight"] = ptext.count('"') // 2
    q["english_curly"] = len(re.findall(r"(?:^|[\s(\[])“", ptext, M))
    q["german_low_high"] = ptext.count("„")
    q["guillemets_swiss_french"] = len(re.findall(r"«[^«»\n]{1,300}»", ptext))
    q["guillemets_reversed"] = len(re.findall(r"»[^«»\n]{1,300}«", ptext))
    dominant = max(q, key=lambda k: q[k]) if any(q.values()) else "none"
    mixed = sum(1 for v in q.values() if v) > 1
    A.add("quote_style", P, "quotation-mark style", "text",
          dominant + (" (mixed)" if mixed else ""), sum(q.values()), None, "neutral", parts=q,
          kind="info")
    # more than one quotation-mark system in one text (complete pairs only)
    q_blocks = [b for b in doc.blocks if b.kind in ("para", "list", "heading") and b.text]
    q_found = OrderedDict()
    # «a» und «b» also contains "» und «": the first guillemet of the text says
    # which of the two guillemet systems it uses
    g_first = re.search("[«»]", "\n".join(b.text for b in q_blocks))
    g_skip = None if not g_first else _GUILLEMET_NAMES[0 if g_first.group(0) == "»" else 1]
    for qname, qre in QUOTE_SYSTEMS:
        if qname == g_skip:
            continue
        for b in q_blocks:
            for m_ in qre.finditer(b.text):
                q_found.setdefault(qname, []).append(mkspan(b, m_.start(), m_.end(), qname))
    q_mixed = len(q_found) >= 2
    q_spans = []
    if q_mixed:
        for qname, found in q_found.items():
            q_spans.extend(found[:2])           # two examples of each system are enough
        q_spans.sort(key=lambda s: s["line"])
    f = A.add("quote_style_mixed", P, "more than one quotation-mark system", "count",
              len(q_found) if q_mixed else 0, len(q_found) if q_mixed else 0, q_spans, "ai",
              note="complete pairs of double marks only; pick one system for the whole text",
              sight=True, parts=OrderedDict((k, len(v)) for k, v in q_found.items()))

    # ------------------------------------------------------- formatting
    F = "formatting"
    hspans = [mkspan(h, 0, len(h.text)) for h in headings]
    n_bold_h = sum(1 for h in headings if h.heading_style == "bold")
    pat("headings", F, "headings", hspans, "ai",
        note=("%d of them bold-only lines" % n_bold_h) if n_bold_h else None)
    tc_yes, tc_det, tc_spans = 0, 0, []
    for h in headings:
        r = _title_case(h.text, lang)
        if r is None:
            continue
        tc_det += 1
        if r:
            tc_yes += 1
            tc_spans.append(mkspan(h, 0, len(h.text)))
    if lang == "en":
        A.add("heading_title_case_share", F, "Title Case headings", "share",
              (tc_yes / tc_det) if tc_det else None, tc_yes, tc_spans, "ai",
              note="of %d headings long enough to judge" % tc_det if tc_det
              else "no heading to judge", kind="info")
    A.add("list_line_share", F, "list items, share of lines", "share",
          (doc.n_list_lines / doc.n_nonblank_lines) if doc.n_nonblank_lines else None,
          doc.n_list_lines, None, "ai", kind="info")
    pat("bold_spans", F, "bold spans in prose", [], "ai", count=doc.n_bold_spans)
    lead = [mkspan(b, 0, min(len(b.text), 40)) for b in prose if b.leadin]
    for s_, b in zip(lead, [b for b in prose if b.leadin]):
        s_["match"] = b.leadin_text
        s_["text"] = "{" + b.leadin_text + "} " + b.text[:50].replace("\n", " ")
    n_lead_items = sum(1 for b in items if b.leadin)
    pat("bold_leadin_items", F, "bold or italic lead-in labels", lead, "ai",
        note="%d on list items, %d on paragraphs" % (n_lead_items, len(lead) - n_lead_items))
    raw_noncode = "\n".join(b.raw for b in doc.blocks if b.kind not in ("code",))
    pat("emoji", F, "emoji", [], "neutral", count=len(EMOJI_RE.findall(raw_noncode)))
    A.add("horizontal_rules", F, "horizontal rules", "count", len(doc.by_kind("rule")),
          len(doc.by_kind("rule")), None, "neutral", kind="info")
    ph_blocks = [b for b in doc.blocks if b.kind in ("para", "list", "heading", "meta") and b.text]
    ph = scan_b(PLACEHOLDER_RE, blocks=ph_blocks, filt=_placeholder_ok)
    f = pat("placeholders", F, "bracketed placeholders", ph, "ai", sight=True,
            note="a marker left for the author is fine; a template slot is not. Citations, "
                 "[sic], [...] and insertions inside quotations are skipped; a bare citation "
                 "label such as [sklearn] is not, so check before acting")
    f["unit"] = "count"
    f["value"] = len(ph)

    # markdown in an e-mail: it arrives as literal asterisks and hashes
    if genre == "email":
        code_lines = set()
        for b in doc.by_kind("code"):
            code_lines.update(range(b.line, b.line + b.raw.count("\n") + 1))
        md, md_parts = [], OrderedDict((sub, 0) for sub, _r in EMAIL_MD)
        plain_list = 0
        for ln, line in enumerate(doc.lines, 1):
            if ln in code_lines or not line.strip():
                continue
            if re.match(r"^\s*(?:[-–•]|\d{1,2}[.)])\s+\S", line):
                plain_list += 1                 # a plain-text list: listed, not counted
            taken = []
            for sub, r_ in EMAIL_MD:
                for m_ in r_.finditer(line):
                    if any(a < m_.end() and m_.start() < e for a, e in taken):
                        continue                # the bold subject label is not also "bold"
                    taken.append((m_.start(), m_.end()))
                    md_parts[sub] += 1
                    md.append({"line": ln, "sub": sub, "match": m_.group(0)[:60],
                               "text": excerpt(line, m_.start(), m_.end()),
                               "_k": (-ln, m_.start(), m_.end())})
        md_parts["hyphen_or_numbered_list_lines (plain text; not counted)"] = plain_list
        f = pat("email_markdown", F, "markdown in a plain-text destination (e-mail)", md, "ai",
                sight=True, parts=md_parts,
                note="bold, headings and asterisk bullets arrive as literal characters; give "
                     "the subject as a plain line. Hyphen and numbered lists read as plain "
                     "text and are not counted")
        f["unit"] = "count"
        f["value"] = len(md)

    # evenness of list items
    ev = []
    for lst in find_lists(doc):
        if lst["cv"] is None:
            continue
        ev.append({"line": lst["line"], "match": lst["first"], "sub": lst["kind"],
                   "cv": round(lst["cv"], 3), "items": lst["items"],
                   "text": "CV %.2f: %d items of %s words; starts “%s”" % (
                       lst["cv"], len(lst["items"]), ", ".join(str(n) for n in lst["items"][:12])
                       + (" …" if len(lst["items"]) > 12 else ""), lst["first"]),
                   "_k": (-lst["line"], 0, 0)})
    ev.sort(key=lambda s: s["cv"])
    f = A.add("list_item_evenness", "structure",
              "list items of even length (lowest CV of item lengths)",
              "ratio", ev[0]["cv"] if ev else None, len(ev), ev, "ai", kind="info",
              note="coefficient of variation of item lengths in words, for lists and runs of "
                   "numbered blocks with at least %d items averaging at least %d words; under "
                   "about %.2f the items are close to one length. No band: the reference texts "
                   "had their lists removed" % (LIST_MIN_ITEMS, LIST_MIN_MEAN_WORDS,
                                                LIST_EVEN_LOOK))
    f["look"] = bool(ev) and ev[0]["cv"] < LIST_EVEN_LOOK
    if ev:
        f["look_note"] = "lowest CV %.2f (under about %.2f the items are close to one length; " \
                         "no band)" % (ev[0]["cv"], LIST_EVEN_LOOK)

    # -------------------------------------------------------- rhetoric
    R = "rhetoric"
    tri, tri_long = [], []
    for b, s in units:
        for (a, e) in find_triads(s.text, lang):
            tri.append(mkspan(b, s.start + a, s.start + e))
        if lang == "en":
            for (a, e) in find_triads(s.text, lang, long_items=True):
                tri_long.append(mkspan(b, s.start + a, s.start + e))
        else:
            for (a, e) in find_triads_long_de(s.text):
                tri_long.append(mkspan(b, s.start + a, s.start + e))
    tri = dedupe(tri)
    pat("triads", R, "lists of three (items of 1-4 words)", tri, "ai")
    pat("triads_long", R, "lists of three, phrase-length items (loose, noisy)",
        dedupe(tri + tri_long)[len(tri):], "ai",
        note="lower precision than triads")

    excluded_scope = []

    def tail_ok(b, s, m):
        tail = m.group(1)
        if _TAIL_SKIP[lang].search(tail) or _TAIL_FINITE[lang].search(tail):
            return False
        if re.search(r"\d", tail) or _CALENDAR.search(tail):
            return False
        main = s.text[:m.start()]
        if len(tc.word_tokens(main)) < 3:
            return False
        if _TAIL_SCOPE_WORD[lang].search(tail) and _QUANTIFIER[lang].search(main):
            excluded_scope.append(mkspan(b, s.start + m.start(), s.start + m.end(),
                                         "scope_qualifier"))
            return False
        return True

    c_all = []
    c_parts = OrderedDict()
    def not_but_ok(b, m):
        # "this is not the whole story, but future studies should ..." is an
        # ordinary but-clause: after a comma the second half must be a phrase
        if "," not in m.group(0):
            return True
        rest = re.split(r"[.;:!?\n]", b.text[m.end():], maxsplit=1)[0]
        return not _TAIL_FINITE["en"].search(rest)

    for sub, regex, scope in CONTRAST[lang]:
        if scope == "s":
            found = scan_s(regex, sub, filt=tail_ok)
        elif sub == "not_but":
            found = scan_b(regex, sub, filt=not_but_ok)
        else:
            found = scan_b(regex, sub)
        c_parts[sub] = found
    # priority order = order in the table; drop overlaps across subtypes
    for sub in list(c_parts):
        kept = dedupe(c_all + c_parts[sub])[len(c_all):]
        c_parts[sub] = kept
        c_all.extend(kept)
    c_all.sort(key=lambda s: (s["line"], s["_k"][1]))
    fct = pat("contrast_total", R, "contrast family, all forms (by form)", c_all, "ai",
              note="matched by form; whether a use is decorative needs the deletion test",
              parts=OrderedDict((k, len(v)) for k, v in c_parts.items()))
    fct["excluded_scope_qualifiers"] = [
        {k: v for k, v in s.items() if not k.startswith("_")} for s in excluded_scope]
    for sub, found in c_parts.items():
        pat("contrast_" + sub, R, "contrast: " + sub.replace("_", " "), found, "ai")
    if lang == "de":
        pat("sowohl_als_auch", R, "sowohl … als auch", scan_b(SOWOHL_RE), "ai",
            note="reported separately from the contrast family")

    # participial rider
    if lang == "en":
        def rider_ok(b, s, m):
            w = m.group(1).lower()
            if w in _ING_STOP or len(w) < 5:
                return False
            nxt = _words(s.text[m.end():m.end() + 60])
            if nxt and nxt[0].lower() not in _EN_DETS and nxt[0].lower() not in _PREP["en"] \
                    and nxt[0].lower() not in _RIDER_OBJ and not nxt[0].lower().endswith("ly") \
                    and re.match(r"^(?:\s+[\w'\u2019-]+){1,3}?\s*(?:,|\s(?:and|or)\s)",
                                 s.text[m.end():]):
                return False               # "..., sizing information or images": a list item
            return len(tc.word_tokens(s.text[:m.start()])) >= 3
        riders = scan_s(RIDER_EN, filt=rider_ok)
        pat("participial_rider", R, "trailing participial rider (“, …ing”)", riders,
            "ai", note="regex proxy; genre-dependent")
        sig = [s_ for s_ in riders if s_["match"].split()[-1].lower() in _ING_SIGNIF]
        pat("participial_rider_significance", R,
            "rider with a significance verb (subset)", sig, "ai")
    else:
        riders = []
        for r_ in RIDER_DE:
            riders.extend(scan_s(r_, filt=lambda b, s, m:
                                 len(tc.word_tokens(s.text[:m.start()])) >= 3))
        pat("participial_rider", R, "trailing comment clause (“, was … zeigt”, "
            "“, wodurch”)", dedupe(riders), "ai",
            note="also matches an indirect question after a comma")

    # counted announcer: a short sentence that announces a count of items
    ann = []
    mid_stop = _ANN_MID_STOP[lang]
    for idx, (b, s) in enumerate(units):
        if idx == len(units) - 1:
            continue                           # nothing follows: nothing is announced
        is_question = s.text.rstrip("\"'”“’»«) ").endswith("?")
        if lang == "de" and _ANN_SCORE_DE.search(s.text):
            continue
        for m in ANNOUNCER_RE[lang].finditer(s.text):
            if lang == "de" and not m.group(3)[0].isupper():
                continue
            before = _words(s.text[:m.start()])
            if before and (before[-1].lower() in _ANN_DEFINITE[lang]
                           or before[-1].endswith(("'s", "’s", "s'", "s’"))
                           or (lang == "de" and len(before) >= 2
                               and before[-2].lower() in _ANN_DEFINITE[lang]
                               and before[-1].endswith("en"))):
                continue                       # "the three factors", "FOIA's three exemptions",
                                               # «diese wichtigen drei Punkte»
            if before and before[0].lower() in _ANN_SUBORD[lang]:
                continue                       # "If there are several reasons, ..."
            if _ANN_INLINE[lang].match(s.text[m.end():]):
                continue                       # "several new features, including A and B"
            if any(w.lower() in mid_stop or w[0].isdigit() for w in m.group(2).split()):
                continue                       # "three of the reasons", "two or three ways"
            # the announcing clause: up to a colon that follows the counted noun closely
            end = len(s.text)
            cpos = s.text.find(":", m.end())
            if cpos >= 0 and len(_words(s.text[m.end():cpos])) <= ANNOUNCER_MAX_AFTER:
                end = cpos + 1
            elif is_question:
                continue                       # "Do three factors explain this?"
            if len(_words(s.text[m.end():end])) > ANNOUNCER_MAX_AFTER \
                    or tc.count_words(s.text[:end]) > ANNOUNCER_MAX_WORDS:
                continue
            vague = bool(_ANN_VAGUE_RE[lang].match(m.group(1)))
            ann.append(mkspan(b, s.start, s.start + end, "uncounted" if vague else "counted"))
            break
    pat("counted_announcer", R, "counted announcer (“Three factors explain this.”)", ann, "ai",
        parts=OrderedDict([("counted", sum(1 for s_ in ann if s_["sub"] == "counted")),
                           ("uncounted", sum(1 for s_ in ann if s_["sub"] == "uncounted"))]),
        note="a clause of at most %d words that announces a number of items (or “several”) "
             "and ends within %d words of the noun; one per section is ordinary signposting"
             % (ANNOUNCER_MAX_WORDS, ANNOUNCER_MAX_AFTER))

    # ordinal chain: First / Second / Third / Finally at the start of sentences
    chains, cur_chain = [], None

    def end_chain():
        if cur_chain and len(cur_chain["members"]) >= 2:
            chains.append(cur_chain["members"])

    for idx, (b, s) in enumerate(units):
        rank, m = None, None
        for r_, rk in ORDINAL_OPENER[lang]:
            m = r_.match(s.text)
            if m:
                rank = rk
                break
        if rank is None:
            continue
        if cur_chain and idx - cur_chain["idx"] <= ORDINAL_MAX_GAP and \
                (rank == cur_chain["rank"] + 1 or (rank == _ORD_END and cur_chain["rank"] >= 1)):
            cur_chain["members"].append((b, s, m))
            cur_chain["rank"], cur_chain["idx"] = rank, idx
            if rank == _ORD_END:
                end_chain()
                cur_chain = None
            continue
        end_chain()
        cur_chain = {"rank": rank, "idx": idx, "members": [(b, s, m)]} if rank in (1, 2) else None
    end_chain()
    oc = []
    for members in chains:
        b0, s0, m0 = members[0]
        sp = mkspan(b0, s0.start + m0.start(), s0.start + m0.end())
        sp["match"] = " / ".join(m_.group(0) for _b, _s, m_ in members)
        sp["text"] = " | ".join("{%s}%s" % (m_.group(0), re.sub(
            r"\s+", " ", s_.text[m_.end():m_.end() + 34]) + ("…" if len(s_.text) > m_.end() + 34
                                                             else "")) for _b, s_, m_ in members)
        oc.append(sp)
    A.add("ordinal_chain", R, "ordinal chains (First / Second / Third / Finally)", "count",
          len(oc), len(oc), oc, "ai",
          parts=OrderedDict([("chains", len(oc)),
                             ("ordinals", sum(len(c_) for c_ in chains))]),
          note="two or more sentence-initial ordinals in sequence; one chain for a real "
               "enumeration is ordinary, a second in the same section is the habit")

    # ", which + verb" tail (English)
    if lang == "en":
        def which_ok(b, s, m):
            head = s.text[:m.start()]
            if len(tc.word_tokens(head)) < 4 or _WHICH_NAMED_ANTECEDENT.search(head):
                return False
            tail = s.text[m.end():]
            c = tail.find(",")
            if c >= 0 and len(_words(tail[:c])) <= 8 and _WHICH_MAIN_VERB.match(tail[c + 1:]):
                return False               # "X, which makes Y, was Z": an embedded relative
            return True
        pat("which_rider", R, "“, which + verb” tail (by form)",
            scan_s(WHICH_RIDER_RE, filt=which_ok), "ai",
            note="a clause-final “, which means / makes / is why …” that appends a consequence "
                 "or an evaluation; matched by a closed verb list, so a relative clause that "
                 "only describes can slip in. Count it together with the participial rider")

    def family(key, label, regexes, side="ai", note=None, sight=False, blocks=None):
        found = []
        for r_ in regexes:
            found.extend(scan_b(r_, blocks=blocks))
        found = dedupe(found)
        found.sort(key=lambda s: (s["line"], s["_k"][1]))
        return pat(key, R, label, found, side, note, sight=sight)

    family("salience_flags", "salience flags (announced importance)", SALIENCE[lang])
    family("intensifiers", "verdict and sincerity intensifiers", INTENSIFIERS[lang])
    family("signposts", "teasing signposts", SIGNPOSTS[lang])

    # question then answer
    qa = []
    for b, ss in by_block:
        for i in range(len(ss) - 1):
            s = ss[i]
            core = s.text.rstrip("\"'”“’»«) ")
            if not core.endswith("?") or s.n_words > 10:
                continue
            nxt = ss[i + 1]
            if nxt.text.rstrip("\"'”“’»«) ").endswith("?"):
                continue
            if s.n_words > 4 and SECOND_PERSON[lang].search(s.text):
                continue
            qa.append(mkspan(b, s.start, min(nxt.end, s.end + 60)))
    pat("question_answer", R, "question, then its own answer", qa, "ai",
        note="short question without address, followed by a statement")

    # colon reveal
    cr = []
    for b, s in units:
        m = re.match(r"^([^:\n]{2,60}):\s+(\S.*)$", s.text, re.S)
        if not m:
            continue
        lead_words = tc.word_tokens(m.group(1))
        max_lead = 6 if (lang == "en" or lead_words[:1] == ["Was"]) else 3
        if not (2 <= len(lead_words) <= max_lead) or len(tc.word_tokens(m.group(2))) < 2:
            continue
        if re.search(r"\b(?:as follows|the following|wie folgt|folgende[nrs]?)\b", m.group(1), I):
            continue
        if lead_words[0].lower().strip(".") in LABEL_WORDS:
            continue
        if not COLON_LEAD[lang].match(m.group(1)):
            continue
        if re.search(r"\d\s*$", m.group(1)) or re.search(r"[,;(]", m.group(1)):
            continue
        if _COLON_NOT_PAYOFF.match(m.group(2)) or _COLON_LIST_LEAD[lang].search(m.group(1)) \
                or ANNOUNCER_RE[lang].search(m.group(1)):
            continue                           # speech, a list, or a counted announcer
        if lang == "en" and len(lead_words) >= 2 and all(
                w[0].isupper() for w in lead_words[1:] if len(w) >= 4) \
                and any(len(w) >= 4 for w in lead_words[1:]):
            continue                           # "The Department of Education: ..." (a label)
        cr.append(mkspan(b, s.start, s.start + min(len(s.text), len(m.group(1)) + 50)))

    def label_span(b, sub):
        # a bold or italic label is not part of b.text; show it with what follows
        sp = mkspan(b, 0, min(len(b.text), 50), sub)
        sp["match"] = b.leadin_text
        sp["text"] = "{" + b.leadin_text + "} " + re.sub(r"\s+", " ", b.text[:60])
        sp["_k"] = (id(b), -1, 0)
        return sp

    for b in prose:
        if b.leadin and VERDICT_LABEL[lang].match(b.leadin_text.strip()):
            cr.append(label_span(b, "label"))
    cr.sort(key=lambda s_: (s_["line"], s_["_k"][1]))
    pat("colon_reveal", R, "colon reveal (short lead-in: payoff)", cr, "ai",
        note="includes verdict labels before a colon (“The upshot:”, «Unterm Strich:»)")

    # closers
    sc = []
    full_paras = [b for b in paras
                  if any(s.terminal and s.n_words >= 5 for s in tc.split_sentences(b.text, lang))]
    final_para = full_paras[-1] if full_paras else None
    final_hit = False
    for b in prose:
        m = SUMMARY_OPENER[lang].match(b.text)
        if b.leadin and SUMMARY_OPENER[lang].match(b.leadin_text.strip()):
            sc.append(label_span(b, "label"))       # "**The bottom line:** ..."
            if b is final_para:
                final_hit = True
        elif m:
            sc.append(mkspan(b, m.start(), m.end(), "paragraph"))
            if b is final_para:
                final_hit = True
    for h in headings:
        m = CLOSER_HEADING[lang].match(h.text)
        if m:
            sc.append(mkspan(h, 0, len(h.text), "heading"))
            if headings and h is headings[-1]:
                final_hit = True
    sc.sort(key=lambda s_: (s_["line"], s_["_k"][1]))
    f = pat("summary_closer", R, "summary openers, synthesis pivots and closing headings", sc,
            "ai",
            note=("the text ends on one" if final_hit else "none at the end of the text")
            + ("; a Conclusion heading is conventional in papers" if genre == "academic" else ""))
    f["at_end"] = final_hit

    sh = []
    for b, ss in by_block:
        if b.kind != "para":
            continue
        ts = [s for s in ss if s.terminal]
        if len(ts) >= 2 and ts[-1].n_words <= 6 and ts[-2].n_words >= 15 \
                and not ts[-1].text.rstrip().endswith(":"):
            sh.append(mkspan(b, ts[-1].start, ts[-1].end, "paragraph_end"))
    sent_paras = [(b, ss) for b, ss in by_block
                  if b.kind == "para" and any(x.terminal for x in ss)]
    if len(sent_paras) >= 3 and genre != "email":
        b, ss = sent_paras[-1]
        if len(ss) == 1 and 2 <= ss[0].n_words <= 8 and ss[0].text.rstrip()[-1:] not in "?:":
            sh.append(mkspan(b, ss[0].start, ss[0].end, "one_line_final_paragraph"))
    pat("short_closers", R, "short closing sentence after a long one", dedupe(sh), "ai",
        note="a shape; check whether it is an aphorism or carries content")

    # connectors
    conn = sorted(CONNECTORS[lang], key=len, reverse=True)
    conn_re = rx(r"^(?:" + "|".join(re.escape(c) for c in conn) + r")(?=[,\s])", I)
    cspans, runs = [], []
    for b, ss in by_block:
        run = 0
        run_start = None
        for s in ss:
            m = conn_re.match(s.text) if s.terminal else None
            if m and lang == "en":
                w = m.group(0).lower()
                rest = s.text[m.end():]
                if w in ("however", "overall") and not rest.startswith(","):
                    m = None               # "However much ...", "Overall cost ..."
                elif w == "instead" and rest.lstrip().lower().startswith("of "):
                    m = None
            if m:
                cspans.append(mkspan(b, s.start + m.start(), s.start + m.end()))
                run += 1
                if run == 1:
                    run_start = s
                if run == 2:
                    runs.append(mkspan(b, run_start.start, min(s.end, run_start.start + 140)))
            else:
                run = 0
    A.add("connector_openers", R, "sentence-initial connectors", "per_100_sent",
          per100s(len(cspans)), len(cspans), cspans, "ai",
          note="single connectors are normal; chains are the anomaly")
    A.add("connector_runs", R, "runs of two or more connector openers", "count", len(runs),
          len(runs), runs, "ai")

    va = []
    for r_ in VAGUE_ATTR[lang]:
        for b, s in units:
            if _HAS_CITATION.search(s.text):
                continue
            for m in r_.finditer(s.text):
                va.append(mkspan(b, s.start + m.start(), s.start + m.end()))
    pat("vague_attribution", R, "vague attribution", dedupe(va), "ai",
        note="sentences that carry a citation are skipped")

    def chat_ok(b, m):
        # In an e-mail "Hope this helps." and "Here is the revised draft"
        # (of an attachment) are what people write; the latter stays residue
        # only when it announces the text itself ("Here is the revised
        # version:").  Calibration run, November 2026.
        if genre != "email" or not CHAT_EMAIL_OK[lang].search(m.group(0)):
            return True
        if not CHAT_EMAIL_HERE[lang].match(m.group(0)):
            return False
        rest = re.match(r"[^.!?\n]{0,80}", b.text[m.end():]).group(0)
        return rest.rstrip().endswith(":")

    chat = []
    for r_ in CHAT_RESIDUE[lang]:
        chat.extend(scan_b(r_, filt=chat_ok))
    if genre != "email":                       # "Sure," / "Great," open many human replies
        for b in prose[:2]:
            m = CHAT_OPENERS[lang].match(b.text)
            if m:
                chat.append(mkspan(b, m.start(), m.end()))
        chat.extend(scan_b(CHAT_GENERIC_LMK[lang]))
    for ln, line in enumerate(doc.lines, 1):
        for m in CHAT_RAW.finditer(line):
            chat.append({"line": ln, "match": m.group(0), "text": "{" + m.group(0) + "}",
                         "_k": (-ln, m.start(), m.end())})
    f = pat("chat_residue", R, "chat residue", dedupe(chat), "ai", sight=True,
            note="the one class to act on at a single sighting")
    f["unit"] = "count"
    f["value"] = f["count"]

    em = []
    em_parts = OrderedDict()
    for sub, r_ in EMAIL_FORMULAS[lang]:
        found = scan_b(r_, sub)
        if sub in EMAIL_SIGNOFF:
            # one closing line is the convention, and the reference e-mails
            # lost most of theirs with the signature block: listed, not counted
            em_parts[sub + " (sign-off, not counted)"] = len(found)
            continue
        em_parts[sub] = len(found)
        em.extend(found)
    f = pat("email_formulas", R, "e-mail formulas", dedupe(em), "ai", parts=em_parts,
            note="stock courtesy phrases in the body; a sign-off line is listed but not counted")
    f["unit"] = "count"
    f["value"] = f["count"]
    f = pat("email_let_me_know", R, "“let me know” (human convention)",
            scan_b(EMAIL_LMK[lang]), "human", note="pre-chatbot convention; do not strip")
    f["unit"] = "count"
    f["value"] = f["count"]

    pat("copula_avoidance", R, "copula avoidance",
        scan_b(COPULA[lang]), "ai")

    # ------------------------------------------------- structure, content
    S = "structure"
    # figures (value plus unit) that the text states three times or more.
    # Headings count (a finding stated as a bold line and again in its
    # paragraph is the pattern); tables, code and e-mail headers do not.
    keep = [""] * len(doc.lines)
    for b in prose + headings:
        for k in range(b.line - 1, min(len(doc.lines), b.line + b.raw.count("\n"))):
            keep[k] = doc.lines[k]
    fr = []
    try:
        fig_items = fid.extract("\n".join(keep), lang, variety)[0].get("numbers")
    except Exception:                          # the meter must not fail on a number format
        fig_items = {}
    for fkey, occ in fig_items.items():
        if "|" not in fkey or fkey.startswith("id:") or len(occ) < 2:
            continue
        lines_ = [o["line"] for o in occ]
        surf = occ[0]["surface"].replace(" (number word)", "")
        fr.append({"line": lines_[0], "match": surf, "sub": fkey.replace("|", " "),
                   "n": len(occ), "lines": lines_,
                   "text": "{%s} ×%d: L%s" % (surf, len(occ),
                                              ", L".join(str(x) for x in lines_[:8])
                                              + (" …" if len(lines_) > 8 else "")),
                   "_k": (-lines_[0], 0, 0)})
    fr.sort(key=lambda s_: (-s_["n"], s_["line"]))
    n3 = sum(1 for s_ in fr if s_["n"] >= RESTATE_MIN)
    f = A.add("figure_restatement", S, "figures stated three times or more", "count", n3, n3,
              fr, "ai",
              parts=OrderedDict([("three_or_more", n3), ("twice_or_more", len(fr))]),
              note="value plus unit, compared after normalising the number format (as "
                   "fidelity.py does); headings count, tables do not. A report normally states "
                   "a figure once and refers back to it. The spans also list figures stated "
                   "twice; in a text under %d words, %d or more of those are marked as a place "
                   "to look" % (RESTATE_LOOK_WORDS, RESTATE_LOOK_TWICE))
    f["look"] = genre in ("report", "academic") and n_words < RESTATE_LOOK_WORDS \
        and len(fr) >= RESTATE_LOOK_TWICE and not n3
    f["look_note"] = "%d figures stated twice or more in a text of %d words" % (len(fr), n_words)

    ofh = []
    for sub, r_ in OWN_FACT_HEDGE[lang]:
        ofh.extend(scan_b(r_, sub))
    ofh = dedupe(ofh)
    ofh.sort(key=lambda s_: (s_["sub"] != "study_fact", s_["line"]))
    strong = [s_ for s_ in ofh if s_["sub"] == "study_fact"]
    own_genre = genre in ("academic", "report")
    f = pat("own_fact_hedge", S, "hedge about the text's own facts", ofh, "ai",
            sight=own_genre and bool(strong),
            parts=OrderedDict([("study_fact", len(strong)),
                               ("generic_qualifier", len(ofh) - len(strong))]),
            note="study_fact = a hedge on a step of the author's own work (“(if it was carried "
                 "out)”, “presumably measured”, «(sofern vorgenommen)»): in a paper or report, "
                 "turn it into a question to the author. generic_qualifier = “(if any)”, "
                 "“(if applicable)”: ordinary in human prose, listed only")
    f["unit"] = "count"
    f["value"] = f["count"]
    f["sight_spans"] = strong               # only these are shown under "act on sight"
    f["look"] = own_genre and bool(ofh) and not strong
    f["look_note"] = "%d generic qualifier(s); ordinary in human prose, check whether the " \
                     "author knows the fact" % (len(ofh) - len(strong))

    # --------------------------------------------------------- lexical
    L = "lexical"
    hits, human_hits = [], []

    def lex_cat(e):
        # an entry marked high_frequency is counted in a feature of its own, so
        # that one ordinary word ("clear", «deutlich») cannot carry its category
        return e["category"] + ("_high_frequency" if e.get("high_frequency") else "")

    for e in lexicon.get("entries", []):
        if e.get("lang") != lang or not e.get("active", True):
            continue
        target = human_hits if e.get("side") == "human" else (hits if e.get("side") == "ai" else None)
        if target is None:
            continue
        for b in prose:
            for m in e["_re"].finditer(b.text):
                sp = mkspan(b, m.start(), m.end(), e["id"])
                sp["category"] = lex_cat(e)
                if e.get("sense_note"):
                    sp["sense_note"] = e["sense_note"]
                target.append(sp)
    hits = dedupe(sorted(hits, key=lambda s: (s["_k"][0], s["_k"][1], -(s["_k"][2]))))
    hits.sort(key=lambda s: (s["line"], s["_k"][1]))
    # every AI-side category of this language gets a feature, also at zero
    # hits: a key that only exists when something was found cannot be banded
    cats = OrderedDict()
    cat_eras = {}
    for e in lexicon.get("entries", []):
        if e.get("lang") == lang and e.get("active", True) and e.get("side") == "ai" \
                and e.get("category"):
            cats.setdefault(lex_cat(e), 0)
            if e.get("era_label"):
                cat_eras.setdefault(lex_cat(e), [])
                if e["era_label"] not in cat_eras[lex_cat(e)]:
                    cat_eras[lex_cat(e)].append(e["era_label"])
    for sp in hits:
        cats[sp["category"]] = cats.get(sp["category"], 0) + 1
    f = pat("lexicon_ai_total", L, "lexicon hits, AI-side entries (all eras)", hits, "ai",
            parts=cats,
            note="dated entries from patterns.json, every era together; read the era categories, "
                 "not this sum, and check sense notes")
    for cat, c in cats.items():
        eras = sorted(cat_eras.get(cat, []))
        era = " / ".join(eras)
        f = pat("lexicon_" + cat, L, "lexicon: %s%s" % (cat, (" [%s]" % era) if era else ""),
                [s for s in hits if s["category"] == cat], "ai",
                note=LEX_ERA_NOTE.get(eras[-1] if eras else "", None))
        f["era"] = era
        f["current_era"] = LEX_CURRENT_ERA in eras
    per_block = {}
    for sp in hits:
        per_block.setdefault(sp["_k"][0], []).append(sp)
    clusters = []
    for b in prose:
        hs = per_block.get(id(b), [])
        if len(hs) >= 3:
            sp = mkspan(b, 0, min(len(b.text), 60))
            sp["match"] = ", ".join(h["match"] for h in hs)
            sp["text"] = "%d hits: %s" % (len(hs), sp["match"])
            clusters.append(sp)
    A.add("lexicon_clustered_paragraphs", L, "paragraphs with three or more lexicon hits",
          "count", len(clusters), len(clusters), clusters, "ai")
    human_hits = dedupe(human_hits)
    pat("lexicon_human_side", L, "lexicon hits, human-side entries", human_hits, "human",
        note="protect where present; do not add")

    # ------------------------------------------------------ human side
    H = "human"
    toks_low = [t.lower() for b in prose for t in tc.word_tokens(b.text)]
    if lang == "en":
        n_con = sum(len(CONTRACTION_RE.findall(b.text)) for b in prose)
        n_con_s = sum(len(CONTRACTION_S_RE.findall(b.text)) for b in prose)
        pat("contractions", H, "contractions (n't, 'm, 're, 've, 'll, 'd)", [], "human",
            count=n_con, note="plus %d pronoun + 's forms; a register switch, not a dial" % n_con_s)
    base = [re.split(r"['’]", t)[0] for t in toks_low]
    n_sg = sum(1 for t in base if t in FIRST_SG[lang])
    n_pl = sum(1 for t in base if t in FIRST_PL[lang])
    pat("first_person", H, "first person (I- and we-forms)", [], "human", count=n_sg + n_pl,
        parts=OrderedDict([("singular", n_sg), ("plural", n_pl)]))
    very = "very" if lang == "en" else "sehr"
    pat("very", H, "“%s”" % very, [], "human", count=sum(1 for t in toks_low if t == very))
    ic = []
    for b, s in stat:
        w = tc.alpha_words(s.text)
        if w and w[0].lower() in INITIAL_CONJ[lang] and w[0][0].isupper():
            ic.append(mkspan(b, s.start, s.start + len(w[0])))
    A.add("initial_conjunctions", H,
          "sentence-initial " + ("And/But/So/Yet/Or" if lang == "en" else "Und/Aber/Doch/Denn"),
          "per_100_sent", per100s(len(ic)), len(ic), ic, "human")
    pat("reporting_verbs", H, "plain reporting verbs", scan_b(REPORTING[lang]), "human")
    n_num = sum(1 for t in toks_low if t[0].isdigit())
    pat("numerals", H, "numerals (digit tokens)", [], "human", count=n_num)
    if genre == "email":
        nq = A.features["question_marks"]["count"]
        A.add("email_questions", H, "direct questions in the e-mail (question marks)", "count",
              nq, nq, list(A.features["question_marks"]["spans"]), "human",
              note="a human-side count: people ask directly in e-mail; none of the 16 e-mail "
                   "drafts measured in November 2026 contained a question mark. Do not add "
                   "questions by formula")
    names = _name_count(units, lang)
    pat("name_density", H, "capitalised names" + (" (proxy)" if lang == "de" else ""), [],
        "human", count=names,
        note="German: acronyms, capitalised runs and titled names only" if lang == "de" else
        "capitalised words that do not start a sentence")
    if lang == "de":
        n_part = 0
        for b, s in units:
            ws = tc.alpha_words(s.text)
            n_part += sum(1 for w in ws[1:] if w in PARTICLES_DE)
        pat("modal_particles", H, "modal-particle candidates (ja doch eben halt wohl mal "
            "eigentlich schon)", [], "human", count=n_part,
            note="upper bound; do not add to neutral or formal registers")
        n_aber = toks_low.count("aber")
        n_jd = toks_low.count("jedoch") + toks_low.count("dennoch")
        n_all = toks_low.count("allerdings")
        A.add("aber_ratio", H, "aber : (jedoch + dennoch)", "ratio",
              (n_aber / n_jd) if n_jd else None, None, None, "human",
              parts=OrderedDict([("aber", n_aber), ("jedoch_dennoch", n_jd),
                                 ("allerdings", n_all)]),
              note="at least as many aber as jedoch + dennoch; allerdings leans human",
              kind="info")
        n_weil = toks_low.count("weil")
        n_da = sum(len(re.findall(r"(?:^|[.!?]\s+|\n)Da\s+(?=[a-zäöüA-ZÄÖÜ])|,\s+da\s+(?=\w)",
                                  b.text)) for b in prose)
        n_daher = toks_low.count("daher")
        A.add("weil_ratio", H, "weil : (da + daher)", "ratio",
              (n_weil / (n_da + n_daher)) if (n_da + n_daher) else None, None, None, "human",
              parts=OrderedDict([("weil", n_weil), ("da_causal_approx", n_da),
                                 ("daher", n_daher)]),
              note="causal da is approximated (sentence-initial or after a comma)", kind="info")

    # -------------------------------------------------- German-specific
    if lang == "de":
        G = "german"
        ap = sum(1 for w in firsts if w in ART_PRON_DE)
        A.add("opener_article_pronoun_share", G,
              "openers: article or pronoun (subject-first proxy)", "share",
              None if short or not firsts else ap / len(firsts), ap, None, "ai", kind="dist",
              note="rough proxy; human news puts the subject first in about half of main clauses")
        f = pat("interference_em_dash", G, "em dash glyph in German text", em_all, "ai",
                sight=True, note="German uses a spaced en dash")
        pat("interference_english_quotes", G, "English curly quotation marks",
            scan_b(EN_OPEN_QUOTE_RE), "ai")
        pat("interference_in_year", G, "“in 2025” without “im Jahr”",
            scan_b(IN_YEAR_DE), "ai")
        tcd = []
        for h in headings:
            ws = tc.alpha_words(h.text)
            bad = [w for i, w in enumerate(ws[1:], 1) if w in DE_FUNC_TITLECASE
                   and not re.search(r"[:?!–]\s*$", h.text[:h.text.find(w)].rstrip() + " ")]
            if bad:
                tcd.append(mkspan(h, 0, len(h.text)))
        pat("interference_title_case_headings", G, "Title Case headings (function words capitalised)",
            tcd, "ai")
        pat("interference_calques", G, "calques from English", scan_b(CALQUES_DE), "ai",
            note="“Sinn machen” is deliberately not listed")
        pat("interference_genitive_apostrophe", G, "genitive apostrophe (Peter's)",
            scan_b(GENITIVE_APOS_DE), "ai")
        pat("interference_straight_quotes", G, "straight double quotation marks (\"…\")",
            scan_b(QUOTE_SYSTEMS[0][1]), "ai",
            note="German print uses „…“ or «…»; common in web and e-mail text typed by hand")
        for k in ("interference_em_dash", "interference_english_quotes", "interference_in_year",
                  "interference_title_case_headings", "interference_calques",
                  "interference_genitive_apostrophe", "interference_straight_quotes"):
            A.features[k]["unit"] = "count"
            A.features[k]["value"] = A.features[k]["count"]
        # Swiss consistency hints: things to ask the writer about, never to convert
        vm = []
        text_blocks = [b for b in doc.blocks if b.kind in ("para", "list", "heading", "meta")
                       and b.text]
        euro = scan_b(EURO_AMOUNT_RE, "euro_beside_swiss_number_format", blocks=text_blocks)
        apos = scan_b(APOS_THOUSANDS_RE, blocks=text_blocks)
        if euro and apos:
            vm.extend(euro[:3])
            vm.append(dict(apos[0], sub="swiss_number_format"))
        raw_text = "\n".join(doc.lines)
        sal = SALUTATION_COMMA_RE.search("\n".join(doc.lines[:10]))
        clo = SWISS_CLOSING_RE.search(raw_text)
        if sal and clo:
            for m_, sub in ((sal, "salutation_comma"), (clo, "swiss_closing")):
                ln = raw_text.count("\n", 0, m_.start() + len(m_.group(0))
                                    - len(m_.group(0).lstrip())) + 1
                vm.append({"line": ln, "sub": sub, "match": m_.group(0).strip(),
                           "text": "{" + m_.group(0).strip() + "}", "_k": (-ln, 0, 0)})
        f = pat("variety_mix", G, "Swiss and German conventions side by side (a query, not a fix)",
                vm, "ai", count=(1 if (euro and apos) else 0) + (1 if (sal and clo) else 0),
                parts=OrderedDict([
                    ("euro_beside_apostrophe_thousands", 1 if (euro and apos) else 0),
                    ("salutation_comma_with_swiss_closing", 1 if (sal and clo) else 0)]),
                note="euro amounts beside 25'000-style numbers, or a comma after the salutation "
                     "together with «Freundliche Grüsse»: ask which convention the reader "
                     "expects; do not convert amounts or currencies")
        f["unit"] = "count"
        f["value"] = f["count"]
        f["look"] = bool(f["count"])
        f["look_note"] = "%d hint(s): ask the writer which convention applies; do not convert" \
                         % f["count"]
        if variety == "de-CH":
            all_text_blocks = [b for b in doc.blocks if b.kind in ("para", "list", "heading", "meta")]
            f = pat("swiss_eszett", G, "ß in a text detected as Swiss",
                    scan_b(rx(r"\w*[ßẞ]\w*"), blocks=all_text_blocks), "ai", sight=True)
            f["unit"] = "count"
            f["value"] = f["count"]
            f = pat("swiss_german_quotes", G, "„…“ quotation marks in a Swiss text",
                    scan_b(rx(r"„"), blocks=all_text_blocks), "ai", sight=True,
                    note="Swiss texts use «…»")
            f["unit"] = "count"
            f["value"] = f["count"]

    # ------------------------------------------------- bands, stability
    for key, f in A.features.items():
        if f["unit"] == "per_1k" and f["value"] is not None and n_words < UNSTABLE_WORDS \
                and f["value"] < UNSTABLE_RATE:
            f["unstable"] = True
        if short and f["unit"] in ("per_1k", "per_100_sent", "ratio", "share", "words", "letters",
                                   "index") and f["kind"] != "info":
            f["value"] = None
            f["status"] = "abstained"
            continue
        if genre:
            band = band_for(bands, variety, lang, genre, key, n_words)
            if band is not None:
                f["band"] = band
                f["status"] = band_status(f["value"], band)
    used = OrderedDict()
    for f in A.features.values():
        b = f["band"]
        if b and f["status"] in ("in band", "below", "above"):
            k = (b.get("band_source"), bool(b.get("borrowed")), b.get("length_tier"))
            used[k] = used.get(k, 0) + 1
    A.meta["bands_used"] = [OrderedDict([("source", k[0]), ("borrowed", k[1]),
                                         ("length_tier", k[2]), ("features", n)])
                            for k, n in used.items()]
    # for scale: how many features a human reference text misses its own band on
    meta_b = bands.get("_meta") if isinstance(bands, dict) else None
    corpora = meta_b.get("corpora") if isinstance(meta_b, dict) else None
    own_src = next((k[0] for k in used if not k[1]), None) or next((k[0] for k in used), None)
    typ = corpora.get(own_src, {}).get("typical_out_of_band") if isinstance(corpora, dict) else None
    if isinstance(typ, dict) and used:
        tier = band_tier(n_words)
        typ_mean = typ.get("mean_300_words") \
            if tier in ("150", "300") and typ.get("mean_300_words") else typ.get("mean_full_length")
        A.meta["typical_out_of_band"] = OrderedDict([("mean", typ_mean),
                                                     ("of", typ.get("banded_features")),
                                                     ("source", own_src)])
    borrowed = sorted(set(k[0] for k in used if k[1] and k[0]))
    if borrowed:
        own = "%s/%s" % (variety or lang, genre)
        A.meta["notes"].append(
            "No human band of its own for %s on %d feature(s): BORROWED BAND from %s. "
            "A borrowed band is a stand-in from the nearest calibrated text type; read its "
            "statuses as hints." % (own, sum(n for k, n in used.items() if k[1]),
                                    ", ".join(borrowed)))
    return A


_NUM_START_RE = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*|__)?\s*(\d{1,2})[.)](?=\s|\*|_|$)")


def _block_number(b):
    """The number that opens a block ("3. ...", "**3. ...**", "### 3. ..."), or None."""
    if b.kind not in ("list", "heading", "para"):
        return None
    if b.kind == "list" and not b.ordered:
        return None
    m = _NUM_START_RE.match(b.raw.split("\n", 1)[0])
    return int(m.group(1)) if m else None


def _block_words(b):
    n = tc.count_words(b.text)
    if b.leadin_text:
        n += tc.count_words(b.leadin_text)
    return n


def find_lists(doc):
    """Bulleted lists and runs of numbered blocks, in document order.

    A bulleted list is a run of adjacent unordered list items.  A numbered
    run is a sequence of blocks that open with consecutive numbers (list
    items "1. ...", bold or ATX heading lines "**1. ...**", paragraphs
    "**1. Title.** text"); paragraphs between two numbered blocks belong to
    the item in front of them, and the last item takes at most as many
    following paragraphs as any item before it.  Each list is a dict with
    kind, line, items (word counts), first (opening words) and cv (the
    coefficient of variation of the item lengths, or None when the list has
    fewer than LIST_MIN_ITEMS items or they average under
    LIST_MIN_MEAN_WORDS words)."""
    blocks = [b for b in doc.blocks if b.kind != "meta"]
    out = []

    def close(kind, groups):
        items = [sum(_block_words(b) for b in g) for g in groups]
        cv = None
        if len(items) >= LIST_MIN_ITEMS:
            mu = sum(items) / float(len(items))
            if mu >= LIST_MIN_MEAN_WORDS:
                cv = pstdev(items) / mu
        first = groups[0][0]
        head = (first.leadin_text + " " if first.leadin_text else "") + first.text
        out.append({"kind": kind, "line": first.line, "items": items, "cv": cv,
                    "first": re.sub(r"\s+", " ", head)[:50].strip()})

    i, n = 0, len(blocks)
    while i < n:
        b = blocks[i]
        num = _block_number(b)
        if num is not None:
            groups, expect, j = [[b]], num + 1, i + 1
            while j < n:
                nb = _block_number(blocks[j])
                if nb == expect:
                    groups.append([blocks[j]])
                    expect += 1
                elif nb is None and blocks[j].kind in ("para", "quote") and len(groups) >= 1 \
                        and any(_block_number(x) == expect for x in blocks[j + 1:j + 4]):
                    groups[-1].append(blocks[j])     # body text of the item in front
                else:
                    break
                j += 1
            # the last item: as many following paragraphs as the longest earlier item
            extra = max([len(g) - 1 for g in groups[:-1]] or [0])
            while extra > 0 and j < n and blocks[j].kind == "para" \
                    and _block_number(blocks[j]) is None:
                groups[-1].append(blocks[j])
                extra -= 1
                j += 1
            if len(groups) >= 2:
                close("numbered", groups)
                i = j
                continue
        if b.kind == "list" and not b.ordered:
            j = i
            while j < n and blocks[j].kind == "list" and not blocks[j].ordered:
                j += 1
            close("bullets", [[x] for x in blocks[i:j]])
            i = j
            continue
        i += 1
    return out


def _title_case(text, lang):
    """True/False, or None when the heading is too short to judge."""
    words = re.findall(r"[^\W\d_][^\W_]*(?:['’-][^\W_]+)*", text)
    if len(words) < 3:
        return None
    cand = [w for w in words[1:] if len(w) >= 4 and not w.isupper()]
    if len(cand) < 2:
        return None
    if lang == "de":
        return None
    caps = sum(1 for w in cand if w[0].isupper())
    return caps / len(cand) >= 0.8


def _name_count(units, lang):
    n = 0
    for _b, s in units:
        toks = list(re.finditer(r"[^\W\d_][^\W_]*(?:['’-][^\W_]+)*", s.text))
        if lang == "en":
            for i, m in enumerate(toks):
                w = m.group(0)
                if i == 0 or w == "I" or w.startswith(("I'", "I’")):
                    continue
                if w[0].isupper():
                    n += 1
        else:
            i = 1
            while i < len(toks):
                w = toks[i].group(0)
                prev = toks[i - 1].group(0)
                if len(w) >= 2 and w.isupper():
                    n += 1
                elif prev in ("Herr", "Herrn", "Frau", "Dr", "Prof") and w[0].isupper():
                    n += 1
                elif w[0].isupper() and prev[0].isupper() and i - 1 >= 1 \
                        and s.text[toks[i - 1].end():toks[i].start()] == " ":
                    n += 1
                    while i + 1 < len(toks) and toks[i + 1].group(0)[0].isupper() \
                            and s.text[toks[i].end():toks[i + 1].start()] == " ":
                        i += 1
                i += 1
    return n


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

# AI-side features that tend to fill the slot when another habit is removed,
# with the habits they usually replace.
SUBSTITUTES = OrderedDict([
    ("semicolon", ["em_dash", "dash_total", "en_dash_spaced", "colon"]),
    ("colon", ["em_dash", "dash_total", "en_dash_spaced", "semicolon"]),
    ("colon_reveal", ["em_dash", "dash_total", "en_dash_spaced"]),
    ("triads", ["em_dash", "dash_total", "contrast_total"]),
    ("triads_long", ["em_dash", "dash_total", "contrast_total"]),
    ("bold_leadin_items", ["em_dash", "dash_total", "headings"]),
    ("short_closers", ["summary_closer", "lexicon_ai_total"]),
    ("summary_closer", ["short_closers"]),
    ("intensifiers", ["salience_flags", "lexicon_ai_total"]),
    ("salience_flags", ["intensifiers", "lexicon_ai_total"]),
    ("contrast_not_tail", ["contrast_total", "em_dash", "dash_total"]),
    ("contrast_nicht_tail", ["contrast_total", "em_dash", "dash_total"]),
    ("contrast_total", ["em_dash", "dash_total", "triads"]),
    ("contrast_rather_than", ["contrast_total"]),
    ("signposts", ["salience_flags"]),
    ("question_answer", ["signposts", "colon_reveal"]),
    ("connector_openers", ["lexicon_ai_total"]),
    ("participial_rider", ["em_dash", "dash_total"]),
    ("copula_avoidance", ["lexicon_ai_total"]),
    ("lexicon_ai_total", ["intensifiers", "salience_flags"]),
    ("sowohl_als_auch", ["contrast_total", "triads"]),
    # added 30 November 2026
    ("which_rider", ["participial_rider", "em_dash", "dash_total"]),
    ("counted_announcer", ["signposts", "salience_flags", "connector_openers"]),
    ("ordinal_chain", ["connector_openers", "connector_runs"]),
    ("figure_restatement", []),
    ("own_fact_hedge", ["placeholders"]),
    ("lexicon_value_words_2026_11", ["lexicon_flourish_2023_2024", "lexicon_evaluative_2026",
                                     "lexicon_claude_2026", "lexicon_adjectives_lexa",
                                     "lexicon_connectors_lexa", "intensifiers", "salience_flags"]),
    ("lexicon_value_words_2026_11_high_frequency", ["lexicon_value_words_2026_11",
                                                    "intensifiers"]),
])
SUBSTITUTES["participial_rider"] = SUBSTITUTES["participial_rider"] + ["which_rider"]
SUBSTITUTES["colon_reveal"] = SUBSTITUTES["colon_reveal"] + ["summary_closer", "counted_announcer"]
# counted on paragraphs, not on hits: "rose" means more paragraphs of that shape
SUBSTITUTES["short_head_share"] = ["short_closers", "summary_closer"]
ZERO_WATCH = ("dash_total", "connector_openers", "contractions", "paren_pairs", "first_person",
              "question_marks", "initial_conjunctions", "modal_particles", "semicolon", "colon")


def _num(v):
    return v if isinstance(v, (int, float)) else None


def compare(before, after):
    """before/after: Analysis.  Returns a dict of deltas and flags."""
    rows = OrderedDict()
    overshoot, substitution, left_band, zeroed, entered = [], [], [], [], []
    fell = set()
    for key, fa in after.features.items():
        fb = before.features.get(key)
        if fb is None:
            continue
        vb, va = _num(fb["value"]), _num(fa["value"])
        cb, ca = fb["count"], fa["count"]
        delta = (va - vb) if (va is not None and vb is not None) else None
        rows[key] = OrderedDict([
            ("label", fa["label"]), ("unit", fa["unit"]), ("before", fb["value"]),
            ("after", fa["value"]), ("delta", delta), ("count_before", cb), ("count_after", ca),
            ("band", fa["band"]), ("status_before", fb["status"]), ("status_after", fa["status"]),
        ])
        if (delta is not None and delta < -1e-9) or \
                (isinstance(cb, int) and isinstance(ca, int) and ca < cb):
            fell.add(key)
        sb, sa = fb["status"], fa["status"]
        if (sb, sa) in (("above", "below"), ("below", "above")):
            overshoot.append(key)
        elif sb == "in band" and sa in ("above", "below"):
            # one occurrence more or less that tips a rate over the band edge is
            # noise, not a finding (a single added "we" in a 560-word post)
            if not (isinstance(cb, int) and isinstance(ca, int) and abs(ca - cb) < 2):
                left_band.append(key)
        elif sb in ("above", "below") and sa == "in band":
            entered.append(key)
        if key in ZERO_WATCH and isinstance(cb, int) and isinstance(ca, int) and cb > 1 and ca == 0 \
                and sa != "in band":
            zeroed.append(key)
    for key, sources in SUBSTITUTES.items():
        fa, fb = after.features.get(key), before.features.get(key)
        if fa is None or fb is None:
            continue
        ca, cb = fa["count"] or 0, fb["count"] or 0
        va, vb = _num(fa["value"]), _num(fb["value"])
        rose = ca > cb and (va is None or vb is None or va > vb * 1.10 + 1e-9)
        if not rose:
            continue
        src = [s for s in sources if s in fell]
        substitution.append(OrderedDict([
            ("feature", key), ("count_before", cb), ("count_after", ca),
            ("fell", src),
            ("kind", "substitution" if src else "introduced"),
        ]))
    # checks without a band that became "a place to look" only in the rewrite
    new_look = [k for k, fa in after.features.items()
                if fa.get("look") and not (before.features.get(k) or {}).get("look")]
    wb, wa = before.meta.get("words") or 0, after.meta.get("words") or 0
    return OrderedDict([("rows", rows), ("overshoot", overshoot), ("substitution", substitution),
                        ("left_band", left_band), ("entered_band", entered), ("zeroed", zeroed),
                        ("new_look", new_look),
                        ("longer", OrderedDict([("words_before", wb), ("words_after", wa),
                                                ("longer", bool(wb) and wa > wb)]))])


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

UNIT_SUFFIX = {"per_1k": "/1k", "per_100_sent": "/100 sent.", "share": "", "ratio": "",
               "count": "", "words": " w", "letters": "", "index": "", "text": ""}


def fmt_value(f_or_val, unit=None):
    if isinstance(f_or_val, dict):
        v, unit = f_or_val["value"], f_or_val["unit"]
    else:
        v = f_or_val
    if v is None:
        return "–"
    if unit == "text":
        return str(v)
    if unit == "share":
        return "%.0f%%" % (100 * v)
    if unit == "count":
        return "%d" % v
    if unit in ("ratio",):
        return "%.2f" % v
    if unit in ("words", "letters", "index"):
        return "%.1f" % v if not float(v).is_integer() or unit != "words" else "%d" % v
    return "%.2f" % v


def fmt_band(band, unit):
    if not band:
        return "–"
    lo, hi = band.get("p10"), band.get("p90")
    if isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
        star = " *" if band.get("borrowed") else ""
        if unit == "share":
            return "%.0f–%.0f%%%s" % (100 * lo, 100 * hi, star)
        return "%s–%s%s" % (_short(lo), _short(hi), star)
    ref = band.get("ref")
    if isinstance(ref, (list, tuple)) and len(ref) == 2:
        return "ref %s–%s" % (_short(ref[0]), _short(ref[1]))
    if isinstance(ref, (int, float)):
        return "ref ~%s" % _short(ref)
    return "–"


def _short(x):
    if isinstance(x, float) and not x.is_integer():
        return ("%.2f" % x).rstrip("0").rstrip(".")
    return "%d" % x


def _row(f, key):
    val = fmt_value(f) + (UNIT_SUFFIX.get(f["unit"], "") if f["value"] is not None else "")
    if f["value"] is None and f["count"] is not None and f["kind"] != "dist":
        val = "n=%d" % f["count"]
    flag = " ~" if f.get("unstable") else ""
    status = f["status"]
    if status in ("in band", "below", "above") and (f["band"] or {}).get("borrowed"):
        status += " (borrowed band: %s)" % f["band"].get("band_source")
    return (f["label"], key, val + flag, fmt_band(f["band"], f["unit"]), status)


def _bands_line(meta):
    """One line that says which bands the statuses rest on."""
    used = meta.get("bands_used") or []
    if not used:
        return "no human band applies to this text"
    parts = []
    for u in used:
        tier = ("texts of about %s words" % u["length_tier"]) if u["length_tier"] != "full" \
            else "documents at full length"
        parts.append("%s%s, %s (%d features)" % ("BORROWED from " if u["borrowed"] else "",
                                                 u["source"], tier, u["features"]))
    return "bands: " + "; ".join(parts)


def _span_lines(f, n, out, indent="      "):
    if n <= 0:
        return
    spans = f["spans"]
    for s in spans[:n]:
        sub = (" [%s]" % s["sub"]) if s.get("sub") else ""
        out.append("%sL%d%s  %s" % (indent, s["line"], sub, s["text"]))
    if len(spans) > n:
        out.append("%s… %d more (use --spans N or --json)" % (indent, len(spans) - n))


# Feature classes for the compact report.  "style" and "lexicon" are what an
# edit can act on; "register" follows the kind of text, "format" the markup,
# "human" lists things to protect, and "specifics" are the content proxies.
SPECIFICS_KEYS = ("name_density", "numerals", "paren_pairs")
REGISTER_KEYS = frozenset(("sent_len_mean", "sent_len_sd", "sent_len_max", "para_len_mean",
                           "word_len_mean", "lex_mtld", "lex_mattr"))
FORMAT_KEYS = frozenset(("headings", "heading_title_case_share", "list_line_share", "bold_spans",
                         "bold_leadin_items", "emoji", "horizontal_rules"))
GROUP_TITLES = OrderedDict([
    ("rhythm", "RHYTHM"), ("punctuation", "PUNCTUATION"), ("formatting", "FORMATTING"),
    ("rhetoric", "RHETORICAL PATTERNS (form only; apply the deletion test)"),
    ("structure", "STRUCTURE AND CONTENT"),
    ("lexical", "LEXICON (patterns.json; categories are labelled by era)"),
    ("human", "HUMAN-SIDE FEATURES (protect; do not add by formula)"),
    ("german", "GERMAN-SPECIFIC"),
])
GENRE_GUESS_NOTE = (
    "GENRE GUESSED, NOT GIVEN: %s. Guessing is unreliable on human text (right for 5%% of "
    "German web texts and 11%% of English reports in the calibration run; it was tuned on "
    "model drafts). The genre decides every band: pass --genre academic|report|email|web|news.")


def feature_class(key, f):
    if key in SPECIFICS_KEYS:
        return "specifics"
    if key.startswith("lexicon_") and key != "lexicon_human_side":
        return "lexicon"
    if key in REGISTER_KEYS:
        return "register"
    if key in FORMAT_KEYS:
        return "format"
    if f.get("side") == "human":
        return "human"
    return "style"


def _is_sub(key):
    """Sub-rows of a family (shown as parts of contrast_total / lexicon_ai_total)."""
    return key.startswith(("contrast_", "lexicon_")) and key not in (
        "contrast_total", "lexicon_ai_total", "lexicon_clustered_paragraphs",
        "lexicon_human_side")


def _sight(feats):
    """(key, feature, spans to show) for every act-on-sight feature that fired."""
    out = []
    for k, f in feats.items():
        if not f["act_on_sight"]:
            continue
        spans = f.get("sight_spans", f["spans"])
        n = len(spans) if "sight_spans" in f else (f["count"] or 0)
        if n > 0:
            out.append((k, f, spans, n))
    return out


def _header(A, out, title="measure"):
    m = A.meta
    lang_s = m["variety"] if m["variety"] != m["lang"] else m["lang"]
    out.append("%s: %s" % (title, m.get("file") or "(text)"))
    out.append("language %s (%s; %s)   genre %s (%s)" % (
        lang_s, m.get("lang_confidence"), "; ".join(m.get("lang_evidence", [])[:4]),
        m["genre"] or "undetermined", m["genre_source"]))
    out.append("%d words of prose, %d sentences, %d fragments, %d paragraphs" % (
        m["words"], m["sentences"], m["fragments"], m["paragraphs"]))
    for note in m.get("notes", []):
        out.append("NOTE: " + note)
    if str(m.get("genre_source", "")).startswith("auto"):
        out.append("NOTE: " + GENRE_GUESS_NOTE % (m["genre"] or "no clear cues, so no genre and "
                                                  "no bands"))
    elif not m["genre"]:
        out.append("NOTE: genre not determined; pass --genre to apply bands.")
    return lang_s


def _footer(out):
    out.append("")
    out.append("~ = rate under %g per 1,000 words in a text under %d words: unstable."
               % (UNSTABLE_RATE, UNSTABLE_WORDS))
    out.append("Bands: p10–p90 of human reference texts measured with this script (sources and "
               "sizes in bands.json, _meta.corpora).")
    out.append("* = borrowed band, taken from the nearest calibrated text type. "
               "No overall score is computed.")
    out.append(LIMITS_LINE)


def _sight_block(A, out, n_spans):
    out.append("")
    out.append("ACT ON SIGHT")
    sight = _sight(A.features)
    if not sight:
        out.append("  none")
    for k, f, spans, n in sight:
        out.append("  %s (%s): %d" % (f["label"], k, n))
        _span_lines(dict(f, spans=spans), max(n_spans, 5), out)


def _compact_value(f):
    val = fmt_value(f) + (UNIT_SUFFIX.get(f["unit"], "") if f["value"] is not None else "")
    if f["value"] is None and f["count"] is not None and f["kind"] != "dist":
        val = "n=%d" % f["count"]
    return val + (" ~" if f.get("unstable") else "")


def render(A, n_spans=3):
    """The default report: what to act on, where to look, the content proxies,
    and one line per group for everything else.  render_full() prints every
    feature."""
    out = []
    m = A.meta
    lang_s = _header(A, out)
    feats = A.features
    _sight_block(A, out, n_spans)

    shown = set(k for k, _f, _s, _n in _sight(feats))
    oob = [(k, f) for k, f in feats.items() if f["status"] in ("above", "below")]
    out_keys = set(k for k, _f in oob)

    def family_has_sub(prefix):
        return any(k.startswith(prefix) and _is_sub(k) for k in out_keys)

    rows, older, other = [], [], []
    in_email_block = ("email_questions", "email_let_me_know", "question_marks") \
        if m["genre"] == "email" else ()
    for k, f in oob:
        cls = feature_class(k, f)
        if cls == "specifics" or k in shown or k in in_email_block:
            continue                    # shown under ACT ON SIGHT, SPECIFICS or E-MAIL
        if k == "contrast_total" and family_has_sub("contrast_"):
            continue                    # the sub-rows say which form it is
        if k == "lexicon_ai_total" and family_has_sub("lexicon_"):
            continue
        if cls == "style":
            rows.append((k, f))
        elif cls == "lexicon":
            (rows if (f.get("current_era") or k in ("lexicon_ai_total",
                                                    "lexicon_clustered_paragraphs"))
             else older).append((k, f))
        else:
            other.append((k, f))
    looks = [(k, f) for k, f in feats.items() if f.get("look") and k not in out_keys
             and k not in shown]

    out.append("")
    out.append("PLACES TO LOOK (outside the human p10–p90 band for %s / %s; hints, not an edit "
               "list)" % (lang_s, m["genre"] or "no genre"))
    out.append("  " + _bands_line(m))
    if m.get("typical_out_of_band"):
        t = m["typical_out_of_band"]
        out.append("  for scale: a human reference text of this kind is itself outside the band on "
                   "about %s of %s banded features" % (t.get("mean"), t.get("of")))
    if not (rows or older or other or looks):
        out.append("  none" + ("" if m["genre"] else " (no genre, so no bands)"))

    def table(pairs, spans=True):
        rr = [_row(f, k) for k, f in pairs]
        w0 = min(56, max(len(r[0]) for r in rr))
        for (k, f), r in zip(pairs, rr):
            out.append(("  %-*s  %12s  %-13s  %s" % (w0, r[0][:w0], r[2], r[3], r[4])).rstrip())
            if spans and f["side"] != "human":
                _span_lines(f, n_spans, out)
            shown.add(k)

    if rows:
        table(rows)
    for k, f in looks:
        out.append("  %s (%s): %s" % (f["label"], k, f.get("look_note") or
                                      (_compact_value(f) + ", no band")))
        _span_lines(f, n_spans, out)
        shown.add(k)
    if older:
        out.append("  word lists of older and other models (they show that a text is unusual for "
                   "its kind, not that it is a current draft):")
        table(older)
    if other:
        out.append("  also outside the band (register, markup and human-side features: they "
                   "describe the text and are not an edit list):")
        for k, f in other:
            out.append("    %s: %s (band %s, %s)" % (f["label"], _compact_value(f),
                                                     fmt_band(f["band"], f["unit"]), f["status"]))
            shown.add(k)

    out.append("")
    out.append("SPECIFICS (content proxies: names, numerals, parentheses)")
    thin = []
    for k in SPECIFICS_KEYS:
        f = feats.get(k)
        if f is None:
            continue
        r = _row(f, k)
        out.append(("  %-34s  %12s  %-13s  %s" % (r[0][:34], r[2], r[3], r[4])).rstrip())
        shown.add(k)
        if f["status"] == "below":
            thin.append(f["label"].split(" (")[0])
    if thin:
        out.append("  thin specifics (%s below the band): a question for the writer, not a style "
                   "edit. Ask what is missing; do not add names or figures." % ", ".join(thin))
    elif not m["genre"]:
        out.append("  no band without a genre; thin specifics are a question for the writer, not "
                   "a style edit.")
    else:
        out.append("  not below the band. Thin specifics would be a question for the writer, not "
                   "a style edit.")

    if m["genre"] == "email" and "email_questions" in feats:
        f = feats["email_questions"]
        qm = feats["question_marks"]
        out.append("")
        out.append("E-MAIL (human-side counts; do not add by formula)")
        out.append("  direct questions (question marks): %d%s" % (
            f["count"], ("   [rate %s, band %s, %s]" % (
                _compact_value(qm), fmt_band(qm["band"], qm["unit"]), qm["status"]))
            if qm["status"] != "no band" else ""))
        out.append("  “let me know”: %d   courtesy formulas: %d" % (
            feats["email_let_me_know"]["count"], feats["email_formulas"]["count"]))
        shown.update(("email_questions", "email_let_me_know"))

    out.append("")
    out.append("OTHER FEATURES BY GROUP (not listed above; --full prints every row)")
    groups = OrderedDict()
    for k, f in feats.items():
        groups.setdefault(f["group"], []).append((k, f))
    for g, title in GROUP_TITLES.items():
        if g not in groups:
            continue
        rest = [(k, f) for k, f in groups[g] if k not in shown and f["unit"] != "text"]
        n_in = sum(1 for _k, f in rest if f["status"] == "in band")
        n_no = sum(1 for _k, f in rest if f["status"] in ("no band", "abstained"))
        n_listed = sum(1 for k, _f in groups[g] if k in shown)
        line = "  %-12s %d in band, %d without a band" % (g + ":", n_in, n_no)
        if n_listed:
            line += ", %d listed above" % n_listed
        present = ["%s %s" % (k, _compact_value(f)) for k, f in rest
                   if f["status"] in ("no band", "abstained") and (f["count"] or 0) > 0
                   and f["side"] != "human" and not (_is_sub(k) and g == "rhetoric")]
        if present:
            line += "; present without a band: " + ", ".join(present[:8]) + (
                " …" if len(present) > 8 else "")
        out.append(line)
    _footer(out)
    return "\n".join(out)


def render_full(A, n_spans=3):
    """Every feature, group by group (the --full report)."""
    out = []
    m = A.meta
    lang_s = _header(A, out)
    feats = A.features
    _sight_block(A, out, n_spans)

    oob = [(k, f) for k, f in feats.items() if f["status"] in ("above", "below")]
    out.append("")
    out.append("OUT OF BAND (human p10–p90 for %s / %s)" % (lang_s, m["genre"] or "no genre"))
    out.append("  " + _bands_line(m))
    if m.get("typical_out_of_band"):
        t = m["typical_out_of_band"]
        out.append("  for scale: a human reference text of this kind is itself outside the band on "
                   "about %s of %s banded features" % (t.get("mean"), t.get("of")))
    if not oob:
        out.append("  none" + ("" if m["genre"] else " (no genre, so no bands)"))
    else:
        rows = [_row(f, k) for k, f in oob]
        w0 = min(52, max(len(r[0]) for r in rows))
        for (k, f), r in zip(oob, rows):
            out.append("  %-*s  %10s  %-12s  %s" % (w0, r[0][:w0], r[2], r[3], r[4]))
            _span_lines(f, n_spans, out)

    groups = OrderedDict()
    for k, f in feats.items():
        groups.setdefault(f["group"], []).append((k, f))
    for g, title in GROUP_TITLES.items():
        if g not in groups:
            continue
        out.append("")
        out.append(title)
        rows = []
        keep = []
        for k, f in groups[g]:
            if g != "rhythm" and f["count"] == 0 and f["status"] == "no band" \
                    and f["kind"] != "dist":
                continue        # zero and no band: listed in one line below
            if _is_sub(k):
                continue        # sub-rows are shown as parts of the total
            rows.append(_row(f, k))
            keep.append((k, f))
        if not rows:
            out.append("  nothing found")
        else:
            w0 = min(56, max(len(r[0]) for r in rows))
            w2 = max(len(r[2]) for r in rows)
            w3 = max(len(r[3]) for r in rows)
            for (k, f), r in zip(keep, rows):
                line = "  %-*s  %*s  %-*s  %s" % (w0, r[0][:w0], w2, r[2], w3, r[3], r[4])
                out.append(line.rstrip())
                if f.get("parts") and any(f["parts"].values()):
                    out.append("      " + ", ".join("%s %s" % (kk, vv)
                                                    for kk, vv in f["parts"].items() if vv))
                if f["status"] not in ("above", "below") and not f["act_on_sight"] \
                        and g in ("rhetoric", "lexical", "german", "structure") and f["count"] \
                        and f["side"] != "human":
                    _span_lines(f, n_spans, out)
                elif k in ("short_head_share",) and f["status"] not in ("above", "below"):
                    _span_lines(f, n_spans, out)
        if g == "lexical":
            eras = [(k, f) for k, f in groups[g] if f.get("era")]
            if eras:
                out.append("  by era: " + "; ".join(
                    "%s [%s] %s" % (k[len("lexicon_"):], f["era"],
                                    ("n=%d" % f["count"]) if f["value"] is None
                                    else "%s (%s)" % (_compact_value(f), f["status"]))
                    for k, f in eras))
        zero = [f["label"] for k, f in groups[g]
                if g != "rhythm" and f["count"] == 0 and f["status"] == "no band"
                and f["kind"] != "dist" and not k.startswith(("contrast_", "lexicon_"))]
        if zero:
            out.append("  zero: " + "; ".join(z.split(" (")[0] for z in zero))
    ex = feats.get("contrast_total", {}).get("excluded_scope_qualifiers")
    if ex:
        out.append("")
        out.append("Not counted as contrast (scope qualifier): " +
                   "; ".join("L%d %s" % (s["line"], s["match"]) for s in ex[:5]))
    _footer(out)
    return "\n".join(out)


def _compare_row(r):
    """One line of the before/after table as a tuple of strings, or None."""
    if r["unit"] == "text":
        return (r["label"], str(r["before"]), str(r["after"]), "", "", "")
    suf = UNIT_SUFFIX.get(r["unit"], "")
    if r["before"] is None and r["after"] is None:
        b_s, a_s = "n=%s" % r["count_before"], "n=%s" % r["count_after"]
        d_s = "%+d" % ((r["count_after"] or 0) - (r["count_before"] or 0))
    else:
        b_s = fmt_value(r["before"], r["unit"]) + suf
        a_s = fmt_value(r["after"], r["unit"]) + suf
        d = r["delta"]
        if d is None:
            d_s = ""
        elif r["unit"] == "share":
            d_s = "%+.0f pt" % (100 * d)
        elif r["unit"] == "count":
            d_s = "%+d" % d
        else:
            d_s = "%+.2f" % d
    st = r["status_after"] if r["status_before"] == r["status_after"] else \
        "%s → %s" % (r["status_before"], r["status_after"])
    return (r["label"], b_s, a_s, d_s, fmt_band(r["band"], r["unit"]), st)


def _print_table(table, out):
    if not table:
        return
    w = [min(50, max(len(t[0]) for t in table))] + [max(len(t[i]) for t in table + [
        ("feature", "before", "after", "delta", "band", "status")]) for i in range(1, 5)]
    out.append("  %-*s  %*s  %*s  %*s  %-*s  %s" % (
        w[0], "feature", w[1], "before", w[2], "after", w[3], "delta", w[4], "band", "status"))
    for t in table:
        out.append(("  %-*s  %*s  %*s  %*s  %-*s  %s" % (
            w[0], t[0][:w[0]], w[1], t[1], w[2], t[2], w[3], t[3], w[4], t[4], t[5])).rstrip())


def _counts(r):
    """' (count 2 → 2)' for a counted feature, so that a rate that moved only
    because the text got shorter is not read as new occurrences."""
    cb, ca = r.get("count_before"), r.get("count_after")
    if isinstance(cb, int) and isinstance(ca, int):
        tail = ", same count: the rate moved with the length" if cb == ca else ""
        return " (count %d → %d%s)" % (cb, ca, tail)
    return ""


def render_compare(B, Af, cmp_, n_spans=3, full=False):
    out = []
    m = Af.meta
    lang_s = m["variety"] if m["variety"] != m["lang"] else m["lang"]
    out.append("measure --compare: before = %s, after = %s" % (B.meta.get("file"), m.get("file")))
    out.append("language %s   genre %s (%s)" % (lang_s, m["genre"] or "undetermined",
                                               m["genre_source"]))
    out.append("words %d → %d (ratio %.2f), sentences %d → %d" % (
        B.meta["words"], m["words"],
        (m["words"] / B.meta["words"]) if B.meta["words"] else float("nan"),
        B.meta["sentences"], m["sentences"]))
    lg = cmp_.get("longer") or {}
    if lg.get("longer"):
        out.append("NOTE: the rewrite is LONGER than the original (%d → %d words, %+.0f%%). A "
                   "rewrite should not grow; check what was added."
                   % (lg["words_before"], lg["words_after"],
                      100.0 * (lg["words_after"] - lg["words_before"]) / lg["words_before"]))
    seen_notes = []
    for note in list(B.meta.get("notes", [])) + list(m.get("notes", [])):
        if note not in seen_notes:
            seen_notes.append(note)
            out.append("NOTE: " + note)
    if str(m.get("genre_source", "")).startswith("auto"):
        out.append("NOTE: " + GENRE_GUESS_NOTE % (m["genre"] or "no clear cues, so no genre and "
                                                  "no bands"))
    rows = cmp_["rows"]

    def lab(k):
        return "%s (%s)" % (rows[k]["label"], k) if k in rows else k

    out.append("")
    out.append("FLAGS")
    any_flag = False
    flagged = set()
    for k in cmp_["overshoot"]:
        any_flag = True
        flagged.add(k)
        r = rows[k]
        out.append("  OVERSHOOT   %s: %s → %s%s, band %s (was %s, now %s)" % (
            lab(k), fmt_value(r["before"], r["unit"]), fmt_value(r["after"], r["unit"]),
            _counts(r), fmt_band(r["band"], r["unit"]), r["status_before"], r["status_after"]))
        _span_lines(Af.features[k], n_spans, out)
    for s in cmp_["substitution"]:
        any_flag = True
        k = s["feature"]
        flagged.add(k)
        if s["kind"] == "substitution":
            out.append("  SUBSTITUTION  %s rose %d → %d while %s fell" % (
                lab(k), s["count_before"], s["count_after"], ", ".join(s["fell"])))
        else:
            out.append("  ROSE        %s rose %d → %d (introduced by the rewrite)" % (
                lab(k), s["count_before"], s["count_after"]))
        _span_lines(Af.features[k], n_spans, out)
    for k in cmp_["left_band"]:
        any_flag = True
        flagged.add(k)
        r = rows[k]
        out.append("  LEFT BAND   %s: %s → %s%s, band %s (now %s)" % (
            lab(k), fmt_value(r["before"], r["unit"]), fmt_value(r["after"], r["unit"]),
            _counts(r), fmt_band(r["band"], r["unit"]), r["status_after"]))
        _span_lines(Af.features[k], n_spans, out)
    for k in cmp_["zeroed"]:
        any_flag = True
        flagged.add(k)
        out.append("  NOW ZERO    %s: %d → 0 (zero is a signature too: in the writer's own "
                   "text check their rate; add nothing back only to raise a count)"
                   % (lab(k), rows[k]["count_before"]))
    for k in cmp_.get("new_look", []):
        any_flag = True
        flagged.add(k)
        f = Af.features[k]
        out.append("  NEW PLACE TO LOOK  %s: %s (in the rewrite, not in the original)"
                   % (lab(k), f.get("look_note") or _compact_value(f)))
        _span_lines(f, n_spans, out)
    for k, f, spans, n in _sight(Af.features):
        any_flag = True
        flagged.add(k)
        out.append("  ACT ON SIGHT  %s: %d in the rewrite" % (lab(k), n))
        _span_lines(dict(f, spans=spans), n_spans, out)
    if not any_flag:
        out.append("  none")
    if cmp_["entered_band"]:
        out.append("  moved into band: " + ", ".join(cmp_["entered_band"]))

    def visible(k, r):
        if _is_sub(k) and not ((r["count_before"] or 0) or (r["count_after"] or 0)):
            return False
        if r["before"] is None and r["after"] is None and not (r["count_before"] or r["count_after"]):
            return False
        if r["unit"] == "text":
            return True
        if r["before"] in (0, None) and r["after"] in (0, None) and \
                not (r["count_before"] or r["count_after"]) and r["status_after"] == "no band":
            return False
        return True

    out.append("")
    if full:
        out.append("BEFORE / AFTER")
        _print_table([_compare_row(r) for k, r in rows.items() if visible(k, r)], out)
    else:
        # compact: flagged rows, rows whose status changed or is outside the
        # band, pattern counts that changed, and the three content proxies
        def wanted(k, r):
            f = Af.features[k]
            if not visible(k, r):
                return False
            if r["unit"] == "text":
                return r["before"] != r["after"]
            if k in flagged or k in SPECIFICS_KEYS:
                return True
            if r["status_before"] != r["status_after"]:
                return True
            if r["status_after"] in ("above", "below"):
                return True
            if f["kind"] == "pattern" and feature_class(k, f) in ("style", "lexicon") \
                    and (r["count_before"] or 0) != (r["count_after"] or 0):
                return True
            return False
        keys = [k for k, r in rows.items() if wanted(k, r)]
        out.append("CHANGED OR OUTSIDE THE BAND (--full prints every row)")
        if keys:
            _print_table([_compare_row(rows[k]) for k in keys], out)
        else:
            out.append("  nothing")
        out.append("")
        out.append("NOT LISTED, BY GROUP")
        groups = OrderedDict()
        for k, f in Af.features.items():
            if k in rows and k not in keys and f["unit"] != "text":
                groups.setdefault(f["group"], []).append(rows[k])
        for g in GROUP_TITLES:
            if g not in groups:
                continue
            n_in = sum(1 for r in groups[g] if r["status_after"] == "in band")
            out.append("  %-12s %d in band before and after, %d without a band; nothing flagged"
                       % (g + ":", n_in, len(groups[g]) - n_in))
    out.append("")
    out.append("Overshoot = moved through the human band and out the other side. "
               "Substitution = a feature rose after another fell.")
    out.append("before: " + _bands_line(B.meta))
    out.append("after:  " + _bands_line(m))
    out.append("* = borrowed band, taken from the nearest calibrated text type. Each text is set "
               "against the band for its own length; the band shown is the rewrite's.")
    out.append("See bands.json for sources. No overall score is computed.")
    out.append(LIMITS_LINE)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def _read(path):
    if path == "-":
        data = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        return data.replace("\r\n", "\n").replace("\r", "\n")
    return tc.read_text(path)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Measure style features of a text against human bands (no overall score).")
    ap.add_argument("file", help="text or Markdown file to measure ('-' for stdin)")
    ap.add_argument("--lang", default="auto", choices=["en", "de", "de-ch", "auto"],
                    type=lambda s: s.lower(),
                    help="language; auto = function-word vote (de-ch forces Swiss variety)")
    ap.add_argument("--genre", default="auto", choices=list(GENRES) + ["auto"])
    ap.add_argument("--compare", metavar="BEFORE_FILE",
                    help="the original text; FILE is then the rewrite")
    ap.add_argument("--json", action="store_true", help="emit everything as JSON")
    ap.add_argument("--full", action="store_true",
                    help="text report with every feature of every group (default: compact)")
    ap.add_argument("--spans", type=int, nargs="?", const=10, default=3, metavar="N",
                    help="spans to print per feature in the text report (default 3; "
                         "--spans alone prints 10)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    try:
        text = _read(args.file)
        before_text = _read(args.compare) if args.compare else None
    except OSError as exc:
        sys.stderr.write("measure.py: cannot read input: %s\n" % exc)
        return 2
    # the skill's own [author: ...] markers are questions to the writer, not
    # text: leave them out so that their colons, question marks and brackets
    # are not measured as the rewrite's
    n_markers = tc.count_markers(text) + (tc.count_markers(before_text) if before_text else 0)
    text = tc.strip_markers(text)
    if before_text is not None:
        before_text = tc.strip_markers(before_text)

    bands = load_bands()
    lexicon = load_lexicon()
    forced = None if args.lang == "auto" else args.lang

    if before_text is None:
        A = analyze_text(text, lang=args.lang, genre=args.genre, bands=bands, lexicon=lexicon,
                         name=args.file)
        if args.json:
            out = json.dumps(A.to_json(), ensure_ascii=False, indent=1)
        else:
            out = (render_full if args.full else render)(A, args.spans)
    else:
        # language, variety and genre are fixed by the ORIGINAL, so that a
        # rewrite that drifted (ß in Swiss text) is measured against it
        bdoc = tc.parse(before_text)
        li = tc.detect_language(bdoc.prose_text() or before_text, forced=forced)
        genre = args.genre
        gsrc = None
        if genre == "auto":
            genre, why = detect_genre(bdoc, li["lang"])
            gsrc = "auto, guessed from the original (%s)" % why
        B = analyze_text(before_text, lang=li["lang"], genre=genre or "auto", bands=bands,
                         lexicon=lexicon, langinfo=li, name=args.compare)
        Af = analyze_text(text, lang=li["lang"], genre=genre or "auto", bands=bands,
                          lexicon=lexicon, langinfo=li, name=args.file)
        if gsrc:
            B.meta["genre_source"] = Af.meta["genre_source"] = gsrc
            B.meta["genre"] = Af.meta["genre"] = genre
        cmp_ = compare(B, Af)
        if args.json:
            out = json.dumps(OrderedDict([
                ("before", B.to_json()), ("after", Af.to_json()),
                ("deltas", cmp_["rows"]), ("overshoot", cmp_["overshoot"]),
                ("substitution", cmp_["substitution"]), ("left_band", cmp_["left_band"]),
                ("entered_band", cmp_["entered_band"]), ("zeroed", cmp_["zeroed"]),
                ("new_look", cmp_["new_look"]), ("longer", cmp_["longer"]),
                ("limits", LIMITS_LINE)]), ensure_ascii=False, indent=1)
        else:
            out = render_compare(B, Af, cmp_, args.spans, full=args.full)
    if n_markers and not args.json:
        out += "\n\nnote: %d [author: ...] marker(s) left out of the measurement" % n_markers
    sys.stdout.write(out + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
