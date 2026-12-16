# What the reviewer checked itself

Dates are those of the machine (KST); times marked Z are UTC.

## The commit and CI

* 322bc21: author and committer fixizer, no trailer, parent e8d91e0. On the remote, `main` is 903aef4.
  Seven files changed (the part, records and list scripts, the helper, the plan, the architecture document and
  the open items list); README, CHANGELOG, `pyproject.toml` and `.github` unchanged.
* CI run 49720336419: ten jobs, 592 passed in each; the list step in the latest job on Python 3.15 printed
  "326 entries", "every entry applies exactly once", "the names are distinct" and exit code 0. Versions: pytest
  9.2.0 (9.0.0 in the lowest jobs), pytest-xdist 3.9.0, 3.8.0 in the jobs of the lowest pytest-xdist, and
  3.9.1.dev5+gd2351ac6c in the development jobs; execnet 2.1.2 and pluggy 1.7.0 everywhere.
* PyPI on 2026-12-16: pytest 9.2.0, pytest-xdist 3.9.0, execnet 2.1.2 and pluggy 1.7.0 are the latest, as in the
  reviewer's environments. pytest-xdist's master gained d2351ac6c and eabd4522d since 63594ba, both changes of
  its documentation only.

## Baseline (`baseline.sh`, `baseline.log`)

* `check_docs.py` (1355 references, 3 quotations), `verify_interface.py`, `verify_order_hook.py`: pass.
* `tests/mutation_list.py`: exit code 0; against e8d91e0: exit code 0.
* `python -m pytest`: 592 passed, none skipped, with pytest-xdist 3.9.0 (365.90 s) and with 3.8.0 (363.40 s).

## One real entry through the new command of a part

Entry 251 ("whole-group selection: the place of the keyword not checked") by name, with pytest-xdist 3.9.0, at
322bc21 (`records-of-the-reviewer/a-byname-251.txt`, 2026-12-16T05:10:42Z to 05:22:18Z): the record has the
form 4; the control reported 592 tests passed in 347 s; the entry was killed by 16 tests in 348 s; no run was
marked (load at most 3.25); `GIT_EDITOR` was taken out and named; exit code 0; the state after showed the same
commit and a clean tree. The script had no child in state Z at any of 657 looks, one a second, and nothing was
left afterwards. `tests/mutation_records.py` of 322bc21 reads it as a run by name with nothing to be dealt with,
exit code 1 (one entry of 326).

## Findings of the lenses that the reviewer reproduced

* Architecture line 456, trial (v): "Each failure ended with exit code 3, the failure line, the state after ...
  inside the ending of a failure" — `/root/pytest-waves-check/trials/r4/3409401/records/v4-failinside.txt` ends at
  the "this run" line, without a failure line or a state after.
* `tests/mutation_part.py` lines 177 to 180 say that a state in which git hangs takes "195 seconds at most"; the
  implementer's trial log (`trials/r5/322bc21/trials-new.log`, line 818) has "exit 2 after 196.00 s".
* Plan line 213 ("which found that a signal in those moments ended the script without a line, or after its first
  line") and architecture line 458 ("no longer ends the script without a line, or after its first line") put the
  window after the last line of a state alone or of a refusal the wrong way round: at e8d91e0 a signal there wrote
  "cut off by signal N" after the last line (`records/s1-afteralone-old.txt`), and at 322bc21 it ends the script
  without a line (`records/s1-afteralone-new.txt`).
* The records of the part lens: `s1-bothfail-old` lists the check's processes in its state after and
  `s1-bothfail-new` none; `s1-cutoffwrite-old` has no state after and `s1-cutoffwrite-new` has one with no process.
* Case BH06 of the reader (a record changed by hand: part 29 without its line of a state before, its state after
  showing `/tmp/pytest.ini`): the script of 322bc21 gives "no state after" and does not name the file.

## The user's decision

On 2026-12-16 the user answered "권장안으로 진행" (proceed with the recommendation) to the reviewer's report: the full
check starts on 322bc21 now, and what the review found goes into the commit after the check, with the records of
the trials of this round and of the check (rejected: one more commit before the check). The commit after the check
is joined to it by the rule for a later commit (plan line 198). `blocks/322bc21-full-check.txt`.
