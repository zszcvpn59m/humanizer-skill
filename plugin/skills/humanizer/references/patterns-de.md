# German patterns: word and sentence level (DE, CH, AT)

Status: 1 December 2026. Entries are dated because these habits change with each model generation. Choices above the sentence, such
as invented specifics, restatement and the skeleton every model shares, are in `structure.md`.

## 1. How to use this file

Current Claude German is idiomatic: in 32 fresh drafts from the four current models the genre conventions are right, there is no
hard calque, and the tells that German catalogues predict are absent (section 5). Such a draft is marked above the sentence
(`structure.md`), by the habits in section 4 and by evenly polished wording, and German drafts that were trimmed and otherwise left
as written lost to plain rewrites with every judge [blind test, Dec 2026, Claude judges]. So an AI draft is rewritten sentence by
sentence (SKILL.md, step 5), and section 4 says what the rewrite should not carry over. Text from older or other models also needs
sections 5 and 6; the writer's own German needs section 2 and the light edit (SKILL.md, step 3).

Each entry in section 4 is ordinary German that marks a text through rate, clustering or emptiness, never through one occurrence.
Examples are labelled DE or CH and quoted in the marks of their variety.

## 2. Variety and typography

Take the variety from the input, not the request, and keep it. Swiss text (CH) shows ss for ß (Strasse, Grüsse), «…», CHF or «Fr.»,
an apostrophe in large numbers and Helvetisms; Austrian text (AT) follows German (DE) in spelling and quotation marks and has words of
its own („Jänner“). A text without cues keeps what it has, and where the destination makes the variety matter, ask the writer.

| Point | DE | CH |
|---|---|---|
| ß | Straße, Grüße, heißt, gemäß | no ß: Strasse, Grüsse, heisst, gemäss; ä, ö and ü stay |
| Quotation marks | „…“ (in books also »…«) | «…», pointing outward |
| Salutation | „Sehr geehrte Frau Kunz,“ then lower case | «Guten Tag Frau Kunz», no comma, next line capitalised (see below) |
| Closing | „Mit freundlichen Grüßen“ | «Freundliche Grüsse» is typical, «Mit freundlichen Grüssen» a little more formal |
| Time | 14:30 Uhr (14.30 Uhr also occurs) | 14.30 Uhr; 14:30 in timetables and software |
| Money | 1.234,50 € (AT: € 1.234,50) | CHF 1'234.50, or «1234 Franken» and «Fr. 1234.50» |
| Gedankenstrich | spaced en dash, „Wort – Wort“ | the same |

Fixed at one sighting, whoever wrote the text, after a look at the place: ß or „…“ in Swiss text, an em dash glyph, a mix of
quotation-mark systems. Names and quotations keep their spelling, and amounts and times their notation, so a notation that does not
fit the variety is queried and left. The salutation follows the origin. In a model's draft, salutation, first line and closing take
the text's variety (Swiss: no comma, then a capital) and the form the writer would use for this reader (`genre-email.md`, section 5);
in the writer's own text they stay, since many Swiss writers set the comma. Three drafts mix varieties, more often in conventions
than in spelling, such as «25'000» beside amounts in euros [measured: Nov 2026 Claude drafts]. Without code execution, compare the
result with the input and this table, each number with its notation.

