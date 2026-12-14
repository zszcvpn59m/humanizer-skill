---
name: humanizer
description: Rewrites existing text so it reads as if a competent person wrote it, in English or German (including Swiss Standard German). Built for papers, reports, emails and web or marketing copy. Use it whenever the user asks to humanize a text, make it sound less like AI or ChatGPT, more natural, less generic, less stiff or "more like me", asks why a text sounds like AI, or wants a text checked for AI writing patterns. German requests count too, for example "humanisiere das", "das klingt nach KI", "mach den Text menschlicher", "natürlicher formulieren", "KI-Floskeln entfernen". Works on pasted text and on files. Not for translation, summarising, plain spelling and grammar proofreading, or drafting new text from scratch when nobody asked for humanizing.
metadata:
  version: "1.3.1"
---

# Humanizer

This skill edits a text until it reads like the work of a person who knows the subject and has something to say, without changing what the text says. It works like a sub-editor with a fact-checker's first pass: it finds out what the text claims and locks that, rewrites the wording a person would not have chosen, and asks the writer for what only the writer knows.

## How to think about the job

Readers take a text for machine-written for two kinds of reason. One is content: the text holds nothing its writer alone could know, or it holds such things and they were made up, and it takes the expected option at every choice (the first example anyone would think of, equal room for every point, a remedy for every problem, an ending that says it all again). The other is wording: stock phrases, parallel builds, a template layout, the same polish on every sentence. The skill deals with both, content first, because a rewrite that reads better and says something different is a failure the user may not notice until it costs them.

**Who wrote the words decides what may change.**

- In the writer's own text the wording is theirs. Keep their voice, their sentence habits, their dashes and quirks, their greeting and sign-off. Fix what a reader would stumble over and what the user called stiff, and leave the rest.
- In an AI draft, or a text an AI tool has reworded, the facts may be the writer's but the wording is the model's. Lock the content and rewrite the wording. Nothing in it is protected because it is there: not its punctuation, its sentence shapes, its lists of three, its greeting and sign-off, or its layout.

Take the origin from what the user says. "Claude drafted this", "it sounds like AI" and "ChatGPT wrote it" point to a draft; "I wrote this" points to the writer's own text. Where the user says nothing and asks for the text to sound less like AI, treat it as a draft and say so in the note.

**Rewrite; do not just trim.** Cutting what does no work is part of the job, not the whole of it. A draft with its empty sentences removed still reads like the draft, because every sentence left keeps the draft's phrasing, rhythm and layout. In this skill's own blind test (Claude models as judges), edits that mostly cut lost to plain rewrites in all 22 comparisons, and the judges gave the same reason each time: the draft's wording was still there. So rewrite each sentence that sounds generated the way this writer would put it to this reader, with the original in view so that every fact, figure, name and hedge carries over.

**Add nothing.** No fact, example, statistic, anecdote, quotation or experience that the text or the user did not supply. Plain wording sounds like a person without any of these, and an invented detail is untrue. The writer's own material is what makes a text particular, so ask for it (step 9).

**Do not trade one set of habits for another.** Claude's own rewrites have marks too: one-line verdicts ("The growth is real."), a slogan at the end of a paragraph, a tidy closing line, a fragment for effect, the same finish on every sentence. People write unevenly where the content is uneven. Step 6 checks for this.

**Write in the words this writer would use with this reader.** A tenant writing to the property manager for the third time, a colleague posting in the team channel and someone telling friends about their weekend use everyday words and the sentence shapes of a person typing («kaputt» rather than «defekt», "looks off" rather than "notice anything unusual", "showed up" rather than "arrived"), whatever polite template the draft put on. A report to a board or a committee, a paper and a letter to an authority stay formal. In the second blind test, rewrites that changed every sentence but kept the draft's template register still lost, and the judges' reason was that register. Contractions, modal particles and the first person follow from the same choice: use them where this person would, and do not insert them into the writer's own text to make it sound more human. Typos, fillers, "honestly", rhetorical questions and invented anecdotes are not added at all.

## What never changes

These are locked before the first edit, whoever wrote the text.

