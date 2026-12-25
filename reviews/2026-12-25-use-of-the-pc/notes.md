# How the mutation check can use more of the PC, measured on 2026-12-25

The user asked on 2026-12-25 whether the work can use as much of the PC as possible (WSL2, Ryzen 9 5950X, 16 cores, 32
processors). The longest runs are those of the mutation check: today one part at a time, with `-n 4` on four processors.
The number of workers was the user's decision of 2026-12-23 (7.5 of `blocks/322bc21-after-check.txt`, `-n 4`), and so was
the limit of the load. What the user decided after these measurements stands at the end.

Two ways were tried:

1. One part at a time as now, with more workers (`workers/`). This is what the reviewer proposes.
2. Several parts side by side, each in namespaces of its own (`side-by-side/`). It works, but it is not proposed:
   * The audit of a block on it (`block-audit/4-places.md`) found 14 errors, five of which can let a wrong verdict count: the
     state after a kill, the limit of the load, the rules of `tests/mutation_records.py` on the order of runs, the second
     environment. The state, the form of the record, the reader and all trials of plan section 6 would have to follow.
   * The second look at a kill would run beside the other parts. With one part at a time it runs with nothing else on the
     machine, so that a test which fails by load alone does not fail again.

## One part, more workers

`workers/scale.sh` runs the whole suite as `tests/mutation_check.py` runs it (1,571 tests of the implementer's state of
21:08, a new environment with Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0, PYTHONDONTWRITEBYTECODE=1, niceness -10),
one run after the other, on the quiet PC (`workers/summary.txt`; the second half of the run with 12 workers fell together
with runs of the implementer):

| Workers | Processors | Time of the suite | Longest test |
| --- | --- | --- | --- |
| 4 (today) | 4 (16, 18, 20, 22) | 239.8 s | 6.8 s |
| 8 | 16 (16-31) | 93.3 s | 5.0 s |
| 12 | 24 (8-31) | 86.4 s | 7.1 s |
| 16 | all 32 | 76.9 s | 8.4 s |
| 24 | all 32 | 76.8 s | 12.4 s |
| 32 | all 32 | 80.9 s | 17.5 s |

Every run passed all 1,571 tests. With 8 workers on half of the processors a run takes 39 % of the time of today, and the
longest test is the shortest of all. (Probably since the parallel runs that the tests start have three processes, and
today one processor for each worker.) More than 16 workers bring nothing, and the longest tests get near 20 seconds, which
is the limit of a single run that a test starts; these tests start several. The processors are virtual: Windows
decides which core runs them, so half of them is not half of the cores.

The load in `workers/summary.txt` is the 1-minute average, which still holds what ran before.

## Rounds with 8 workers

`workers/rounds/` is the same with 8 workers, five runs without a pause, with the time of every single run that a test
starts (`conftest.diff`). The implementer's runs were going on beside them, so the PC was not quiet:

| End (KST) | Time of the suite | Highest 1-minute load of the PC | Longest single run |
| --- | --- | --- | --- |
| 23:16 | 132.6 s | 30.3 | 4.4 s |
| 23:18 | 118.7 s | 30.0 | 3.4 s |
| 23:21 | 192.1 s | 39.5 | 4.1 s |
| 23:23 | 101.4 s | 31.6 | 3.5 s |
| 23:24 | 115.0 s | 23.1 | 3.5 s |

Every run passed all 1,571 tests, and none of the 2,978 single runs of each took more than 5 seconds, where the limit is
20. The load is that of the whole PC, so it does not tell the load of the 8 workers alone. It passed the limit of
`tests/mutation_part.py` (16) in each round: a part with 8 workers needs the PC for itself as well.

## Several servers

The user asked next whether the work can be spread over several servers. What follows was the reviewer's proposal. It is
on hold: the user has three boards for it (below), and no trial on GitHub's servers was made.

GitHub's servers, which run the CI of the project, would each run one part at a time:

* The rule that a machine runs one part at a time holds without namespaces, since each server is a machine of its own.
  The second look runs with nothing beside it, and `-n 4` and the limit of the load can stay.
* Speed: the 592 tests of 322bc21, one after the other, took 140.1 s (Python 3.11) and 163.1 s (Python 3.15) there (CI
  run 49720336419), and 154.0 s on the PC beside other runs. With `-n 4` they took 66.5 s on the PC; on a server this is
  not measured. A server has four virtual processors, so the estimates below allow it up to 1.6 times the time of the PC.
* By GitHub's documents, these servers are free for a public repository, 20 jobs run at once on the Free plan, and a job
  may take 6 hours: https://docs.github.com/en/actions/reference/limits and
  https://docs.github.com/en/actions/reference/runners/github-hosted-runners