Swiss numbers come in two systems [external data: Federal Chancellery guidance, second-hand; Unicode CLDR, Nov 2026]. Federal style
has a decimal comma («3,5 Prozent»), a point only between francs and Rappen, a fixed space from five digits («10 000»), «Franken» in
running text and «Fr. 45.–» in brackets and tables; business style has the point throughout, the apostrophe («10'000») and CHF first
(«CHF 45.00»). Keep the text's system. A point as thousands separator («25.000») belongs to neither and is a question.

Helvetisms stay [external data: Duden labels, second-hand, Nov 2026]: «Velo», «parkieren», «Traktandum», «zügeln», «bis anhin»,
«Offerte», «Lernende» (apprentice), and «allfällig», «Spital» and «innert», which Austria shares; pan-German «Mitarbeitende» stays
too. No Helvetism goes into DE or AT text. Where a draft mixes «Velo» and «Rad», as two did, the client's word decides, so ask.

Dashes [measured: Nov 2026 Claude drafts]. German prose does not use the em dash (—): no rule text was found, but only 10 of 1,479
human German texts have one. It becomes the spaced en dash, as does a spaced hyphen used as a dash, or in an AI draft the sentence is
recast. The Gedankenstrich itself is ordinary German. The writer's own stay; in an AI draft a run of them is edited like any other
device, with a comma, full stop or parentheses, not a colon in each gap.

Quotation marks [measured: Nov 2026 Claude drafts]. Straight double quotes used consistently are acceptable in German reports and
e-mails, as the human reference texts of German news and reports use them, and stay in the writer's own text. In an AI draft of Swiss
web, magazine or report copy, set «…». A mix is fixed on sight. The meter's band for straight quotes describes register and is no
instruction.

Source strength: the ß rule is solid. Guillemets and the point in times rest on LanguageTool's Swiss rules and second-hand Federal
Chancellery guidance, which Unicode CLDR does not follow (it gives „…“ and 15:30), so software output is no argument against them.
The comma-less salutation comes from Swiss Post and trade guides.

## 3. Residue: act on sight

One occurrence justifies the edit, after a look at the place.

- Bracketed placeholders («[Bestellnummer]», «[Datum, z. B. in fünf Werktagen]») stand in all four supplier e-mails and three of four
  team e-mails [measured: Nov 2026 Claude drafts]. A bracket in human German is usually an editorial «[…]» or a legal reference, so
  read the span first. A real placeholder stays visible (SKILL.md, step 5).
- Chat residue: a sentence to the person who asked for the text («Hier ist die überarbeitete Fassung:», constructed) goes; the same
  words addressed to an e-mail's recipient stay.
- Markdown in an e-mail body (a bold `**Betreff:**` in four of eight e-mails) follows `genre-email.md`, section 2, and a hedge about
  the study's own facts („trotz Randomisierung (sofern vorgenommen)“, three of four discussions) becomes a marker (`structure.md`,
  section 3). A generic «(sofern vorhanden)» and hedges on inferences stay.

## 4. Habits of current Claude models in German (November 2026)

Read from 32 drafts by Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5 (eight tasks in four genres) and compared by the meter with
pre-2022 human German; counts are drafts out of 32 unless stated. The models share one profile: Opus 5.5 is the most rhetorical,
Haiku 5.5 the most monotone and nearest to section 5, Sonnet 5.5 has the most calques, Fable 5.2 is the plainest. The entries are for
AI drafts. In the writer's own text the same devices are the writer's and stay, unless a reader would stumble (SKILL.md, step 3).

### Dreierfigur: lists of three [measured: Nov 2026 Claude drafts]
In 23 drafts at 7 to 10 per 1,000 words, none in e-mail; reports run at 7.4 against 2.4 in human reports. Most are noun lists
(«Kommunikation, Koordination und Wissenstransfer») that present a list as representative without saying which item matters. In an
AI draft the items stay and the three-beat shape need not: say them as the sentence would carry them. A real inventory
(«Versand-, Prüf- und Wiedereinlagerungskosten») keeps its length, and an item goes only when it adds nothing, as an interchangeable
or merely evaluative one does. Do not cut every triad to a pair or choose yourself which item goes, since the shorter list claims
less; where the text later uses only one item, the others are a question for the writer.
- CH: «Jedes Lager wird geprüft, jeder Zug ersetzt, jede Kette vermessen.» → «Wir prüfen jedes Lager, ersetzen die Züge und messen
  die Kette nach.» The three tasks stay; the drumbeat of «jedes … jeder … jede» and the clipped passive go. Both judges named this
  passage as polished copy left in place [blind test, Dec 2026, Claude judges].
- CH: «… auf Abläufe, Entscheidungswege und das Arbeitsergebnis aus.», in a paper that studies only the result: the items stay, and
  the note can ask «Untersucht die Arbeit alle drei oder nur das Arbeitsergebnis?»

### The colon as the only joint, and the label before it [measured: Nov 2026 Claude drafts]
27 drafts join clauses with a colon, about five per 1,000 words, beside four semicolons and no Gedankenstrich in running prose. The
rate is inside the human range in every genre; a reader notices one shape repeated in a short text, as in consecutive list items of
one post („Bei Kilometer 15 war klar: …“, „Im Team ist es genauso: …“). A colon before an explanation or a list is idiomatic. Where
colons repeat, write two sentences, or «weil» or «denn» where the text states the cause, and no Gedankenstrich or semicolon instead.
Twelve drafts, five of them e-mails, put a label before a colon. A verdict label («Unterm Strich:», «Ich sage es offen:») goes, with
its sentence where the verdict was already given; a framing label («Bitte beachten Sie:», „kurz zur Info:“) gets the deletion test.
- CH: «Ich sage es offen: Wenn wir bis dahin keinen festen Termin haben oder dieser für uns nicht mehr tragbar ist, werden wir einen
  Teil der Bestellung stornieren … müssen.» → «Wenn wir bis dahin keinen festen Termin haben oder er für uns nicht mehr tragbar ist,
  müssen wir einen Teil der Bestellung stornieren …»

