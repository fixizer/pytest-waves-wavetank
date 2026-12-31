# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-31.

## pytest-waves

* The latest release is 0.3.0, of 2026-12-31 (UTC): the tag `v0.3.0` on 8655840, PyPI, and the GitHub release. `main` is at 41d5d18, which records it.
* The full mutation check of stage 8 has passed for b61c510 (2026-12-29 to 2026-12-31: 1,287 entries on the PC and three boards), and its verdicts hold for
  8655840. Its records are in the project, `docs/design/mutation-records/stage-8/`.
* The full mutation check of 322bc21 passed on 2026-12-23 (326 killed). Its verdicts hold for that commit alone: `src/` has changed
  since.
* Since 2026-12-24 the work runs in WSL2 on a PC with 32 processors (before: a board with 8).

## The round that led to 0.3.0

* `reviews/2026-12-23-full-check/`: the check read; 55 gaps of the tests; four bugs of the unchanged code.
* `blocks/322bc21-after-check.txt` asks the implementer for one round: the bugs, tests and entries for all gaps, a
  mutation check that runs the suite with `-n 4` and looks at each kill a second time, the points of the review of
  322bc21, and the documents. Its section 7 has the user's decisions of 2026-12-23. No 0.2.2: the fixes come with 0.3.0.
* The implementer handed over five local commits on 2026-12-26 (504b70f, 9bf4a23, aa11c70, 86f3cea, bb9cd80; 1,775 tests, 928
  entries), as `blocks/322bc21-after-check-handover.txt` asks: `worker-reports/worker-report-handover-bb9cd80.md`.
  `blocks/322bc21-after-check-handover-sybil.txt` was never handed on; the implementer knew of the fault from the notes of the
  project and put it right in bb9cd80.
* `reviews/2026-12-26-handover/`: the review of the five commits (eleven findings), what was recommended for each point, and
  what the user decided the same day.
* The rest of the round is asked for in two parts. `blocks/bb9cd80-after-handover.txt`: a small commit and the push of the stage
  branch, so that CI runs on Windows early (done); then the decisions, the findings and the limits (done: 33203a9 and eee6aec, with
  a50797e and 88418b5 for two more points that the user decided in the evening of 2026-12-26 and for what the implementer's own
  review found).
  `blocks/bb9cd80-after-handover-2.txt` follows it: the code of points 7 to 9 (`reviews/2026-12-26-handover/point-7/`), what the
  full check on four machines needs (`reviews/2026-12-26-handover/machines/`; `reviews/2026-12-25-use-of-the-pc/` has how that was
  decided), and the hand-over to the review. The user decided what was open in it the same day (`points.md` there, at its end).
  Points 7 to 9 are done (1debcf4 takes in the first of the two blocks below, e93d8dd is the commit for these points, and 0dd2d3e repairs
  a test on Windows; f983d62, 2645f3e and 3c9e676 were earlier forms of e93d8dd). 24ee0a0 has the scripts for the check on four machines. The
  second block below was published after that push.
* The review reads the implementer's commits as they come, so that less is left for the hand-over. `reviews/2026-12-27-34b8bf6/` has the
  review of the first part (33203a9 and the form that eee6aec had in the evening of 2026-12-26), and `blocks/34b8bf6-early-review.txt`
  what comes of it: one internal error, thirteen rules without a test, some tests, entries and sentences.
  `reviews/2026-12-27-2645f3e/` has that of the commit for points 7 to 9, of what eee6aec and 88418b5 brought after the form that the
  first review had read, and of a50797e once more. Its first finding is section 7 of that block, and the rest `blocks/2645f3e-early-review.txt`: what the user
  decided on 2026-12-27 (a plugin's own order of the tests is an error; pytest-cleanslate stays one, with the way out in its text; a
  session that collects twice with `-n` stays a limit), five points of the code, rules without a test, tests, entries and documents, with
  a patch for all but the documents. The implementer took the first of the two files by itself; the second came after its push and its hand-over of
  2026-12-28, so the user relays it.
  `reviews/2026-12-28-24ee0a0/` has the review of the scripts for the four machines (24ee0a0) and of three more places in `src/`, and
  `blocks/24ee0a0-machines-review.txt` what comes of it for the same round: two ways in which a check could pass without one of its runs
  with pytest-xdist 3.8.0; what the look, the start and `add` say at a rare moment or after a slip; rules of the scripts that no trial held;
  and in `src/` what a fixture or a conftest puts in the place of a function or a class, and a directory of verdicts that is gone. In every
  release since 0.1.0 a test could vanish without a word that way, and the run passed although that test fails (`-n 2` and a fixture that
  replaces `os.path.join`; `-n` and a test or a fixture that empties the temporary directory). Its patch, `third.patch`, has all but the
  documents, for which it has the sentences. The user relays it with the second block. `guard.patch` there is for what remains of such
  losses.
  The implementer has taken in the second and the third block in six commits (e6998da, a3be90c, 4ace928, 807ed97, b0b6164 and 38159c5; 2,397 tests, 1,233
  entries) and handed over on 2026-12-29: `worker-reports/worker-report-handover-38159c5.md`.
