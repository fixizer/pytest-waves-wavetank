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

The load in `workers/summary.txt` is the 1-minute average, which still holds what ran before. What the load is when run
follows run, and whether tests fail by chance, is measured next: rounds without a pause, with the time of every single run
that a test starts.
