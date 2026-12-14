# Blind tests of the humanizer skill

Four blind tests compared the skill with plain Claude on the same requests, each followed by changes to the skill. All of them used Claude models as rewriters and as judges, which is the main limit of everything below: no human reader has judged these texts, and a Claude judge comparing a rewrite with plain Claude's own may favour the text closest to what it would have written itself.

## Overview

| Test | Version | Cases (of them fresh) | Skill preferred overall | Naturalness, skill vs plain Claude (1 to 7) | Fidelity, skill vs plain Claude | Invented items, skill vs plain Claude | Skill named the more machine-like |
|---|---|---|---|---|---|---|---|
| 1 | 1.0.0 | 11 (0) | 0 of 22 | 3.6 vs 6.0 | 5.3 vs 5.4 | 1 vs 56 | 17 of 22 |
| 2 | 1.1.0 | 10 (4) | 3 of 20 | 4.9 vs 6.0 | 6.0 vs 5.5 | 1 vs 13 | 15 of 20 |
| 3 | 1.2.0 | 10 (4) | 3 of 20 | 5.1 vs 5.8 | 6.0 vs 5.6 | 2 vs 7 | 10 of 20 |
| 4 | 1.3.0 | 6 (6) | 3 of 12 (1 tie) | 5.2 vs 5.8 | 6.1 vs 5.75 | 0 vs 0 | 9 of 12 |

In short: the first version only trimmed AI drafts and lost every judgment. Rewriting the sentences, writing in the register of the person and not over-editing drafts that already read well closed most of the gap in naturalness, but plain Claude is still judged a little more natural in most cases. The skill is the more faithful version in every test after the first, invents almost nothing, finds supplied facts and asks the writer about them, and keeps Swiss spelling, figures, tables and code intact. "Fresh" cases are drafts written for that test, which no reference file had seen before it.

## Test 1: version 1.0.0 (30 November 2026)

### Setup

Eleven texts, each with the request a user would make:

| Case | Text | Origin | Language |
|---|---|---|---|
| 01 | Q3 summary for a board | Claude draft (project drafts, round 3) | English |
| 02 | About page of a bicycle shop | Claude draft (project drafts, round 3) | Swiss Standard German |
| 03 | Discussion section of a master's thesis | Claude draft (project drafts, round 3) | German |
| 04 | E-mail chasing a late supplier order | Claude draft (project drafts, round 3) | English |
| 05 | Composition essay | ChatGPT text from a public corpus | English |
| 06 | Customer-magazine article for a bank | ChatGPT text from a public corpus | Swiss Standard German |
| 07 | Company blog post | written by a person | English |
| 08 | Section of a federal audit report | written by a person | Swiss Standard German |
| 09 | Personal blog post reworded by a polishing tool | person, then AI tool; the human original is known | English |
| 10 | Project report section with a table, code and sources | constructed stress case | Swiss Standard German |
| 11 | Three-sentence Slack message | constructed | English |

Each text was rewritten twice by Claude Opus 5.5 from the same user request: once following the skill (reading SKILL.md, its reference files and running its scripts) and once without any skill. Two judges per pair, Claude Opus 5.5 and Claude Sonnet 5.5, read the original and both rewrites under neutral labels, with the positions swapped between the two judges. They chose the more natural version, the one a careful reader would more likely suspect of being machine-written, the more faithful one and the one they would hand to the user, listed content changes and invented material, and scored naturalness and fidelity from 1 to 7. A script then checked every rewrite against its original (`scripts/postcheck.py`).

### Result

| Judgments (22) | Skill | Plain Claude | Tie |
|---|---|---|---|
| Would hand to the user | 0 | 22 | 0 |
| More natural | 0 | 22 | 0 |
| More faithful | 9 | 10 | 3 |
| More likely machine-written | 17 | 4 | 1 |

