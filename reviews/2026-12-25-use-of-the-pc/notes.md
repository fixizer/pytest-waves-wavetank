# How the mutation check can use more of the PC, measured on 2026-12-25

The user asked on 2026-12-25 whether the work can use as much of the PC as possible (WSL2, Ryzen 9 5950X, 16 cores, 32
processors). The longest runs are those of the mutation check: today one part at a time, with `-n 4` on four processors.
Nothing here is decided: the number of workers is the user's decision of 2026-12-23 (7.5 of
`blocks/322bc21-after-check.txt`, `-n 4`), and so is the limit of the load.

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

The user asked next whether the work can be spread over several servers. What follows is the reviewer's proposal. Nothing
of it is decided, and no part has run on such a server yet.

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
