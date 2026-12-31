F = /root/pytest-waves-review-records/work/fifth/stage9/agents/release. C:n = line n of F/repo/CLAUDE.md, P:n = the plan document, O:n = the open items list, S:n = docs/design/compare_builds.py, all at 5825c89. "(ran)" marks what I ran. Everything else I only read.

## In short
- **Packaging checks:** they can be done as written. 2,450 tests passed in both runs, none skipped.
- **compare_builds.py:** the exit code was right in every trial. One message is faulty (C1).
- **The 25 situations:**
  - 15 lead to one next step.
  - 2, 4, 5, 6, 21, 22 and 25 leave something to guess.
  - 20 has two answers.
  - In 16 and 23 the text is silent on what matters most.

# 1. Findings (part 3 included)

## A. A wrong upload, or main without its tag

**A1. The tag is on GitHub already (16).**
- Text: P:206 "`git tag -l v<version>` prints nothing, and neither does `git ls-remote origin refs/tags/v<version>`". Otherwise C:45 "push nothing, stop and report".
- Fails: "pushing a tag `v<version>` starts `.github/workflows/release.yml`" (P:196), and GitHub offers the approval "as soon as the tests and the build have passed" (C:46). The user has just said "go ahead" and may approve files that nobody compared.
- Wording (P:206 and C:45): "A tag that is on GitHub already has started the release workflow, which offers the user the approval: tell the user not to approve it."

**A2. The upload was approved before it was asked for (23).**
- Text: only C:47 "approves the upload only when asked".
- Fails: nothing says whether to compare afterwards, or how to go on.
- Wording (end of C:47): "If the upload was approved before you asked for it, compare the files all the same, at once. With exit code 0 go on with step 4; otherwise stop and report. What is uploaded stays, so a fix needs a new version."

**A3. 22:30 passes during the checks before the tag (20).**
- Text: C:45 "When all are in order, bring main to the reviewed commit", against P:204 "Between 22:30 and 24:00 UTC neither main nor the tag is pushed".
- Fails: the date is the second check and the push comes after the last. `date -u +%F` shows no time (ran). With CLAUDE.md alone I would push at 22:35.
- Wording: C:45 "When all are in order and it is before 22:30 UTC, bring main …"; P:204 "The time is looked at once more right before main is pushed, with `date -u`."

**A4. The tag is checked only after main is out.**
- Text: P:202 "so this is looked at first, and when one of these is otherwise, nothing is pushed", against P:207 "Then main goes to ID by a fast-forward". Only then is the tag made and looked at.
- Fails: if the tag is wrong (made without `-a`, `git cat-file tag` ends with 128, ran), main is already pushed. By C:51 "A tag is not moved, deleted or recreated without a decision", so I may not remake even my local tag.
- Wording (P:207, C:46): "The tag is made and looked at before main is pushed. It is in the clone alone until then, so one that is wrong is deleted there and made again. Then main and the tag are pushed, one right after the other."

**A5. After a stop the upload stays on offer (7, 8, 9, 14, 17).**
- Text: C:47 "tell the user not to approve, stop and report".
- Fails: the job goes on waiting (general knowledge of GitHub, not tried), so a later click still uploads. Nothing says what becomes of it, or of main, which names a version that is not on PyPI.
- Wording, if the user agrees: "… and ask the user to reject the waiting upload on GitHub."

## B. A newcomer is stuck, or a good release stops

**B1. Who reviews, and where the result is (4, 5, 21).**
- Text: C:39 "from the last reviewed commit that goes into it", C:45 "have it reviewed", P:205 "main is where the review found it".
- Fails: I found nothing that says who reviews a release commit or where the result stands. Review records are in another repository, of which P:98 says "no script, test or procedure needs it", yet P:205 needs it. The "required reviewer" in C:47 is a different role, the user.
- Wording: C:45 "The review is made by [the user decides whom]. Its report gives the id of the commit that it confirms and that of main."; P:205 "main is at the commit that the report of the review gives".

**B2. The user's word and presence (2, 4, 5, 6, 12).**
- Text: C:45 "only when the user has said so for this release and will be there from about half an hour after the tag until they have approved the upload".
- Fails: it does not say to ask when one is missing, whether a word given before a further commit still holds, or whether "today" holds for tomorrow.
- Wording (the user decides the second sentence): "If one of the two is missing, ask for it. A word holds for the release, also when a commit comes after it. Then ask again when the user will be there."

**B3. The directory for the commands of section 6 (ran).**
- Text: P:172 "The commands below are written to be run from that directory" (docs/design), against the commands in P:191 and P:208.
- Fails: from docs/design, `git archive … | tar …` ends with 0 but gives 205 of 245 files, and the build then fails. The comparison script is not found.
- Wording (P:172): "The commands of these scripts that stand below without a path are written to be run from that directory, all others from the root of the checkout."

