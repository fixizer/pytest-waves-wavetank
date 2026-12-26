# Common brief for the readers of the review of 504b70f..bb9cd80 (pytest-waves)

You help the reviewer of pytest-waves, a pytest plugin: tests are put in waves and groups; a failed wave blocks the next one; a
group with `stop_on_failure=True` skips its rest after its first failure; a group with `no_partial_selection=True` ("the keyword")
may be selected only whole, else the run ends with a configuration error (exit code 4).

**The tree to read:** `SPD/review` (a clone at commit bb9cd80; SPD =
$SP). The five commits under review are
322bc21..bb9cd80 (`git -C SPD/review log --stat 322bc21..bb9cd80`). The rules are in `README.md`, `docs/design/pytest-waves-concept.md`
(concept), `docs/design/pytest-waves-architecture.md` (sections 4 and 5: components and hooks; section 6: list of functional tests)
and `docs/design/pytest-waves-architecture-open-items.md` (items 18, 19, 21, 25, 26, 28; the long notes in item 28 are those of this
round). `CLAUDE.md` holds the procedures.

**Hard limits**
* `/root/workspace/pytest-waves` and `/root/pytest-waves-check` belong to another agent: read only, never write, never run anything in
  them that writes (also no `__pycache__`: use `python -B`).
* Do not change anything in `SPD/review` either. Your own files go into `SPD/agents/YOUR-NAME/` only. Do not create pytest.ini,
  .pytest.ini, pytest.toml, .pytest.toml, pyproject.toml, tox.ini, setup.cfg or setup.py directly in `/tmp` or `/`.
* No commits, no pushes, no network, no messages to anyone, nothing sent anywhere.
* The machine is shared. You may run single small pytest projects and single tests (one process, or `-n 2`), one at a time. Never the
  whole test suite, never the mutation check, never loops of more than about 30 small runs.
* To run: `env -u PYTEST_ADDOPTS PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=SPD/review/src TMPDIR=SPD/agents/YOUR-NAME/tmp
  /root/pytest-waves-review-records/points/env/bin/python -m pytest -p pytest_waves.plugin -p no:cacheprovider ...` in a project of
  your own (pytest 9.2.0, pytest-xdist 3.9.0, pytest-rerunfailures, pytest-describe, anyio installed; `-p pytest_waves.plugin` loads
  the plugin). A test of the suite: the same with `cd SPD/review` and `--no-waves tests/test_x.py::name` and WITHOUT `-p
  pytest_waves.plugin`, with the Python `/root/pytest-waves-review-records/side/env/bin/python` (there the plugin is installed by its
  entry point, and PYTHONPATH decides which source it takes).
* The commits' own claims ("tried", "verified", numbers) are what is being reviewed: do not take them as evidence.

**What to report** (your final message; you cannot write a report file for the reviewer, so put everything into the message):
1. Findings, most serious first. For each: file and line; what is wrong; the rule or sentence it breaks (quote it); a concrete
   scenario with inputs and result; how you confirmed it (command and output, or the exact lines you compared). Say plainly when
   something is only suspected.
2. What you read completely and found right, in a few lines, so that the reviewer knows what is covered, and what you did not get to.
Do not pad: no style remarks, no praise, no suggestions for more features, no finding that only restates a limit which the documents
already record (look into items 21, 25, 26 and 28 and the README before you report one).