### Ankündigungssatz, counted announcers and «Erstens / Zweitens» [measured: Nov 2026 Claude drafts]
A short sentence that says what kind of thing follows, 40 times in 21 drafts: an evaluation, relevance («Diese Gruppe ist aus
mehreren Gründen interessant.»), a count («Daraus ergeben sich zwei Teilfragen.») or limitations („Mehrere Einschränkungen sind zu
beachten.“, nearly word for word in three models); «Erstens», «Zweitens» open sentences in 7 drafts. The meter separates these from
human academic prose, and the counted announcer also from web copy. The announcer delays the content: delete it and see whether the
next sentence stands. Stacks, counted announcers, ordinal chains and the limitations paragraph follow `structure.md` (section 4); the
«Gang der Untersuchung» paragraph is a convention (`genre-academic.md`).
- CH: «Die Forschungslage ist uneinheitlich. Einige Studien berichten von Produktivitätsgewinnen, …» → «Einige Studien [Autor:
  welche?] berichten von Produktivitätsgewinnen, …»

### Additive openers: «Gleichzeitig», «Hinzu kommt», «Dabei» [measured: Nov 2026 Claude drafts]
In 15 drafts, counting «Erstens / Zweitens»; the family opens about 18 of 100 sentences in the academic drafts and 7 in the reports,
and «dabei» is as common in human text. «Gleichzeitig» and «Hinzu kommt» are the current neighbours of «Zudem» and «Darüber hinaus»,
so a removed «Zudem» tends to return as one of them. An additive opener gives every point the same weight and leaves open how two
relate. Delete it where the order shows the addition, and name the relation where the text states one.
- CH: «Gleichzeitig ist die Retourenquote von 8 % auf 11 % geklettert.» → «Die Retourenquote ist von 8 % auf 11 % geklettert.», as
  the next sentence names the relation («Beides drückt auf die Marge …»).

### «gezielt», «solide», «sauber», «deutlich», «klar», and no «sehr» [measured: Nov 2026 Claude drafts]
«deutlich» occurs in 9 drafts, «klar» in 9, «gezielt» in 6 and «sauber» in 5, beside «solide» and «stark»; «sehr» occurs once in
about 11,000 words. With «Gleichzeitig», «Hinzu kommt», «Unterm Strich», «ehrlich» and exemplifying «etwa», the rarer words separate
drafts from human academic, report and web prose (an upper bound, as the list came from the same drafts); the frequent «deutlich» and
«klar» weigh little. So the trigger is density: several in a passage, or a verdict word on each figure. Ask what each word stands in
for: «klare Zuständigkeiten» means a named owner, «gezielte Gegenmassnahmen» are measures nobody has named. The fact takes the word's
place where the text has it; otherwise the word goes if the sentence says the same without it, and becomes a question if not. Both
judges listed a dropped «gezielt» («Werkzeuge gezielt … einsetzen») among the content changes [blind test, Dec 2026, Claude judges].
A synonym («erheblich», «spürbar») changes nothing, literal uses stay («sauber verpackt»), and «sehr» is not put back.
- DE: „Damit wir die neuen Anforderungen sauber umsetzen können, brauchen wir …“ → „Für die neuen Anforderungen brauchen wir …“

### Exemplifying «, etwa …» [measured: Nov 2026 Claude drafts]
Fourteen uses in 10 drafts, all academic or report, three in one discussion of about 450 words («etwa» before a number, meaning
"roughly", is not concerned). Examples the writer supplied are information, those the model chose are the first that come to mind,
and the reader cannot tell them apart. They are content, so an «etwa» list stays, above all one that holds the only variables of its
statement. Where it reads as a gesture, the question goes in the note (SKILL.md, step 9), with a marker only where the writer cannot
be asked; a citation in such a list is a supplied fact (`structure.md`, section 2). Where several cluster, rewrite the sentences so
that not every one turns on «etwa»; «zum Beispiel» in each place keeps the tic.
- DE: „Subgruppenanalysen etwa nach Alter, Vorkenntnissen oder Zielsprache“ holds its limitation's only variables and stays. The note
  can ask „Welche Subgruppen meinen Sie?“, or `[Autor: welche Subgruppen?]` follows where the writer cannot be asked.
