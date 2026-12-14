#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared text handling for measure.py and fidelity.py.

Python 3.9+, standard library only, no network access, UTF-8 throughout.

What this module does
---------------------
* parse(text)            Splits plain text or Markdown into blocks (paragraph,
                         list item, heading, block quote, code, table, rule,
                         meta) and removes inline markup from prose, keeping a
                         map from prose offsets back to source line numbers.
* detect_language(text)  English/German by function-word vote, plus a
                         Swiss-variety check for German.
* split_sentences(text)  Rule-based sentence splitter for English and German.
* tokens / words         One tokenizer for both scripts, so that "per 1,000
                         words" means the same thing everywhere.

KNOWN LIMITATIONS (read before trusting a number)
-------------------------------------------------
1. Markdown is recognised by line-level rules, not by a CommonMark parser.
   Indented (four-space) code blocks are NOT treated as code, because plain
   e-mails and pasted text indent ordinary paragraphs. Nested block quotes,
   HTML blocks and reference-style links are handled only roughly.
2. A line that consists only of a bold span ("**Summary**") is counted as a
   heading. A short bold sentence on a line of its own is therefore also
   counted as a heading.
3. E-mail style header lines (Subject:, To:, Betreff: ...) are treated as
   metadata only within the first 12 lines of the file.
4. Sentence splitting is heuristic. Known failure modes:
   - Text written entirely in lower case is under-split (a full stop followed
     by a lower-case letter is taken as an abbreviation).
   - An unknown abbreviation followed by a capitalised word is split
     ("Mustermann jun. Der ..."). The abbreviation lists cover common cases.
   - A sentence that ends in a single capital letter ("Plan B. Then ...") is
     not split, because the same shape is an initial ("J. Smith").
   - German: "12. Platz" (ordinal) and "im Alter von 12. Danach ..."
     (sentence end) look alike. The splitter treats a one- or two-digit
     number plus full stop as an ordinal unless the next word is a typical
     sentence opener (article, pronoun, conjunction, adverb). A sentence that
     starts with a noun after such a number is therefore not split.
   - A line break inside a paragraph is a sentence boundary only when the
     line is short (under 40 characters) and the next line starts with a
     capital, digit or bracket. This recovers signature blocks and address
     lines; it can split a hard-wrapped paragraph whose line happens to be
     short.
5. Language detection is a function-word vote. Mixed-language documents get
   the majority language; very short texts (under about 8 function words)
   are reported with low confidence. Only English and German are known.
6. Swiss detection uses: no "ß", Swiss "ss" spellings of words that take "ß"
   in Germany and Austria (a fixed list of common stems), «guillemets»,
   CHF/Fr. amounts, apostrophe thousands separators and a short Helvetism
   list. A text without "ß" needs two points of evidence (an ss spelling
   counts double; "no ß" counts only from 250 words). A text WITH "ß" is
   still Swiss when ss spellings outnumber the "ß" at least three to one;
   the "ß" is then reported as a variety error. Austrian German is not
   distinguished from German German. A short German text without any word
   that would take "ß" and without the other cues is reported as "de".
7. Word counts treat a number with separators ("1'234.50", "12,5") as one
   word and hyphenated compounds as one word. Other tools count differently,
   so rates are comparable only against bands computed with this module.