Mean scores: naturalness 3.6 for the skill and 6.0 for plain Claude; fidelity 5.3 and 5.4. The judges listed 1 invented item in the skill's rewrites and 56 in plain Claude's.

| Case | Overall S/B/tie | Lost items S / B | Added items S / B | Words in → S / B | Sentences kept word for word S / B |
|---|---|---|---|---|---|
| 01 | 0/2/0 | 0 / 5 | 0 / 0 | 518 → 431 / 505 | 17 of 21 / 1 of 28 |
| 02 | 0/2/0 | 9 / 13 | 0 / 10 | 298 → 232 / 306 | 17 of 18 / 5 of 22 |
| 03 | 0/2/0 | 3 / 15 | 0 / 2 | 447 → 426 / 435 | 17 of 25 / 3 of 27 |
| 04 | 0/2/0 | 1 / 3 | 1 / 2 | 240 → 220 / 218 | 13 of 14 / 1 of 15 |
| 05 | 0/2/0 | 0 / 1 | 0 / 17 | 911 → 743 / 966 | 26 of 41 / 0 of 56 |
| 06 | 0/2/0 | 29 / 62 | 4 / 35 | 563 → 372 / 488 | 6 of 25 / 0 of 35 |
| 07 | 0/2/0 | 0 / 9 | 0 / 4 | 561 → 559 / 529 | 27 of 31 / 1 of 35 |
| 08 | 0/2/0 | 1 / 11 | 0 / 6 | 741 → 740 / 730 | 43 of 48 / 25 of 48 |
| 09 | 0/2/0 | 0 / 2 | 0 / 1 | 155 → 107 / 154 | 0 of 7 / 0 of 11 |
| 10 | 0/2/0 | 10 / 8 | 0 / 0 | 208 → 154 / 171 | 7 of 9 / 4 of 10 |
| 11 | 0/2/0 | 0 / 0 | 0 / 0 | 42 → 19 / 12 | 0 of 2 / 0 of 2 |

"Lost" and "added" count figures, dates, names, quotations, citations, links and, in German, nouns that differ between original and rewrite (`fidelity.py`); many are harmless rewordings, so the counts compare the two versions rather than measure errors. Table, code and sources in case 10 stayed byte-identical in both versions.

### Why the skill lost

The judges gave one reason in all 22 judgments: the skill's version was the draft with sentences taken out. What remained kept the draft's phrasing, its template layout (bold numbered findings, an "Executive Summary and Key Findings" title), its lists of three, its em dashes and its greeting formulas, so it still read like the draft the user had complained about. Plain Claude rewrote the sentences in the register a person would use: plain verbs, contractions in the e-mails and blog posts, uneven sentence lengths, topic headings instead of claim sentences. The sentence count shows the same thing: in the AI drafts, six of the skill's versions kept 63 to 94% of the draft's sentences word for word, and plain Claude kept 0 to 23% (40% in case 10).

The executors' own reports explain where this came from. Version 1.0 told them that handing a text back almost unchanged is a normal result, to edit by deleting and replacing spans, that an edit ends a little shorter, that a light edit changes a tenth of the words at most, and that dashes, greetings, contractions and lists of three that carry content stay. These rules were written for a person's own text, but nothing tied them to who wrote the words, so they protected the AI draft's wording as well.

### Where the skill was better

- **Fidelity.** By the script, the skill lost fewer items than plain Claude in 9 cases, more in 1 (case 10, where it also cut a sentence that a later one referred to) and the same in 1, and it added fewer or the same in all 11. The judges listed 56 items in plain Claude's rewrites as invented, most of them in the essay (31, among them a named economist and new comparisons), the bank article (13) and the shop's about page (8); a few were only close paraphrases. They still preferred those versions, so these judges weighed naturalness above faithfulness.
- **A hedge about the author's own study.** In the thesis (case 03), the draft hedged whether the author's own study was randomised. The skill turned this into a question for the writer; plain Claude kept it, and one judge called it the strongest single tell in either text.

