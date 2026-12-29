# The commits a4bf01f, d5ae790 and c82f7fd: what was looked at and run

It belongs to `blocks/c82f7fd-review.txt`. Linux 6.18; Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0 where nothing else is said.

## 1. The commits

* a4bf01f was compared with the tree of `blocks/38159c5-review.txt`. `src/`, the changelog, the README, the workflow of CI, the two scripts of trials, the
  architecture document and the open items are the same byte for byte. `tests/` differs in the numbers of the example in the introduction of
  `tests/mutation_machines.py` and in one wrapped comment, the plan and `CLAUDE.md` in the figures alone. The figures were checked against the implementer's records. CI 52434950370: ten jobs passed.
* d5ae790: `src/` compiled without docstrings is that of a4bf01f. Its seven new entries ran against the tests of the commit, each noticed by exactly one of them;
  without a change all passed. The eight breaks that the implementer's script left alone were read one by one: each changes nothing, or breaks no rule that the documents
  have. CI 52444767977: ten jobs passed.
* c82f7fd changes three documents. The three document scripts and `tests/mutation_list.py` end with exit code 0, the latter also against d5ae790.
  CI 52469077773: ten jobs passed.

## 2. The facts of the record (architecture, section 7)

* The full check of 322bc21, from its 30 records (`reviews/2026-12-23-full-check/records/`): 2026-12-21T04:12:37Z to 2026-12-22T21:14:51Z, 41 hours and 2 minutes; 328
  lines "killed" and 30 controls, together 358 runs.
* The table of the commits after 322bc21: the tests and the entries of the 20 commits up to 38159c5, and those of a4bf01f and d5ae790, were counted anew from the commits, and all are right.
  The runs of CI and the two that failed, with the jobs and the tests that failed: right.
* 376 changes to the scripts, of which 145 broke a rule that no trial noticed: 86 + 199 + 91 and 25 + 96 + 24 (`blocks/24ee0a0-machines-review.txt`).
* The trials of the round of 322bc21: by sample against their logs. The trials of this round: the implementer's second reader checked 119 statements against the logs; its 13 findings were
  read, and each is taken in, but for the example numbers in the introduction of `tests/mutation_machines.py` (2.3 of the block).

## 3. The suite and the sweep on the code and the tests of c82f7fd (those of d5ae790)

All tests with `-n 6`, each run with an environment and a temporary directory of its own, without the cache of pytest and without bytecode.

| Python | pytest | pytest-xdist | |
|---|---|---|---|
| 3.11.15 | 9.0.0 | 3.8.0 | 2,450 passed |
| 3.12.16 | 9.2.0 | 3.9.0 | 2,450 passed |
| 3.13.5 | 9.2.0 | 3.9.0 | 2,450 passed |
| 3.14.11 | 9.2.0 | 3.9.0 | 2,450 passed |
| 3.15.2 | 9.2.0 | 3.9.0 | 2,450 passed |
| 3.15.3 | 9.2.0 | 3.9.0 | 2,450 passed |
| 3.15.2 | 9.2.0 | 3.8.0 | 2,450 passed |
| 3.15.2 | 9.2.0 | 3.9.1.dev10 | 2,450 passed |
| 3.15.2 | 10.0.0.dev313 | 3.9.0 | 2,443 passed, 7 failed: the cases of three tests that item 28 names for the development version of pytest |

The sweep (`tests/mutation_sweep.py`): the control passed, 2,450 tests; 1,279 of the 1,287 entries were noticed by a test that is known, and the other eight when they ran against all tests. None
survived.

## 4. `--doctest-modules` where a hook gives the modules other node ids

A file with two functions and two doctests and `pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)`. A `pytest_collection_modifyitems` gives each
module of the tests that it sees the node id of the module with "@w" at its end (`module._id = type(module._id).parse(...)`; pytest 9.2.0 has no `_nodeid` any more).

| Selected | without the hook, both | with it, 322bc21 | with it, d5ae790 |
|---|---|---|---|
| all four | pass | pass | pass |
| the two functions, by node ids or with `--deselect` for the doctests | error, names the doctests | the same | pass |
| the two doctests, in the same two ways | error, names the functions | the same | pass |
| one function, by `-k` or its node id | error, names the other three | the same | error, names the other function alone |
| one doctest, in the same two ways | error, names the other three | the same | error, names the other doctest alone |
