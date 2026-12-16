# What the reviewer checked itself

Dates are those of the machine (KST); times marked Z are UTC.

## The commit and CI

* e8d91e0: author and committer fixizer, no trailer, parent ea6c291. On the remote, `main` is 903aef4.
  Eight files changed; README, CHANGELOG, `pyproject.toml` and `.github` unchanged.
* CI run 49591520352: ten jobs, 592 passed in each; the step of the list script printed exit code 0.
* PyPI on 2026-12-16: pytest 9.2.0 and pytest-xdist 3.9.0 are still the latest, as in the reviewer's
  environments. The development version of pytest-xdist gained one commit, 63594ba "Preserve duplicate
  collected items in grouped scheduling", which changes `src/xdist/scheduler/loadscope.py` alone;
  pytest-waves imports only `xdist.workermanage.WorkerController` and schedules with its own scheduler, so
  nothing of it is expected to matter. CI's development job runs it at the next push.

## Baseline (`baseline.sh`, `baseline.log`)

* `check_docs.py` (1355 references, 3 quotations), `verify_interface.py`, `verify_order_hook.py`: pass.
* `tests/mutation_list.py`: exit code 0; against ea6c291: the same trees, exit code 0.
* `python -m pytest`: 592 passed, none skipped, with pytest-xdist 3.9.0 (369.68 s) and with 3.8.0
  (369.39 s).

## One real entry through the new command of a part

Entry 119 by name, with pytest-xdist 3.9.0, at e8d91e0 (`records-of-the-reviewer/a-byname-119.txt`,
2026-12-15T23:02:07Z to 23:14:04Z): the record has the form 4; the control reported 592 tests passed in
363 s; the entry was killed by 4 tests (the test of the channel and the three stop cases) in 353 s; no
run was marked (load at most 8.24, from review agents beside it, which marks nothing by itself); the
variable `GIT_EDITOR`, which this environment sets, was taken out and named; exit code 0; the state after
showed the same commit and a clean tree. The script had no child in state Z at any of 672 looks, one a
second, and nothing was left afterwards. `tests/mutation_records.py` of e8d91e0 reads it as a run by name
with nothing to be dealt with, exit code 1 (one entry of 326).

## Findings of the lenses that the reviewer reproduced

* Architecture line 447: the 110 cases are those of the implementer's own review of its local commit
  f530849, read with the script of f530849 and with the fixed one, not "the review's 110 cases of
  2884f2d". `/root/pytest-waves-check/trials/r3/review-cases/{old,new}` hold 110 cases each; the old
  outputs print "no run without words", which the script of 2884f2d does not have and that of ea6c291 has;
  three exit codes differ (`cut-this-run-unmarked-state-no-mark` 0 to 2, `glued-failed-line` 0 to 2,
  `stale-in-3.8.0` 0 to 1).
* Architecture line 447: of the 88 cases of the table of that round
  (`/root/pytest-waves-check/trials/r3/ea6c291/cases-table.txt`), 59 give an exit code in their rule; one,
  2.12a (a part run again and cut off before its control), gave 0 against the rule's 1 with the scripts of
  ea6c291 and of 2884f2d alike. The record says that each case came out as the rules give it and that
  each point failed with 2884f2d and passed with ea6c291.
* Architecture lines 426 and 433: 2884f2d wrote "as the plan document has it now" and "with the names
  that they get"; ea6c291 left both; e8d91e0 rewrote both in place, while line 445 says that the records
  above stay as written but what ea6c291 itself wrote, and line 452 lists both under "Corrected in place
  of what ea6c291 wrote". The block's line 5 gives dated records dated notes.
* `tests/mutation_part.py`, `_Ending.fail`: a failure of the write of the failure line that is not a
  `RecordError` skips the state after, the output line and the traceback (the helper's `failinside`
  case). The usage says so ("or the ending of the failure fails itself"); the plan's line 210 and the
  docstring's lines 192 to 194 do not.

## The user's decisions

On 2026-12-16 the user answered "권장안으로 진행" (proceed with the recommendations) to the reviewer's report:
the implementer's first question as its (b), the approved sentence kept (a control is named until its part has
run again); its second question as its (a) and wider (every line "tests/mutation_part.py failed" of a run that is
neither a trial nor started with `--start-anyway` reported, wherever it stands); a list without an entry refused
by the list script and the records script; and the check of a clean tree kept as coded, with the rule worded after
it (a directory that git names as one entry counts as a whole). `blocks/e8d91e0-followup.txt`, section 4.

The audit of the block (`block-audit/audit-1.md`) found that a failure of the part script between the first line
of a run and its `command:` line, other than a failure to write, leaves no line in the record, so that the second
decision could not reach it. Asked the same day, the user chose that the script writes its failure line into the
record from the first line of the run on (rejected: saying in the plan that such a failure shows only by the exit
code 3 and the output). The block's 1.4 and 4.5.

The second audit of the block (`block-audit/audit-2.md`) found that two of its points were the review's choices
where the rules were open or an approved sentence said otherwise. Asked the same day, the user decided both as
the reviewer recommended: a run without a state before is read, for its line STALE and the names that the list
lacks, as a run of the commit of the check (rejected: leaving them out, as for a run of another commit); and a run
that selects no entry needs no control and gets no name for a missing one, which changes the approved sentence of
plan line 224 (rejected: naming it as that sentence has it, which no run with the same arguments could clear).
The block's 2.4, 2.8 (d), 4.6 and 4.7.

The fourth audit (`block-audit/audit-4.md`) found that asking the code to name for a run without a state before
what the plan names for any run would, in some records, name a state after that nothing could clear. Asked the
same day, the user decided as the reviewer recommended: such a run gets nothing more named after its report but
its failure line and its line STALE, which narrows the approved sentence of plan line 224 (rejected: naming for it
what that sentence names for any run). The block's 2.8 (e) and 4.8.