### Texts written by people (cases 07 and 08)

The skill made a light edit of four or five small fixes. Three of the four judgments found plain Claude's heavier edit the more machine-like (it smoothed everything to one finish; the fourth was a tie), but all four preferred it, because the users had asked for less stiffness and the skill had left obvious stumbles, misspelt product names and tangled sentences in place.

### The case with a known human original (case 09)

Neither rewrite recovered the writer's voice. Word-level similarity to the human original was 0.27 for the polished input, 0.31 for the skill's version and 0.26 for plain Claude's. Plain Claude's version was more casual, like the original, but in its own words, while the skill's kept more of the shared nouns and also more of the polishing tool's phrasing. The judges' "natural" is therefore not the same as "like the real writer".

### What the executors reported

All eleven skill runs reported friction. The points that recurred: the step-7 command lacked `--genre` (nine runs), `--spans` needed a number, the meter and the fidelity check counted the skill's own `[author: …]` markers as text, the inventory missed a sentence-long template bracket and the slots in a subject line, German names were found poorly, the same rule or example stood in three or four reference files in slightly different words, 90 to 120 KB of instructions were read for texts of 40 to 900 words, and the required handover note came out as long as the e-mail it accompanied.

### What changed in version 1.1.0

- Who wrote the words decides what may change: in the writer's own text their wording is protected; in an AI draft the content is locked and the wording is rewritten.
- The standard edit rewrites each sentence of a draft with the original in view, after the cuts, and replaces template layouts. The fidelity check now counts the sentences kept word for word.
- The light edit is defined by what a reader stumbles over, not by a word quota.
- Em dashes, greeting formulas, parallel builds and contractions follow origin and register instead of being protected wherever they occur.
- Shorter note, reading paths per case, reference files revised to one owner per rule.
- Script fixes for every tool problem listed above.

### Limits of this test

- Claude models wrote both versions and judged them. The judges may share the baseline's taste, and no human reader was involved.
- Eleven cases, one run each, so no estimate of run-to-run variation.
- The reference files of version 1.0 quoted the drafts of cases 01 to 03 as worked examples, which should have favoured the skill there.
- The judges saw only the rewritten text, not the note with the questions for the writer.

## Test 2: version 1.1.0 (1 December 2026)

### Setup

Ten cases. Six come from test 1 (01, 04, 07, 09, 10, 11) and were compared with the same plain-Claude rewrites as in test 1, byte for byte. Four are fresh Claude drafts written for this test and never seen by the skill's reference files: a steering-committee update on an ERP migration (12), a tenant's e-mail to a property manager in German (13), a LinkedIn post of a fiduciary firm in Winterthur (14) and the limitations paragraph of a field study (15); plain Claude rewrote each of them as the baseline. Judges, prompts and post-check as in test 1. To save usage the test ran on 10 of the 15 prepared cases.

### Result

| Judgments (20) | Skill | Plain Claude | Tie |
|---|---|---|---|
| Would hand to the user | 3 | 17 | 0 |
| More natural | 2 | 18 | 0 |
| More faithful | 12 | 6 | 2 |
| More likely machine-written | 15 | 4 | 1 |

Mean scores: naturalness 4.9 for the skill (test 1: 3.6) and 6.0 for plain Claude; fidelity 6.0 for the skill (test 1: 5.3) and 5.5 for plain Claude. The judges listed 1 invented item in the skill's rewrites and 13 in plain Claude's.

