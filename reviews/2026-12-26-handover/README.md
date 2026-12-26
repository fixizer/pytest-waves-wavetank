# The review of the five commits before the long runs (2026-12-26)

The implementer handed over five local commits (504b70f, 9bf4a23, aa11c70, 86f3cea, bb9cd80) with the points to decide, as
`blocks/322bc21-after-check-handover.txt` asks, before the runs that take days. The hand-over is
`worker-reports/worker-report-handover-bb9cd80.md`.

* `findings.md`: what the review found, with what to do.
* `points.md`: for each point of the hand-over what was checked and what is recommended, and what the user decided.
* `notes.md`: what the reviewer ran, with the numbers.
* `readers/`: the task of the eight readers and their reports.
* `projects/`: the small projects behind the findings; below.
* `point-7/`: the repair of points 7, 8 and 9 as it was tried: `repair.patch` against bb9cd80, 52 small projects,
  `cases.py`, which runs them in 111 cases, `expected.txt`, what they give before and after, and `breaches/`, 67 changes that
  each break one rule of the repair, with the cases that notice each (`results.txt`), and `random/hooks.py`, random projects in
  which a hook changes the tests, against a model of the rules.
* `scripts/`: the measurement of selections that a plugin makes without telling pytest. It needs the implementer's scripts of
  the table (`tab.py` and the files of cases), which stay on the machine of the project.
* `runs/`: the lines of the runs with other versions.
* `workers-option/`: the trial of the option for the number of workers of the mutation check.
* `machines/`: a prototype of the script for the check on several machines, with its trials (`trials.md`).
* `boards/`: the three records of a rehearsal of the check on the boards.
* `h1/`: the repair of H1 as it was tried. `h7/`: the tests that H6 and H7 change, in forms that were tried.
* `audits/`: the audits of the blocks that came out of this review, with what became of each finding. In them `$W` is the
  reviewer's folder on the machine of the project.

`$SP` stands for the reviewer's scratch directory.

## The projects

Each runs with `PYTHONPATH` on `src/` of the state to try and `python -m pytest` in the folder.

* `testmon/` (H2): once with `--testmon`, then change `add` in `shop.py`, then again.
* `shard/` (H5): `--num-shards 2 --shard-id 0` with pytest-shard 0.1.2, against `-k test_1`.
* `class-that-tells/` (H5, the other way round): with and without `TELL=1` in the environment.
* `added-at-the-end/` (H6, 1): with `HOW=genitems` and with `HOW=collect` in the environment.
* `no-file/` (H6, 2): `pytest`, `pytest .`, `pytest test_n.py`.
* `sections-in-a-class/` (H6, the shape without a test): `pytest`.
* `sybil-below-colons/` (H4): with sybil 10.2.0; the folder `a__b` has to be named `a::b`.
* `collector-with-a-file/` (H9, 2): `-k test_1`.
* `getparent-in-a-class/` (H9, 3): `-k "test_1 or test_2" test_k.py`, and `--waves-plan`.