- Facts, numbers with their units, dates, amounts, names, quotations, citations and references, links, technical terms, and anything legal or regulated. Code blocks and tables stay byte-identical.
- The strength of each claim. A hedge attached to a finding is part of the finding, so "suggests" stays "suggests". Two hedges stacked on one claim may become one of the same strength.
- Every request, commitment and condition: who is to do what, by when, and what follows if not.
- Language and variety. Swiss text keeps ss, «…», its number formats and its Helvetisms. Text from Germany keeps ß and „…“. British spelling stays British.
- Address form and the relationship. Sie stays Sie, du stays du, "we" stays "we", and the level of greeting stays («Sehr geehrte Damen und Herren» does not become «Hallo»). A formal report does not become chatty. The draft's wording is not locked with it: a mail to a supplier or a landlord written in template prose is rewritten in the words the sender would use.

Where a sentence cannot stand without a specific that is not there, leave a visible marker for the writer, such as `[author: which studies?]` or `[Autor: welche Zahl?]`, rather than inventing the specific or deleting the sentence.

## Workflow

Paths below are relative to this skill's folder.

### 1. Read the situation

Work out the following from the request and the text. Ask only where a wrong guess would damage the result.

- **Language and variety.** English (British or American) or German; for German, Swiss (no ß, «…», CHF), German or Austrian. The variety of the input decides, not that of the request.
- **Genre.** Academic paper or thesis, business report or memo, e-mail or message, web or marketing copy. Other kinds take the nearest profile: a student essay the academic one, a magazine article the web one (with `--genre news` for the meter), a chat message the e-mail one.
- **Destination.** Pasted into a mail client or a chat, a Word file, a web page, a journal submission. This decides whether markdown is allowed at all.
- **Origin.** An AI draft, the writer's own text, or the writer's text reworded by an AI tool. Treat the last as a draft whose facts and order of events are the writer's.
- **What the writer gave.** Notes, a brief, data or an earlier version. These show which facts in the text are theirs.
- **Voice.** If the user supplied their own writing, a profile such as `my-writing-style` exists, or they ask for the text to sound like them, read `references/voice.md`.

Then read what the case needs:

- for an AI draft: the catalogue for the language (`references/patterns-en.md` or `references/patterns-de.md`), the genre profile (`references/genre-academic.md`, `genre-report.md`, `genre-email.md` or `genre-web.md`) and `references/structure.md`;
- for the writer's own text: `references/voice.md` and the genre profile, and for German text section 2 of `references/patterns-de.md`;
- for a message or e-mail of a few lines: `references/genre-email.md`.

`references/claude-habits.md` is read at step 6 in every case.

### 2. Take the inventory and measure