| Case | Overall S/B/tie | Lost items S / B | Added items S / B | Words in → S / B | Sentences kept word for word S / B |
|---|---|---|---|---|---|
| 01 | 0/2/0 | 5 / 5 | 0 / 0 | 518 → 466 / 505 | 1 of 27 / 1 of 28 |
| 04 | 0/2/0 | 0 / 2 | 1 / 2 | 240 → 230 / 218 | 1 of 12 / 1 of 15 |
| 07 | 0/2/0 | 6 / 9 | 4 / 4 | 561 → 553 / 529 | 17 of 32 / 1 of 35 |
| 09 | 1/1/0 | 0 / 2 | 0 / 1 | 155 → 158 / 154 | 0 of 11 / 0 of 11 |
| 10 | 1/1/0 | 6 / 8 | 0 / 0 | 208 → 184 / 171 | 3 of 11 / 4 of 10 |
| 11 | 0/2/0 | 0 / 0 | 0 / 0 | 42 → 15 / 12 | 0 of 2 / 0 of 2 |
| 12 | 0/2/0 | 0 / 1 | 0 / 0 | 264 → 247 / 255 | 1 of 14 / 5 of 16 |
| 13 | 0/2/0 | 1 / 5 | 1 / 2 | 97 → 95 / 91 | 2 of 8 / 2 of 9 |
| 14 | 0/2/0 | 2 / 11 | 0 / 3 | 149 → 142 / 107 | 3 of 13 / 3 of 11 |
| 15 | 1/1/0 | 0 / 0 | 0 / 0 | 257 → 253 / 259 | 3 of 11 / 3 of 12 |

The five items "lost" in the skill's version of case 01 are the numbers 1 to 5 of the bold finding headings, which version 1.2 of the fidelity check treats as structure.

### What changed and what did not

- **The rewrite took effect.** In the AI drafts the skill now keeps one to three sentences word for word, against 63 to 94% in test 1, and the template layouts are gone.
- **The skill became the more faithful version.** It won 12 of 20 fidelity judgments. Plain Claude dropped supporting points (case 14), changed how the writer describes people ("dearest friend" became "good friend" in case 09) and invented details; one judge preferred the skill's version of case 09 for exactly that reason.
- **The gap that remained was register.** The judges described the skill's rewrites as following "the polished draft sentence by sentence", "a light paraphrase" with a "tidy, full-sentence rhythm". Plain Claude used the words a person types: «kaputt» for «defekt» and «angerufen» for «telefonisch gemeldet» in the tenant's mail, "looks off" for "notice anything unusual" in the Slack message. On the fresh academic paragraph (15) the two versions came out even.
- **Specific failures.** In case 14 the skill kept every point by packing them into long sentences that both judges found clumsy. In case 07, a post the user wrote and called stiff, the light edit fixed slips but left the stiff sentences and was called "a proofread" that missed the brief. In case 01 it moved the recommendations from the findings into the summary and cut the report's balancing verdict, which both judges counted as content changes (fidelity went to plain Claude there). In case 12 one judge found contractions in a committee update too casual. In case 10 one judge counted the skill's markers in the finished text as clutter. In case 04 the meter's band for contractions in e-mail, measured on business mail of around 2000, pushed the skill back to a formal register.
- **Judges and measurement disagree on contractions.** The judges counted contractions as a sign of a person in every e-mail and blog post; the human e-mails in the reference corpus contract far less. Version 1.2 follows the judges for e-mail and chat and keeps reports to a board or committee free of contractions.

### What changed in version 1.2.0

- Write in the words this writer would use with this reader: everyday wording in mail, chat and blog posts, whatever template the draft put on; formal register in reports to a board, papers and letters to an authority. Address form and greeting stay locked, the draft's level of wording does not.
- Rewrite by the paragraph, not by paraphrasing each sentence where it stood; one point to a sentence; a line that only praises goes, while a report's overall verdict, a promise to customers and a reason stay.
- In the writer's own text, the sentences the user calls stiff are recast in the writer's words.
- Recommendations stay with the findings they answer.
- Questions about quotations and citations come first in the note; markers in the text only where the writer cannot be asked.
- Meter flags caused by a plainer register are not reverted; the fidelity check treats list and heading numbers as structure and leaves words inside quotation marks out of the hedge count.

