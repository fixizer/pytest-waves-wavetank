# pytest-waves-wavetank

The wave tank of [pytest-waves](https://github.com/fixizer/pytest-waves): the place where the reviewer of
the project keeps the tools and the records of its reviews. A wave tank is the basin of a laboratory in
which waves are made, to see what they do to what is put into them.

* It is not part of pytest-waves. The project never depends on anything here: whatever its procedures
  rely on (the tests, the mutation check, the document scripts, the procedure of a full check) is in its
  own repository.
* It is independent on purpose. The tools here look at the implementation from outside, with
  expectations taken from the rules of the project's documents, and they are not kept in step with the
  project's tests by the one who writes those tests.

## Layout

* `STATE.md`: where the reviewer's work stands and what comes next.
* `tools/scenarios/scenarios.py`: 224 runs of small projects for whole-group selection (stage 8), each
  with the exit code that the rules give. `SCEN_PY=<python> SCEN_SRC=<src of a checkout>
  SCEN_CODES_ONLY=1 python scenarios.py` compares an implementation with them.
* `tools/mutation-runs/`: helpers that run changes of the implementation which the project's mutation
  list does not have, to see whether a test notices them.
* `tools/part-script/`: the experiments on `tests/mutation_part.py` (signals, limits, a stall, the
  environment), and `narrowed-check.patch`, which narrows a copy of `tests/mutation_check.py` to two
  test files and a few entries so that a "part" takes a minute. Apply it to a copy, never to a checkout
  that is used for anything else.
  `for-2884f2d/` has the tools of the review of 2884f2d, which try the script beyond its own trials (a
  process name that is no UTF-8, a second run on the same record, a second signal, a blocked output,
  a full `/tmp`, injected moments of a signal).
* `tools/records-reader/`: the reviewer's own reader of the records of a full check (`reader.py`),
  written from the rules without the project's `tests/mutation_records.py`, with a generator of
  records (`gen.py`), 230 cases (`cases.py`), the comparison of the two readers (`diff.py`) and random
  combinations (`fuzz.py`). `reader.CHOICES` lists every place where the rules left a choice.
* `tools/run-scenarios/`: drivers for scratch projects (a stopped parallel run, Ctrl-C, timings).
* `blocks/`: the instruction blocks that the reviewer wrote for the implementer, by round. A block is
  written for the options that the reviewer recommends; the decisions are the user's.
* `worker-reports/`: the implementer's reports of the rounds, as they were relayed, abridged.
* `reviews/<dates>-<commit>/`: what each review found: the reports of its reviewers and auditors, the
  records and logs of its runs, and the small projects that reproduce a finding.

## Reading the records

* Each directory of `reviews/` names the commit of pytest-waves that it is about.
* The paths of the machine are shortened: `$SP` is the reviewer's scratch directory, `$OTHER_SP` that of
  another session, `$SESSION_TMP`, `$TASKS`, `$SESSION_DIR` and `$PROJECT_DIR` other directories of a
  session. `$REALTMP_SP` and `$SP_BELOW_TMP` are the scratch directory as it was seen through a bind of
  the real `/tmp` in a private mount namespace. A script that names one of them needs it set, or the path replaced.
* Dates are those of the machine (KST) unless a time is marked as UTC.
* A finding that was fixed is kept in pytest-waves as a test; an accepted limit is recorded in its
  design documents. What is here is the evidence and the way to it.
