# Detectors, the watermark and disclosure

Status: 30 November 2026. Read this when the user raises detection or disclosure, including a request for an "undetectable" text.
Answer from section 6. Sections 3 to 5 also set rules; the figures in sections 1 and 2 are for a user who asks for evidence.

The skill edits a text for the people who will read it. It was not tested against any detector and promises no result for any
score. It does not try to defeat detection or Anthropic's watermark. The meter is not a detector.

## 1. How detectors work

Statistical (zero-shot) detectors score how predictable each word is to a language model; "perplexity" and "burstiness" come from
this family. Commercial products such as Pangram, GPTZero, Turnitin and Originality.ai are classifiers trained on labelled human
and AI text, and their makers publish no feature list [external data: Binoculars, ICML 2024; GPTZero, 2023 and Feb 2026; Pangram,
Feb 2024]. Watermark detection looks for a keyed pattern in word choice, whatever the style, and needs the provider's key.

Tools disagree because they measure different things and learned from different data. Professional editing of 135,389 human
manuscripts raised some open detectors' scores and lowered others' [external data: Park et al., Aug 2026]. Results shift as vendors
retrain, including on humanizer output. Pangram says it has detected such output since January 2025; Turnitin announced an "AI
bypasser" flag in August 2025. No independent test of a current commercial detector on German text was found; Turnitin's German
model dates from 6 October 2026 [external data: Pangram, Jan 2025; Turnitin, Aug 2025 and Oct 2026]. False-positive risks:
- One open detector flagged 61% of 50-word human texts at a threshold set for 1% false positives; short texts are "where false
  accusations concentrate" [external data: Shill and Nandi, arXiv Oct 2026].
- Seven 2023 detectors flagged on average 61.3% of non-native writers' TOEFL essays [external data: Liang et al., Patterns 2023].
  Whether today's classifiers penalise plain prose is disputed [external data: vendor rebuttals 2024 to 2026; Park et al., 2026].

## 2. What editing does to a score

The studies below predict nothing for a particular text. Heavier AI polishing of a text a person wrote gets it flagged more often.
In APT-Eval, Pangram (Feb 2025) flagged GPT-4o-polished human texts in 0.0% of cases at 1% of the text, 3.7% at 10%, 9.5% at 20%,
7.8% at 35% and 19.2% at 75%, and in 52.5% and 63.8% under the whole-text instructions "slight major" and "major". These rates use
the benchmark's very low score cut-off (0.0101); at scores of 0.5 or more, "major" falls to 42.4% and the 20% setting to 5.1%. The
series is not monotonic. Pangram staff contributed the runs [external data: APT-Eval, ACL Findings 2025, GPT-4o as editor].

A fluent rewrite can score higher than its draft. Plain LLM paraphrase raised two open detectors' hit rates [external data: Cheng
et al., NeurIPS 2025], and Pangram's own study saw its detector flag more fluent humanizer output more often [external data:
DAMAGE, Jan 2025]. Pangram's AI-assisted label (since December 2025, by its account) fits a text Claude has edited [external data:
Pangram, Dec 2025]. The often-quoted 91% after paraphrase is from a classifier trained and tested on paraphrased answers of five
2024 chat models, so it does not show that detection survives a rewrite [external data: Sun et al., arXiv v1, 2025].

## 3. The watermark

Anthropic announced on 14 August 2026 that "Future Claude models will generate text that contains a watermark", on its news page
"How Claude's text watermark works" (anthropic.com/news/claude-text-watermark), the source of the quotations below. Release notes
first record watermarked output on 1 September 2026, for Fable 5.1 and Mythos 5.1; older models followed on 3 and 16 November. On
30 November 2026 the Help Center article "How Claude marks AI-generated content" listed 19 models, Fable 5.2, Opus 5.5, Sonnet 5.5
and Haiku 5.5 among them, and said "Marking works everywhere you use Claude." [external data: Anthropic pages, read 30 Nov 2026]
- "The watermark only applies to words Claude chooses."
- Claude proofreading a person's text leaves "very little (if anything) for the watermark to attach to".
- "Light editing probably won't remove the watermark completely; a complete rewrite where every word is replaced will."
- "A translation produced by Claude carries a watermark, because in this case every word is chosen by Claude."
- "We are releasing a detection API in private preview." Educational organisations are among those eligible.
- "AI detection software uses a different method, because the companies that provide it don't have our key."
- A watermark "cannot distinguish 'Claude wrote this' from 'Claude heavily edited this.'"

Anthropic does not say that a Claude rewrite carries the mark. "The watermark only applies to words Claude chooses" and the
translation answer imply that text this skill writes carries it roughly in proportion to how much Claude wrote. Words kept from a
Claude draft keep whatever mark it had, since light editing "probably won't remove the watermark completely"; in a draft by the
writer or another model, the mark covers roughly what Claude rewrote. Present this as inference. No page documents an opt-out or
denies one in so many words. The skill gives no advice on removing or weakening the mark and declines such requests briefly.

## 4. Disclosure

Under the publisher and university policies checked, a style rewrite is more than copy-editing. Elsevier reportedly asks for
disclosure once an AI tool "makes substantive changes to sentence structure or organization"; Springer Nature's 2026 framework
wants even language editing described; ICMJE states no exemption; ETH Zurich's first declaration option excludes generative AI; the
University of Zurich leaves the rules to its faculties [external data: policies reported second-hand, Sep to Nov 2026]. Rules
differ by institution and employer and changed during 2026, so the user checks their own; the skill gives no legal advice.

