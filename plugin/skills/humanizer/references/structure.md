# Structure: the fact inventory, the default choices and the questions for the writer

Status: 1 December 2026. Counts come from close readings of 64 fresh drafts by the four current Claude models (32 English, 32
German). Findings tagged [blind test] are what two Claude judges listed or preferred when comparing whole edits in the skill's first
blind test. German examples keep their draft's variety: «…» and ss for Switzerland, „…“ and ß for Germany.

## 1. Why this comes before sentence editing

A current Claude draft is fluent and right for its genre, but it states things about the writer's life or work that nobody told it
and makes the choices every other draft makes on the same task. Rewording reaches neither: a finishing time the model made up is
still made up after its sentence has been rewritten. In fiction, structural choices alone told machine stories from human ones at
93% macro-F1 [external data: StoryScope, fiction, early-2026 models], and one model's cleanup of the wording barely moved that score
[external data: StoryScope, Gemini, read second-hand]; whether either holds for non-fiction is untested. The audit comes first and
does not replace the rewrite (SKILL.md, "Rewrite; do not just trim").

## 2. The fact inventory

### Building it
Before any edit, list what the text asserts that a reader could check or rely on. The examples are facts a draft supplied unasked.

| What to list | Example from a draft |
|---|---|
| Figures with units, amounts, dates | «Unsere Fileserver sind rund sechs Jahre alt.» |
| Names and places | "a shared cellar in Wiedikon" |
| Quotations and citations | „Metaanalysen, etwa jene von Cepeda et al. (2006)“ |
| Commercial and legal terms | "you can send it back within 30 days" |
| Method details | "although participants were randomly assigned" |
| Commitments | „Ich schicke euch … eine aktualisierte Planung“ |
| First-person experience, origin stories | "13.1 miles, 2 hours and 9 minutes" |
| Reasons and causes | «Das entlastet das Weihnachtsgeschäft» |

Reading finds what the script misses (SKILL.md step 2). In a text the user wrote, the inventory is the lock list: their facts are not
questioned, and a contradiction between two of them is reported and left to the writer.

### Supplied facts in an AI draft [measured: Nov 2026 Claude drafts]
Ask of each item whether the model could have known it from what the user gave (request, notes, data, an earlier version). What that
material lacks is supplied, apart from values computed from given figures, such as a relative rise from two given rates, which are
checked by arithmetic and kept. Supplied facts stand unmarked in 28 of 32 English and 21 of 32 German drafts, and the drafts that read
most like a person's work had invented the most. Without the user's input, these signs point to a supplied fact:

- The detail fits the point too well: a stranger reads the runner's name off the bib just where the post needs a lesson on praise.
- The number is round or comes as a plausible range ("an estimated $25,000 to $35,000 in hardware").
- An anecdote carries sensory detail („hinter einem Läufer mit einem roten Cap“).
- A citation with author and year names a study the whole field knows and has no entry in a reference list, or there is none.
- It is the detail you would have picked yourself (section 5), such as „2:04 Stunden“ in two models' posts.

No sign proves anything, so the result is a question. Lock every item, suspected or confirmed: when its sentence is rewritten, the
item carries over as it stands, not improved, rounded, attached to another claim or made vaguer. A suspected item is neither deleted
nor vouched for, and only a value the writer gives replaces it; where the writer cannot confirm it, a marker takes its place
(section 6). Examples the model chose are content too (`patterns-en.md`, "Such as"; `patterns-de.md`, exemplifying «etwa»).

A citation stays as written. The editor neither supplies nor corrects one, since a citation recalled from memory can exist and still
not support its sentence, and one that may not exist comes first among the questions, with a marker only where the writer cannot be asked (SKILL.md
step 9): „… (Cepeda et al., 2006) [Autor: im Literaturverzeichnis?]“. Making a suspect sentence general (constructed: "we have a fair returns policy") hides the gap and still
asserts something.

## 3. Hedges about the author's own facts [measured: Nov 2026 Claude drafts]

