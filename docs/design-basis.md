# Humanizer: what the research says and what the skill does about it

This is the synthesis of three research rounds and the design the skill is built on. Where the rounds disagree, round 3 wins, because it checked the earlier claims at their sources and measured fresh output from the four current Claude models. The research notes and source reports themselves are not part of this repository; each finding below names its source.

Status: 30 November 2026, revised 1 December 2026 after the blind tests (`evals/blind-test-results.md`). Every rule here is dated. The patterns of machine text change with each model generation, so expect to revise the lists once or twice a year.

## The short version

A text reads as written by a person when it contains things only its writer could know and choices a default would not have made. Style is the smaller part. The famous tells (the em dash, "delve", "it's not X, it's Y") have almost disappeared from current Claude output, and a rewrite that only removes them changes little for a careful reader. What marks a current draft is that it supplies facts nobody gave it, that it makes the same choices every other draft makes, and a short list of countable habits.

So the skill works like a sub-editor with a fact-checker's first pass. It lists what the text claims and asks the writer what is true and what is missing. It cuts what does no work. It edits the habits that are actually present in this text, at the rate a human text of the same kind has them. It checks by script that no fact changed. It is allowed to say "this needs no change".

## What the three rounds established

### 1. What makes a text read as human

- **Particulars.** Names, figures, dates, a case, an opinion the writer holds. In every source that tested it, material from the writer moved readers and judges more than any style rule. The size of the effect is overstated in the best-known experiment (the notes given to the rewriter were extracted from the finished human text), but the direction held in every source.
- **Choices a default would not make.** Human stories and articles occupy a wider range of structural choices than model output. In StoryScope, the source of the two pictures that started this project, structural choices alone identified machine stories at 93% and rewording changed that by under two points. Models end tidily, give every point equal weight, resolve every problem and pick the first example anyone would think of.
- **Unevenness that follows the content.** The important point gets more room. The text stops when it has said its piece.

None of this can be added by formula. Inserted typos, fillers, contractions, "honestly" and invented anecdotes are each a recognisable pattern of their own, and the last one is false.

### 2. The patterns, in three layers

**Residue, where one sighting is enough.** Bracketed placeholders (122 in 20 of our 64 fresh drafts), chat phrases left in the deliverable, markdown in a text that will be pasted as plain text (a bold `**Betreff:**` in four of eight German e-mails), mixed spelling varieties, hedges about facts the author must know ("despite randomisation (if it was carried out)").

**Countable habits, which belong to a model generation.**

| Generation | Typical habits | Status in November 2026 |
|---|---|---|
| 2023–2024 chat models | "delve", "tapestry", "crucial", "leverage"; chains of Moreover / Furthermore; "It is important to note"; "In conclusion" | Gone from current Claude (34 of 35 list words never occur in 64 drafts). Still what many readers think of as AI. Several of the words are ordinary in human government and academic prose |
| 2025 to mid-2026 models | Heavy em dashes; "not X but Y" and its relatives; "genuinely", "honestly"; "This matters."; teasing signposts; Title Case headings; fragment rows | Mostly gone from current Claude (no em dash in 64 drafts). Common in text from other or older models |
| Current Claude (Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5) | Lists of three inside the sentence; a wide vocabulary that avoids repeating the key term; the colon as the only joint (common, though it does not separate drafts from human text in any genre); a short label sentence at the head of a paragraph ("Three factors explain this."); First / Second / Third; a ", which …" tail that adds a consequence; "X, but Y" verdicts; a small set of value words (practical, real, properly, meaningful, carries; gezielt, sauber, solide; the frequent clear, deutlich and klar count least; «tragen» was seen in reading but does not separate when measured); maxims at the end of list items; an ending that summarises or states a credo | Measured in this project |

Every one of these is also an ordinary human device. The tell is rate, clustering and evenness. A rule set with zero tolerance fails human writing.

**Choices above the sentence, which rewording cannot reach.** These were the strongest findings of the close reading, in both languages:

- Invented specifics presented as the user's own: 28 of 32 English and 21 of 32 German drafts. A finishing time for a half-marathon, the age of a server, a cellar in Wiedikon, citations from memory.
- The same skeleton, and often the same sentence, from three or four different models on the same task. Asking another Claude model for a second version does not diversify a draft.
- Each figure stated two or three times; every risk paired with a remedy; every anecdote with a moral; a "yes, but" verdict on every fact; parallel blocks of near-identical length; recommendations and next steps nobody asked for.