* On 2026-12-29 the user decided the four points E to H of that hand-over, each as the reviewer recommended: a failed test of a group that stops runs
  again only where a plugin runs that test by itself once more, and not where the whole group is run once more (E); the measure of the versions in
  `tests/mutation_records.py` is never a run by name with pytest-xdist 3.8.0 (F); a result of a report that goes by what pytest has read of it already stays
  a limit (G); and a test that a worker leaves out in a run that nothing has stopped is an error (H, `guard.patch`).
  `blocks/38159c5-review.txt` hands them on, together with what the review of the six commits found; `reviews/2026-12-29-38159c5/` has the
  code, the tests, the entries and the sentences for them, and what was tried. The decision on E does not name the case where only a part of the group
  comes once more with the failed test: that the failed test runs then (2.1 of the block) is the reviewer's choice, of which the user is told with the
  block. On the same day the user gave the word for the full check: it starts once the review has
  confirmed the last commit of this round. For the user's word remain `main`, the version and the release.
* The implementer took that block in with a4bf01f, added d5ae790 (seven rules of a4bf01f that no test looked at, found by a reader and a script of its own) and
  wrote the record of the round with c82f7fd, after the trials on the PC and on the four machines (2,450 tests, 1,287 entries, 184 parts).
  `reviews/2026-12-29-c82f7fd/` has the review of the three, and `blocks/c82f7fd-review.txt` what comes of it: c82f7fd is confirmed as the commit of
  the full check, which began the same day on the user's word. Some sentences of the reviewer's on which plugins are known to give pytest-xdist
  a scheduler of their own, or to take tests out late, were wrong. `blocks/c82f7fd-documents.txt` has their corrections, with `sentences.txt` and `plugins.md` in the
  same folder; they are committed after the check. Its second version, of the same evening, also puts right what the unreleased section of the changelog,
  read against the code, had wrong or left out (`changelog.md` there), and completes the README in the same way (`readme.md`), since they become the notes and
  the PyPI page of 0.3.0. One limit came to light with it: in a run with waves, `--sw` can leave out tests that have never run. The user decided the same day that
  the README of 0.3.0 says that such a plugin's way to distribute the tests cannot be used in a run with waves, and that a configuration error for it
  follows in 0.4.0.
* On 2026-12-30 part 57 of that check hung on the PC, at entry 396, "a collector that reported collected again for the check", and took all of its
  memory. The implementer ended the part by the procedure, and the check goes on without the entry. The code is not at fault: the entry, which is older
  than two loops of this round, takes the end from them. The user decided the same day that its text changes once the check is over, and that it then
  runs alone with all tests on that commit. The check is closed by hand then: `blocks/c82f7fd-entry-396.txt`.
* The check ended on 2026-12-31 with 1,286 of 1,287 entries killed on c82f7fd, and entry 396 was killed with its new text on b61c510. The implementer
  committed the records (f719c97), what `blocks/c82f7fd-documents.txt` asks for (92abc7f) and the preparation of 0.3.0 (8655840).
  `reviews/2026-12-31-full-check/` has the review of the records and of the four commits: nothing to change.
* The user gave the word for the release on 2026-12-31 at 09:39 and approved the upload themselves. `blocks/release-0.3.0-publish.txt` had the steps, and
  `reviews/2026-12-31-full-check/` has what the review saw of each. The implementer recorded it with a6d2a10 and 41d5d18;
  `worker-reports/worker-report-41d5d18.md` is its final report.

## Towards 0.4.0

* On 2026-12-31 the user told the reviewer to go on as recommended with both open points: 0.4.0 begins with its documents, and "When releasing" in CLAUDE.md
  names the two steps that a6d2a10 put into section 6 of the plan, with the script for the comparison of the built files in the project.
* `blocks/stage-9-documents.txt` asks the implementer for three commits on a branch of their own, with nothing in `src/` or `tests/`: the release procedure; the
  configuration error where a plugin gives pytest-xdist a scheduler of its own in a run with waves, decided by the user on 2026-12-29; and subwaves, decided on
  2026-12-22.
  `reviews/2026-12-31-0.4.0-trials/` has the prototypes that the rules of the block were tried with, the scripts of the trials and what they gave.
* The implementer pushed them the same day: bba569b, a8e6aee and 5825c89 on `stage-9-subwaves` (`worker-reports/worker-report-5825c89.md`).
  `reviews/2026-12-31-stage-9-documents/` has their review: no rule is wrong, but situations of a release without an answer, sentences that hold only in some
  cases, and gaps in the lists of tests.
* In the evening of 2026-12-31 the user answered every point to confirm and every question as the reviewer recommended; that folder names them. Two of the
  answers change something: `web/extra` beside `web/{login, pages}` is a configuration error, which narrows the decision of 2026-12-22, and the error for another
  plugin's scheduler also comes where a test fails before pytest-waves has assigned the tests, and names who can have given the scheduler.
  The user also said that the reviewer hands on the code without asking again if the review of the follow-up finds nothing wrong, for `stage-9-subwaves` alone.
* `blocks/stage-9-followup.txt` asks for the follow-up, two commits with the two patches of that folder. The user begins it with a word to the implementer.

## Next

1. The review of the two commits. `main` stays at 41d5d18 until the code is there: the corrections of the release procedure lie behind the two commits that wait for their code.
2. The code of 0.4.0: the error for another plugin's scheduler first, then subwaves (stage 9), each with its tests first and with the mutation check. The full
   check, `main` and the release each wait for a word of the user.
3. For the user to decide: whether pytest-waves does more about `--sw`, which can leave out tests that have never run (item 5 of the open items).
4. With the first commit that changes the tests: the time limit of the tests has to ring again until the run has ended (what let entry 396 hang), and the
   sentences that the README got on 2026-12-29 get tests.