- DE: „… etwa im freien Sprechen oder Schreiben …“ keeps its examples too; both judges listed their cut as lost content [blind test,
  Dec 2026, Claude judges].

### The repeated «X, aber Y» verdict and its idioms [measured: Nov 2026 Claude drafts]
All four quarterly summaries weigh fact after fact as a gain with a cost, up to seven times in under 400 words, headings included,
and about half of all «aber» in the drafts sit in that task. The verdicts come as idioms, one to eight per text: «hat aber seinen
Preis», «teuer erkauft» (three models), «kein Freifahrtschein», «in den Griff bekommen». Every paragraph gets the same two beats, with
the news second. The shape stays once, where the mixed result is the message (`structure.md`, section 4), and so does the idiom that
carries a section's verdict (`genre-report.md`). Elsewhere the sentence leads with the fact and its figure, with no new idiom, and a
plain «aber» between two facts stays.
- CH: «… 12 % mehr als im Vorjahresquartal. Das Wachstum ist erfreulich, hat aber seinen Preis. Die Kundenakquisitionskosten sind um
  23 % gestiegen, also fast doppelt so stark wie der Umsatz.» → «… 12 % mehr als im Vorjahresquartal. Die Kundenakquisitionskosten
  sind aber um 23 % gestiegen, fast doppelt so stark wie der Umsatz.»
- CH heading: «1. Das Umsatzwachstum ist solide, aber teuer erkauft.» → «1. Umsatz plus 12 %, Akquisitionskosten plus 23 %»

### Decorative «nicht X, sondern Y» [measured: Nov 2026 Claude drafts]
In 8 drafts, five of them web copy, none from Fable 5.2. By rate the contrast family does not differ from human German in any genre,
and «nicht nur …, sondern auch» in academic text is at the human rate. A negated foil makes the reader discard a position nobody held:
ask whether anyone held X, and if nobody did, state Y. The shape also comes split with an initial «Sondern», as «Weniger X, mehr Y.»
and as a «, nicht Y» tail. A negation that corrects a belief readers hold stays („Und schließlich ist die Cloud kein Backup.“).
- DE: „Führung heißt nicht, vorne wegzulaufen und sich nicht umzudrehen. Sondern das Tempo so zu wählen, dass das ganze Team ins Ziel
  kommt.“ → „Führung heißt, das Tempo so zu wählen, dass das ganze Team ins Ziel kommt.“

### Maxims, «Wer X, Y» and twin sentences [measured: Nov 2026 Claude drafts]
Generalisations on «Wer …» or «Was …» occur 13 times in 7 of the 8 web drafts, three of four posts define „Gute Führung heißt, …“,
and two models wrote „Wer zu schnell startet, zahlt später“ almost word for word. The posts set a maxim under each lesson and one at
the end, and the shop pages add twin sentences. A maxim on every unit turns each anecdote into a rule any post could carry. One
proverb-shaped line per post is native to the genre: keep the one that carries the point, and coin none for a deleted one. A twin
becomes one plain sentence that keeps what both halves say. A closing line that reports what happened stays as a fact to confirm
(`structure.md`).
- DE: „… nach sechs Wochen war die Luft raus. Ein Tempo, das man nur am Anfang durchhält, ist das falsche Tempo.“ The lesson ends on
  „… war die Luft raus.“, as its heading states the maxim.
- CH: «Was nicht mehr taugt, fliegt raus. Was gut ist, bleibt.» → «Was nicht mehr taugt, fliegt raus, der Rest bleibt.»

