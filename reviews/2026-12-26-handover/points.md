# The points of the hand-over: what the review checked and what it recommends

The numbers are those of the hand-over (`worker-reports/`). "D3" is bb9cd80. The runs behind each point were repeated with
the implementer's projects on 0.2.1, 322bc21, 86f3cea and D3: every line of the hand-over's tables holds.

What the user decided stands at the end.

## 3 and 4c: what a hook or a collector of a project gives of a module or a class outside of it

The table of the 289 projects was made again (`scripts/` has what the reviewer added; 2,149 runs with those of the rules):

| Rule | Wrong: runs / projects | of these, passes without a test | refuses a run that has every test |
| --- | --- | --- | --- |
| D3 | 242 / 92 | 78 | 57 |
| the simplest rule | 566 / 189 | 416 | 48 |
| always collect | 553 / 146 | 74 | 179 |
| what stands elsewhere always says it | 334 / 134 | 174 | 57 |
| 322bc21 | 591 / 163 | 155 | 102 |

* Against 322bc21, D3 is worse in 80 runs of 45 projects.
* Real plugins in small projects, each selection compared with what the group has: two sets of projects, no difference but
  the disagreement that README line 60 states for doctest plugins (pytest-doctestplus, xdoctest, IPython's doctests).
* 840 runs of random projects in both ways of running (`whole.py`, `whole2.py`, `series.py` of the earlier reviews): none
  otherwise than the model.
* The review found one shape more, in which D3 is worse than 322bc21 (H5 in `findings.md`), and two lines that the table
  lacks (H6).

**Recommended: keep D3, make no further rule, record the lines of the table and H5 and H6 as limits.** It is the strictest of
the rules that still lets runs with every test pass: the simplest one lets five times as many selections pass in silence. Its
price is the code (114 lines, 132 entries of the list, 325 cases), and that each review found new shapes in it. No plugin
that is known reaches them.

README line 43 needs a clause either way. The implementer's, with the clause of the review for the case that D3 misses: "A
test that a hook adds after pytest collected its module is not seen when the selection leaves it out, and neither are some
of those that a hook or a collector of a project gives outside the report of their own module or class."

## 7: reports and tests with a node id that pytest-waves does not know

The heaviest for users: with schemathesis (a schema from a fixture) and with anyio (a hook that adds its marker) a failure
does not block the next wave, and every run with `-n` ends with an internal error. On 0.2.1 as well.

The two changes were tried in a copy (`point-7/`): right in all cases of the hand-over, and in harder ones, sequentially and
with `-n 2`: a node id that changes while subtests run, in a group that stops, with a worker that crashes, with `--reruns 1`.
(Later the same day an audit found harder cases still, in which the two changes were not enough; what is built is the repair in
`point-7/repair.patch`: `notes.md`.)

**Recommended: both changes, before the full check.** The error for a test that came into the run later says what to do: for
anyio the marker in the test file or `anyio_mode = auto`. Price: sequential runs with such a hook pass today and would end
with exit code 4 until then. The place for the check in the controller is `add_start`, as the implementer says.

## 1 and 2: told apart by the report that lists them

**Recommended: keep.** Ordinary code reaches it (stacked `parametrize`, `--doctest-modules` with a function named after its
module), and otherwise a partial selection passes in silence. Price: `--nf` in a group with the keyword that has two tests
with one node id is an error until an `ids=` tells them apart.

## 4a and 4b: what asks for the keyword

**Recommended: keep both.** Without 4a the keyword does nothing with schemathesis; without 4b every run of a project without
the keyword can end with an error.

## 9: two selected tests with one node id in two groups

Since 0.1.0 both run in the wave of the last: a failure in `setup` does not block `main`.

**Recommended: a configuration error that names the node id and both groups**, as for two files with one node id (item 25).
Price: every run that selects two such tests in two groups ends with exit code 4 until one is renamed or both get one group.
The other way is to record it as a limit.

## 8: one report without `report.waves`

**Recommended: the two-line fix.** No price. README line 80 promises the attribute on every report.

## 6: a file that a plugin collects inside another is a group of its own

**Recommended: keep.** It is what 0.2.1 does; the state between (`504b70f` to `86f3cea`) let a stop cross two files.

## 5 and 16: two internal errors less

**Recommended: keep both.** No price.

## 11: README lines 43 and 60

**Recommended: change both.**

* Line 60: "with a collector of its own that is not a module" becomes "... that is not a module and not inside one".
* Line 43: after "how to run the whole group" the addition "(where `addopts` or a hook leaves tests out, undo that as well)".

## 10 and 12: nothing to change

**Recommended:** 10 stays as it is, recorded as undecided; 12 gets a sentence in item 28 as a limit.

## 13 to 15: the next full check on the PC

Overtaken by the user's decision of 2026-12-26: one part at a time on each of four machines, the boards with `-n 4`, the PC
with `-n 8` through an option.

## 6.2 of the block in force: the entries by name before the push

657 entries would run by name (45 to 55 hours on the PC as the check runs now), and the full check runs all of them again on
the same commit.

**Recommended: the full check on the same commit stands in for 6.2.** The sweep of the whole list before the commit stays: it
has found a killing test for each entry. What is lost is an early warning only: an entry that survives shows in the full
check and not two days before.

## Besides: concept line 136

"A test that no file holds is grouped in the same way, by the path that its node id names, so the tests that a hook adds
directly under the session form one such group in each wave." The second half holds only while the hook gives these tests no
node ids of its own: with `checks/a.yaml::x` the group is that of `checks/a.yaml` (README line 83, architecture 27, and three
groups in `tests/test_files.py`).

**Recommended: complete the sentence**: "... form one such group in each wave, unless the hook gives their node ids paths of
their own."

# What the user decided (2026-12-26)

All as recommended:

1. Points 3 and 4c: the rule of D3 stays, no further rule; what it gets wrong is recorded as limits. Rejected: the simplest
   rule (114 lines and 132 entries less, and five times as many selections that pass in silence).
2. Point 7: both changes, before the full check. Rejected: the first change alone (anyio with `-n` would be right by chance);
   a limit.
3. Point 9: a configuration error that names the node id and both groups. Rejected: a limit.
4. 6.2 of `blocks/322bc21-after-check.txt`: the full check on the same commit stands in for it. The sweep of the whole list
   before a commit stays. Rejected: both.
5. The sentences, with this wording:
   * README line 43, after "how to run the whole group": "(where `addopts` or a hook leaves tests out, undo that as well)".
   * README line 43, at the end: "... is not seen when the selection leaves it out, nor are some tests that a hook or a
     collector of the project gives somewhere else than in their own module or class, so with such hooks and collectors a
     partial selection can pass, a whole one can be refused, or the run can end with a configuration error about a test that
     was not selected."
   * README line 60: "with a collector of its own that is not a module and not inside one".
   * Concept line 136: "... form one such group in each wave, unless the hook gives their node ids paths of their own."
6. Points 1, 2, 4a, 4b, 5, 6 and 16 stay as they are made; point 8 gets the two-line fix; points 10 and 12 change nothing and are
   recorded.

Decided the same day, before the hand-over: the mutation check runs on four machines, one part at a time on each; the boards
with `-n 4`, the PC with `-n 8` through an option (`reviews/2026-12-25-use-of-the-pc/notes.md`).

## Later the same day, for the second part of the block

All as recommended:

1. The configuration error of point 7 holds also for a test to which a hook only gives another node id before the first test, and for
   one that a hook puts in a place that was not its group's. Inside its group a test may change places. Rejected: limits, with which
   such a hook has a later wave run before an earlier one, and with `-n` leaves tests out or runs a module on two workers, without a
   word. The words for the README and the concept document are in 4.1 of the second part. The user saw the sentence of the README
   as "A test that a hook adds, gives another node id or moves out of its group ... is a configuration error as well"; the review
   made it narrower afterwards, since a test may take the node id of another test of its group before the first test, and any node
   id once tests run, and since a new test that a hook adds while tests run is reported only when it starts. "Before the first
   test" takes in the hooks of the run loop for a test that is added or moved (the review's reading). 
   For the node id alone the user decided at about 22:00 that it ends where the run loop begins: from then on the repair knows a
   test whatever its node id is, so such a run is right, and pytest-loop 1.0.13 gives each test another node id right before it
   starts it. Rejected: the error until the first test for the node id too, with which every run of pytest-loop with `--seconds`
   would end with it.
2. Point 11, third part: the statements that pytest-waves tells tests and groups apart by their node ids (README line 63, concept
   §7.1), and that `by="class"` gives a test that another plugin collects without a module its file group (README line 60, concept
   §4.3), stay as they are. Rejected: completing them.
3. Each machine works through its list of the full check by itself; the others are stopped when somebody looks. It changes rules of
   2026-12-12, -14, -15 and -16, which 4.3 of the second part lists, the cores among them (all eight of a board, 16 of the PC's 32
   processors). Rejected: a look by an agent before every part.
4. Four more rules of the full check (asked at about 21:00, after the audit of the script for the four machines had found that they
   change what the plan records as the user's; the end of 4.3 of the second part). The parts with an entry of `scheduler.py` come
   first on each machine and not before all others. An entry whose run took more than twice as long as the shortest control of its
   machine runs once more. While the PC works through its list, no session runs a test there. When more than half of the lines of a
   part are marked, whoever looks stops that machine and reports it. Rejected: leaving the rules as they were.

## In the evening of the same day: two points of item 28 that had been left open

The implementer's own reviews after that of bb9cd80 had found two shapes, made only by a hook of a project, in which 0.2.1 is right and
322bc21 is not. The documents had both as undecided, with a limit as the alternative. The user decided at about 23:25 that both are
repaired and get tests:

1. The result of a collector's report that can be read only once, as a generator: pytest-waves read it before pytest did, so the tests of
   that collector did not run and nothing said so, also in a project that uses nothing of pytest-waves. It is made a list first.
2. A str as the path of a `pytest.File` beside the module of the same path: the run ended with the error for two files with one node id.
   The two are compared as paths.

Rejected for both: a limit. No plugin is known that makes either shape. The review of the repair asks for the same for a relative path
(`blocks/34b8bf6-early-review.txt`, 5.1). That goes a step beyond this decision; the user was told so on 2026-12-27.
