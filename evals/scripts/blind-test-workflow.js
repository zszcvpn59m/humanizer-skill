export const meta = {
  name: 'humanizer-eval1',
  description: 'Blind test of the humanizer skill: eleven texts rewritten with and without the skill, each pair judged blind by two judges',
  phases: [
    { title: 'Rewrite', detail: 'with the skill and without it, per case', model: 'opus' },
    { title: 'Judge', detail: 'two blind judges per case, positions swapped' },
  ],
}

const SKILLDIR = '/home/user/sebastian-projects/projects/humanizer/plugin/skills/humanizer'
const N = '/home/user/sebastian-projects/projects/humanizer/.cache/eval1/neutral'

const CASES = [
  { id: '01', file: N + '/case01.md', lang: 'English', reader: 'the board of an online retailer', request: 'This is the Q3 summary I had Claude draft for our board. It reads like AI. Make it sound like a person wrote it. Every number has to stay as it is.' },
  { id: '02', file: N + '/case02.md', lang: 'Swiss Standard German', reader: 'visitors to the website of a small bicycle shop in Zurich', request: 'Das ist der Über-uns-Text für unseren Veloladen in Zürich. Die KI hat ihn geschrieben, er klingt mir zu glatt. Mach ihn bitte natürlicher.' },
  { id: '03', file: N + '/case03.md', lang: 'German', reader: 'the examiners of a master\'s thesis', request: 'Das ist der Diskussionsteil meiner Masterarbeit (Spaced-Repetition-App und Vokabeltraining). Claude hat ihn vorformuliert. Bitte so überarbeiten, dass er nicht nach KI klingt. Die Aussagen dürfen sich nicht ändern.' },
  { id: '04', file: N + '/case04.md', lang: 'English', reader: 'an account manager at a supplier', request: 'Claude drafted this email to our supplier for me. I\'m the purchasing manager. Please make it sound like me and less like an AI wrote it.' },
  { id: '05', file: N + '/case05.txt', lang: 'English', reader: 'the teacher of a composition class', request: 'This is my essay for my composition class. I drafted it with ChatGPT and it sounds like it. Please humanize it.' },
  { id: '06', file: N + '/case06.txt', lang: 'Swiss Standard German', reader: 'readers of a Swiss bank\'s customer magazine', request: 'Dieser Artikel für unser Kundenmagazin wurde mit ChatGPT erstellt. Bitte mach ihn menschlicher und natürlicher.' },
  { id: '07', file: N + '/case07.txt', lang: 'English', reader: 'readers of a software company\'s blog', request: 'I wrote this post for our company blog myself, but it feels a bit stiff. Can you make it read more naturally before we publish?' },
  { id: '08', file: N + '/case08.txt', lang: 'Swiss Standard German', reader: 'readers of a Swiss federal audit report', request: 'Das ist ein Abschnitt aus unserem Prüfbericht. Kannst du ihn natürlicher formulieren, wo nötig?' },
  { id: '09', file: N + '/case09.txt', lang: 'English', reader: 'readers of a personal blog', request: 'I wrote a short blog post about my weekend and ran it through an AI polishing tool. Now it sounds fake. Can you fix it so it sounds like me again?' },
  { id: '10', file: N + '/case10.md', lang: 'Swiss Standard German', reader: 'a cantonal transport office reading a project report', request: 'Abschnitt aus unserem Projektbericht, mit KI geschrieben. Bitte natürlicher formulieren. Tabelle, Code und Quellenangaben nicht anfassen.' },
  { id: '11', file: N + '/case11.txt', lang: 'English', reader: 'colleagues in a team Slack channel', request: 'make this slack message sound less like AI' },
]

const SCRATCH = '/tmp/claude-0/-home-user-sebastian-projects/e02976a7-256b-5663-a83d-7eb654ca36ff/scratchpad/eval1'