### Comma plus «und» between two main clauses [measured: Nov 2026 Claude drafts]
37 times in 21 drafts: „Der Kunde hat den Umfang geändert, und dafür brauchen wir etwas mehr Zeit.“ German writers would more often
write two sentences or subordinate; the pairing mirrors English ", and" (an editor's judgement, with no German baseline). One goes
unnoticed, several are worth rewriting: two sentences, or a subordinate clause where the text states the relation, as «dafür» does
(„Weil der Kunde den Umfang geändert hat, brauchen wir etwas mehr Zeit.“). Invent no causal link and reach for no semicolon.

### Short, even sentences and subject-first runs [measured: Nov 2026 Claude drafts]
No sentence in the drafts exceeds 35 words, and report and web drafts average about 13 words against 18 to 19 in human texts of those
genres. Variation in length does not separate drafts from human text, so there is no spread to restore, though a German academic
reader may find the missing long sentence «schulbuchhaft» (an editor's judgement). Length follows the content (SKILL.md, step 5): a
statement takes its condition or reason into its sentence, and a setup sentence joins what it sets up. Subject-first openings are 55%
of declaratives overall, but five drafts, four by Haiku 5.5, open over 70% with the subject; where such a run drones, put first an
adverbial or object the sentence already has.

### Trailing qualifier after the main statement [measured: Nov 2026 Claude drafts]
In 9 drafts, five by Haiku 5.5, sentences end on a qualifier hung after the statement («, bevor wir Massnahmen festlegen»,
«, insbesondere …», «, auch wenn der Umsatz steigt»), the nearest German relative of the English participial tail. Several in a
paragraph end each sentence on an afterthought: front a real condition and cut a tail that only adds emphasis.
- CH: «Wir sollten die Ursachen gezielt untersuchen, etwa nach Produktkategorie, Grössenangaben und Lieferzeit, bevor wir Massnahmen
  festlegen.» → «Bevor wir Massnahmen festlegen, sollten wir die Ursachen untersuchen, etwa nach Produktkategorie, Grössenangaben
  und Lieferzeit.»

### Honesty vocabulary in web copy [measured: Nov 2026 Claude drafts]
Honesty vocabulary appears in 8 drafts and «ehrlich» in 5, three of them LinkedIn posts („ehrliches Feedback“), and three of four
about pages assert honesty («Wir beraten ehrlich», «Wir beschönigen nichts»); older models' "genuinely" and "honestly" have no German
counterpart here. A reader cannot check an assertion of honesty. Delete the word where the sentence shows the practice; a sentence
that only claims honesty follows `structure.md` (section 4, the about page). A sentence that gives a reason passes the deletion test
and is rewritten: both judges listed the cut of «Wir beschönigen nichts, weil wir keine Lust auf Rücksendungen haben …» as lost
content [blind test, Dec 2026, Claude judges].
- CH: «Deshalb beschreiben wir jedes Rad ehrlich, mit vielen Fotos und allen Gebrauchsspuren.» → «Deshalb beschreiben wir jedes Rad
  mit vielen Fotos und allen Gebrauchsspuren.» The page says «Velo» elsewhere, so «Rad» is a question.

### Subtle calques and wrong collocations [measured: Nov 2026 Claude drafts]
In 9 drafts, seven by Sonnet 5.5 and Haiku 5.5: errors by ordinary standards, each fixed on its merits. Established loanwords stay
(Homeoffice, Code-Reviews, Management Summary, KPIs).

| Draft | Problem | Plain German |
|---|---|---|
| «welche Kanäle den Kostenanstieg treiben» | "drive" | «welche Kanäle den Kostenanstieg verursachen» |
| «Das Umsatzwachstum ist real» | "is real" | «Der Umsatz ist gewachsen» |
| «wird Wachstum zunehmend ein Nullsummenspiel» | not what a zero-sum game is | «lohnt sich Wachstum immer weniger» |
| «die weniger gute Lösung» | "the less good solution" | «die schlechtere Lösung» |
| «Das eröffnet neue Kundensegmente» | collocation | «Das erschliesst neue Kundensegmente» |
| „Vokabelbehaltung“; «ein verändertes Kanal-Mix» | non-word; gender | „das Behalten von Vokabeln“; «ein veränderter Kanalmix» |

## 5. Predicted for German, not found in current Claude drafts

These items fill German catalogues of machine text and come from older and other models. The largest word list behind them, LexA,
measured GPT-4.1 mini continuing German news articles from 2020 and 2021 [external data: LexA, GPT-4.1 mini]. Of 63 LexA-derived
entries checked against the 32 drafts, 36 do not occur and 10 are at least as common in pre-2022 human text (among them «jedoch»,
«zudem», «dabei», «erheblich»), so do not hunt for them in a current Claude draft. The drafts have «aber» 31 times against «jedoch» 7
and «dennoch» once, six connector openers («Zudem», «Darüber hinaus», «Ferner», «Somit») in 744 sentences, about the rate of human
news, and no «sowohl … als auch», translated e-mail formula („Ich hoffe, diese Nachricht erreicht Sie wohlauf“), stock frame («Es ist
wichtig zu beachten», «Zusammenfassend lässt sich sagen»), hype («innovativ», «nahtlos») or agent audit vocabulary («Verifiziert:»).

In the LexA continuations «insbesondere» ran at about 26 times the human rate and «betonen» at 17, while «aber» stood at about a
quarter and «weil» at a tenth. German catalogues list the same items [practice, untested], and no German reader study shows which
cues readers use. In text from older or other models, rewrite toward the plain forms where these cluster: «jedoch», «dennoch» →
«aber»; «da», «daher» → «weil», «deshalb»; «zudem» → «auch», «ausserdem» (DE „außerdem“) or nothing; «betonen», «hervorheben» →
«sagen»; «Es ist wichtig zu beachten, dass …» → the statement itself; «sowohl A als auch B» and «nicht nur A, sondern auch B» → «A und
B», with both halves kept. A single «jedoch», or a causal «da» in academic prose, is ordinary German. Haiku 5.5 is the current model
nearest to this list (no «weil» in its eight texts).

## 6. English interference [practice, untested]

Errors by German standards of typography or idiom, listed by German practitioner catalogues and corrected whoever wrote the text.
They are near zero in the drafts and in human German alike [measured: Nov 2026 Claude drafts], so they point to translation and older
models. Not flagged: «Sinn machen», which is established usage (LanguageTool offers a replacement only as an optional hint in formal
registers), «basiert auf», «in Bezug auf» and single loanwords («Meeting», «Feedback»). The examples are constructed.

- An em dash, above all an unspaced one («Wort—Wort»): a spaced en dash, or recast the sentence (section 2).
- English quotation marks (“…”): the marks of the variety.
- «in 2025»: «2025» or «im Jahr 2025».
- Title Case in headings („Die Wichtigsten Vorteile Im Überblick“): German capitalises the first word and nouns.
- A genitive apostrophe („Martin's Profil“): „Martins Profil“, except in firm names.
- Hard calques such as «am Ende des Tages» for «letztlich».

## 7. Leave these alone

Harmless habits [measured: Nov 2026 Claude drafts]. They are frequent and nothing is wrong with them, so none is a reason to change a
sentence, in a draft or in the writer's own text.

- «Ob …» at the head of the sentence, the focus particle «gerade» («Gerade diese Zwischenposition …»), and «lässt sich» or «lassen
  sich» (13 drafts) as a normal substitute for the passive.
- Nominal style and the «werden» passive at the genre's level, which in academic text is German Wissenschaftssprache. A pile of nouns
  or a passive that hides who acts is fixed where a reader stumbles (SKILL.md, step 3).
- Fronted objects and predicatives («Belegt ist das noch nicht.»), hedges tied to evidence, «die vorliegende Arbeit».
- Abstract «tragen», as frequent in human German (0.09 per 1,000 words against 0.10 in the drafts), unless it stands in for a figure:
  «ob sie das Wachstum tragen oder die Kennzahlen belasten», after a sentence naming Umsatz, Marge, Retourenquote and
  Akquisitionskosten, can name the measure that decides once the writer says which.

Register markers [measured: Nov 2026 Claude drafts]. The drafts' modal particles, mostly «schon», «eigentlich» and «einfach», follow
the register: about as many in the LinkedIn posts as in informal human text, few in academic and report prose, none in the team
e-mails, and no «mal», «eben» or «halt». In the writer's own text every particle stays and none is added, since inserted fillers are a
pattern of their own. In the rewrite of an AI draft, elisions such as «gibt's» and particles such as «ja», «halt» or «eben» belong
only in informal web copy and team messages, sparingly and where a person writing to this reader would say them, never as decoration
and never in reports, academic text or formal mail. «sehr», dashes and parentheses follow the same origin rule: the writer's own stay
and none is added, while in an AI draft they are the model's and are rewritten within the genre's register. The text's person is
locked either way (SKILL.md).

## 8. What takes the free place

A removed habit tends to come back as its neighbour. The substitutes table is in `claude-habits.md` (step 6), and the entries above
name the German neighbours. Two more: a verdict label («Unterm Strich:») where a summary sentence was, and German stock lines („Danke
für eure Flexibilität“) where a translated e-mail formula was [measured: Nov 2026 Claude drafts].