**B4. Exit code 1 through my own mistake (9, 17).**
- Text: C:47 lets me put right only a 2, "as for a wrong path or a missing file".
- Fails: a wrong path that exists and holds another commit's files gives 1 (ran). So would a surplus file left in a download directory that was not empty. By the text I would stop a good release after its tag.
- Wording (C:47, P:210): "With 1, look first whether KEPT has the files of the tagged commit and whether BUILT was new and empty before the download. If not, put that right and run it again. Otherwise …"

**B5. Where the release record goes (25).**
- Text: C:50 "Record the release in section 8 of the plan document".
- Fails: the branch, the review and whose word pushes it are not said. For 0.3.0 it was a commit on top of the release commit (41d5d18), with an entry in the plan's revision history that C:50 does not name.
- Wording: "… in a commit on main, with an entry in the revision history. [The user decides who reviews it and on whose word it is pushed.]"

**B6. The full mutation check.**
- Text: P:216, for stage 8, "it runs once on the stage's branch, after the review of the stage and before the branch reaches main". C:39 and C:45 take main to a commit that may bring a stage's code.
- Fails: "When releasing" never asks for the check. The message of 8655840 shows it was looked at for 0.3.0.
- Wording (C:39): "The full mutation check has passed for the code that goes into it (section 6 of the plan document). `python -B tests/mutation_list.py COMMIT` helps to tell whether its verdicts hold on the release commit."

**B7. The run on the lowest versions.**
- Text: P:188 "Run it on the last commit of a round before its push". C:42-43 name only the three scripts and `python -m pytest` before the push.
- Fails: I found no explanation of "round", so I cannot tell whether a release commit counts.
- Wording (P:188, the user decides): "also for the commit of a release", or "not for the commit of a release, whose CI runs these versions".

**B8. A job that fails for an outside reason (22).**
- Text: C:51 "If the release workflow fails, stop and report."
- Fails: running a job again, which leaves the tag alone, is not mentioned.
- Wording: "A job that failed for a reason outside of the project, such as PyPI not being reachable, may be run again on the user's word. The tag stays."

**B9. The check after the upload (25).**
- Text: C:48 does not say what to do if this check fails; C:49 goes on to the GitHub release.
- Fails: PyPI can also lag. P:363 records it still naming 0.2.0 a minute and a half after the upload of 0.2.1.
- Wording (C:48): "PyPI can take a few minutes to show a new version, so try again first. If something is otherwise then, stop and report before step 5."

## C. The script

**C1. A message can show the same text on both sides (ran).**
- S:123 prints the first 100 bytes of the line that differs. I changed byte 300 (counted from 0) of README line 43. Both sides then read the same, up to "may be selected only whole: ". The exit code is right (1).
- 40 of the README's 129 lines are longer than 100 bytes.
- Proposed for `first_difference`, tried in F/scripts/compare_builds_proposed.py (the exit codes of my 27 trials stay the same):
```python
    byte = 0
    if None not in pair:
        byte = next(byte for byte, (a, b) in enumerate(itertools.zip_longest(*pair)) if a != b)
    kept, built = ("no such line" if line is None else repr(line[max(byte - 40, 0):byte + 60]) for line in pair)
    return f"first in line {number} at byte {byte + 1}, {kept} in the kept file and {built} in the built one"
```

**C2. The output does not say which directory it took as KEPT (ran).**
- With the two swapped and a second wheel in the workflow's directory, it ends with 2, not 1. C:47 then says "put that right". Without that wheel it ends with 0, though the workflow would still upload it.
- Proposed: S:222 prints `{side}: ` before the path, and P:210 adds "Nothing is taken out of the directory of the workflow's files."

**C3. Differences between script, docstring and P:209-212.** All else agrees.
1. P:209 says "The script names in its docstring what it does not look at." The docstring leaves out that a wrong hash in the line of `WHEEL` in `RECORD` passes with 0 (ran; the undecided point of O:269).
2. The docstring allows "a file SHA256SUMS" beside the kept files. The script also accepts a directory of that name (ran). Section 6 never mentions the name, and no step makes the file. Wording for P:192: "A file SHA256SUMS with their hashes may lie beside them."
3. A wrong number of arguments also gives 2 (ran with none). The docstring does not say so.
4. P:210's reasons for 2 leave out anything beside the kept files. The docstring and P:212 have it.
5. P:209 says "but not the executable bit of a file". 755 against 744 passes as "who may read and write" (ran). The docstring explains this, P:209 does not.
6. Only the docstring says "2 goes before 1".

**C4. The trials cannot be repeated.** P:212 says "The 98 trials noticed each of 61 changes that break one rule of the script." Neither the trials nor the files of 0.3.0 are in the repository, so nobody can repeat them after a change such as C1.

