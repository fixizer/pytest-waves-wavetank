# The early review of the commit for points 7 to 9 (2645f3e, now 3c9e676): the first findings

This file is not complete: the review goes on, and the rest is added here with `blocks/2645f3e-early-review.txt`. What stands here is what
section 7 of `blocks/34b8bf6-early-review.txt` asks for. A reader of the source found it, and the reviewer brought it about once more with
tests of its own, those of the patch.

States: 2645f3e, whose `src/` is that of f983d62; 3c9e676, which replaced it on 2026-12-27 with what the implementer's own reader had
found; "before" is a50797e, a state without the code of points 7 to 9 (88418b5, the parent, has the same `src/`); 0.2.1; "alone" is
`--no-waves`. Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0, if nothing else is said.

## 7.1: the comparison

| run | before | 2645f3e | 3c9e676 | with the patch |
|---|---|---|---|---|
| two batches of two modules, a hook reverses the first in `pytest_collection_finish` | runs in the wrong order | exit 4, "this test is not in a place of its group" | the same | the same |
| the same for the second batch | runs in the wrong order | **exit 0, `test_d2` (wave late) before `test_c2` (main)** | **the same** | exit 4, the same error, after the tests of the first batch |
| the hook of the run loop called twice, a node id changed for good in between | exit 0, as on 0.2.1 and alone | **exit 4, "a hook put this test into the run, or gave it this node id"** | **the same** | exit 0 |

`projects/batches` (with `BATCH=1` or `BATCH=2`) and `projects/loop-twice` show them. `points-7-9.patch` is against 2645f3e and applies
to 3c9e676 as well. With it tests/test_changes.py and tests/test_reports.py pass on 2645f3e with the latest versions, the lowest (Python
3.11, pytest 9.0.0, pytest-xdist 3.8.0), pytest-xdist 3.8.0 with the latest pytest, and pytest-xdist's development version (226 tests).
Without one of the two lines its own test fails, on both. On 3c9e676 the two files pass with this patch and
`reviews/2026-12-27-34b8bf6/tests-and-entries.patch` together (254 tests).

With the second batch reversed and the patch, the runner of buildkite-test-collector 1.11.0 catches the error, gives the batch as errored
and ends with exit code 1, not 4 (on 2645f3e, with an earlier form of the patch).

One shape stays an error with the patch (exit code 4, where "before", 0.2.1 and alone pass; also on 3c9e676): a node id changed for good
while the tests ran, then one more collection, then a second run loop over the tests of both. No plugin is known that does this.

An earlier form of the patch had the repair of the first point below in it as well. With that one, 240 runs of
`reviews/2026-12-26-handover/point-7/random/hooks.py` with new seeds and 150 random projects against a second model, which compares every
report with its attribute too, went as the model says; without it five of the 150 showed that point.

## What both reviews found, and 3c9e676 has repaired

| run | 2645f3e | 3c9e676 |
|---|---|---|
| the note of a skip: `--keep-duplicates test_a.py test_a.py`, the second test of the file fails, all tests run twice: the setup reports of this node id | passed; skipped with `skip`; **passed with `skip`**; skipped with `skip` | passed; skipped with `skip`; passed; skipped with `skip` |
| the teardown of a skipped test: the runner of buildkite-test-collector 1.11.0, a module that stops at its first failure and whose fixture fails in its teardown; the failed test and the skipped last one are handed out once more | **the skipped test runs and passes** | skipped again, as on 0.2.1 |
| a failure that a rerun takes back: the first test fails in a subtest, is run again and passes, the second fails for good, and then all run once more | **the first test runs** | it is skipped, as before |

Before, only a skipped setup report had a `skip`: the stop skipped the failed test as well.
