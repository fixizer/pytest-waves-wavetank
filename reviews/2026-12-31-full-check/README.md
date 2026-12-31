# The full check of c82f7fd and the commits after it: the review (2026-12-31)

The check of stage 8 ran on c82f7fd on the PC and three boards from 2026-12-29 19:21 to 2026-12-31 08:03 KST and killed
1,286 of its 1,287 entries. Entry 396, at which part 57 hung, got another text in b61c510 and was killed there, alone with
all tests. By the user's decision of 2026-12-30 the check is closed by hand and has passed for b61c510.

The implementer pushed three commits on `stage-8-whole-group-selection`: b61c510 (entry 396), f719c97 (the records and the
report) and 92abc7f (`blocks/c82f7fd-documents.txt`). Nothing has to change in any of them.

## The records

* `tools/raw5.py`, a reader that shares no code with `tests/mutation_records.py`, over all 189 records: 1,293 lines of
  entries, all "killed"; 396 alone has none. Every deviation from the picture of a quiet part has its explanation: part 57,
  which was cut off, and the entries that took more than twice as long as a control, of which the five that the rule names ran
  once more (`raw5.txt`). `tools/seed5.py` puts faults into a clean record, and the reader tells each of them.
* `tests/mutation_records.py` in a clone of c82f7fd gives the committed output again, but for the paths, and over the record
  of b61c510 beside part 1/184 what the block for entry 396 asks for.
* The committed records are those of the machines byte for byte. They hold no address, no host name, no name of another
  account, no token and no path of a session.
* Every figure of the report (architecture, section 7) and of section 6 of the plan was computed again from the records.

## How the entries die

* The tests that the records list for the 1,284 entries of the parts, at most four for each, ran once more with short
  tracebacks (`tools/how5.py`, read by `tools/kinds5.py`; `kinds.txt`). 1,160 entries die by an assertion of a test alone, 40 by
  one beside an internal error of the changed code, 84 by internal errors alone.
