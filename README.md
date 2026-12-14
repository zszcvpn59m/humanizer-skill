# Humanizer

A Claude skill that rewrites papers, reports, e-mails and web copy in English and German (including Swiss Standard German) so that they read as if a person who knows the subject wrote them, without changing what they say.

It works like a sub-editor with a fact-checker's first pass. It lists what the text asserts and locks it, checks the text against human reference texts of the same kind, and then edits according to who wrote the words: an AI draft is rewritten in the words its writer would use with that reader, while a text the writer wrote keeps their voice and gets only the fixes a reader needs. A script then checks that no figure, name, citation or hedge was lost, and the text comes back with a few questions for the writer about facts only they know. "This needs no change" is one of its possible answers.

## Install

**claude.ai and the Claude desktop app:** download [`release/humanizer.zip`](release/humanizer.zip) and upload it under Customize → Skills. Turn on code execution (Settings → Capabilities) so the skill can run its checks; without it, the skill does the same steps by reading.

**Claude Code, as a plugin:**

```bash
claude plugin marketplace add zszcvpn59m/humanizer-skill
```

```bash
claude plugin install humanizer@humanizer-skill
```

Inside a session (Claude Code 2.1.275 or later) one command does both: `/plugin install humanizer --marketplace zszcvpn59m/humanizer-skill`.

**Claude Code, as a personal skill:** copy the folder `plugin/skills/humanizer` to `~/.claude/skills/humanizer`.

## Use

Ask for it in your own words, with the text pasted or as a file:

- "Humanize this report before it goes to the board, keep every number."
- "Why does this paragraph sound like AI?"
- "Mach den Text natürlicher, er klingt nach KI. Schweizer Rechtschreibung."
- "KI-Floskeln aus dieser Mail entfernen, beim Sie bleiben."

Tell it who wrote the text (an AI draft, your own writing, or a mix) and where it will be used. Your own text gets a light edit that keeps your voice; an AI draft is rewritten, with every fact kept. If you have a sample of your own writing, add it and the skill matches your habits.

Expect questions at the end. Current models invent plausible details (a finishing time, the age of a server, a citation from memory) and present them as yours, and no edit can supply the facts only you know. Answering two or three questions does more for the text than any rewording.

**Languages.** English (British and American), German from Germany and Austria, and Swiss Standard German. The variety is taken from the text: Swiss text keeps ss, «…», its number formats (CHF 1'234.50) and its Helvetisms, and the checks flag a stray ß or „…“.

## How it was tested

Four blind tests compared it with plain Claude on 25 different texts in English, German and Swiss Standard German: AI drafts, texts people wrote, a post reworded by an AI tool, e-mails, reports, web copy and academic text. Claude Opus 5.5 rewrote each text once with the skill and once without; two Claude judges (Opus 5.5 and Sonnet 5.5) compared the versions blind, with positions swapped; a script checked every rewrite for lost or added content. After each test the skill was changed.

| Test | Version | Skill preferred | Naturalness, skill vs plain Claude (1 to 7) | Fidelity, skill vs plain Claude |
|---|---|---|---|---|
| 1 | 1.0.0 | 0 of 22 | 3.6 vs 6.0 | 5.3 vs 5.4 |
| 2 | 1.1.0 | 3 of 20 | 4.9 vs 6.0 | 6.0 vs 5.5 |
| 3 | 1.2.0 | 3 of 20 | 5.1 vs 5.8 | 6.0 vs 5.6 |
| 4 | 1.3.0 | 3 of 12 | 5.2 vs 5.8 | 6.1 vs 5.75 |

What this means in practice: the skill is the more faithful editor. It keeps figures, names, hedges and commitments, invents almost nothing (the judges listed 56 invented details in plain Claude's rewrites in the first test), finds facts a draft made up and asks you about them, and keeps Swiss spelling, tables and code intact. The judges still found plain Claude's rewrite a little more natural in most cases; the skill won where a report needs its structure and verdict kept and where a good draft needs only small changes. All judges were Claude models comparing against Claude's own rewrites, and no detector was run, so none of this is a human reader's verdict. [`evals/blind-test-results.md`](evals/blind-test-results.md) has the details.

## What it will not do

It makes no promise about AI detectors and does not try to fool them. It was not tested against any. It inserts no typos, look-alike characters or invisible characters and does not spin synonyms. Anthropic marks the text its models generate, so a rewrite by Claude should be assumed to carry that mark roughly in proportion to how much Claude wrote. The rewrite does not change what you have to disclose about AI use. [`plugin/skills/humanizer/references/detectors.md`](plugin/skills/humanizer/references/detectors.md) has the details.

## Repository

- `plugin/`: the installable plugin. `plugin/skills/humanizer/` is the skill itself: `SKILL.md`, reference files per language and genre, and the scripts (standard-library Python, no network access): `measure.py` compares a text with human reference texts, `fidelity.py` lists what a text asserts and checks a rewrite against its original.
- `.claude-plugin/marketplace.json`: the marketplace entry that makes the repository installable with `claude plugin marketplace add`.
- `release/humanizer.zip`: the same skill packed for upload to claude.ai, built by `build_zip.py`.
- `docs/design-basis.md`: what the research found and the design decisions taken from it.
- `evals/`: the trigger test, the four blind tests and the scripts that ran and checked them. Texts derived from third-party sources are not included; for those cases only the numbers are.

## Maintenance

Run the script tests with:

```bash
python3 -m unittest discover -s plugin/skills/humanizer/scripts/tests
```

After changing the skill, raise `version` in `plugin/.claude-plugin/plugin.json` (installed copies only update when it changes) and rebuild the zip:

```bash
python3 build_zip.py
```

The word lists and pattern descriptions are dated (November 2026). The patterns of machine text change with each model generation, so the catalogue needs a fresh look about twice a year. The reference bands in `scripts/bands.json` were measured on 2,372 human texts written before 2022; those texts are third-party and not part of this repository.

## License

MIT. See [LICENSE](LICENSE).
