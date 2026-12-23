export const meta = {
  name: 'verify-test-gaps-2',
  description: 'For each surviving change: is the rule documented, does the real code follow it, and which test would notice the change',
  phases: [{ title: 'Verify' }],
}
const SP = '$SP'
const ITEM = { type: 'object', additionalProperties: false, required: ['id', 'verdict', 'rule_quote', 'real_code_follows_the_rule', 'evidence', 'test_file', 'passes_on_plain', 'fails_on_changed', 'severity', 'same_gap_as', 'note'], properties: {
  id: { type: 'string' },
  verdict: { type: 'string', enum: ['gap', 'gap, rule only in the design documents', 'rule not documented', 'accepted limit', 'equivalent change', 'real bug in the unchanged code'] },
  rule_quote: { type: 'string', description: 'The sentence of README.md or docs/design that states the rule, quoted exactly, with file:line' },
  real_code_follows_the_rule: { type: 'boolean' },
  evidence: { type: 'string', description: 'What the runs on the unchanged and the changed copy showed, in one to three sentences' },
  test_file: { type: 'string', description: 'Path of the test file you wrote, or empty' },
  passes_on_plain: { type: 'boolean' }, fails_on_changed: { type: 'boolean' },
  severity: { type: 'string', enum: ['high', 'medium', 'low'], description: 'What a user would lose if this rule broke unnoticed: high = wrong blocking, tests run or skipped wrongly, a failure hidden or a false error; medium = wrong or missing message, plan or attribute; low = internal order or rare set-up' },
  same_gap_as: { type: 'string', description: 'ids of your list or of the others that one test would cover too, or empty' },
  note: { type: 'string' } } }
const SCHEMA = { type: 'object', additionalProperties: false, required: ['items'], properties: { items: { type: 'array', items: ITEM } } }
const GROUPS = [
  ['classify-2-5', 'readme-8', 'classify-2-9', 'classify-2-10'],
  ['classify-2-6', 'classify-2-7', 'classify-2-8', 'readme-10'],
  ['scheduler-1', 'scheduler-2', 'scheduler-3', 'scheduler-6', 'scheduler-5', 'readme-7'],
  ['scheduler-4', 'scheduler-7', 'scheduler-8', 'scheduler-9'],
]
const PROMPT = ids => `pytest-waves is a pytest plugin that runs tests in ordered "waves"; the clone at commit 322bc21 is ${SP}/review (read only). A reviewer found changes of the implementation that break a documented rule and that NONE of the 592 tests notices ("survivors"). For each survivor on your list decide, by running it, whether it is a real gap of the tests, and whether the UNCHANGED code really follows the rule: a rule that no test checks may hide a bug, and finding one is the most valuable result you can bring.

Your survivors: ${ids.join(', ')}. For each, ${SP}/chk/gaps/ID.md has the change, the rule and why the proposer thinks no test notices; ${SP}/chk/copies/ID is the package with the change, ${SP}/chk/copies/plain without it.

For each survivor:
1. Read the rule in README.md and docs/design (concept, architecture, open items) yourself and quote it. Look for an accepted limit or a rejected alternative that makes the "broken" behaviour allowed. Do not trust the proposer.
2. Try the unchanged code with small projects beyond the proposer's case (sequential and with -n 2; neighbouring inputs), to see whether it follows the rule everywhere the rule reaches. If it does not, that is a bug: reduce it and describe it exactly.
3. Write ONE focused test (parametrized where the rule has several faces) in the style of the project's tests, with its fixtures (pytester, and run from tests/conftest.py: read that file and a neighbouring test first), in ${SP}/chk/gapsuite/GROUP/test_gap_ID.py (GROUP: a directory of your own named after your first id; replace - by _ in the file name). It must pass on the unchanged copy and fail on the changed one FOR THE RULE (an assertion on the rule, not a crash). Run it with: ${SP}/chk/tools/gaptest.sh ID ${SP}/chk/gapsuite/GROUP/test_gap_ID.py (it runs the file against both copies ; TAILN=60 shows more; PY=${SP}/venvdev/bin/python uses the development version of pytest-xdist). Run each test at least three times; a test of a parallel run must not depend on timing: use barriers, files and event order as tests/test_parallel.py does, not sleeps where it can be avoided.

Rules: other timed runs are going on, so run nothing but gaptest.sh and single small pytest runs with \`nice -n 5\`, one at a time, never the whole suite, never tests/mutation_check.py or mutation_part.py. For your own projects use a directory below ${SP}/chk/gapsuite/GROUP/, set TMPDIR to a directory below it, and put configuration in a tox.ini there. Never create pytest.ini, .pytest.ini, pytest.toml, .pytest.toml, pyproject.toml, tox.ini, setup.cfg or setup.py directly in / or /tmp. Modify nothing in ${SP}/review, ${SP}/chk/copies or /root. Delete nothing.`
const results = await parallel(GROUPS.map(ids => () => agent(PROMPT(ids), { label: `verify:${ids[0]}`, phase: 'Verify', schema: SCHEMA })))
return results.filter(Boolean).flatMap(r => r.items)