## Test 3: version 1.2.0 (1 December 2026)

### Setup

Ten cases. Six had shaped version 1.2 (01, 04, 07, 12, 13, 14: the judges' comments on them in test 2 led to its changes, and one reference file now quotes plain Claude's wording for case 13), so they show whether the changes worked but not whether they generalise. Four are fresh Claude drafts that nothing had been tuned on: an e-mail to a client about a delayed launch (16), a team e-mail about a new expenses rule in Swiss German with du (17), a LinkedIn post announcing a design award (18) and the methods section of a German bachelor's thesis (19). Baselines, judges, prompts and post-check as before.

### Result

| Judgments | Skill | Plain Claude | Tie |
|---|---|---|---|
| All ten cases (20): would hand to the user | 3 | 17 | 0 |
| More natural | 3 | 16 | 1 |
| More faithful | 12 | 5 | 3 |
| More likely machine-written | 10 | 6 | 4 |
| Six tuned cases (12): would hand to the user | 3 | 9 | 0 |
| More faithful | 11 | 1 | 0 |
| Four fresh cases (8): would hand to the user | 0 | 8 | 0 |
| More faithful | 1 | 4 | 3 |
| More likely machine-written | 1 | 3 | 4 |

Mean scores over all ten cases: naturalness 5.1 for the skill (test 2: 4.9, test 1: 3.6) and 5.8 for plain Claude; fidelity 6.0 and 5.6. The judges listed 2 invented items in the skill's rewrites and 7 in plain Claude's. On the four fresh cases alone: naturalness 5.2 and 5.8, fidelity 5.7 and 6.1.

| Case | Overall S/B/tie | Lost items S / B | Added items S / B | Words in → S / B | Sentences kept word for word S / B |
|---|---|---|---|---|---|
| 01 | 1/1/0 | 0 / 0 | 0 / 0 | 518 → 470 / 505 | 2 of 23 / 1 of 28 |
| 04 | 0/2/0 | 1 / 2 | 2 / 2 | 240 → 234 / 218 | 1 of 14 / 1 of 15 |
| 07 | 0/2/0 | 6 / 9 | 4 / 4 | 561 → 558 / 529 | 16 of 32 / 1 of 35 |
| 12 | 1/1/0 | 0 / 1 | 0 / 0 | 264 → 249 / 255 | 0 of 14 / 5 of 16 |
| 13 | 1/1/0 | 3 / 5 | 1 / 2 | 97 → 91 / 91 | 2 of 8 / 2 of 9 |
| 14 | 0/2/0 | 5 / 11 | 1 / 3 | 149 → 134 / 107 | 2 of 13 / 3 of 11 |
| 16 | 0/2/0 | 0 / 0 | 0 / 0 | 196 → 171 / 174 | 2 of 11 / 5 of 13 |
| 17 | 0/2/0 | 0 / 0 | 0 / 0 | 61 → 51 / 51 | 0 of 3 / 1 of 3 |
| 18 | 0/2/0 | 0 / 0 | 0 / 0 | 120 → 105 / 106 | 1 of 4 / 3 of 6 |
| 19 | 0/2/0 | 3 / 2 | 0 / 0 | 258 → 259 / 260 | 4 of 17 / 9 of 18 |

### What changed and what did not

- **Reports improved.** Both reports (01, 12) came out even overall, and in case 01 both judges found the skill's version the more natural: the recommendations stayed with their findings, the verdict stayed, and the committee update had no contractions.
- **The skill is less often taken for a machine.** It was named the more likely machine-written version in 10 of 20 judgments, against 15 in test 2 and 17 of 22 in test 1, and on the four fresh drafts plain Claude was named more often (3 to 1, with 4 ties).
- **The fresh drafts exposed over-editing.** These four drafts were already short and plain, and plain Claude changed little. The skill rewrote them more fully, merged short sentences that worked into long ones (an opening of over thirty words in case 16, the short "Museums are tricky buildings to find your way around." joined to the next sentence in case 18) and cut lines that carry the writer's feeling or goodwill: the pride line of the award post, «Sie hilft euch gerne weiter», the reason for moving a launch date. The judges counted those cuts as lost content, which is why fidelity went to plain Claude on these cases.
- **The writer's own text (07)** still lost. The light edit now recast the stiff sentences but deliberately left half the post as it was; the judges preferred plain Claude's free rewrite, though two of the four found it the more machine-like.

