# Parts of the mutation check side by side, tried on 2026-12-25

The reviewer's trials on the PC of the project (WSL2, Ryzen 9 5950X, 32 processors), 21:17 to 21:59 KST. The question: can
several parts run at once without a change of `tests/mutation_part.py`, which refuses to start beside another part? The
answer is yes, with much around it, and the reviewer no longer proposes it: see `../notes.md`.

`$SIDE` is the directory of the trials. `$SIDE/clone` is a clone of the implementer's local commit 86f3cea, narrowed with
`docs/design/part_trials.py narrow 3 4 6 26` to four entries and two test files (30 tests) and committed there alone;
`$SIDE/env` has Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0, execnet 2.1.2 and pluggy 1.7.0. The implementer's own runs
went on meanwhile (about 23 of the 32 processors busy at 21:19), so nothing here says how long a run takes or how many
parts at once are best, and every run of the first trials is marked for its load. A part here takes about half a minute.

## The scripts

* `apart.sh` starts a part, `apart-state.sh` the `--state` form, each in a process namespace with a `/proc` of its own and
  in a mount namespace with a tmpfs of its own as `/tmp`. All parts share one clone and one environment.
* `place.sh`, the last form: the same with a lock for each processor (`flock`), and with a copy of the clone (17 MB) and of
  the environment (32 MB) mounted over their paths, so that the paths in a state stay the same. `trap '' HUP` before
  `unshare` (problem 4 of the audit).
* `audit-namespaces.md`: what an auditor found that such namespaces hide or change, with small trials of its own. It is about
  the first form, with one clone for all parts.

## Namespaces alone, one clone (`apart.sh`)

1. Two parts side by side (`n2-a.txt` on 0-3, `n2-b.txt` on 4-7, `--nice -10`): both started, both states name no process
   and no directory, both ended with exit code 0, 30 tests passed in each control, two entries killed in each.
   `tests/mutation_records.py` read both (`records-read.txt`): nothing to be dealt with, exit code 1 since every run is
   marked for the load (22.28 to 25.15). `/tmp` of the machine had the same content before and after.
2. Cut-offs after the control, three parts at once (`NICE=10`, as in all trials below):
   * `cut-term.txt`: SIGTERM to the script alone: exit code 143, 15 processes in the namespace before, none after; the
     script wrote the state after.
   * `cut-limit.txt`: `timeout -k 1.5 -s TERM 17` in front: exit code 124; the script wrote the state after.
   * In both the state after names the part's own directory of a check. It went with the tmpfs, while the reader still
     says to remove it.
   * `cut-kill.txt`: SIGKILL to `unshare` alone: 15 processes before, none after. The `--state` form was then started
     outside a namespace and listed the processes of the other part that still ran, which the reader names with a report.
   * On the machine no process of the three and no directory of a check was left.
3. The `--state` form in namespaces of its own beside a part that runs (`st-killed.txt` beside `st-beside.txt`): it lists
   nothing, and the reader names nothing; the part beside it ended with exit code 0. The same part started without
   namespaces beside them was refused with exit code 2 (`st-refused.txt`).
4. A record of a part that still runs (made from `n2-a.txt`, cut before its exit code) is read as a run without a state
   after, which is to be written "before anything else".
5. The limit of the load: with `MOST_LOAD` at 64 in a copy, `tests/mutation_records.py` refuses the records of the first trial,
   "no line of tests/mutation_part.py in a form that it writes", exit code 2, since it takes the reasons of a mark from the
   script.

## A copy for each part (`place.sh`)

6. Two parts in places (`pl-a.txt`, `pl-b.txt`) and, at the same time, two that share the clone (`sh-a.txt`, `sh-b.txt`). From
   the controls until after the first entries the clone had a line in `src/` that raises an error at import. The parts in
   places did not notice: exit code 0, two killed in each, nothing to be dealt with. The two others had a line BROKEN each,
   and since they ended soon after, their states after show the tree.
7. A third part on the processors 7-10 beside one on 4-7 was refused (exit code 5 of `place.sh`; no record was made).
8. Signals after the control: SIGHUP to the process group (`hup-trial.sh`, `sig-hup.txt`): exit code 129, "cut off by signal
   1" and the state after are in the record. SIGTERM to `unshare` alone (`sig-term.txt`): nothing, the part went on to its
   end. SIGKILL to `unshare` alone (`sig-kill.txt`): nothing was left, and a part started at once in the same place ran to
   its end (`sig-again.txt`).

## What they did not try

The whole suite, a real part, more than four parts at once, a quiet PC, a full `/tmp`, a sleep of the PC, the second
environment (pytest-xdist 3.8.0), and a script that looks for what runs outside of the places.
