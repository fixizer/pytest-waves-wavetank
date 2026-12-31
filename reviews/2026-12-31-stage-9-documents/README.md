# Review of the documents of 0.4.0 (2026-12-31)

`blocks/stage-9-documents.txt` asked the implementer for three commits of documents on the branch `stage-9-subwaves`: bba569b (the release procedure in CLAUDE.md
and the script that compares the built files), a8e6aee (open item 29, the configuration error for another plugin's scheduler) and 5825c89 (open item 30, subwaves).
`worker-reports/worker-report-5825c89.md` is the report on them. This folder has their review.

**Result.** No rule is wrong. The first commit left some situations of a release without an answer, and the script passed over three kinds of files that differ. The second
had sentences that hold only for some plugins, and its list of tests lacked the core of the rule. The third had two wrong sentences on the cause of a block, and its list
of tests had gaps. All this is in two patches, which `blocks/stage-9-followup.txt` hands to the implementer.

**The user's answers of the same day**, each as the reviewer recommended:

1. `web/extra` beside `web/{login, pages}` is a configuration error (point 20 of open item 30). This narrows point 5 of the decisions of 2026-12-22.
2. Open item 29 gets both additions of the review: the same error where a test of the run fails, or a worker has left one out, while pytest-waves has not assigned the tests
   yet; and the names of the plugins and conftest files that can have given the scheduler.
3. The rest as recommended: points 6 to 17 of open item 30 and its questions 18, 19 and 21 to 25; the rules of open item 29; the release procedure of open item 15; the
   check of the line of `WHEEL` in `RECORD`.
4. Where the review of the follow-up finds nothing wrong, the reviewer hands on the code of 0.4.0 without asking again, for the branch `stage-9-subwaves` alone. The full
   mutation check, `main` and the release each wait for a word of their own.

## What is here

| Path | What it is |
| --- | --- |
| `stage-9-followup-1.patch`, `stage-9-followup-2.patch` | The two commits of the follow-up, for 5825c89, in this order |
| `readers/` | The reports of the readers: `reader.md` (a user of the README alone), `release.md` and `release2.md` (the release procedure, with the 25 and 34 situations of `situations.md`), `sched.md` (open item 29), `subs.md` (open item 30). They hold what the readers found, not what was taken in |
| `cmp-trials/` | 157 trials of `docs/design/compare_builds.py`, 98 of them the implementer's, and 89 changes that break one rule of it each |
| `scheduler/` | The trials of open item 29 with stand-ins written anew, and the prototype with both additions |
| `subwaves/` | The trials of what `subs.md` reported |
| `tools/`, `refused-push.txt`, `separate-waves.txt` | Smaller trials, below |

The versions: `latest` is Python 3.15.2 with pytest 9.2.0 and pytest-xdist 3.9.0, `lowest` 3.11.15, 9.0.0 and 3.8.0, `dev` or `development` 3.15.2, 9.2.0 and pytest-xdist
3.9.1.dev21 (commit e9e1e42), `x380` 3.15.2, 9.2.0 and 3.8.0.

## The comparison of the built files

`COMPARE=<the script> python trials.py` in a copy of `cmp-trials/` with an empty directory `tmp` beside it; `--mutate` breaks the script in one place after the other. `trials.py`
names at its top the directories with the two files of 0.3.0, as they were built before the release and by the release workflow (those on PyPI are the latter). Its two cases with builds
under another umask run only where such builds lie beside it, as `umask-002/tree/dist` and `umask-077/tree/dist`.

With the script of the first patch, no trial fails on Python 3.11 to 3.15, and each of the 89 changes is noticed (`trials.out`). The script of bba569b fails 51 of the 157: a line of
`WHEEL` in `RECORD` that is wrong, what stands behind the end of the sdist, a member of the wheel without a type, and the new texts. The review's own first form of the script
fails 11: nine for that line, where it passed over a field more before the hash and over zeros before the size and ended with a traceback for a size of 5000 digits, and two for a member
without a type. An audit of the patch found both before it was handed on. `tools/seeds.py`, written before the script was seen, makes 36 copies with a fault; both scripts give the wanted exit code for each. `tools/wrong_hash.py` shows the wrong hash
that the script of bba569b passes.

`tools/refused_push.sh` (`refused-push.txt`): after a push of `main` that was refused, the tag of the next command went out alone; joined with `&&`, nothing went out.

## Another plugin's scheduler

`scheduler/prototype.patch` is for the code of 0.3.0. It was written to try the rule; it has had no review and no mutation check.

* `check.py` (`check.txt`): 27 cases with 0.3.0, with the rule alone (`scheduler/prototype.patch` of `reviews/2026-12-31-0.4.0-trials/`), and with both additions. The outcome is the
  same with the three sets of versions, but for which test pytest names first, and for a usage error in the workers (a node id that does not exist, an error of a hook), where
  pytest-xdist 3.8.0 gives another exit code. With both additions, each scheduler that hands the workers on and gives out the tests itself gets the error; one that has pytest-waves
  assign the tests and gives out tests besides stays unnoticed; and one that hands a worker on late, or in an object of its own, gets the error although 0.3.0 runs such tests in order.
* `more.py` (`more.txt`): what the error names, in fourteen cases; what a plugin may log before the tests are assigned, in five; and pytest-threadlanes with the attribute
  that it misses.
* `lines.py` (`lines.txt`): the lines of the list of tests in architecture section 6, written by an auditor of the second patch without `check.py`; also with pluggy 1.5.0 and 1.6.0.
* `interrupts.py` (`interrupts.txt`): after an interrupt of the controller nothing is said of the scheduler; where the workers alone are interrupted and still send their lists, the
  error comes.
* `tx.sh` (`tx.txt`): `--tx` starts workers without `-n` only beside `-d` or `--dist`.
* Of the 2,450 tests of 0.3.0, 2,446 pass with both additions. The other four give a run with waves another scheduler on purpose.

## Subwaves

`subwaves/check.py` (`check.txt`) runs with the prototype of `reviews/2026-12-31-0.4.0-trials/`, which is wrong in two of these cases: a failure that is taken back after
the end of its subwave, in one process (point 25), and a number between the pieces of an entry.

`subwaves/late.py` (`late.txt`) tries point 25 in one process, with `-n2` and with `-n4`, each with the latest and the lowest versions, with that prototype and `point25.patch` on it. A failure
that is taken back, or that comes, with the setup report of the first test of the next subwave gives the same outcome in every mode. At the start of that test one process differs, since it
has not given the verdict yet.

`tools/separate_waves.py` (`separate-waves.txt`): with four separate waves, none of the 16 lists for `waves_continue_on_failure` skips `pages` after a failed `login` and still runs
`cleanup`. With `web/{login, pages, logout}` and `["web"]` it is so. The README now gives this as the reason to divide a wave.

White space at the ends of a wave's name counts, in 0.3.0 as in the documents. All 2,450 tests pass with a change that strips it, so none of them holds that rule yet.

## The audits

Two auditors read the two patches and the block before they were handed on, one each, and once more what was corrected. The first found the fault in the check of the `RECORD` line (above), the
missing next step after a push that fails, and places that did not say what else had changed; in its second look, what the first sentence on such a push left out. The second found one wrong sentence in the README, on the cause of a block where an earlier
wave blocks a divided one; one test in the list that contradicts a decision of 2026-12-03 (the interrupts have none); six rules without a line in the lists; and statements that
did not hold for `--tx` or for the lowest versions. All of it is in the patches. It also asked that the documents do not call the user's what the user was not asked: open items 15, 29 and 30
name these places. In a third look, at the last sentences that had changed, neither found anything more to mend in the patches.

## What was not taken in

* From `release.md` and `release2.md`: a run of its own with the lowest versions before a release (the CI of the release branch has it); a rule for what follows "stop and report" (that is the
  user's to decide); a directory with the name `SHA256SUMS` beside the kept files; a `WHEEL` that is missing in both wheels (such a wheel cannot be installed, so the packaging checks fail
  before); and changes to what the history of the plan already says.
* From `sched.md`: its form of the second look, which went by the start of a test. A plugin that logs the start of a test while a worker collects would have had a run ended that passes with
  0.3.0 (tried: "a worker logs the start of a test" in `more.txt` and `check.txt`). The one taken in goes by a failed or left-out test.
* From `subs.md`: a further sentence in the README on groups, since the one before it covers the case; and that `verify_interface.py` refuses forms that are right but that the README does not use.
