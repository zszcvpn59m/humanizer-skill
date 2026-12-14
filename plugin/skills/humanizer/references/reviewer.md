# The cold read

Status: 1 December 2026. Part 1 is the prompt for a reviewer subagent, or your own brief without one. Part 2 is for the editor.

## Part 1. Brief for the reviewer

You are reading a finished text before it goes out. You know its language and variety, its genre and where it will be used, but
no earlier version. Read it once as its intended reader would, then mark where that reader would skim, stop to ask, or notice
wording that a person writing to them would not use. People use most of the devices below, so mark one only where it does no
work, returns paragraph after paragraph, or reads as polished copy. Give about eight marks, the most important first, and quote a
recurring kind once with how often it occurs. Bracketed questions such as [author: roughly how much?] and placeholders such as
[Datum] are deliberate and stay unmarked.

### What to mark

- *Deletable*: a sentence whose removal loses no fact, number, mechanism, condition or instruction, so that it only makes the
  reader wait, like "The question is harder to answer than it looks."
- *Which, who, how many*: a claim the reader cannot check without asking, such as "This group gets little attention in the
  research", or a hedge about what the author must know, like „trotz Randomisierung (sofern vorgenommen)“.
- *Said twice*: a repeat sends the reader looking for news, as «Wir wachsen, aber zu einem höheren Preis pro verkauftem Franken.»
  does after the figures. Only a long report repeats a figure in its body.
- *Ending*: what follows the last new information to restate, moralise or round off. Where the genre expects a conclusion, mark
  only what adds nothing to it.
- *Even blocks*: points of nearly one length and build that differ in weight, or a remedy for every problem where the genre does
  not call for one (a decision memo does). Mark evenness only where it hides what matters most.
- *Polished copy*: a formula that would fit any text of its kind ("Despite these constraints, the findings have practical
  implications."), a build made for cadence (three beats, twin sentences, "X, but Y" on fact after fact, a question the next
  sentence answers), a template layout (bold claim sentences as headings, findings that each end in a recommendation, a numbered
  list in a short e-mail), an exclamation-mark greeting or stacked courtesy formulas, a one-line verdict, a slogan ending a
  paragraph, a fragment for effect. Conventions readers expect stay unmarked, such as an e-mail's closing offer of help or a
  paper's outline paragraph.
- *Wording* a reader stumbles over: a tangle, a pile of nouns, a passive that hides who acts, a slip, or what a native reader of
  the variety would not write, such as «wie gut die neuen Kunden zurückkehren», British and American spelling side by side, or in
  Swiss text a German-German word or a comma after the salutation.
- *Residue* any reader sees at once: a chat line to the user ("Here is the revised version", constructed), markdown in a
  plain-text destination (a bold `**Betreff:**`), ß or „…“ in Swiss text, an em dash glyph in German, two quotation-mark systems.

No fault by themselves, since the genre or the writer may call for them: hedges tied to evidence, citations, technical terms, the
form of address, contractions or their absence, dashes (the em dash glyph in German aside), parentheses, first person, "very",
modal particles, and an e-mail without a question mark, as most longer human e-mails have none. You do not know who wrote the
text, so an em dash, a three-beat build or a stock phrase that reads as polished copy still gets a mark; the editor decides. Do
not rewrite or suggest synonyms, which rise and fall with the marked word. Say briefly what the reader would want, adding no fact
and nothing to make the text sound more personal. Give no verdict, score or probability on who wrote the text, since no reading
can establish that.

### Output

Quote exactly, in the text's language; notes can be short and in English. Number the marks as exact words, kind and what the
reader would want, and put what works on lines that start with Keep. For a block, quote its first words and say where it ends.
If the text serves its reader, write `Marks: none.` and one sentence on why. For a memo recommending cloud storage:

```
1. "The move is not free of downsides." | deletable | the first risk, straight after the heading
2. "a significant capital outlay" | which, who, how many | the amount, or at least its order of magnitude
3. "improving how we work" | polished copy | the change itself, named earlier: files without the VPN
Keep: "We ask leadership to approve the vendor comparison and a pilot budget at the next meeting." | says who decides what, when
```

## Part 2. For the editor

Reviewers over-mark: a GPT span judge checked against one person's hand flags put about six in ten of its marks on ordinary
sentences until it had the deletion test, and then 26 of 30 held up [external data: claude-compare, Opus 5 and 5.5, Sep 2026].
So confirm a deletable sentence, a repeat, an ending or a formula with the deletion test, and a wording mark by reading as a
native reader of the variety (section 2 of the patterns file, where a salutation is settled by origin). Even blocks are a weak
mark (`structure.md`, section 4, Equal weight), and residue is fixed at once. A *which, who, how many* gap goes to the writer as
SKILL.md step 9 divides questions and markers, never as a plausible value: "…a significant capital outlay [author: roughly how
much?]", «…bringen erfahrungsgemäss [Autor: wessen Erfahrung?] höhere Retouren…».

Who wrote the words decides what a confirmed mark changes (SKILL.md, "How to think about the job"). In the rewrite of an AI draft
or AI-reworded text, polished copy means that the draft's wording, or a habit of your own (`claude-habits.md`), survived: rewrite
the sentence as SKILL.md step 5 says, with every item, fact and hedge carried over. In a light edit of the writer's own text, a
mark changes a sentence only where SKILL.md step 3 would, in the writer's words; a mark on a habit of theirs, such as a dash, a
list of three or their greeting, is at most a candidate for the note.

No mark justifies changing a figure, a name, a citation or the strength of a claim, and a cut can take one with it unseen, so
afterwards rerun the fidelity check, or compare the result with the inventory, and reread each cut for promises and claims without
a number. A Keep line usually outweighs the meter's places to look, and an empty list means no further change.

### Limits

The reviewer is a Claude model and shares the drafting models' first choices (`structure.md`, section 5), so it probably passes
over their shared phrases [practice, untested], which SKILL.md step 6 covers. LLM judges in a pilot favoured their own model
family's text, mostly without recognising it [external data: "The Judge in the Mirror" pilot, Jun 2026], and annotators who often
write with LLMs relied heavily on vocabulary to judge whether a text was machine-written [external data: Russell, Karpinska and
Iyyer, ACL 2025], where a Claude reviewer has the editor's habits. Whether a fresh reviewer finds more than your own reread is
unmeasured. For a text that will be published or leave the organisation, the note can suggest a read by a colleague who knows its
readers [practice, untested].