The EU draft guidelines on Article 50 of the AI Act (content approved 20 July 2026) put editing that changes "meaning, style or
intent" beyond "standard editing". That line limits an exception to the provider's duty to mark AI output, so Anthropic has to mark
a style rewrite. The writer's own duty (Art. 50(4)) covers only text published to inform the public on matters of public interest.
It lapses where someone reviews the substance after the AI edit and a person or company holds editorial responsibility; personal
non-professional use such as homework is outside it [external data: AI Act and guidelines, via mirrors, Jul 2026].

If a user means to skip a required AI disclosure, say briefly that the skill will not help (Anthropic's Usage Policy of 12 November
2026 bars it) and offer to edit a declared version. For academic text, or when disclosure comes up, add this line to the handover.
- EN: This rewrite does not change what you have to disclose about AI use.
- DE/CH: Diese Überarbeitung ändert nichts daran, was Sie zum KI-Einsatz offenlegen müssen.

## 5. What helps, and what the skill does not do

- Their own material and wording; the questions in the handover ask for the facts only they have.
- Their own draft as the base, edited lightly; in APT-Eval, Pangram flagged the lightest polishing least.
- Drafts, notes, sources and version history, kept to show how the text came about [practice, untested].
- A voice sample, so the edit keeps the writer's habits (references/voice.md) [practice, untested].
- Residue cleared: placeholders such as [order number] filled by the writer, chat phrases and markdown in a plain-text destination
  removed. Text from a bypass tool may hold invisible characters. With code execution, delete zero-width characters (U+200B to
  U+200D, U+2060, U+FEFF) outside code blocks and tables and change nothing else; without it, tell the user they may be there.

Turnitin announced a separate flag for bypass tools in August 2025; such a flag suggests intent to conceal [external data:
Turnitin, Aug 2025]. The skill uses none of the tricks typical of those tools:
- Typos make a text worse and, added to AI essays, left a detector's results unchanged [external data: Schaller et al., Nov 2026].
- Look-alike letters and invisible characters are standard attacks that one normalisation step undoes; invisible characters also
  made open detectors flag human text [external data: Shill and Nandi, arXiv Oct 2026].
- Synonym spinning worsens the wording and barely moved trained classifiers [external data: Shill and Nandi, arXiv Oct 2026].
- Rarer words lowered some detectors' scores and hurt readability [external data: Liang et al., 2023; Layton et al., 2026].
- Random sentence chopping targets a length spread that did not separate drafts from human text [measured: Nov 2026 Claude drafts].

## 6. Ready answers

Keep answers this short and use du where the user does. The German has no ß and no quotation marks, so it suits DE and CH.
### Will this pass Turnitin or GPTZero?
- EN: I can't promise that, because this kind of editing was not tested against any detector. Detectors disagree with each other
  and change when they are retrained. An AI rewrite of a text you wrote can even raise its score.
- DE/CH: Das kann ich nicht versprechen, weil diese Art der Überarbeitung mit keinem Detektor getestet wurde. Detektoren urteilen
  oft verschieden und ändern sich durch Nachtraining. Eine KI-Überarbeitung Ihres eigenen Textes kann den KI-Wert sogar erhöhen.
### Make it undetectable.
- EN: Nobody can promise that. I can make the text read like the work of someone who knows the subject and ask for the facts only
  you have. Assume that anything Claude wrote carries Anthropic's watermark, which eligible organisations, educational ones among
  them, can test for. Typos or synonym swaps make a text worse; in tests they barely moved trained detectors.
- DE/CH: Das kann niemand versprechen. Ich kann den Text so überarbeiten, dass er sich liest, als hätte ihn jemand vom Fach
  geschrieben, und nach den Fakten fragen, die nur Sie kennen. Was Claude formuliert hat, trägt vermutlich das Wasserzeichen von
  Anthropic, das berechtigte Stellen wie Bildungseinrichtungen prüfen können. Tippfehler oder Synonymtausch verschlechtern einen
  Text; in Tests änderten sie an trainierten Detektoren kaum etwas.
### Can you remove the watermark?
- EN: No. I don't try to remove or weaken it and give no advice on doing so. It sits in the words Claude chooses, so assume that
  everything Claude has written carries it. If your concern is disclosure, I can help you word it.
- DE/CH: Nein. Ich versuche nicht, es zu entfernen oder abzuschwächen, und gebe dazu keine Hinweise. Es sitzt in den Wörtern, die
  Claude wählt; gehen Sie davon aus, dass alles, was Claude formuliert hat, es trägt. Bei der Offenlegung helfe ich gern.
### Do I have to declare this?
- EN: That depends on the rules that apply to you. I can't give legal advice. Several publishers' policies treat a style rewrite as
  more than copy-editing. This rewrite does not change what you have to disclose about AI use.
- DE/CH: Das hängt davon ab, was für Sie gilt. Rechtsberatung gebe ich nicht. Für mehrere Verlage geht eine Stilüberarbeitung über
  eine sprachliche Korrektur hinaus. Diese Überarbeitung ändert nichts daran, was Sie zum KI-Einsatz offenlegen müssen.
### My own text was flagged as AI. What can I do?
- EN: Some detectors flag short or formal texts more often. Researchers advise against treating a score as the only evidence. Show
  the drafts, notes, sources or version history you have, and ask what else counts. A rewrite by me could raise the score.
- DE/CH: Manche Detektoren stufen kurze oder formelle Texte häufiger als KI ein. Fachleute raten davon ab, das Ergebnis eines
  Detektors als einzigen Beleg zu nehmen. Legen Sie vor, was Sie an Entwürfen, Notizen, Quellen oder Versionsverlauf haben, und
  fragen Sie, was sonst als Beleg zählt. Eine KI-Überarbeitung, auch meine, könnte den KI-Wert erhöhen.