| Way | 864 entries | The 588 new or changed entries by name |
| --- | --- | --- |
| PC, 4 workers (today) | about 60 h | about 40 h |
| PC, 8 workers | about 25 h | about 16 h |
| 20 servers, 4 workers each | about 4 to 6 h | about 3 to 4 h |

All of these are estimates from the times of the suite. What spreading the check would need:

* The commit has to be on GitHub, so the stage's branch would be pushed before the check. Today it is pushed after it.
* `tests/mutation_records.py` orders all runs by their start and lets a later state answer for an earlier one, as on one
  machine. With several machines each record is to be read by itself as well, or the script has to tell them apart.
* The work stops when `tests/mutation_part.py` fails, since the same script runs every part. Parts that run at the same
  time would have to be stopped as well.
* A workflow file, and other sentences in the documents, among them "CI does not run the mutation check".

A small trial comes first: whether the scripts run there unchanged, the time with `-n 4`, and how even the speed of the
servers is, since a single run has a limit of 20 seconds.

## Three boards and the PC

On the night of 2026-12-25 the user proposed to split the check over the PC and three boards (Orange Pi 5 Plus with
16 GB, four slow and four fast cores, Armbian on Debian 13; two of them run from an SD card). One of them is the machine
of the check of 322bc21. `boards/` has the scripts and the times. Each board got a folder of its own with Python 3.15.2,
pytest 9.2.0, pytest-xdist 3.9.0 and a clone at 322bc21.

The 592 tests of 322bc21, at niceness -10, on all three boards at the same time (every run passed all tests):

| Workers | Cores | Time | Longest test |
| --- | --- | --- | --- |
| 4 | the four fast ones | 146.1, 146.5, 146.9 s | 7.3 to 8.0 s |
| 4 | all eight | 132.0 s | 7.1 s |
| 6 | all eight | 121.0 s | 9.0 s |
| 8 | all eight | 121.5 s | 14.3 s |

* A Python that uv has just installed has no compiled standard library (184 of 694 files after the set-up), and the runs of
  the check write no bytecode, so every run compiled `pdb`, `unittest`, `asyncio` and others again. The first runs took 191
  to 193 s for that reason, a third more. `python -m compileall` on the standard library, once, puts it right. A set-up of
  the check on a new machine needs this step.
* The boards are even (0.5 % apart), stay below 56 degrees and keep the full clock of their fast cores.
* `/tmp` is in memory on all of them, and a run writes 0 MB to the card. With the temporary directory on a disk, a run of
  these 592 tests writes 30 MB in 4,180 files (measured on the PC).

On the PC, four workers get faster with more processors, without a change of `-n 4`: the 592 tests take 42.4 s on 16-31
and 42.7 s on 16-23, where they took 66.5 s and, in a busier moment, 111.9 s on four processors. The 1,571 tests take
188.2 s on 16-31 beside the implementer's runs (`workers/summary-4-workers-16-processors.txt`), 239.8 s on four
processors, 93.3 s with 8 workers.

Estimates from these times, with a control run in each part. The 1,571 tests did not run on a board; they are taken as 4.0
to 4.4 times the 592 tests (on the PC 4.4 times, beside other runs).

| Way | 864 entries | The 588 new or changed entries by name |
| --- | --- | --- |
| Boards and PC, `-n 4` everywhere | 24 to 26 h | 16 to 18 h |
| Boards with `-n 4`, PC with `-n 8` | about 17 h | about 12 h |
| Boards with `-n 6`, PC with `-n 8` | about 17 h | about 11 h |
| Boards alone, `-n 4` | 50 to 54 h | 34 to 37 h |
| PC alone, `-n 8` | about 26 h | about 17 h |

What a check on several machines needs:

* One part at a time on each machine, and nothing else heavy beside it. Each kill gets its second look on the machine of
  its part.
* The same versions, and the clone at the same path on every machine: `pip list` names the path, and
  `tests/mutation_records.py` compares it between the runs.
* The records of each machine read by themselves after each part, since a later state answers for an earlier one only on
  the same machine, and all of them together at the end. The clocks have to agree; those of the boards are synchronized.
* When `tests/mutation_part.py` fails on one machine, no machine starts another part until the cause is found.
* The commit gets to the boards over ssh, so nothing is pushed before the check.
* For `-n 8` on the PC alone, a number of workers that the command gives, since `WORKERS` is one constant for all machines.

The user decided on 2026-12-26: the three boards and the PC share the check, one part at a time on each machine, and the
procedure of plan section 6 gets that rule. The boards run with `-n 4`, the PC with `-n 8`, through an option for the
number of workers with the default 4. This changes the decision 7.5 of 2026-12-23 for the PC. Rejected: `-n 4` on all
machines (24 to 26 h), the boards alone (50 to 54 h). It goes to the implementer in the block after the hand-over.
