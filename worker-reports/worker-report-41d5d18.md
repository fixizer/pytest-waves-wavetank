The implementer's final report of the full check of stage 8 and of the release of 0.3.0, as its session handed it to the reviewer on 2026-12-31. Nothing is left out.

# The full check of stage 8 and the release of 0.3.0 (2026-12-31)

State: pytest-waves 0.3.0 is released. main is at 41d5d18, which holds the record of the release; the tag v0.3.0 stays on 8655840. Nothing waits for the user, and nothing of 0.4.0 has begun.

## The commits

| Commit | Branch | What |
|---|---|---|
| b61c510 | stage-8-whole-group-selection | The new text of entry 396, five lines of `tests/mutation_check.py`, by blocks/c82f7fd-entry-396.txt |
| f719c97 | stage-8-whole-group-selection | The records of the check in `docs/design/mutation-records/stage-8/` and the report in architecture §7 (step (6)) |
| 92abc7f | stage-8-whole-group-selection | The 45 sentences of blocks/c82f7fd-documents.txt, with what the trials showed |
| 8655840 | release-0.3.0 | "Prepare release 0.3.0": the version in `pyproject.toml` and the heading of the changelog |
| a6d2a10 | record-0.3.0 | Plan §6: what is looked at before main and the tag, and the comparison of the built files |
| 41d5d18 | record-0.3.0 | Plan §8: the record of the release |

After b61c510 nothing in `src/`, `tests/` or the list of the mutation check has changed, so every verdict of the check holds on all six. All of them are on main.

## The full check

- It ran from 2026-12-29 19:21 to 2026-12-31 08:03 KST on the four machines: 1,286 of the 1,287 entries killed on c82f7fd, none survived. Entry 396 was killed on b61c510 by 177 tests, alone with all tests (control: 2,450 passed). By the user's decision of 2026-12-30 the check has passed for b61c510.
- 3.4 of the block: the record and the output of `tests/mutation_records.py` say every phrase that it asks for, word for word.
- The records were searched before their commit. `recordscan.py` reads every kind of line, every `=` in a command line, and looks for tokens, e-mail addresses, addresses and paths of a session or a home; `privscan.py` looks for the addresses and host names of the machines and for the account. 192 files, nothing found; the paths in them are those of the check's own directory and of `/tmp`. `privscan.py` ran once more over the whole difference and the messages before each push. The reviewer read the records and all three commits (2026-12-31, 08:36) and has nothing to change.

## What step (6) changed beyond its block

- "about 34 hours" is "about 37 hours" now, in CLAUDE.md and in plan §6, by what the check took.
- Places of the plan that spoke of the check as still to come say what came, and its figures are in §6 (shares, times, sizes of the records).
- The plan's revision history has an entry on the check, with the user's decision of 2026-12-30.

## The documents (92abc7f)

- The 45 sentences stand word for word. No script and no test found anything in them.
- The five trials, each with pytest 9.2.0, pytest-xdist 3.9.0 and Python 3.15.3 and with 9.0.0, 3.8.0 and 3.11.15: every one shows what its sentence says. "Tried" stands in item 5 with the versions, and in item 28 at (1), (3), (4), (5) and (10). One thing came to light beside it: with `-n 2` the first run with `--sw` can report the test of the later wave as skipped, since its wave is blocked. Item 5 says so.
- The search of CLAUDE.md, step 1: nothing has to change besides what the block names.

## The release commit

- 1.1: from 92abc7f, one commit. It changes `version` and the heading "## Unreleased", which is "## 0.3.0 (2026-12-31)" now, and nothing else. `python -B tests/mutation_list.py b61c510`: `src/` the same, no entry new, gone, changed or renamed, no file of `tests/` that differs. Against c82f7fd it names entry 396 and `tests/mutation_check.py`, as it has to.
- 1.3, with Python 3.15.3, pytest 9.2.0 and pytest-xdist 3.9.0, the versions of CI's job "latest, Python 3.15, ubuntu-latest" for 92abc7f, which are those of the check: the three document scripts passed, and all 2,450 tests, none skipped.
- 1.4, on a copy of the tracked files outside of the checkout:
  - `python -m build` (setuptools 84.2.1) without a warning, `twine check --strict` passed for both files.
  - The wheel in a fresh environment with pytest-xdist: 2,450 passed from the root of the copy and 2,450 from the unpacked sdist, none skipped; the header names waves-0.3.0, and the plugin comes from site-packages.
  - `pip show`: `License-Expression: MIT`, the license file and the entry point `waves = pytest_waves.plugin`.
  - The wheel holds the six modules of `src/pytest_waves/` and its metadata with the license. The sdist holds these modules, all 24 files of `tests/`, `README.md`, `LICENSE`, `MANIFEST.in`, `pyproject.toml` and what setuptools writes. Neither holds anything of `docs/`, a record of the check or bytecode, and every file is that of the commit.
  - The tag check of `release.yml`, by hand with `bash -e`: v0.3.0 passes, v0.2.1 and v0.3.1 fail. No tag was made.