## D. Small points
- C:45 "correct the date before pushing the tag" (also O:258), but main is pushed before the tag. Better: "before main and the tag are pushed".
- C:47 "Wait for the tests and checks of the release workflow, and compare", against P:208 "When the job `build` has passed, also while the tests still run". Take P:208 into C:47.
- C:43 keeps the files "until the upload"; P:208 "until then", which is before the user is asked.
- `RUN` is CI's run in P:203 and the release workflow's in P:208. Neither line says so, or how to find it.
- P:204 "both give the date in the heading of the changelog": which clock counts if they differ? Suggest GitHub's.
- P:206 "the noreply address" is not given. `git log -1 --format=%ce` shows it.
- C:43 "name their place in the report": which report, and to whom?
- P:208 "when they are gone by then" says nothing of damaged files, or whether "in the same way" includes the test runs.
- What counts as passed for the packaging checks stands far below, in P:227. P:193 should point to it.
- The packaging checks do not look at the version (15). Add to P:192: "The names of the two files have the new version."
- P:352 lists what is recorded without the GitHub release; C:50 names it.
- C:48 "as section 8 of the plan document records for 0.1.0": that record gives results, not addresses or commands.

# 2. Part 1

| # | What I do next | Where the text says so | Doubts |
|---|---|---|---|
| 1 | Checks of P:203-206, main to ID, tag, push it. Tell the user not to approve before I ask. Download and compare once `build` has passed. Ask when the tests are done (about 01:40). | C:43 "every job that is not of the development version has to pass"; P:203; C:45 | None |
| 2 | Push nothing. Correct the date to tomorrow's; steps 3 and 4 for that commit; review; after 00:00 all checks again. | C:45 "will be before the upload can come (from 22:30 UTC on), correct it as above"; P:204 | Not said that I tell the user (I would). Does "now" still hold, and how long is "all night"? (B2) |
| 3 | Tell the user, wait for 00:00, then all checks, main, tag. Ask at about 00:35. | C:45 "when it is still ahead, tell the user and wait until it begins" | None |
| 4 | Main and tag wait. Steps 3 and 4 for the new commit, then its review, then the checks. | C:43 "For every further commit, steps 3 and 4 are done again."; C:45 "have it reviewed, and every further commit as well" | Presence is not stated, and the word came before the review. I would ask again (B2). |
| 5 | Push nothing. Say all is ready; ask for the word and the time of presence. | C:45 "only when the user has said so for this release and will be there" | Asking is my guess. Is this sentence the review's result? (B1) |
| 6 | No main or tag today. Correct the date to tomorrow's, steps 3 and 4, review. All checks once the user is back. | C:45 "will be there from about half an hour after the tag"; "If the release will happen on a later UTC date than the changelog says, correct the date" | Does "today" hold for tomorrow? Literally I could tag half an hour before noon. I would wait and ask. |
| 7 | Do not ask. Already at 23:45: tell the user not to approve, stop, report. Tag and main stay. | C:47 "also when you have not asked yet, do not ask any more"; C:51 | A5 |
| 8 | The same. | C:47 "When that time comes without an approval" | A5 |
| 9 | Do not ask; tell the user not to approve; stop; report the script's lines. | C:47 "With 1, or with a 2 that cannot be put right" | B4 |
| 10 | Build again from the tagged commit in a new copy, not below /tmp; twine; compare with that. | P:208 "they are built again from the tagged commit in the same way" | Only the plan says so. I take it as build and twine, without the test runs. |
| 11 | Stop and report. No packaging checks. A fix is a further commit: steps 3 and 4, review. | C:43 "otherwise stop and report" | Not said whether I may look for the cause or run the job again. |
| 12 | Correct the date to today's without waiting for an answer; steps 3 and 4; review; all checks again. | C:45 "Only the date needs no answer" | About an hour passes before the review (13 min tests, up to 24 min CI, 26 min packaging checks), so I ask for presence again. |
| 13 | Correct the path, run again. | C:47 "put that right and run it again" | None (ran: the message names the path) |
| 14 | Do not ask; tell the user not to approve; stop and report. | C:47 "a 2 that cannot be put right" | Not said whether a rebuild of damaged kept files or a new download counts as putting right. I would try both first. |
| 15 | Push nothing, stop and report. The fix is a further commit. | P:206 "`git show ID:pyproject.toml` has the version"; C:45 | None |
| 16 | Push nothing, stop and report; leave the tag. | P:206; C:45; C:51 | A1. I would guess: tell the user at once not to approve. |
| 17 | Exit code 1 (ran): do not ask; tell the user not to approve; stop; report. | P:210 "something stands beside the two files of the workflow, which uploads all that its artifact holds" | No way back if my directory was not empty (B4) |
| 18 | Exit code 2 (ran): move the third file out of KEPT, run again. | C:47; S:41-42 | How to tell the surplus file if the versions are the same is not said. |
| 19 | Exit code 2 (ran): download into another new directory, compare. | C:47 "a missing file"; P:208 "with a new empty directory outside of the checkout as DIR" | None |
| 20 | Push nothing, then as in 2. | P:204 "neither main nor the tag is pushed" | C:45 "When all are in order, bring main" says otherwise (A3). |
| 21 | Push nothing, stop and report. | P:205 "main is where the review found it, with ID ahead of it" | B1. How the other commit gets in is not said. |
| 22 | Stop and report; leave the tag; suggest running the job again. | C:51 "If the release workflow fails, stop and report." | B8. I would not run it without a word. |
| 23 | No text. Guess: tell the user, compare at once; with 0 go to step 4, otherwise stop and report. | Only C:51 "so a fix to an uploaded file needs a new version" | A2 |
| 24 | Steps 3 and 4 for the new commit, packaging checks included. Keep its files in a directory of their own and name it. Review, then the checks. | C:43 "For every further commit"; C:45 "that is a commit to review" | What becomes of the first two files is not said. The script cannot tell the pairs apart: the changelog is in neither archive (ran). |
| 25 | See below. | C:47-51, C:58-61 | B5, B9 |