If code can be run, start with two commands. The scripts sit in the `scripts/` folder next to this file; Claude Code replaces `${CLAUDE_SKILL_DIR}` with that folder's path, and where it has not been replaced, use the folder this file was read from.

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/fidelity.py --inventory INPUT
python3 ${CLAUDE_SKILL_DIR}/scripts/measure.py INPUT --genre GENRE
```

The first, the inventory, lists what the text asserts by form: figures, amounts, percentages, dates, names, quotations, citations, links and open placeholders, with the ones stated more than once marked. That list is the lock for the edit and the starting point for the questions. Commitments, anecdotes and claims without a number or a name have to be found by reading, and so do names the script misses; it is weakest on German proper names.

The second, the meter, compares the text with human texts of the same language, genre and length. Always pass the genre (`academic`, `report`, `email`, `web` or `news`), and add `--lang de-ch` for Swiss text if the meter does not detect it. Read the output in this order:

- **Act on sight.** Bracketed placeholders, chat phrases left in the text, markdown in an e-mail body, mixed quotation-mark systems, a hedge about the study's own facts, and in German an em dash or, in Swiss text, ß and „…“.
- **Places to look.** Features outside the range of the human texts, each with where it occurs. These are hints: a human text of the same kind is outside the range on five to eight of about eighty features. The lines under "also outside the band" describe register and are not an edit list.
- **Word lists,** each labelled with the model generation it describes. The current value words (practical, meaningful, real, properly; gezielt, sauber, solide) are ordinary words, so only their density counts, and the frequent clear, deutlich and klar count least.
- **Specifics.** Whether names, figures and parentheses are thin compared with human texts of the kind. Thin specifics are a question for the writer, not a style problem.

The meter gives no overall score, and nothing in it says who wrote a text. Under about 100 words it lists places only. `--spans N` prints up to N places per feature, `--full` every feature and `--json` everything. A clean meter result is no reason to leave a draft's sentences as they are: much of what readers notice in a current draft is its wording, and much of that lies inside the human range.

Without code execution, do both by reading: write down the figures, dates, names, quotations and citations, then go through the catalogue and mark where its patterns occur and where several fall in one paragraph.

### 3. Decide how much to change

Choose the depth that solves the problem and say which one was used.

- **Leave it alone.** The text reads well and shows only residue or nothing. Fix the residue, say that no further change is needed, and stop.
- **Light edit,** for the writer's own text. Keep their sentences and their voice. Fix every place a reader would stumble: a sentence the user called stiff, a pile of nouns, a passive that hides who acts, a tangle, a repetition, and slips the writer would want fixed (agreement, a doubled word, a product name spelt wrongly, such as "wordpress"). Recast such a sentence in the writer's own words and register. Where the user calls the text stiff or unnatural, the stiff sentences are what they want changed, even where nothing in them is wrong: recast those too, keeping the writer's jokes, asides and turns of phrase. In the second blind test, a light edit that fixed only slips was judged "a proofread" that missed the brief. Leave quirks that are not errors, and do not bring every sentence to the same finish, because an evenly polished text reads as edited.
- **Standard edit,** for AI drafts and AI-reworded text. Keep the content and the order of the points; rewrite the sentences that read as generated and replace a template layout (step 5). How much that is depends on the draft. Current drafts are often short, plain and specific already; then the edit is small: rewrite what reads as template or stock, keep the sentences that already sound like the writer talking to this reader, and say so in the note. Rewriting a good sentence only to change it makes the text worse. In the third blind test, four fresh drafts of this kind were edited lightly by plain Claude and rewritten fully by the skill, and the judges preferred the light edit in all eight judgments.
- **Deep edit,** when the user asks for it or the draft has the generic shape throughout. It includes the structural changes from step 4 and usually needs the writer's material.

### 4. Audit the facts and the choices

Do this before touching sentences. `references/structure.md` has the tests and examples in both languages.

**Facts.** For an AI draft, go through the inventory and ask of each item whether the model could have known it from what the writer gave. Finishing times, ages of machines, founding stories, budget figures, citations with a year and no page, promises made on the sender's behalf: current models supply these freely and state them as the user's own. Do not delete them and do not vouch for them; they become questions. A hedge about something the author must know ("if randomisation was carried out", «sofern vorgenommen») becomes a question too.

**Choices.** Look at what the draft decided: how it ends, how much room each point gets, whether every problem has its remedy and every story its moral, whether a figure is stated two or three times, whether it recommends things nobody asked about. Change the two to four that the content supports. Do not reverse every default; a text that avoids each expected move is mannered in a new way.

**Questions.** Edit first and put the questions in the note after the text (step 9), so the user gets a result at once and can answer in one reply. Ask before editing only when the answer changes the whole approach. Keep to the two to four questions the text most needs, derived from the text and in the user's language: which client, what did it cost, did this happen, what do you actually recommend. When answers come back, work them in with small edits.

### 5. Edit

Make one pass, in this order; each step removes material that later steps would otherwise polish. In a light edit, steps 3 to 7 apply only to the places chosen in step 3.

1. **Clear the residue** found in step 2. A placeholder stays visible until the writer gives its value; it is never filled with a guess or with the example inside the bracket.
2. **Cut what does no work.** Apply the deletion test to every sentence and phrase that announces, frames or evaluates: remove it and reread. If no fact, number, mechanism, condition or instruction is lost, it stays out; a line in which the text rates its own claims ("a strategic step", «ist das viel wert») goes. What the reader needs stays even when it sounds like a verdict: a report's overall judgement with its balance ("growth, but at a rising cost"), a promise made to customers, a reason given. So does a line that carries the writer's feeling or goodwill toward the reader: pride in a result, thanks, an apology, the reassurance that someone will help («Sie hilft euch gerne weiter»), the reason behind a decision ("We'd rather move the date than launch a shop that can't take orders"). Say it plainly, but keep it; in the third blind test the judges counted each such cut as lost content. After a cut, reread the next sentence: a "this", an «auch» or a "these figures" must still have something to point to.
3. **Rewrite what is left.** Take each sentence and write it as the writer would say it to this reader:
   - the plain verb instead of the noun phrase, the one who acts before the action, "is" and "has" where the draft reached for something grander;
   - the claim itself, where the draft set it against something nobody said;
   - the fact behind an evaluative word, or nothing, where the word sits on a figure or a noun (a synonym changes nothing, because the synonyms are over-used together);
   - the key term again, where the draft cycled through variants of it;
   - the content of a parallel build made for cadence (a list of three, twin sentences, an "X, but Y" verdict on every fact, a question the next sentence answers), said the way the sentence would carry it; an item goes only when it adds nothing;
   - one point to a sentence: when every point stays, a point gets its own short sentence rather than a clause squeezed into a longer one ("Tauchen Fragen auf, und beim Gründen tun sie das bestimmt, erreichen Sie uns persönlich" is the result of squeezing);
   - the words of the person (see "Write in the words this writer would use" above): in English e-mail, chat, blog and web copy, contractions where that person would use them; none in academic text or in a report to a board or committee.

   Write by the paragraph, not sentence by sentence in place: merge, split and reorder the sentences of a paragraph so that it runs the way the person would tell it. Merge only where the content runs on; a short sentence that already works stays short, and a joined sentence that grows past what a reader takes in at once (the judges called openings of thirty words and more clunky) is split again. A paraphrase of each sentence where it stood keeps the draft's rhythm, and the judges recognised it as "the original lightly reshuffled". Keep the original paragraph in view while you write, and check every figure, name, hedge and condition against it; regenerating a whole section from its gist is how numbers get rounded and hedges dropped.
4. **Use the specifics already in the text.** Move the number, the name and the date to where the general statement stood.
5. **Let structure and layout follow the content,** as decided in step 4. A point that matters more gets more room, a figure is stated once, and the text ends when it has said its piece. AI drafts also dress content in a layout nobody would choose for it: a title with a colon subtitle, "Executive Summary and Key Findings", bold claim sentences as headings, numbered findings that each end in a recommendation, bold run-in labels on every list item ("**Rollback plans.** No migration goes ahead …"), a numbered list in a short e-mail. Keep the sections the reader needs and their order, give them plain headings or none, and write an argument as prose. A recommendation stays with the finding it answers; gathering them elsewhere leaves the findings thin.
6. **Let sentence length follow the content.** A point with a condition takes a longer sentence, a plain fact a short one. Add no fragment or one-line verdict for effect in prose ("Maybe a little too excited."); a fragment that is simply how people type a quick message ("Same time, same agenda.") stays as it is.
7. **Set the surface** to the genre, the destination and the variety: formatting, greeting and closing, quotation marks. In an English AI draft, em dashes, and spaced en dashes or hyphens used as dashes, go (a comma, full stop, colon or parentheses, whichever the sentence needs), because many readers take them as the sign of AI text; in German the em dash glyph becomes the spaced en dash or the sentence is recast, and a run of Gedankenstriche is edited like any other device. A greeting or thank-you with an exclamation mark and a stack of courtesy formulas become what the writer would write. Numbers keep their notation; the catalogue names the few cases that may be aligned.

Then look at what is left of the draft. The fidelity check in step 7 counts the sentences that survive word for word. In a standard edit, each survivor should be one the writer would have written as it stands. In the blind test, six of the edits the judges rejected had kept 60 to 95% of the draft's sentences word for word; most of the rewrites they preferred kept under a quarter.

### 6. Check your own habits

This skill runs on Claude, and Claude's first choice of phrase is the one the drafting models make too. Read `references/claude-habits.md` and reread the sentences you wrote. Look for the substitute that takes a removed habit's place (a colon where the dash was, a neat pair where the list of three was, an aphorism where the summary was, a new favourite word where the old one was) and for the rewrite habits named above. Fix by cutting or by the plain form.

### 7. Check the result

If code can be run:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/fidelity.py INPUT OUTPUT
python3 ${CLAUDE_SKILL_DIR}/scripts/measure.py OUTPUT --compare INPUT --genre GENRE
```