### 3. What measurement can and cannot do

We measured about 80 features on 2,372 human texts written before 2022 (1.56 million words; English, German and Swiss German; academic, report, e-mail, web, news) and on the 64 drafts.

- Most catalogue features do not separate current Claude drafts from human text: in the recalibration of 30 November 2026, 42 of 83 English and 55 of 90 German features show no separation in any genre (a few of them residue checks that are zero on both sides). That includes sentence-length variation ("burstiness"), the contrast constructions, the participial tail and contractions.
- What separates most is content: capitalised names run at about a sixth of the human rate in English reports, with figures and parentheses lower too.
- A few style features survive a change of reference genre: lexical diversity, lists of three and the current value words in English; short, even sentences and lists of three in German reports.
- A human reference text is itself outside its own band on five to eight of about eighty features. Any rule of the form "three or more features outside the band" flags roughly nine in ten human texts. The rules that catch every draft detect register (they also flag three of the four Berkshire Hathaway letters).
- Bands depend on length. Bands from full documents put 82% to 100% of the same human texts out of band once cut to 500 words, so the bands are stored in length tiers.

The meter is therefore an instrument for finding places to look and for comparing a rewrite with its original. It gives no score, and no number from it is a statement about who wrote a text.

### 4. What works when rewriting

- Rewrite the draft's sentences, with each original sentence in view. Professional editors of machine text replace and delete spans, and the edited text ends up a few percent shorter; regenerating a paragraph from its gist rounds numbers, drops hedges and brings the model's habits back. But cutting alone is not enough: in the first blind test, version 1.0 of the skill deleted the empty sentences of each draft and left the rest word for word, and the judges preferred plain Claude's rewrite in all 22 judgments because the draft's wording was still there.
- Rewrite in the writer's words, not only in new words. In the second blind test, version 1.1 changed nearly every sentence and still lost, because it kept the draft's polite template register; the judges preferred the words a person types in that situation ("kaputt" rather than "defekt" in a tenant's mail, "looks off" rather than "notice anything unusual" in a chat message). Reports to a board and papers are the exception: there a formal register, without contractions, is what the reader expects.
- Do not over-edit a draft that already reads well. In the third blind test, four fresh drafts were short and plain already; plain Claude changed little and the skill's fuller rewrite lost all eight judgments, partly because it cut lines that carry the writer's feeling or goodwill (pride in a result, an offer of help, the reason for a decision) and merged short sentences into long ones.
- Use a deletion test for anything that announces, frames or evaluates: remove it; if no fact, number, mechanism, condition or instruction is lost, leave it out.
- Do not swap a marked word for a synonym. The synonyms rise and fall together. Delete the evaluation or state the fact behind it.
- Suppressing a habit produces its neighbour: the colon took over from the dash, the pair from the list of three, the aphorism from the summary. Check for the substitute.
- Heavier AI editing of a text a person wrote makes it read more generated and gets it flagged more often by detectors. Human text gets a light edit or none. A light edit still has to fix what the reader stumbles over: in the blind test, the judges found plain Claude's heavier edit of two human texts the more machine-like and preferred it anyway, because the skill's four or five fixes had left the stiffness the user asked about.
- A lower pattern count is not a better text. In one source a two-rule style guide cut flagged tics by about 70% and the one blind human reader preferred the unedited version four times out of four. Nobody has yet shown in a blind test with human readers that these edits improve a text; our own tests use Claude models as judges and say so. The two results point the same way from opposite sides: count-driven edits do not make a better text, and neither does an edit so cautious that the draft's wording survives.

### 5. Language and genre

**German.** Current Claude German is idiomatic. The predicted German tells did not appear (no «jedoch» for «aber», no translated e-mail formulas, no Gedankenstrich at all). What appears is the colon, lists of three, the announcing sentence, «deutlich» and «klar» as all-purpose words, exemplifying «etwa», and the structural patterns above. For Swiss texts the risks are mechanical: a stray ß, „…“ beside «…», euros beside 25'000, a salutation comma with «Freundliche Grüsse». The rules for Swiss text are few and one-directional: no ß, keep «…», keep whichever number system the text uses, keep Helvetisms, keep the form of address.

**Genre decides most rules.** Contractions, first person, fragments and lists are right in one genre and wrong in another. Academic text is edited under the tightest lock (hedges tied to evidence stay, citations are untouched, gaps become visible markers). Reports from current models already carry a verdict; their faults are restatement and judgement words on every figure. E-mails need the ask first, plain text and no placeholders; no measured rule applies to them at all. Web copy needs claims a reader could check, and nothing invented.

### 6. Detectors, the watermark and disclosure

- **Detectors.** No detector was run on any text in this project, and the literature supports no prediction for a given text. Detector families differ (statistical, trained classifiers, watermark), the commercial ones are retrained on humanizer output, and a fluent rewrite can score higher than the draft. The skill edits for readers and makes no claim about any detector.
- **Watermark.** Since autumn 2026 Anthropic marks the text its models generate, including all four current models, on every surface. Anthropic says the mark "only applies to words Claude chooses", that light editing probably does not remove it and that only a complete rewrite by someone else does. It follows that whatever this skill writes carries the mark in proportion to how much it wrote. Detection is not public. The skill does not try to affect the mark and gives no advice on it.
- **Disclosure.** A style rewrite goes beyond "standard editing" under the EU guidance and beyond the copy-editing exemptions of the publishers we could check. The skill carries one sentence: the rewrite does not change what you have to disclose about AI use.
- **What this means for the goal "natural, with a low detector score".** The honest levers are the ones the skill already pulls: the writer's own material and wording, a light hand on text the writer wrote, a voice sample, and removing residue. The skill does not use the adversarial tricks (typos, look-alike characters, synonym spinning), which damage the text and are what detectors are trained on.

## Design decisions

1. **One skill.** One entry point with reference files per language and genre triggers more reliably than several skills competing for the same request. A style filter applied while drafting is a different job and belongs in a separate skill.
2. **Fact inventory first.** Before any edit the skill lists what the text asserts (figures, dates, names, quotations, citations, commitments, first-person experience). For an AI draft it asks the writer which are real. For any text it locks them.
3. **Questions to the writer are a main output.** One short round, two to four questions, derived from the text. Where the writer cannot be asked, gaps become visible markers such as `[author: which studies?]`.
4. **The meter finds places, the editor decides.** Residue is acted on at sight. Band results are hints, shown with the scale that five to eight are normal. The genre is always passed.
5. **Four depths:** leave alone, light edit (text a person wrote; fix every stumble and keep the voice, with no word quota), standard edit (AI drafts; the sentences are rewritten and template layouts replaced, the content and its order kept), deep edit (structure too; usually needs the writer's material).
6. **Edit what is present, and let origin decide what is protected.** The catalogue is organised by generation so that a 2024 ChatGPT text, a 2026 Claude draft and a person's own stiff prose each get the edits they need. In the writer's own text, their contractions, dashes, particles, greeting and quirks are protected. In an AI draft they are the model's choices: the content is locked and the wording is rewritten in the register of the genre. Nothing is inserted to fit a profile in either case.
7. **Deterministic checks after the edit:** a two-way fidelity check on figures, dates, names, citations, links, quotations and hedges; a before-and-after comparison that flags overshoot and substitution; typography and variety checks for German. At most two rounds, fixing only flagged sentences.
8. **One cold read** by a reviewer who sees only the result.
9. **Plain handover:** the text, then a few lines naming the depth, the open questions and what was deliberately left alone. No scores and no detector claims.
10. **The skill's own text is written the way it should make Claude write:** plain prose, reasons with each rule, scope stated, no shouted absolutes. Anthropic's guidance for Fable 5.2 says a "never" is taken as absolute and hard numeric limits make the prose choppy.

## Limits to keep in view

- The 64 drafts were produced inside a coding-assistant harness from eight tasks per language. Missing chat residue and em dashes may partly be the setting.
- The human reference genres fit imperfectly (short internal reports against government reports; business mail against the Enron corpus and private mail). Swiss German e-mail and English news have no reference texts.
- All judges available here are Claude models, and so is the baseline they compare against. A model judge may prefer text close to what it would write itself, which favours plain Claude's rewrite; part of the remaining naturalness gap in the blind tests may be that preference. A blind test with human readers is still the missing experiment.
- Several primary sources (arXiv, publishers, EU sites) could only be read through mirrors; the round 3 report marks each.