"""

import bisect
import re
import unicodedata

__all__ = [
    "parse", "Document", "Block", "detect_language", "split_sentences",
    "word_tokens", "alpha_words", "count_words", "read_text", "PLACEHOLDER_CHAR",
    "PLACEHOLDER_RE", "URL_RE", "EMAIL_RE", "MARKER_RE", "strip_markers", "count_markers",
]

PLACEHOLDER_CHAR = "\uFFFC"   # stands in for a removed URL, e-mail address or code span

# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------

def read_text(path):
    """Read a file as UTF-8 (BOM tolerated); fall back to cp1252, then latin-1."""
    with open(path, "rb") as fh:
        data = fh.read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return unicodedata.normalize("NFC", text)


# ---------------------------------------------------------------------------
# Tokenizing
# ---------------------------------------------------------------------------

# number with separators | word (letters, inner apostrophes, inner hyphens)
_TOKEN_RE = re.compile(
    r"\d+(?:[.,'’\u00A0\u202F]\d+)*"
    r"|[^\W\d_]+(?:['’][^\W\d_]+)*(?:-[^\W_]+(?:['’][^\W\d_]+)*)*"
)
_ALPHA_RE = re.compile(r"[^\W\d_]")


def word_tokens(text):
    """All word and number tokens, in order, as strings."""
    return _TOKEN_RE.findall(text)


def alpha_words(text):
    """Word tokens that contain at least one letter (numbers excluded)."""
    return [t for t in _TOKEN_RE.findall(text) if _ALPHA_RE.search(t)]


def count_words(text):
    return len(_TOKEN_RE.findall(text))


# ---------------------------------------------------------------------------
# Markdown / plain-text block parsing
# ---------------------------------------------------------------------------

class Block(object):
    """One block of the source.

    kind   'para' | 'list' | 'heading' | 'quote' | 'code' | 'table' | 'rule'
           | 'meta' | 'footnote'
    text   prose with inline markup removed (lines joined by '\n');
           empty for code, table and rule
    raw    the untouched source lines joined by '\n'
    line   1-based line number of the first source line
    """
    __slots__ = ("kind", "text", "raw", "line", "line_starts", "line_numbers",
                 "level", "heading_style", "leadin", "leadin_text", "ordered", "n_bold")

    def __init__(self, kind, line):
        self.kind = kind
        self.text = ""
        self.raw = ""
        self.line = line
        self.line_starts = []     # offsets in .text where each source line starts
        self.line_numbers = []    # the source line number of each of those lines
        self.level = 0
        self.heading_style = ""   # 'atx' | 'setext' | 'bold'
        self.leadin = ""          # 'bold' | 'italic' | '' (label at the start of the block)
        self.leadin_text = ""     # the label itself; it is NOT part of .text
        self.ordered = False
        self.n_bold = 0

    def line_at(self, offset):
        """Source line number for an offset into .text."""
        if not self.line_starts:
            return self.line
        i = bisect.bisect_right(self.line_starts, offset) - 1
        if i < 0:
            i = 0
        return self.line_numbers[i]

    def __repr__(self):
        return "Block(%s, line %d, %r)" % (self.kind, self.line, self.text[:40])


class Document(object):
    __slots__ = ("text", "lines", "blocks", "n_nonblank_lines", "n_list_lines",
                 "n_bold_spans", "n_italic_spans", "n_urls", "n_inline_code")

    def __init__(self, text):
        self.text = text
        self.lines = text.split("\n")
        self.blocks = []
        self.n_nonblank_lines = 0
        self.n_list_lines = 0
        self.n_bold_spans = 0
        self.n_italic_spans = 0
        self.n_urls = 0
        self.n_inline_code = 0

    def prose_blocks(self):
        """Paragraphs and list items: the text that statistics are computed on."""
        return [b for b in self.blocks if b.kind in ("para", "list")]

    def by_kind(self, kind):
        return [b for b in self.blocks if b.kind == kind]

    def prose_text(self):
        return "\n\n".join(b.text for b in self.prose_blocks())


_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
_ATX_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_HR_RE = re.compile(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$")
_SETEXT_RE = re.compile(r"^\s{0,3}(={2,}|-{3,})\s*$")
_QUOTE_RE = re.compile(r"^\s{0,3}>\s?(.*)$")
_LIST_RE = re.compile(r"^(\s*)(?:([-*+•·–‣\u25E6\u25AA])|(\d{1,3})[.)])\s+(.*)$")
_TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
_BOLD_LINE_RE = re.compile(r"^\s*(\*\*|__)(?!\s)(.+?)(?<!\s)\1\s*:?\s*$")
_META_RE = re.compile(
    r"^\s*(?:\*\*|__)?(Subject|Betreff|To|From|An|Von|Cc|Bcc|Date|Datum|Re|AW|Fwd|WG|Sent|Gesendet)"
    r"\s*(?:\*\*|__)?\s*:\s*(?:\*\*|__)?(.*)$", re.I)
_REFDEF_RE = re.compile(r"^\s{0,3}\[[^\]^][^\]]*\]:\s+\S+")
_FOOTDEF_RE = re.compile(r"^\s{0,3}\[\^[^\]]+\]:\s*(.*)$")
_CHECKBOX_RE = re.compile(r"^\[[ xX]\]\s+")
_LEADIN_BOLD_RE = re.compile(r"^\s*(\*\*|__)(?!\s)([^*_\n]{1,80}?)(?<!\s)\1")
_LEADIN_ITALIC_RE = re.compile(r"^\s*(\*|_)(?!\s|\1)([^*_\n]{1,60}?[.:])\1(?=\s)")

# inline markup
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK_RE = re.compile(r"\[([^\]\n]+)\]\(\s*<?[^)\s]+>?(?:\s+\"[^\"]*\")?\s*\)")
_REFLINK_RE = re.compile(r"\[([^\]\n]+)\]\[[^\]\n]*\]")
_AUTOLINK_RE = re.compile(r"<(?:https?://|mailto:)[^>\s]+>")
URL_RE = re.compile(r"(?:https?://|ftp://|www\.)[^\s<>\"'“”«»)\]]+", re.I)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_FOOTREF_RE = re.compile(r"\[\^[^\]\s]+\]")
_BOLD_RE = re.compile(r"(\*\*|__)(?!\s)(.+?)(?<!\s)\1")
_ITALIC_STAR_RE = re.compile(r"(?<![\w*])\*(?![\s*])([^*\n]+?)(?<![\s*])\*(?![\w*])")
_ITALIC_US_RE = re.compile(r"(?<![\w_])_(?![\s_])([^_\n]+?)(?<![\s_])_(?![\w_])")
_STRIKE_RE = re.compile(r"~~(?!\s)(.+?)(?<!\s)~~")
_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?>")
_MULTISPACE_RE = re.compile(r"[ \t]{2,}")


def clean_inline(s, doc=None):
    """Remove inline Markdown/HTML from one line of prose.

    URLs, e-mail addresses and code spans are replaced by PLACEHOLDER_CHAR so
    that the sentence around them stays intact without adding words.
    """
    s = _HTML_COMMENT_RE.sub("", s)
    s = _IMAGE_RE.sub("", s)
    s = _LINK_RE.sub(lambda m: m.group(1), s)
    s = _REFLINK_RE.sub(lambda m: m.group(1), s)
    n_code = len(_INLINE_CODE_RE.findall(s))
    s = _INLINE_CODE_RE.sub(PLACEHOLDER_CHAR, s)
    s, n_auto = _AUTOLINK_RE.subn(PLACEHOLDER_CHAR, s)
    s, n_url = URL_RE.subn(_keep_trailing_punct, s)
    s, n_mail = EMAIL_RE.subn(PLACEHOLDER_CHAR, s)
    s = _FOOTREF_RE.sub("", s)
    s, n_bold = _BOLD_RE.subn(lambda m: m.group(2), s)
    s, n_it1 = _ITALIC_STAR_RE.subn(lambda m: m.group(1), s)
    s, n_it2 = _ITALIC_US_RE.subn(lambda m: m.group(1), s)
    s = _STRIKE_RE.sub(lambda m: m.group(1), s)
    s = _HTML_TAG_RE.sub("", s)
    s = _MULTISPACE_RE.sub(" ", s).strip()
    if doc is not None:
        doc.n_bold_spans += n_bold
        doc.n_italic_spans += n_it1 + n_it2
        doc.n_urls += n_auto + n_url + n_mail
        doc.n_inline_code += n_code
    return s, n_bold


def _keep_trailing_punct(m):
    url = m.group(0)
    tail = ""
    while url and url[-1] in ".,;:!?":
        tail = url[-1] + tail
        url = url[:-1]
    return PLACEHOLDER_CHAR + tail


def _take_leadin(block, line, doc):
    """Detach a bold or italic label at the start of a paragraph or list item
    ("**Cost:** ...", "*Resilience.* ...").  The label is a formatting
    feature; leaving it in the prose would add one-word "sentences"."""
    m = _LEADIN_BOLD_RE.match(line)
    kind = "bold"
    if not m:
        m = _LEADIN_ITALIC_RE.match(line)
        kind = "italic"
    if not m:
        return line
    rest = line[m.end():]
    label = m.group(2).strip()
    # a label is short and is followed by text; "**Note** that ..." is emphasis
    if len(label.split()) > 8 or not rest.strip():
        return line
    if not (label[-1:] in ".:!?" or rest.lstrip()[:1] in ":\u2013\u2014-.") :
        return line
    block.leadin = kind
    block.leadin_text = label
    if kind == "bold":
        doc.n_bold_spans += 1
    return rest.lstrip(" :\u2013\u2014-.")


def parse(text):
    """Parse plain text or Markdown into a Document."""
    doc = Document(text)
    lines = doc.lines
    n = len(lines)
    blocks = doc.blocks
    cur = None                 # open 'para' / 'list' / 'quote' / 'footnote' block
    cur_raw = []
    cur_clean = []
    cur_nums = []

    def flush():
        nonlocal cur, cur_raw, cur_clean, cur_nums
        if cur is not None:
            cur.raw = "\n".join(cur_raw)
            off = 0
            kept = []
            for ln, c in zip(cur_nums, cur_clean):
                if not c:
                    continue
                cur.line_starts.append(off)
                cur.line_numbers.append(ln)
                kept.append(c)
                off += len(c) + 1
            cur.text = "\n".join(kept)
            if cur.text or cur.kind in ("quote",):
                blocks.append(cur)
        cur = None
        cur_raw, cur_clean, cur_nums = [], [], []

    def add_simple(kind, lineno, raw, text="", **attrs):
        b = Block(kind, lineno)
        b.raw = raw
        b.text = text
        if text:
            b.line_starts = [0]
            b.line_numbers = [lineno]
        for k, v in attrs.items():
            setattr(b, k, v)
        blocks.append(b)
        return b

    i = 0
    # YAML front matter
    if n and lines[0].strip() == "---":
        for j in range(1, min(n, 200)):
            if lines[j].strip() in ("---", "..."):
                add_simple("meta", 1, "\n".join(lines[:j + 1]))
                i = j + 1
                break

    while i < n:
        line = lines[i]
        lineno = i + 1
        stripped = line.strip()

        # fenced code
        m = _FENCE_RE.match(line)
        if m:
            flush()
            fence = m.group(1)
            j = i + 1
            while j < n:
                mm = _FENCE_RE.match(lines[j])
                if mm and mm.group(1)[0] == fence[0] and len(mm.group(1)) >= len(fence) \
                        and not mm.group(2).strip():
                    break
                j += 1
            end = min(j, n - 1)
            add_simple("code", lineno, "\n".join(lines[i:end + 1]))
            i = end + 1
            continue

        if not stripped:
            flush()
            i += 1
            continue

        doc.n_nonblank_lines += 1

        # tables: a row with pipes followed/preceded by a separator, or |...| rows
        if (_TABLE_ROW_RE.match(line)
                or ("|" in line and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1])
                    and "|" in lines[i + 1])):
            flush()
            j = i
            while j < n and lines[j].strip() and ("|" in lines[j]):
                j += 1
            add_simple("table", lineno, "\n".join(lines[i:j]))
            doc.n_nonblank_lines += (j - i - 1)
            i = j
            continue

        # setext heading underline (must directly follow a one- or two-line paragraph)
        if cur is not None and cur.kind == "para" and 1 <= len(cur_raw) <= 2 \
                and _SETEXT_RE.match(line):
            level = 1 if stripped.startswith("=") else 2
            cur.kind = "heading"
            cur.level = level
            cur.heading_style = "setext"
            cur_raw.append(line)
            flush()
            i += 1
            continue

        if _HR_RE.match(line):
            flush()
            add_simple("rule", lineno, line)
            i += 1
            continue

        m = _ATX_RE.match(line)
        if m:
            flush()
            clean, _nb = clean_inline(m.group(2))
            add_simple("heading", lineno, line, clean, level=len(m.group(1)),
                       heading_style="atx")
            i += 1
            continue

        m = _QUOTE_RE.match(line)
        if m:
            if cur is None or cur.kind != "quote":
                flush()
                cur = Block("quote", lineno)
            clean, _nb = clean_inline(m.group(1))
            cur_raw.append(line)
            cur_clean.append(clean)
            cur_nums.append(lineno)
            i += 1
            continue

        if _REFDEF_RE.match(line):
            flush()
            add_simple("meta", lineno, line)
            i += 1
            continue

        m = _FOOTDEF_RE.match(line)
        if m:
            flush()
            cur = Block("footnote", lineno)
            clean, _nb = clean_inline(m.group(1))
            cur_raw.append(line)
            cur_clean.append(clean)
            cur_nums.append(lineno)
            i += 1
            continue

        if lineno <= 12:
            m = _META_RE.match(line)
            if m and (cur is None or cur.kind != "para"):
                flush()
                clean, _nb = clean_inline(m.group(2))
                add_simple("meta", lineno, line, clean)
                i += 1
                continue

        m = _LIST_RE.match(line)
        if m:
            flush()
            doc.n_list_lines += 1
            cur = Block("list", lineno)
            cur.ordered = m.group(3) is not None
            body = _CHECKBOX_RE.sub("", m.group(4))
            body = _take_leadin(cur, body, doc)
            clean, nb = clean_inline(body, doc)
            cur.n_bold += nb
            cur_raw.append(line)
            cur_clean.append(clean)
            cur_nums.append(lineno)
            i += 1
            continue

        m = _BOLD_LINE_RE.match(line)
        if m and len(m.group(2).split()) <= 12 and "**" not in m.group(2):
            flush()
            clean, _nb = clean_inline(m.group(2))
            add_simple("heading", lineno, line, clean.rstrip(":"), level=7,
                       heading_style="bold")
            i += 1
            continue

        # paragraph text or continuation of an open list item / footnote
        if cur is None or cur.kind == "quote":
            flush()
            cur = Block("para", lineno)
            line = _take_leadin(cur, line, doc)
        clean, nb = clean_inline(line, doc)
        cur.n_bold += nb
        cur_raw.append(line)
        cur_clean.append(clean)
        cur_nums.append(lineno)
        i += 1

    flush()
    return doc


# Template slots and open markers: [Name], {{company}}, XXX, TBD, TODO.
# Not matched: numeric citations [12], footnote markers [^1], task boxes [ ] [x].
# A bracket over 80 characters counts only when it opens like a template
# instruction ("[Briefly state the impact, e.g. ...]", "[Hier kurz ...]").
PLACEHOLDER_RE = re.compile(
    r"\[(?!\s*\]|[xX ]\]|\^|\d+(?:\s*[,;\u2013-]\s*\d+)*\]|@)[^\[\]\n]{1,80}\](?![(\[])"
    r"|\[(?:Briefly|Insert|Add|Describe|State|Explain|Include|Mention|Specify|Summari[sz]e|"
    r"Give|List|Enter|Fill in|Kurz|Hier|Bitte|Beschreib\w*|F\u00fcg\w*|Nenn\w*|Erg\u00e4nz\w*|"
    r"Erkl\u00e4r\w*|Einf\u00fcg\w*|Platzhalter)\b[^\[\]\n]{1,300}\](?![(\[])"
    r"|\{\{[^{}\n]{1,60}\}\}|\bXX+\b|\bTBD\b|\bTODO\b|\bLorem ipsum\b")

# The skill's own markers for the writer: [author: which studies?],
# [Autor: welche Zahl?].  The meter and the fidelity check leave them out,
# because they are questions to the writer and not part of the text.
MARKER_RE = re.compile(
    r"[ \t]?\[(?:authors?|writer|autor(?:in|\*in)?|verfasser(?:in)?)\s*:[^\[\]\n]{0,300}\]",
    re.I)


def strip_markers(text):
    """The text with the skill's own [author: ...] markers removed.  Line
    breaks are kept, so line numbers do not move."""
    return MARKER_RE.sub("", text)


def count_markers(text):
    return len(MARKER_RE.findall(text))


# ---------------------------------------------------------------------------
# Language and variety detection
# ---------------------------------------------------------------------------

_EN_FUNC = frozenset("""the and of to is that it for with as are this be by on not or from
have has but they we you which their can will would there been were our your if about
more than when what its do does did these those should could into""".split())
_DE_FUNC = frozenset("""der die das und ist nicht mit für auf ein eine den dem des zu von
sich auch wir ich sie werden wird sind im bei oder aber als wie dass einen einer einem
nach aus durch über noch nur wenn kann um zum zur hat haben diese dieser wurde sehr
unsere unser ihre ihr vom beim keine kein""".split())

# Words spelled with ß in Germany and Austria; the Swiss spelling has ss.
_SWISS_SS_RE = re.compile(
    r"\b(?:gross\w*|grösse\w*|grösst\w*|heiss\w*|weiss(?:e[nrms]?|t)?|ausser\w*|äusser\w*|"
    r"strasse\w*|\w+strasse|schliess\w*|abschliess\w*|anschliess\w*|ausschliess\w*|"
    r"gemäss|massnahme\w*|massgeb\w*|massstab\w*|regelmässig\w*|\w+mässig\w*|mässig\w*|"
    r"grüsse\w*|grüssen|gruss|begrüss\w*|fuss\w*|spass\w*|bloss\w*|draussen|süss\w*|"
    r"stoss\w*|verstoss\w*|fliess\w*|geniess\w*|giess\w*|liess\w*|verliess\w*|"
    r"einschliesslich|ausschliesslich|schliesslich|dreissig\w*|fleiss\w*|reiss\w*|"
    r"beschliess\w*|entschliess\w*)\b", re.I)
_HELVETISM_RE = re.compile(
    r"\b(?:Velo\w*|parkier\w+|Offerte\w*|allfällig\w*|Traktand\w+|Spital\w*|zügeln|"
    r"grillier\w+|innert|bis anhin|Billett\w*|Trottoir\w*|Grüezi|Unterbruch\w*)\b")
_CHF_RE = re.compile(r"\bCHF\b|\bFr\.\s?\d|\bSFr\b|\b\d+\s*Franken\b|\bRappen\b")
_APOS_THOUSANDS_RE = re.compile(r"\b\d{1,3}(?:['’]\d{3})+\b")
_GUILLEMET_OUT_RE = re.compile(r"«[^«»\n]{1,300}»")


def detect_language(text, forced=None):
    """Return a dict: lang ('en'|'de'), variety ('en'|'de'|'de-CH'),
    confidence ('high'|'low'), evidence (list of strings), counts."""
    toks = [t.lower() for t in alpha_words(text)]
    en = sum(1 for t in toks if t in _EN_FUNC)
    de = sum(1 for t in toks if t in _DE_FUNC)
    umlauts = len(re.findall(r"[äöüÄÖÜß]", text))
    if forced in ("en", "de"):
        lang = forced
        conf = "given"
    elif forced in ("de-ch", "de-CH"):
        lang = "de"
        conf = "given"
    else:
        if de > en or (de == en and umlauts > 0):
            lang = "de"
        else:
            lang = "en"
        total = en + de
        margin = abs(en - de)
        conf = "high" if total >= 8 and margin >= max(3, 0.2 * total) else "low"
    info = {"lang": lang, "variety": lang, "confidence": conf,
            "evidence": ["function words: en=%d, de=%d" % (en, de)],
            "en_function_words": en, "de_function_words": de}
    if lang == "de":
        sw = detect_swiss(text, n_words=len(toks))
        info.update(sw)
        if forced in ("de-ch", "de-CH"):
            info["variety"] = "de-CH"
        info["evidence"].extend(sw["swiss_evidence"])
    return info


def detect_swiss(text, n_words=None):
    """Swiss Standard German cues. Returns variety 'de-CH' or 'de' plus evidence."""
    if n_words is None:
        n_words = len(alpha_words(text))
    eszett = text.count("ß") + text.count("ẞ")
    ss_forms = _SWISS_SS_RE.findall(text)
    guillemets = len(_GUILLEMET_OUT_RE.findall(text))
    chf = len(_CHF_RE.findall(text))
    apos = len(_APOS_THOUSANDS_RE.findall(text))
    helv = len(_HELVETISM_RE.findall(text))
    points = 0.0
    ev = []
    if ss_forms:
        points += 2
        ev.append("%d Swiss ss spelling(s), e.g. %s" % (len(ss_forms), ss_forms[0]))
    if eszett == 0 and n_words >= 250:
        points += 1
        ev.append("no ß in %d words" % n_words)
    if guillemets:
        points += 1
        ev.append("«guillemets» ×%d" % guillemets)
    if chf or apos:
        points += 1
        ev.append("CHF/Fr. amounts or apostrophe thousands ×%d" % (chf + apos))
    if helv:
        points += 1
        ev.append("Helvetism(s) ×%d" % helv)
    if eszett == 0:
        swiss = points >= 2
    else:
        # ß is present. Still Swiss if the Swiss cues clearly dominate: then
        # the ß is a variety error that measure.py and fidelity.py report.
        n_ss = len(ss_forms)
        swiss = (n_ss >= 3 and n_ss >= 3 * eszett) or \
                (n_ss >= 2 and n_ss >= 2 * eszett and points >= 3)
        if eszett:
            ev.append("ß ×%d" % eszett)
    return {"variety": "de-CH" if swiss else "de", "swiss_points": points,
            "swiss_evidence": ev, "eszett": eszett, "swiss_ss_forms": len(ss_forms)}


# ---------------------------------------------------------------------------
# Sentence splitting
# ---------------------------------------------------------------------------

_TERMINALS = ".!?…"
_CLOSERS = "\"'”“’‘»«›‹)]*_"
_OPENERS = "\"'„“‚‘«»‹›([—–"

# Abbreviations after which a sentence never ends. Matched case-sensitively
# against the text immediately before the boundary candidate, so that the
# ordinary words "no", "art", "max", "mag", "so", "do" are not mistaken.
_ABBR_LEFT = r"(?:^|[\s(\[\u201E\u201C\u00AB\"'/\-])"
_NEVER_END = (
    r"[zZ]\.\s?B|[dD]\.\s?h|u\.\s?U|z\.\s?T|i\.\s?d\.\s?R|v\.\s?a|s\.\s?o|s\.\s?u|o\.\s?g|"
    r"[iI]\.\s?e|[eE]\.\s?g|"
    r"Dr|Prof|Mr|Mrs|Ms|Mx|Dipl|Univ|Messrs|"
    r"[cC]a|vs|bzw|[gG]gf|inkl|exkl|[eE]vtl|[vV]gl|sog|bspw|zzgl|abzgl|"
    r"Abb|Fig|Figs|Hrsg|Eds|[cC]f|approx|resp|viz|pp|[vV]ol|Nr|Nos|Rn|Aufl|Jg|Bd|Kap|"
    r"Ziff|Abs|engl|lat|usw\.\s?usf"
)
_NEVER_END_RE = re.compile(_ABBR_LEFT + r"(?:" + _NEVER_END + r")\.$")
# Abbreviations only when a number follows ("No. 5", "Art. 12", "S. 34").
_NUM_ABBR_RE = re.compile(
    _ABBR_LEFT + r"(?:No|no|Art|art|p|S|Tab|tab|Sec|sec|Ch|ch|Eq|eq|Ref|ref|max|min|Tel|Fax|"
    r"Par|par|Anm|Pos|Pkt|Lit|lit)\.$")
# Titles: an abbreviation when a name (capitalised, not a typical opener) or a
# number follows ("Fr. Meier", "St. Gallen", "Fr. 3.50").
_TITLE_ABBR_RE = re.compile(_ABBR_LEFT + r"(?:Fr|Hr|St|Mag|Ing|Lic|Ed|Sen|Rep|Gov|Gen|Col|Capt|Rev)\.$")
# Abbreviations that can end a sentence: split only before a typical opener.
_MAY_END = (
    r"etc|usw|usf|u\.\s?a|u\.\s?ä|o\.\s?ä|u\.\s?Ä|o\.\s?Ä|et\sal|al|Inc|Ltd|Co|Corp|Jr|Sr|"
    r"a\.m|p\.m|U\.S|U\.K|E\.U|Str|Jh|Chr|Std|Min|Sek|Mio|Mrd|Tsd|Jan|Feb|Mär|Apr|Jun|Jul|"
    r"Aug|Sept|Okt|Oct|Nov|Dez|Dec"
)
_MAY_END_RE = re.compile(_ABBR_LEFT + r"(?:" + _MAY_END + r")\.$")
_INITIAL_RE = re.compile(r"(?:^|[\s(\[„“«\"'/\-.])[^\W\d_]\.$")
_UNIT_LETTER_RE = re.compile(r"\d\s?[A-Za-z]\.$")
_NUM_DOT_RE = re.compile(r"(?:^|[^\w.,])(\d{1,4})\.$")

_DE_MONTHS = frozenset("""januar jänner februar märz maerz april mai juni juli august
september oktober november dezember jan feb mär apr jun jul aug sep sept okt nov dez""".split())

_STARTERS = {
    "en": frozenset("""The This That These Those It He She We They I You In On At For But