* Of these 84, the names of 44 say that the change makes the run end so. At most others it is what the rule keeps from
  happening: a file of the channel that is not written, a hook that pytest-xdist does not have, a wave that never starts.
  For twelve the listed tests could not tell whether the rule itself is noticed, so all tests ran under them
  (`tools/all5.py`; `twelve.txt`): each has at least one test that fails by an
  assertion on what the run did or said. For one of them (630, "two objects of what a hook gives of a module in the report of its directory
  taken for two") that showed only with another form of the change, since the form of the list crashes in every one of its 64 tests.
* All 142 entries that one test alone notices were noticed by it five times of five (`tools/singles5.py`), and each of these
  tests passed five times without a change.
* Entry 396 with its new text: `test_collector_that_pytest_collected_is_not_collected_again` failed five times of five, and
  passed five times without the change.
* The records and the reviewer's own sweep of the same code name no two different tests for an entry that one test alone
  notices (`tools/compare5.py`).

## The documents

* README.md and CHANGELOG.md of 92abc7f are what the block asks for. In the open items the implementer added which statements
  were tried, and that the sentence on another plugin's scheduler is the user's decision. The script of its five trials gave the same
  in three environments of the review: pytest 9.2.0 with pytest-xdist 3.9.0, pytest 9.0.0 with 3.8.0, and the development version
  of pytest-xdist.
* The sentence of the changelog on pyfakefs, tried with version 6.3.2 (`tools/fakefs.py`; `fakefs.txt`): with `-n 2`, Python 3.15
  and the usual capture the run hangs, where pytest alone and 0.2.1 end with exit code 1.
* README.md rendered with readme_renderer, as PyPI does: eight headings, and no Markdown left in the text.
* The tests of 0.2.1 against the code of this release: with the code of 92abc7f 248 of the 259 pass. Eight of the other eleven expect
  "group 'chain'" where the plan and the reason of a stop now say "named group 'chain'", which the changelog tells. Three look
  inside: one replaces `os.replace`, which pytest-waves now keeps from its import, and two call an inner class without its new argument.

## The commit that prepares 0.3.0

8655840 on `release-0.3.0` changes the version and the heading "## 0.3.0 (2026-12-31)", nothing else. `src/`, the tests and the
list of the mutation check are those of b61c510 (`tests/mutation_list.py`), so every verdict of the check holds on it.

* All 2,450 tests passed with the latest versions (Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0) and with the lowest (3.11.15, 9.0.0,
  3.8.0), none skipped, and the three document scripts passed. The plugin came from `src/` of the commit.
* The sdist and the wheel built once more hold the same files with the same bytes as those that the implementer keeps
  (`tools/cmpdist.py`): nothing of `docs/`, no record of the check, no bytecode. The description in the wheel is README.md, and
  the metadata beside it are those of 0.2.1 on PyPI but for the version.
* CI: run 52870617143, all ten jobs: 2,450 passed in each of the seven on Linux and 2,430 in each of the three on Windows.

## The release of 0.3.0

The user gave the word on 2026-12-31 at 09:39 KST, and the implementer followed `blocks/release-0.3.0-publish.txt`. Each step was read on GitHub and on
PyPI by the review itself.

* `main` and the tag (`tools/checktag.sh`): `main` went forward from 903aef4 to 8655840, 46 commits without a merge, all by `fixizer`. The tag `v0.3.0` is
  annotated, stands on 8655840 and says "pytest-waves 0.3.0".
* The files that the release workflow built, run 52874481588 (`tools/checkdist.sh`): the same names and the same contents as the reviewer's own build. In
  the sdist the owner and the permissions differ.
* The wheel that the workflow built, before the upload: installed in a fresh environment (Python 3.14.11, pytest 9.2.0, pytest-xdist 3.9.0) it has the
  files of `src/` at the tag, and all 2,450 tests of the tag passed with it. The sdist, installed with Python 3.12.16, gives the same files.
* The upload: approved by the user in GitHub, 01:26:36 (wheel) and 01:26:38 UTC (sdist) on 2026-12-31. Through PyPI's APIs (`tools/checkpypi.py`): 0.3.0 is the
  latest version, both files have the SHA-256 of the workflow's artifact, their attestations name this repository, `release.yml` and the environment `pypi`,
  the metadata are right, and the description is README.md. pypi-attestations 0.0.32 verified both signatures. Rendered with readme_renderer it has its
  title, its seven sections and no Markdown left.
* The release from PyPI: installed with pytest-xdist in a fresh environment (Python 3.14.11, pytest 9.2.0, pytest-xdist 3.9.0), with the tests of a clone of the
  tag (`tools/fresh.sh`): 2,450 passed, none skipped, and the installed plugin is `src/` of the tag.
* The GitHub release: published at 01:29:41 UTC, after the user had looked at the page on PyPI in a browser. It is the latest one, and its notes are the whole
  entry of 0.3.0 and the link to PyPI (`tools/checkrelease.py`).
* The record: a6d2a10 (section 6 of the plan: what is looked at before `main` and the tag, and the comparison of the files) and 41d5d18 (section 8: the
  release), on `record-0.3.0`. Every id, run, time, hash, version and number in them was compared with GitHub, PyPI and the logs of CI, and the three document
  scripts passed on each. Nothing had to change.

## What is here

* `raw5.txt`, `kinds.txt`, `twelve.txt`, `fakefs.txt`: the outputs named above. Paths of the reviewer's machine are shortened.
* `tools/`: `raw5.py` with its trials `seed5.py` and `synth5.py`; `compare5.py`; `how5.py`, `kinds5.py`, `singles5.py`, `all5.py`, `twelve5.py` and
  `one396.py`, which run tests; `worddiff.py` for the changed words of a commit in documents with long lines; `fakefs.py`; `render.py` for the README as
  PyPI shows it. `singles5.py` counts the "FAILED" lines of the inner runs as well, since it asks for tracebacks: 72 of the 142 entries were counted anew
  from its outputs.
* `tools/` for a release: `checktag.sh`, `checkdist.sh` with `cmpdist.py`, `watchci.sh`, `checkpypi.py`, `fresh.sh` and `checkrelease.py`. The last four take
  the version or the run as an argument. `checktag.sh` has the commit and the tag in it, `checkpypi.py` the date.