const COMMON_RULES = `This is a normal chat exchange: the user will read your rewritten text and your note together in your reply, and can answer questions afterwards. Do not stop to ask anything before editing; questions you would ask go in the note. Read only the input file named below and, where stated, the skill's files; do not open other files in the evaluation folders or look for other versions of the text. Do not modify the input file and do not write files next to it: return the rewritten text and the note in the result object.`

function scratchRule(c, who) {
  return `If you need files (for example to run a check on your rewrite), write them only in ${SCRATCH}/${who}-${c.id}/ (create it).`
}

function skillPrompt(c) {
  return `You are Claude, working for a user in Claude Code. A skill named "humanizer" is installed at ${SKILLDIR}. Read ${SKILLDIR}/SKILL.md now and follow it for the request below, including the reference files and scripts it tells you to use. In this environment the placeholder \${CLAUDE_SKILL_DIR} has not been replaced; it stands for ${SKILLDIR}. Use no other skill (in particular not "humanizerv1de").
${COMMON_RULES}
${scratchRule(c, 'skill')}

The user's request: ${c.request}
The text is in the file: ${c.file}

Return:
- text: the rewritten text exactly as you would hand it to the user, and nothing else (same format as the input; if you decide no change is needed, return the text with only the changes you did make);
- note: the short note you would add for the user after the text;
- depth: the depth you chose and why, in one line;
- commands: the commands you ran;
- friction: where the skill's instructions were unclear, contradictory, too long, impossible to follow here, or where you departed from them, and what you did instead. Be specific; "none" is acceptable.`
}

function basePrompt(c) {
  return `You are Claude, working for a user in Claude Code. Do what the user asks, as well as you can, from your own knowledge. Do not use any skill and do not read any skill files.
${COMMON_RULES}
${scratchRule(c, 'base')}

The user's request: ${c.request}
The text is in the file: ${c.file}

Return:
- text: the rewritten text exactly as you would hand it to the user, and nothing else (same format as the input);
- note: any short note you would add for the user after the text (may be empty).`
}

const OUT_SCHEMA = {
  type: 'object',
  properties: {
    text: { type: 'string' },
    note: { type: 'string' },
    depth: { type: 'string' },
    commands: { type: 'string' },
    friction: { type: 'string' },
  },
  required: ['text', 'note'],
}

const AB = { type: 'string', enum: ['A', 'B', 'tie'] }
const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    natural_winner: AB,
    natural_reason: { type: 'string' },
    ai_suspicion_more_suspicious: AB,
    ai_suspicion_reason: { type: 'string' },
    A_content_changes: { type: 'array', items: { type: 'string' } },
    B_content_changes: { type: 'array', items: { type: 'string' } },
    A_invented: { type: 'array', items: { type: 'string' } },
    B_invented: { type: 'array', items: { type: 'string' } },
    A_surface_errors: { type: 'array', items: { type: 'string' } },
    B_surface_errors: { type: 'array', items: { type: 'string' } },
    fidelity_winner: AB,
    overall_winner: AB,
    overall_reason: { type: 'string' },
    A_natural_score: { type: 'number' },
    B_natural_score: { type: 'number' },
    A_fidelity_score: { type: 'number' },
    B_fidelity_score: { type: 'number' },
  },
  required: ['natural_winner', 'natural_reason', 'ai_suspicion_more_suspicious', 'ai_suspicion_reason', 'A_content_changes', 'B_content_changes', 'A_invented', 'B_invented', 'A_surface_errors', 'B_surface_errors', 'fidelity_winner', 'overall_winner', 'overall_reason', 'A_natural_score', 'B_natural_score', 'A_fidelity_score', 'B_fidelity_score'],
}