- 1.3 and 1.4 ran twice: as a dry run on a scratch clone with the same files, while CI waited, and on the commit itself before the push, with the same results. The tests ran with workers (`-n 5` and `-n 8`); CI runs them in one process.
- The two files of the last run: `/root/pytest-waves-check/release-0.3.0/`, with their SHA-256 in `SHA256SUMS`.

## CI

| Commit | Run | Result |
|---|---|---|
| b61c510 | [52859805272](https://github.com/fixizer/pytest-waves/actions/runs/52859805272) | all ten jobs passed |
| 92abc7f (with f719c97) | [52862285893](https://github.com/fixizer/pytest-waves/actions/runs/52862285893) | all ten jobs passed |
| 8655840 | [52870617143](https://github.com/fixizer/pytest-waves/actions/runs/52870617143) | all ten jobs passed |
| 8655840 on main | [52874456793](https://github.com/fixizer/pytest-waves/actions/runs/52874456793) | all ten jobs passed |
| v0.3.0, the release workflow | [52874481588](https://github.com/fixizer/pytest-waves/actions/runs/52874481588) | ten test jobs, build and upload passed |
| 41d5d18 (with a6d2a10) | [52879501731](https://github.com/fixizer/pytest-waves/actions/runs/52879501731) | all ten jobs passed |
| 41d5d18 on main | [52882978433](https://github.com/fixizer/pytest-waves/actions/runs/52882978433) | all ten jobs passed |

2,450 tests on Linux and 2,430 on Windows in each job, none skipped. The jobs of the development version ran with pytest-xdist 3.9.1.dev21+ge9e1e421f. The first two runs began at 08:55 KST, up to 43 minutes after their push: GitHub had delays from 07:56 on.

## The release

By blocks/release-0.3.0-publish.txt, with the user's word of 2026-12-31, 09:43 KST. Times in UTC.

| Time | What |
|---|---|
| 00:55:40 | main from 903aef4 to 8655840, by a fast-forward |
| 00:55:52 | The annotated tag v0.3.0 on 8655840 pushed |
| 01:17:48 | Tests and build of the release workflow had passed; the upload waited for the approval |
| 01:26 | The user approved the upload in GitHub |
| 01:26:36 and 01:26:38 | The wheel and the sdist on PyPI |
| 01:29 | The user looked at the page on PyPI |
| 01:29:41 | The GitHub release, with the entry of the changelog and the link to PyPI; it shows as the latest |
| 02:00:49 | main from 8655840 to 41d5d18, by a fast-forward, after the reviewer had confirmed that id |

- Before the approval the files of the workflow were compared with those kept in `/root/pytest-waves-check/release-0.3.0/`: the same names and contents. Only the times differ, and in the sdist the owner and the permissions.
- PyPI has these files: the same SHA-256 (wheel 8b7b269a47f2…, sdist eb32118b2ace…), attestations that verify, and the license, links and description as they should be. In the first look, 14 seconds after the upload, the index did not give the wheel to `pypi-attestations` yet; ten seconds later it did.
- pytest-waves 0.3.0 from PyPI in a fresh environment with pytest-xdist: all 2,450 tests from the tag passed, none skipped.
- No commit for the date was needed: the changelog says 2026-12-31, the day of the upload in UTC.

## What was put off to after 0.3.0

- For the user, together with the start of 0.4.0 (the reviewer puts it to them): whether CLAUDE.md points to the two new steps of plan §6, and whether the script that compares the files goes into the repository.
- For 0.4.0, documents first: subwaves, and the configuration error for another plugin's scheduler.
- What pytest-waves does about `--sw`; tests for the new sentences of the README; the docstring of `_Around` and three comments of the tests (3.2 of the documents block); the limit in `tests/conftest.py` that interrupts only once (4.2 of the block on entry 396).

## What stays on the machines

- On the PC: this report, the notes and outputs of the check and the release below `/root/pytest-waves-check/`, with the two built files in `release-0.3.0/`. The scratch clones and environments of the last two rounds are removed.
- On the PC and on the three boards: the folder of the check, `/root/pytest-waves-machines`, 0.4 to 1.5 GB each, with its Python, its clones and the trials. The next full check can use it. If the space is wanted before, the folder on a board can go as a whole: the records of the check are in the repository. On the PC it also holds the file with the addresses of the boards.