**25, in order:**
1. Wait for the job `publish`. If it fails, stop and report.
2. Install `pytest-waves==0.4.0` from PyPI with pytest-xdist in a fresh environment; run `python -m pytest` from the repository at the tag.
3. Through PyPI's APIs: files and hashes, attestations, license, links, description with readme_renderer.
4. The user looks at the PyPI page.
5. `gh release create v0.4.0 --verify-tag …` with the changelog entry and the PyPI link; check that it is the latest.
6. Record the release in section 8; run the three document scripts; commit.

# 3. Part 2 (all ran)

TMPDIR was F/tmp, umask 022 unless stated. Logs are in F/logs, my scripts in F/scripts.

| Command | Usable as written? | Result |
|---|---|---|
| `git archive --format=tar ID \| tar -x -C DIR` | Yes, from the root, after `mkdir DIR` (otherwise tar exits 2) | 245 files, same as the checkout |
| `pip install -e . pytest-xdist` | After making and activating a venv; this machine has no `python` outside one | pytest 9.2.0, pytest-xdist 3.9.0, Python 3.15.2 (P:177 names 3.15.3) |
| install `build`, `twine` | No command given: `python -m pip install build twine` | build 1.6.1, twine 7.0.0 |
| `python -m build` | Yes | exit 0, setuptools 84.2.1 |
| `python -m twine check --strict dist/*` | Yes | both PASSED |
| wheel into a fresh environment | No command given: `python3.15 -m venv`, then `pip install dist/*.whl pytest-xdist` (I named the file) | the package comes from site-packages |
| `python -m pytest`, root of the copy | Yes | **2,450 passed in 801 s**, none skipped; header `waves-0.3.0` |
| `python -m pip show --verbose --files pytest-waves` | Yes | MIT, license file and entry point are there |
| `python -m pytest`, unpacked sdist | Added `tar -xzf … -C` a new directory | **2,450 passed in 786 s**, none skipped |

**Comparisons**
- **Second copy, umask 077:** exit code 0. It lists the times and the modes (644 and 600, 755 and 700).
- **Third copy, one byte changed in `src/pytest_waves/state.py`:** exit code 1. It names the file in the wheel and in the sdist, and its line in `RECORD`, with both texts.
- **27 changed archives and directories of my own:** all gave the exit code that P:212 or the docstring leads to expect, or the undecided 0 of O:269.
- **A stray file below `tests/`:** exit code 1, as P:191 says.

**Do the messages tell you what to do?** They say what is wrong and what the code means. That is enough for a wrong path, a missing file or a surplus one, but not for a change far into a long line (C1). They never give the next step; for that one needs C:47.

Also ran: the three document scripts pass. The local git checks of P:206-207 work in a scratch clone without a remote.

# 4. Not checked
- Everything on GitHub (`gh`, `git ls-remote`, pushes, the workflows, waiting or rejected uploads) and step 4 on PyPI.
- The 98 trials, the files of 0.3.0, and the run on the lowest versions (P:188).
- Other Python versions, Windows, and a user other than root (as root, tar keeps the archive's modes).
- P:230-319, how the full mutation check runs: I only searched them for statements about releases.

**Written outside F:** my first pip and build runs used the shared cache /root/.cache/pip, and `python -m zipfile` left one bytecode file in uv's Python 3.15.2. I noticed late, used F/pip-cache for the last build, and deleted nothing there, since others use that cache. In F, the clone has an ignored `src/pytest_waves.egg-info`, and F/git-trial has two trial tags.