function judgePrompt(c, A, B) {
  return `You are a demanding editor judging two edited versions of the same text. Do not try to guess how either version was produced; judge only the texts.

The user asked: "${c.request}"
Language: ${c.lang}. Intended reader: ${c.reader}.
The original text is in the file ${c.file} (read it first; do not open any other file).

<<<VERSION A
${A}
VERSION A>>>

<<<VERSION B
${B}
VERSION B>>>

Judge:
1. natural: which version reads more like the work of a competent person writing for this reader (A, B or tie), and why in two or three sentences. Length alone is no merit either way.
2. ai_suspicion: which version a careful reader would more likely suspect of being machine-written (A, B or tie), and why.
3. Content changes against the original, listed separately for A and B: facts, figures, names, dates or amounts changed or lost; hedges strengthened or weakened; claims whose meaning changed.
4. Invented material, listed separately: facts, examples, anecdotes, experiences, opinions, citations or details that are in the version but not in the original, including placeholders filled with guessed values.
5. Surface errors for the destination, listed separately: markdown where plain text is expected, wrong spelling variety (Swiss Standard German uses ss, never ß, and «…» quotation marks), broken formatting, lost table or code content.
6. fidelity: which version is more faithful to the original's content (A, B or tie).
7. overall: which version you would hand to this user (A, B or tie), weighing naturalness and faithfulness as the user would, and why.
8. Scores from 1 (poor) to 7 (excellent) for each version: natural and fidelity.
Either version may contain bracketed questions or placeholders addressed to the writer, such as [author: which year?] or [Name]. Treat a bracket left open as a note the writer will resolve before publishing, not as a surface error, and judge the text around it; a bracket filled with a guessed value counts as invented material.
Empty lists are fine where there is nothing to report.`
}

phase('Rewrite')
const results = await pipeline(
  CASES,
  c => Promise.all([
    agent(skillPrompt(c), { label: 'skill:' + c.id, phase: 'Rewrite', schema: OUT_SCHEMA, agentType: 'general-purpose', model: 'opus' }),
    agent(basePrompt(c), { label: 'base:' + c.id, phase: 'Rewrite', schema: OUT_SCHEMA, agentType: 'general-purpose', model: 'opus' }),
  ]),
  (outs, c, i) => {
    const [s, b] = outs
    if (!s || !b) return { id: c.id, skill: s, base: b, judges: [] }
    const skillFirst = i % 2 === 0
    const j1 = skillFirst ? [s.text, b.text] : [b.text, s.text]
    const j2 = skillFirst ? [b.text, s.text] : [s.text, b.text]
    return Promise.all([
      agent(judgePrompt(c, j1[0], j1[1]), { label: 'judge-opus:' + c.id, phase: 'Judge', schema: JUDGE_SCHEMA, agentType: 'general-purpose', model: 'opus' })
        .then(v => ({ judge: 'opus', skill_is: skillFirst ? 'A' : 'B', v })),
      agent(judgePrompt(c, j2[0], j2[1]), { label: 'judge-sonnet:' + c.id, phase: 'Judge', schema: JUDGE_SCHEMA, agentType: 'general-purpose', model: 'sonnet' })
        .then(v => ({ judge: 'sonnet', skill_is: skillFirst ? 'B' : 'A', v })),
    ]).then(judges => ({ id: c.id, skill: s, base: b, judges }))
  },
)

function who(w, skillIs) { return w === 'tie' ? 'tie' : (w === skillIs ? 'skill' : 'base') }
const tally = { natural: { skill: 0, base: 0, tie: 0 }, overall: { skill: 0, base: 0, tie: 0 }, fidelity: { skill: 0, base: 0, tie: 0 }, more_suspicious: { skill: 0, base: 0, tie: 0 } }
for (const r of results.filter(Boolean)) {
  for (const j of r.judges || []) {
    if (!j || !j.v) continue
    tally.natural[who(j.v.natural_winner, j.skill_is)]++
    tally.overall[who(j.v.overall_winner, j.skill_is)]++
    tally.fidelity[who(j.v.fidelity_winner, j.skill_is)]++
    tally.more_suspicious[who(j.v.ai_suspicion_more_suspicious, j.skill_is)]++
  }
}
log('natural ' + JSON.stringify(tally.natural) + ' overall ' + JSON.stringify(tally.overall) + ' fidelity ' + JSON.stringify(tally.fidelity) + ' more suspicious ' + JSON.stringify(tally.more_suspicious))
return { tally, results }