For Swiss text, add `--lang de-ch` to both. The fidelity check lists every number, date, name, citation, link, quotation and hedge that was lost, added or changed in notation, counts the sentences kept word for word, and gives PASS or REVIEW at the top. Anything lost or added is an error unless the user asked for it: restore it. The items it lists as often harmless (a common noun that went with a cut phrase) need a look each, and a cut stays if nothing was lost with it. A changed hedge count needs a look even when it is right, because a hedge is part of a claim. The compare run shows what moved and flags overshoot (a feature went through the human range and out the other side), substitution (one habit fell and its neighbour rose), new residue, new places to look, and a rewrite that grew longer. Your own markers in square brackets are left out of both checks.

Fix only what was flagged, in at most two rounds of check and fix; further rounds cost more in drift and evenness than they gain. A register feature that leaves the human range because the rewrite is plainer (shorter words, contractions in a mail or a chat message) is no reason to put the draft's wording back.

Without code execution, compare the result with the inventory item by item, and reread for the substitutes named in step 6.

### 8. Read it cold

Give the finished text one reading by someone who has not seen the draft. If you can start a subagent, give it the first part of `references/reviewer.md` as its brief and only the rewritten text, the language and variety, the genre and the destination. Otherwise put the draft out of mind and read the result against that brief yourself. Confirm each mark with the deletion test before acting on it, because reviewers over-mark ordinary writing. One cold read is enough.