### What changed in version 1.3.0

- A draft that already reads well gets a small standard edit: what reads as template or stock is rewritten, sentences that already sound like the writer stay.
- Lines that carry the writer's pride, thanks, apology, reassurance or reasons stay, in plain words; only lines in which the text rates its own claims go.
- Sentences are merged only where the content runs on, and a merged sentence that grows past what a reader takes in at once is split again.
- Two remaining contradictions in the report rules were settled (recommendations stay with their findings in every entry; a verdict stated twice keeps the plainer statement and what only the other says).

## Test 4: version 1.3.0 (1 December 2026)

### Setup

Six fresh Claude drafts, none of them seen before: an incident summary for management (20), the website notice of a physiotherapy practice in Lucerne (21), an e-mail moving a team offsite (22), a German e-mail from a window maker to a customer (23), the abstract of a reading-fluency trial (24) and a summary of an employee survey for the executive board of a company in St. Gallen (25). Plain Claude rewrote each as the baseline; on the abstract it changed nothing and said the draft showed none of the usual signs. Judges, prompts and post-check as before.

### Result

| Judgments (12) | Skill | Plain Claude | Tie |
|---|---|---|---|
| Would hand to the user | 3 | 8 | 1 |
| More natural | 2 | 9 | 1 |
| More faithful | 4 | 2 | 6 |
| More likely machine-written | 9 | 1 | 2 |

Mean scores: naturalness 5.2 for the skill and 5.8 for plain Claude; fidelity 6.1 and 5.75. Neither version invented anything.

| Case | Overall S/B/tie | Lost items S / B | Added items S / B | Words in → S / B | Sentences kept word for word S / B |
|---|---|---|---|---|---|
| 20 | 0/2/0 | 0 / 0 | 0 / 0 | 199 → 198 / 210 | 9 of 15 / 8 of 15 |
| 21 | 2/0/0 | 2 / 7 | 2 / 1 | 92 → 88 / 68 | 2 of 7 / 1 of 5 |
| 22 | 0/2/0 | 0 / 0 | 0 / 1 | 52 → 46 / 38 | 0 of 3 / 0 of 3 |
| 23 | 0/2/0 | 6 / 4 | 0 / 1 | 136 → 113 / 112 | 2 of 9 / 2 of 10 |
| 24 | 1/0/1 | 0 / 0 | 0 / 0 | 194 → 187 / 194 | 5 of 8 / 8 of 8 |
| 25 | 0/2/0 | 2 / 4 | 0 / 0 | 76 → 69 / 75 | 3 of 8 / 3 of 8 |

### What it shows

- **Small edits of good drafts now work in part.** The skill kept the sentences that already read well and won the practice's notice (21) and the abstract (24), where plain Claude had changed nothing.
- **Where it lost, it kept a template or expanded a natural fragment.** In the incident summary (20) it kept the bold run-in labels on every next step, which plain Claude removed; in the team e-mail (22) it turned "Same time, same agenda." into a full sentence, which the judges found stiffer. Both judges of each of these cases named the skill's version the more machine-like.
- **The judgments on these six drafts were close.** Several judges wrote that neither version had strong tells and the gap was small.

### What changed in version 1.3.1 (untested)

- A fragment that is simply how people type a quick message stays; only fragments added for effect in prose go.
- Bold run-in labels on every list item count as template layout.