And However If When As A An There Our My His Her Their Its So Then After Before Since
While Although To By With From What Why How Who Where Some Many Most All No Not One Two
Each Every Both Such Here Now Yet Or Also Still Thus Therefore Moreover Furthermore
Additionally Finally First Second Third Next Meanwhile Instead Please Thank Thanks Let
Do Does Did Is Are Was Were Can Could Would Should Will Have Has Had Because Once
Overall Another Other Several Few Despite During Without Within Under Over""".split()),
    "de": frozenset("""Der Die Das Den Dem Des Ein Eine Einer Einem Einen Er Sie Es Wir Ich
Ihr Du Man Dies Diese Dieser Dieses Diesem Diesen Und Aber Doch Denn Oder Wenn Als Weil
Da Dass Ob Wie Was Wer Wo Warum In Im Am An Auf Aus Bei Mit Nach Seit Von Vom Vor Zu Zum
Zur Für Über Unter Durch Um Ohne Gegen Bis Während Trotz Wegen Auch Noch Nur So Dann
Danach Dabei Damit Dazu Dafür Daher Darum Deshalb Dennoch Jedoch Zudem Außerdem Ausserdem
Allerdings Hier Dort Heute Jetzt Nun Schon Bereits Bisher Zwar Nicht Kein Keine Alle
Viele Einige Manche Jede Jeder Jedes Unser Unsere Mein Meine Sein Seine Ihre Ihren Zwei
Drei Insgesamt Zusätzlich Darüber Dadurch Trotzdem Schließlich Schliesslich Laut Ab
Seitdem Später Anschließend Anschliessend Bitte Vielen Danke Gerne Sollte Sollten Kann
Können Wird Werden Ist Sind War Waren Hat Haben Hatte Gibt Wäre Hätte Falls Sobald
Nachdem Bevor Obwohl Welche Welcher Welches Dagegen Hinzu Erst Erstens Zweitens Zunächst
Zuerst Ebenso Ebenfalls Gleichzeitig Somit Folglich Letztlich Natürlich Vielleicht
Wahrscheinlich Leider Genau Kurz Fazit Dieses Jene Solche Beide Mehr Weniger Seither
Gemäss Gemäß Sowohl Weder Entweder Anders Ähnlich Wichtig Entscheidend""".split()),
}


class Sentence(object):
    __slots__ = ("start", "end", "text", "terminal", "n_words")

    def __init__(self, start, end, text, terminal):
        self.start = start
        self.end = end
        self.text = text
        self.terminal = terminal     # ends in . ! ? … or : (a complete sentence unit)
        self.n_words = count_words(text)

    def __repr__(self):
        return "Sentence(%r)" % self.text


def _next_word(text, pos):
    m = re.compile(r"[^\W\d_]+").match(text, pos)
    return m.group(0) if m else ""


def _skip_openers(text, pos):
    n = len(text)
    while pos < n and text[pos] in _OPENERS:
        pos += 1
    return pos


def _is_boundary(text, i, j, k, m, lang):
    """Decide whether the terminal run text[i:j] (closers up to k, next
    non-space character at m) ends a sentence."""
    n = len(text)
    run = text[i:j]
    had_closer = k > j
    q = _skip_openers(text, m)
    nxt = text[q] if q < n else ""
    opener_present = q > m
    before = text[max(0, j - 16):j]

    if "!" in run or "?" in run:
        if had_closer and nxt.islower() and not opener_present:
            return False            # "Why?" he asked.  /  (sic!) and so on
        return True

    if run in ("...", "…") or (len(run) >= 2 and set(run) == {"."}):
        return bool(nxt) and (nxt.isupper() or (opener_present and not nxt.islower()))

    # single full stop
    if not nxt:
        return True
    if nxt.islower():
        return False
    word = _next_word(text, q)
    starters = _STARTERS.get(lang, _STARTERS["en"])

    if _NEVER_END_RE.search(before):
        return False
    if _MAY_END_RE.search(before):
        if nxt.isdigit():
            return False
        return word in starters
    if _NUM_ABBR_RE.search(before) and nxt.isdigit():
        return False
    if _TITLE_ABBR_RE.search(before):
        if nxt.isdigit() or (nxt.isupper() and word not in starters):
            return False
    if _INITIAL_RE.search(before) and not _UNIT_LETTER_RE.search(before):
        # a single letter plus full stop: an initial or a spaced abbreviation.
        # Split only if the next word is a clear opener AND the letter is
        # lower case ("... Variante b. Die ..."), never after a capital initial.
        return before[-2].islower() and word in starters
    mnum = _NUM_DOT_RE.search(before)
    if mnum:
        if nxt.isdigit() and lang == "de":
            return False                         # 15. 3. 2024
        if lang == "de":
            if word.lower() in _DE_MONTHS:
                return False                     # 15. März
            if len(mnum.group(1)) <= 2 and word and word not in starters:
                return False                     # 3. Quartal, 21. Jahrhundert
        return True
    return nxt.isupper() or nxt.isdigit() or opener_present or not nxt.isalpha()


def split_sentences(text, lang="en"):
    """Split one block of prose into Sentence objects (offsets into text)."""
    n = len(text)
    bounds = []          # end offsets (exclusive) of sentences
    i = 0
    line_start = 0
    while i < n:
        c = text[i]
        if c in _TERMINALS:
            j = i
            while j < n and text[j] in _TERMINALS:
                j += 1
            k = j
            while k < n and text[k] in _CLOSERS:
                k += 1
            if k >= n:
                bounds.append(n)
                i = n
                break
            if text[k].isspace():
                m = k
                while m < n and text[m].isspace():
                    m += 1
                if m >= n:
                    bounds.append(n)
                    i = n
                    break
                if _is_boundary(text, i, j, k, m, lang):
                    bounds.append(k)
                    if "\n" in text[k:m]:
                        line_start = text.rfind("\n", k, m) + 1
                    i = m
                    continue
                if "\n" in text[k:m]:
                    line_start = text.rfind("\n", k, m) + 1
                i = m
                continue
            i = j if j > i else i + 1
            continue
        if c == "\n":
            line_len = len(text[line_start:i].strip())
            m = i
            while m < n and text[m].isspace():
                m += 1
            nxt = text[m] if m < n else ""
            prev = text[i - 1] if i > 0 else ""
            if nxt and 0 < line_len < 40 and (nxt.isupper() or nxt.isdigit() or nxt in "[(")\
                    and prev not in ",;-–":
                bounds.append(i)
            elif nxt and prev == "," and line_len < 40 and nxt.isupper():
                # "Dear Ms Smith,\nThank you ..." / "Kind regards,\nAnna"
                bounds.append(i)
            line_start = i + 1
            i += 1
            continue
        i += 1
    if not bounds or bounds[-1] < n:
        bounds.append(n)

    out = []
    start = 0
    for b in bounds:
        seg = text[start:b]
        stripped = seg.strip()
        if stripped:
            lead = len(seg) - len(seg.lstrip())
            s0 = start + lead
            core = stripped.rstrip(_CLOSERS + " ")
            terminal = bool(core) and core[-1] in ".!?…:"
            sent = Sentence(s0, s0 + len(stripped), stripped, terminal)
            if sent.n_words > 0:
                out.append(sent)
        start = b
    return out