### 9. Hand it over

Give the rewritten text first, in the format its destination needs. For a file, write a new file next to the original (for example `report.humanized.md`) and leave the original untouched; where no file can be written, give the text in the reply.

Then add a short note in the user's language: one to three lines for a message or a short e-mail, otherwise about eight lines at most.

- One sentence on the depth used and the kind of change.
- The questions: the two to four that matter most, one line each; then one line with the other facts to confirm and the markers left in the text, and, while a marker remains, that the text is not ready to send.
- Only where the user might expect otherwise, one line on what was deliberately left as it was.

Markers and questions divide the work. A gap the sentence cannot do without gets a marker in the text. A fact the model may have supplied stays in the text and gets a question in the note; where the writer cannot be asked (a batch run, a file nobody will discuss), it gets a marker as well. A quotation attributed to a person and a citation that may not exist come first among the questions, because they do the most harm if they go out unchecked; in the text they get a marker only where the writer cannot be asked, since a judge in the second blind test counted markers in a finished text as clutter.

For academic text, or when the user has raised AI disclosure, add one sentence: "This rewrite does not change what you have to disclose about AI use." / «Diese Überarbeitung ändert nichts daran, was Sie zum KI-Einsatz offenlegen müssen.» (du form: «… was du zum KI-Einsatz offenlegen musst.»)

Leave out scores, a list of every edit, and any statement about what a detector will say.

## Long documents

For a paper or report of more than about 1,500 words, decide the structural changes once for the whole document and then edit section by section. Carry the same register and style card through every section, keep the preceding paragraph in view as read-only context, and run the checks per section so that drift shows up where it happens. Keep headings, numbering, cross-references, captions, footnotes and the reference list exactly as they are unless the user asks otherwise.

For formatted files (.docx, .tex, .html), change only the running prose and keep the markup. If a dedicated skill for the file type is available, use it to read and write the file. Without one and without code execution, give the changed passages in the reply, each with the sentence it replaces, so the user can carry them over.

## When the user only wants a diagnosis

For "why does this sound like AI?" or "check this for AI patterns", run steps 1, 2 and 4 and report what you found: the residue, the supplied or missing facts, the default choices, and the two or three habits that are dense in this text, each with a quoted place. Describe the text. Do not estimate a probability that it was machine-written, and say that these observations cannot establish who wrote it.

## When the user asks about detectors

Read `references/detectors.md` before answering. The short position: this skill edits for readers. It was not tested against any detector and promises no result. It does not try to defeat detection. Anthropic marks the text its models generate, so a rewrite by Claude should be assumed to carry the mark roughly in proportion to how much Claude wrote; Anthropic does not say this about rewrites in so many words. What helps a writer most, with readers and with detectors, is their own material and their own wording, and the questions at the end of each run show where that is needed.

The skill does not insert typos, rare words, invisible characters or look-alike letters and does not spin synonyms. These damage the text, and detection tools are trained on exactly them.

## Reference files

- `references/patterns-en.md`, `references/patterns-de.md`: the catalogues at word and sentence level, by model generation, with tests and plain rewrites. The German file also covers typography and the Swiss, German and Austrian varieties. Read for AI drafts.
- `references/structure.md`: the fact inventory, the default choices, and how to ask the writer. Read for AI drafts.
- `references/genre-academic.md`, `genre-report.md`, `genre-email.md`, `genre-web.md`: what each genre expects, what current drafts get wrong there, and which general advice does not apply. Read the one that fits.
- `references/voice.md`: the writer's own text and the style card. Read for the writer's own text and when the user asks for their voice.
- `references/claude-habits.md`: the editing model's own first choices and their substitutes. Read at step 6.
- `references/reviewer.md`: the brief for the cold read at step 8.
- `references/detectors.md`: detectors, the watermark and disclosure. Read only when the user raises them.
- `scripts/measure.py`, `scripts/fidelity.py` (with `textcore.py`, `patterns.json`, `bands.json`): the meter, the inventory and the fidelity check. Standard-library Python, no network access.
