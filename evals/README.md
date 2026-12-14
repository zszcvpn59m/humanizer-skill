# Evaluations

- `blind-test-results.md`: the four blind tests of versions 1.0 to 1.3 against plain Claude, with setup, results per case and what changed after each.
- `blind-test-1/` to `blind-test-4/`: per case, the input, the skill's rewrite, plain Claude's rewrite, the skill's note to the user and the judges' verdicts, for every case whose text may be published (the project's own Claude drafts and constructed texts). `summary.json` holds only numbers for all cases, including those built from third-party texts, whose texts are not included.
- `trigger-eval.json`, `trigger-results.json`: requests that should and should not start the skill, and how the skill's description performed on them.
- `inputs/`: two constructed test inputs (a Swiss report section with a table, code and sources, and a short Slack message).
- `scripts/`: the workflow templates that ran the tests and the scripts that checked them (`postcheck.py` runs the skill's own fidelity check and meter on every rewrite, `export_results.py` writes the folders above). They were written for the environment the tests ran in, so file paths in them point there.

All judges were Claude models, and the baselines were plain Claude's own rewrites; see the limits stated in `blind-test-results.md`.