Three of four German discussion sections hedge about what the author of the study must know, such as the design or their own data;
an English form would be "if randomisation was carried out" (constructed). One sighting is enough to act on: the meter found no such
hedge in 2,372 human texts, and a blind-test judge called the one left in the rewrite made without the skill the strongest single tell
in either text [blind test, Dec 2026, Claude judges]. A hedge on an inference ("may reflect greater exposure rather than spacing
alone") is part of the claim and locked, and a report's menu of causes is a separate case (section 4). The edit makes the question
visible and decides nothing, since deleting „(sofern vorgenommen)“ would assert a randomisation nobody confirmed.

- Before: „Drittens kann trotz Randomisierung (sofern vorgenommen) eine selektive Motivation nicht ausgeschlossen werden“
- After: „Drittens kann trotz Randomisierung [Autor: Wurden die Teilnehmenden zufällig zugeteilt?] eine selektive Motivation …“

## 4. The default choices

This section applies to drafts from a model. In the writer's own text the choices are theirs: the light edit (SKILL.md step 3) leaves
them, and one worth questioning can go into the note.

Each choice below is one a competent person also makes; a draft is marked because it takes all of them at once, the same ones as
every other draft on the task. Change the two to four that the content supports and leave the others [practice, untested], since a
text that refuses every expected option is mannered in a new way: banning a pattern that did separate machine posts from human ones
made one practitioner project's rewrites read "too even" to its LLM judges [external data: quiron, LLM judges].

Where an entry says that something stays, its content stays and its sentences are still rewritten, as in any standard edit (SKILL.md
step 5). Moving or merging units, cutting a whole finding or lesson and deciding what matters most wait for a deep edit or the
writer's answer. Before a sentence goes because it restates, read it clause by clause: a claim that stands nowhere else stays, in one
plain sentence, and is a candidate for the note where the model supplied it, and a sentence that gives a reason does not merely
restate.

### Ending that restates, moralises or states a credo [measured: Nov 2026 Claude drafts]
Such endings close 12 of 32 English and 14 of 32 German drafts and none of the e-mails. The last unit is the last thing read, so sort
it by what it does.

- Sentences that say again what the text has said go, and the text ends with its last new information; where a «Fazit» repeats a
  memo's opening recommendation, only its request stays («Wir bitten um Freigabe …»).
- A credo or moral that any text on the topic could end on goes („Und im Job? Weniger Sprint, mehr Ausdauer.“), and no shorter
  maxim or tidy last line takes its place (`claude-habits.md`).
- A claim found nowhere else stays without its frame (above). The blind test's Swiss pilot report ends «Zusammenfassend lässt sich
  sagen, dass die Pilotphase die Erwartungen klar übertroffen hat …», nothing before it mentions expectations, and both judges listed
  its cut as lost [blind test, Dec 2026, Claude judges]; the note can ask which targets it was measured against.
- An ending that is an action, a date or a fact stays, and so do an about page's stance (genre templates, below) and the closing
  paragraph of a Discussion without a separate Conclusion, which loses only its pivot (`genre-academic.md`).

If a web text still needs a last line, ask the writer for the last real thing, such as the next race or the way to reach the shop.

### Every problem paired with a fix, every anecdote with a moral [measured: Nov 2026 Claude drafts]
The habit runs through 16 of 32 drafts in each language, and a reader of such memos every week sees that no risk ever stays open.
In a decision memo, risk plus mitigation is good practice and stays; ask whether each remedy answers its risk, and where that is
open, the writer decides. One Swiss memo meets vendor dependence with a backup at a third party that «stellt sicher, dass wir
jederzeit wechseln können»; both stay, and the note can ask «Ist dieses Risiko damit gelöst oder bleibt es offen?». The LinkedIn
lesson's bridge follows the genre templates below, and in a paper the pivot after the caveats ("Despite these limitations, …") loses
its opening phrase.

### Equal weight [measured: Nov 2026 Claude drafts]
In 17 of the 28 drafts with a list the meter can measure, the items are all about one length, as in 19 of 61 human English and 6 of
46 human German web texts, so evenness is a place to look and no tell by itself. The four lessons of one English post run to 65, 67,
66 and 67 words, and the reader cannot see which one matters. Let the item with something behind it, such as a figure or a
consequence, keep its room, and bring an item that only repeats an earlier passage down to a line. Do not pad or vary lengths for
their own sake, and leave parallel findings in a report and evenly sized paragraphs in academic prose.

### Each figure stated twice or more [measured: Nov 2026 Claude drafts]
Figures stated twice or more occur in all eight quarterly drafts, three to five in each, against 3 to 4% of human reports of the same
length. Ask what every occurrence after the first adds. Every figure stays in the text once, and one named in summary and body stays
in both where the body adds to it. Where a heading and the sentence under it state the same fact, a plain heading (SKILL.md step 5)
leaves it to the body, and under a heading that stays as it is the body sentence goes. A repeat that draws a conclusion carries a
claim, which stays.

- Before: "**1. Revenue growth remained healthy.** Online shop revenue reached CHF 1.84 million, up 12%. That is a meaningful
  increase and shows demand holding up."
- After, under the heading "Revenue": "Online shop revenue reached CHF 1.84 million, up 12%, so demand is holding up." Where an edit
  cut the whole last sentence, both judges listed the cut among the content changes [blind test, Dec 2026, Claude judges].

### A "yes, but" reading for every fact, and pro and contra as the plan [measured: Nov 2026 Claude drafts]
Nine German drafts weigh a fact two ways, among them all four quarterly summaries, and so do 11 English drafts; by the third such
verdict a reader stops weighing them. Ask whether the fact is mixed in itself or the draft supplied the second side, which is then a
question, like the benefit all four German summaries give the postponed warehouse move. Keep the construction once, where the mixed
result is the message, and where one verdict stands twice, keep the plainer statement wherever it stands. A Q3 summary gives its
verdict in the opening sentence and again after "Put simply," ("we sold more, but each sale cost more to win …"); both judges listed
the cut of the second as lost, and the version they preferred kept it [blind test, Dec 2026, Claude judges]. Elsewhere the fact
leads, headings included (`patterns-de.md`, «X, aber Y»).

Twelve German drafts are organised as advantages against drawbacks or good news against bad, among them all four memos. A careful
decision memo looks like this, and three of the four put the recommendation first, so it mostly stays. If the text does not say which
reason decides, ask ("Which of the four reasons would settle it for you?"); leading with that reason and folding the minor ones into a
line follow the answer, in a deep edit.

### Recommendations, next steps or commitments nobody asked for [measured: Nov 2026 Claude drafts]
Eleven German drafts extend the task, and all four English quarterly reports add recommendations or an outlook to what seems to have
been a request for a summary and findings; three German supplier e-mails add a question about partial delivery that a real buyer
would ask. Such parts are often useful, and the sender is held to what they promise, so they stay, a closing paragraph included, and
are candidates for the note as additions the writer may drop. Where every finding ends on its own recommendation, the
recommendations stay and that layout need not (SKILL.md step 5; `genre-report.md`).

### A menu of causes [measured: Nov 2026 Claude drafts]
Where a report's writer would know the cause or say that it is unknown, all four English quarterly drafts list possible causes behind
"may" ("The increase may reflect higher advertising prices, spend aimed at launching the new lines, or weaker conversion on some
channels."), and an informed reader concludes that the writer does not know the business. The menu stays at its strength and, where
the cause would show in the writer's own records, such as spend by channel, becomes the question "Is the cause known? If not, who is
checking?". Hedges on what is not yet known ("it is too early to say how much") stay, as do those in a user's report.

### The expected opener [measured: Nov 2026 Claude drafts]
All four German introductions open on the pandemic and all four English ones on the shift to remote work. The verdict at the head of
a report and the news first in an e-mail stay. Elsewhere, ask whether the opening sentence could open any text on the topic and where
the text reaches its own question, in one German introduction the fourth sentence. Moving that to the front loses nothing but is a
deep edit, and cutting the context would remove a date and an event from the inventory, so propose it unless asked. Priority is low:
examiners meet this opener in many papers, human or not (a judgement from the reading).

### Uncited claims about prior research [measured: Nov 2026 Claude drafts]
Seven of eight English academic drafts and all four German introductions describe the literature without a source («Einige Studien
berichten … Andere weisen darauf hin …»), in the drafts only in academic text. Where a supervisor would write "source?" in the margin,
keep the claim with its hedge and mark the place: "Studies of individual developers often report gains from remote work [author: which
studies?]". A draft's own "[citation]" stays as it is.

### Label sentence, counted announcer and ordinal chain as scaffolding [measured: Nov 2026 Claude drafts]
The catalogues treat each at sentence level, with its rates (`patterns-en.md`, section 3; `patterns-de.md`, section 4). This is the
rule for a stack of them and for the limitations paragraph:

- A label or counted announcer goes when what it announces follows at once and nothing is lost: "The size of the effect deserves
  comment." before the sentence that starts the point, or „Mehrere Einschränkungen sind zu beachten.“ under a heading on limitations.
- It stays where it says something the items do not, a fact („Als Erklärung kommen zwei Mechanismen in Betracht, die sich mit
  unserem Design nicht voneinander trennen lassen.“) or a count the reader acts on ("I need two things from you by [date]";
  `genre-email.md`, section 4). In a paper, one announced list of contributions or research questions per section and the roadmap
  paragraph («Die Arbeit gliedert sich wie folgt.») are conventions, and a second announcer in the section goes [practice, untested].
- Ordinals ("First … Second …", «Erstens / Zweitens») may stay where the items are long and real, as in a limitations or methods
  paragraph, or where the text refers back to them, as to numbered research questions; with no heading above them, the label they
  count from stays too. They go where the items are short or the count is never used.
- Where ordinals go, rewrite the paragraph so that the items hang together: say how each relates to the one before where the text
  gives a relation, put items of one kind side by side, and set no "Moreover" or «Hinzu kommt» in their place. When an edit struck
  the label and ordinals of the blind test's German limitations paragraph and left the rest, one judge read its items as "a string of
  disconnected statements" [blind test, Dec 2026, Claude judges].

### Genre templates: the LinkedIn lesson post and the about page [measured: Nov 2026 Claude drafts]
All four posts in each language share one skeleton: a hook, a counting line ("Three lessons stayed with me."), numbered lessons built
as anecdote, bridge and rule, a closing reflection, a question to the audience, and hashtags in seven of the eight. People wrote posts
this way before the models did, so the form alone says little; a feed reader notices the complete set arriving in equal blocks. The
counting line goes, since the numbers show the list. The bridge („Im Team ist es genauso:“) and the rule come off the lessons whose
anecdote already makes the point, and the post ends on the last real thing. Which lessons happened to the writer is a question, and
cutting the others waits for the answer.

About pages open on an origin story (an inventory item) and close on the firm's stance, and three of the four German ones assert
honesty («Wir beraten ehrlich»). A sentence that only claims honesty or openness goes where the page shows the practice («Kratzer
fotografieren wir.») and otherwise becomes a question («Woran sehen Kunden das?»). A sentence that gives a reason says more and
stays, rewritten plainly («Wir beschönigen nichts, weil wir keine Lust auf Rücksendungen haben …»), as does the closing paragraph
that states the stance, which is what the page is for («Wir sind keine grosse Firma und wollen auch keine werden. …»). Both judges
listed the cut of each as lost content [blind test, Dec 2026, Claude judges], and the stance, which the model wrote, is a candidate
for the note.

## 5. Convergence [measured: Nov 2026 Claude drafts]

On each of the eight tasks in both languages, at least three of the four models chose the same skeleton, and often the same sentence:
three German quarterly summaries contain «fast doppelt so stark wie der Umsatz» and «teuer erkauft», and 31 of 32 English drafts share
a six-word sequence with another model's draft on the same task. In English the agreement lies mostly in ideas; all four reports
suspect sizing behind the returns although the product is not named. So a second version from another Claude model does not diversify
a draft, and the editor's own first phrase is probably in the drafts already (`claude-habits.md`). A convergent claim is a question
(does the writer know that sizing causes the returns?), though some convergent choices are simply right and stay, such as acquisition
cost rising nearly twice as fast as revenue.

## 6. Asking the writer

Material from the writer moved judges more than any style rule in each source that tested it, though the best-known test overstates
the size [external data: quiron, LLM judges, Sept to Nov 2026]. Ask about what will be published or acted on: commercial and legal
terms, figures, commitments made in the writer's name, method details. A good question names its place in the text and asks, in the
user's language and form of address, for a value or a decision that only the writer has and can give in one line. "Can you add some
personal details?" hands the work back without saying where; these questions on the drafts name theirs:

- Academic: "The draft says participants were randomly assigned. Were they, and what did the control group do?"
- Report (CH): «Entlastet die Verschiebung das Weihnachtsgeschäft? Weiss man das?» (from Germany: „Weiß man das?“)
- E-mail (DE): „Der Entwurf kündigt für die nächsten Tage eine aktualisierte Planung an. Willst du das zusagen?“
- Web: "The post gives your time as 2 hours and 9 minutes. Is that right? Which of the five lessons happened to you?"

Do not ask what the text or the user's material already answers, and offer no candidate value (one draft's placeholder suggests
"Friday, 5 December", a Saturday). Where the writer gives nothing, the note can say so plainly ("Without your own details this version
stays general."), and nothing that only sounds particular fills the gap. A light edit of the user's own text and a short e-mail whose
brackets already are the questions get none, unless a fact looks supplied. SKILL.md steps 4 and 9 set how many questions there are,
what the note holds and which gaps also get a marker.

### Markers
A marker is a question in square brackets, addressed to the writer, in the language of the text: `[author: which studies?]`,
`[Autor: welche Zahl?]`. The prefix keeps it apart from a citation such as [12]. It stands where the missing value would stand ("…
within [author: return period?]."), or directly after a suspected value that stays in place („21,1 Kilometer, 2:04 Stunden [Autor:
Stimmt die Zeit?].“). Use one short marker per gap and propose no answer in it. In German a full question after «Autor:» starts with a
capital letter (`[Autor: Wurden die Teilnehmenden zufällig zugeteilt?]`) and a fragment does not (`[Autor: welche Studien?]`).

## 7. When no structural change is needed

Where the structure is sound, it stays: a rewriter that has to change something trades a convention readers expect for a habit of its
own (a judgement from the readings), and the note can say why nothing structural changed. The genre profiles name the sound shapes
the readings found; a finding restated at the start of a Discussion, numbered next steps with durations, one availability closer in a
German e-mail and a subject line that carries the news are conventions too.

No structural change is not no change: the sentences are still rewritten (SKILL.md step 5), and the inventory still applies
(section 2). The blind test's English supplier e-mail had a sound shape, and the edit that kept 13 of its 14 sentences as the draft
had them lost both judgments to a rewrite with the same points in the same order [blind test, Dec 2026, Claude judges].

## 8. A note on evidence

The counts come from 64 drafts on eight tasks per language, written in a coding-assistant setting and read by one analyst each without
the requests, so "supplied" was inferred from what differed between the four models. Human rates are the meter's, from 2,372 pre-2022
human texts of the same language, genre and length; no person wrote to the same tasks. No study has measured human readers on edits
of a non-fiction text's structure or choices alone, so treat the audit as editorial judgement and claim no measured improvement in
the note. The counts will age with the next model generation, and other or older models were not read; the tests may apply where the
counts do not.
