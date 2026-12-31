Read: F/repo at 6978e8c only. My context also held the older CLAUDE.md of /root/workspace/pytest-waves and a memory index; I took nothing from them.
Everything I made is below F = /root/pytest-waves-review-records/work/fifth/stage9/agents/release2. F/repo is unchanged, nothing was pushed, `gh` was not used.

Places: C:n = CLAUDE.md line n (C:40-43 = preparing 1-4, C:45-55 = publishing 1-6, C:56 = failure). P:n = plan line n. O:n = open items line n. (+n/-n) = characters against the present wording; every quotation was checked against the files.

**Result:** the text answers most of the 34 situations. I had to guess what to do in 4, 6, 16, 22, 28 and 34. The script does what is written in 77 of 81 trials; the other four are corners.

# A. Findings that need a change

**1. Nothing ties the push of the tag to the success of the push of main (read; no push tried).**
- C:48 "Then bring main to the reviewed commit, by its id, as it says there, and right after that push this tag alone." P:209 says the same.
- Main can move between the look and the push (situation 21, a minute later). C:47 "push nothing, stop and report" covers only the looks. Whoever runs both commands in a row starts the workflow for a commit that is not on main, and a pushed tag is not moved.
- C:48: "…, as it says there, and only if that worked push this tag alone." (+3)
- P:209: "Then `git push origin ID:refs/heads/main && git push origin refs/tags/v<version>`: main goes to ID by a fast-forward and, if that worked, this tag alone right after it, so that main does not describe for long a version that nobody can install; `--tags` would push every tag." (+3)

**2. The record of the release (situation 34, at every release; read).**
- C:55 "The commit is reviewed, and main goes to it on the user's word for this release."
- This can mean the word already given in step 1, or a new one. Also missing: the branch it is pushed on, whether its CI has to pass, how main moves.
- Either "Once reviewed, main goes to it as in step 2; the word of step 1 covers this." (-4) or "Once reviewed, main goes to it as in step 2, when the user says so again." (-7)

**3. Open item 15 still has the old order (read).**
- O:259 "on the reviewed commit on main", against C:48, P:209 and O:264 "the tag is made and looked at before main is pushed".
- "on the reviewed commit, so that it records…" (-8)
- O:363 has it too: "`CLAUDE.md` tags only a reviewed commit on main" → "tags only a commit that main goes to" (+1)

**4. The user is told to reject what does not wait yet (read).**
- C:50 "tell the user not to approve and to reject the upload that waits on GitHub"; likewise P:212, and C:51 "in the same way".
- The comparison is made "also while its tests still run" (C:49), and at 23:45 the tests may still run (situation 7). `publish` needs both jobs (release.yml:49), so nothing can be rejected then.
- C:50: "tell the user to reject the upload as soon as GitHub offers it, and report." (-12)
- P:212: "is told to reject the upload as soon as GitHub offers it, and gets a report" (-2)

**5. compare_builds.py:130 uses `os.path.commonprefix`, deprecated in Python 3.15 (ran).**
- On 3.15, the Python of the test environment, a DeprecationWarning is printed whenever contents differ. Not on 3.11 or 3.13.
- With the function removed (simulated), the script ends in a traceback with exit code 1 and never says what differs.
- `byte = 0 if None in pair else sum(1 for _ in itertools.takewhile(lambda two: two[0] == two[1], zip(*pair)))`; `import os.path` can go. Same results in all trials, no warning.

**6. Kept files of another commit (situations 9, 28; read).**
- C:50 names "files of another commit there" as a mistake to put right. P:210 lets files be built again only "when they are gone or damaged". Nothing says to note the commit, and nothing else may lie beside the files (P:194).
- P:210: "when gone, damaged or of another commit, they are built again from the tagged one in the same way" (-1)
- O:267: "Kept files that are gone, damaged or of another commit are built again from the tagged one in the same way" (-6)
- C:43: "and report their place and commit" (-1)

**7. What the word covers (situations 4, 6; read).**
- C:46 "Ask for the word again after a further commit that changes more than the date, and whether they will be there when the release moves to another time."
- Unclear: a word given after a commit that the user may not know of, and "Release today" once the release moves to tomorrow.
- "A word from before a commit that changes more than the date does not count: ask again. Ask whether they will be there when the release moves in time." (0). This settles 4. Whether "today" ends the word is for the owner to decide.

**8. A tag that is already on GitHub (situation 16; read).**
- C:47 and P:208 say only "not to approve its upload". C:50 and O:264 have the upload of a stopped release rejected.
- If the same is meant: "tell the user at once to reject its upload" (-5)

**9. An approval after the stop is not covered (situation 8; read).**
- C:52 "If they have approved it before, compare…" → "If they approved it unasked, compare…" (-4)
- A late one needs a report even with 0, since the date in the changelog is then wrong.

**10. May a failed job run again (situation 22; read)?**
- C:56 says "stop and report". Only P:212 has "a failed job can be run again for 30 days", and only for a rejection.
- C:56: "If the release workflow fails, stop and report: only the user has its jobs run again." (+38)

**11. Step 4 (situations 25, 33; read).**
- C:53 "the files and their hashes" does not say against which files. `SHA256SUMS` of the kept files lies ready, but their hashes always differ, so a newcomer would stop a good release. "the files and the hashes of BUILT" (+7)
- Nor whether step 5 waits for the user's look at the page. If so: "…in a browser, before step 5." (+15)

**12. The plan's history contradicts open item 15 (read).**
- P:84 "to be confirmed by the user; open item 15 lists them, with a point of the script that is undecided", against O:263 "confirmed by the user on 2026-12-31" and O:269 "Decided by the user on 2026-12-31".
- "confirmed by the user the same day; open item 15 lists them, with a point decided then." (-12)

**13. A rule that preparing a release does not mention (read).**
- P:190, the suite on the lowest versions on one's own machine: "Run it on the last commit of a round before its push".
- "Round" is explained nowhere, and P:35 calls a preparation "Release 0.1.0, round 1". C:42-43 do not have this run. The owner has to say whether it applies.

**14. Sentences I read twice, and terms (read).**
- P:193 "a new directory as DIR, at the root of the checkout" reads against "outside of the checkout" just before. → "Run at the root of the checkout, `git archive --format=tar ID | tar -x -C DIR` makes one, with the id of the commit as ID and a new directory as DIR; run below the root, it takes in that directory alone, without an error." (-12)
- P:206 "since the date would be over before the upload, and main would be there without its tag" → "since the date could be over before the upload" (-41)
- P:207 "the commit that the review names": it names two (C:45). → "main is at the commit that the review names for it, ID is ahead, and the branch is at ID." (-1)
- P:208 "in the first heading of a version, since the file begins with `# Changelog`" → "in its first `##` heading" (-50)
- P:209 "The push of main and the tag take ID": the push of the tag does not. → "`git tag` and the push of main take ID, never a branch name." (-5)
- C:47 "or will be before the upload can come (from 22:30 UTC on)" → "or would be before the upload (from 22:30 UTC on)" (-8)
- "The word" is not introduced. C:46: "…are pushed only on the user's word for this release, and when they will be there from…" (+4)
- CLAUDE.md never says who "the user" is (`fixizer`: P:349). C:45 and C:52 speak of two different reviewers.

**15. Script against text, corners (ran); none can stop or pass a normal release.**
- Line 108 "as gzip itself reads it": true for gzip and tar, not for pip. With zero bytes between two gzip parts, pip unpacked the changed tests/conftest.py of the second part, and the script gave 0. `if not data: break` gives 2, also for any other bytes behind the end, which the docstring now leaves out. My builds and the published 0.3.0 have none.
- A directory named SHA256SUMS in KEPT passes, though the docstring says "a file".
- `WHEEL` missing in both wheels while `RECORD` names it: 0.
- "never have the same hashes": with SOURCE_DATE_EPOCH set for both builds the wheels were identical, and the script wrongly said that the same file was given twice (2).

# B. Part 1

Quotations used more than once:
- **[two]** C:46 "only when the user has said so for this release and will be there from about half an hour after the tag until they have approved the upload"; "Ask for what is missing of the two."
- **[word]** C:46, quoted in finding 7
- **[date]** C:47 "when it is over, or will be before the upload can come (from 22:30 UTC on), correct it as above, to the UTC date on which the upload will come, tell the user, and begin again once the new commit has been reviewed; when it is still ahead, tell the user and wait until it begins"
- **[other]** C:47 "When one of the things that it looks at is otherwise, push nothing, stop and report."
- **[again]** C:43 "For every further commit, steps 3 and 4 are done again."; C:45 "have it reviewed, and every further commit as well"
- **[own]** C:50 "With 1 or 2, look first for a mistake of your own…Put it right and run the script again, but never take away a file that the workflow has built."
- **[stop]** C:50 "When that does not lead to 0, stop the release: do not ask for the approval, tell the user not to approve and to reject the upload that waits on GitHub, and report."
- **[time]** C:51 "When that time comes without an approval, also when you have not asked yet, stop the release in the same way."

| No. | What I do | Where | Doubts |
|---|---|---|---|
| 1 | Go on: looks, tag, look at it, `date -u`, main, tag, tell the user not to approve yet; compare after `build`; ask after the tests | C:43 "every job that is not of the development version has to pass"; P:199 "it does not hold a release back"; [two] | Not said whether to tell the user of the failed job; I would |
| 2 | Push nothing. Date to tomorrow, tell the user, scripts, pytest, CI, packaging checks, review; after 00:00 all looks | [date]; P:206 "Between 22:30 and 24:00 UTC neither main nor the tag is pushed"; [again] | [word] says to ask about being there; "all night" seems to answer it |
| 3 | Tell the user, wait for 00:00, then all looks | [date], last part | Not said whether the other looks may come before midnight; I make them after |
| 4 | Scripts, pytest, branch, CI, packaging checks for that commit, then its review; ask whether they will be there | [again]; [two] | Does the word hold for a commit they may not know? I ask again (finding 7) |
| 5 | Push nothing; ask for the word and whether they will be there | [two]; C:45 "names the commit that the review confirms and the one at which main is" | May I look meanwhile? "Then go through": I wait |
| 6 | No push today. Ask about tomorrow; date to tomorrow, checks, review; tag from about 11:30 | [two]; C:45 "correct the date before main and the tag are pushed"; [word] | Does "today" hold tomorrow (finding 7)? Noon in which time zone? |
| 7 | Stop at 23:45: do not ask, tell not to approve and to reject, report | [time]; [stop] | Nothing waits yet at 23:45 (finding 4). How a stopped release goes on is not said |
| 8 | Stop, in the same way | [time]; [stop] | A later approval (finding 9) |
| 9 | Check KEPT, its commit, RUN and DIR; put right, run again; if still 1, stop | [own]; [stop] | How to see the commit of KEPT; I build again (finding 6) |
| 10 | New copy of the tagged commit, build, twine check, compare | P:210 "they are built again from the tagged commit in the same way" | With the test runs too? I leave them out |
| 11 | Stop and report; no packaging checks | C:43 "otherwise stop and report" | Run the job again? Not said; I do not |
| 12 | Date to today, tell the user, checks, review, all looks; no new word | [date]; [again]; [word] | Whether "all morning" covers the later time; I ask |
| 13 | Right path, run again | [own] | none |
| 14 | Stop | [stop] | none (a damaged kept file would be built again, P:210) |
| 15 | Push nothing, stop, report; later a further commit, its review, the word again | P:208 "`git show ID:pyproject.toml` has the version"; [other]; [word] | none |
| 16 | Tell the user at once not to approve; push nothing, leave the tag, report | C:47 "tell the user at once not to approve its upload"; C:56 | Reject as well (finding 8)? |
| 17 | Exit 1. DIR was new: stop, take nothing away. It was not: download anew | P:212 "something stands beside the two files of the workflow"; [own]; [stop] | none |
| 18 | Exit 2. Take the third archive out of KEPT, run again | C:50 "a file too many in KEPT"; P:194 "and nothing else" | none |
| 19 | Exit 2. Download into another new directory, run again | C:50 "a missing file"; P:210 "a new empty directory" | none |
| 20 | Push nothing, make no tag; date to tomorrow, as in 2 | P:206; C:48 "when it is 22:30 UTC by then, it is deleted and step 1 begins again with the date" | By the letter the tag is made only to be deleted; I skip it |
| 21 | Push nothing, stop, report | P:207 "main is at the commit that the review names"; [other] | How to go on is not said; I guess: that commit goes into the branch, then [again] |
| 22 | Stop, report, leave the tag | C:56 "If the release workflow fails, stop and report." | Running the job again (finding 10); I propose it |
| 23 | Compare at once; 0: step 4, otherwise report | C:52 "with 0 go on with step 4, otherwise stop and report" | none |
| 24 | Scripts, pytest, CI, packaging checks again; new files into KEPT; tell the user; review; looks | [again] | That the old files of the same names leave KEPT is not said |
| 25 | See the list below | C:53-55 | Findings 2 and 11; how to check attestations: only the tool's name (P:355) |
| 26 | `git tag -d`, make it with `-a`, look, `date -u`, go on | P:209 "a wrong one is deleted with `git tag -d v<version>` and made again" | none |
| 27 | Delete the tag, push nothing, date to tomorrow, tell the user, checks, review, ask whether they will be there | P:209 "from 22:30 UTC on the tag is deleted, nothing is pushed"; [word] | none |
| 28 | Put the files of the tagged commit into KEPT, building them again if needed; run again | C:50 "files of another commit there" | P:210 only for "gone or damaged" (finding 6) |
| 29 | Download into a new empty directory, leave the old one, run again | C:50 "a BUILT that was not new and empty before the download" | none |
| 30 | Ask for the word again, then the looks | [word] | none |
| 31 | No new word; all looks; if the release moved to another day, ask whether they will be there | [word]; P:206 "all of this begins again" | none |
| 32 | Wait some minutes, try again; no GitHub release before | C:53 "PyPI can take some minutes to show a new version, so try again first" | How long; P:365: 0.2.1 was missing after 1.5 minutes |
| 33 | Make sure I compared with BUILT, not KEPT; stop and report before step 5 | C:53 "stop and report before step 5"; C:56 "needs a new version" | Finding 11 |
| 34 | Review, then main | C:55 | Branch, CI, how main moves, new word or not. I push the branch, wait for CI and review, and ask (finding 2) |

Situation 25, in order:
1. Wait until `publish` has ended well; otherwise C:56.
2. Step 4: `pytest-waves==0.4.0` and pytest-xdist from PyPI in a fresh environment, `python -m pytest` at the tag; files, hashes, attestations, license, links and description through the APIs; the user looks at the page.
3. Step 5: `gh release create v0.4.0 --verify-tag --title "pytest-waves 0.4.0" --notes-file <notes>`, then `gh release list --json tagName,isLatest`.
4. Step 6: record in section 8 of the plan, three document scripts, commit, review, main.

# C. Part 2, what I ran (Python 3.15.2, build 1.6.1, twine 7.0.0, setuptools 84.2.1)

**Copy and build**, from a trial commit "0.4.0" in F/clone:
- `git archive --format=tar ID | tar -x -C DIR`: 245 files, the same list as the commit. DIR has to be made first, otherwise tar ends with 2. Run in docs/design it takes that directory alone (205 files), without an error, as P:193 says.
- `python -m build` and `twine check --strict dist/*`: both files passed. The three document scripts passed.
- Wheel in a fresh environment: `pip show` and the header of the run are as in P:195-196. Only tests/test_registration.py was run, from the copy and from the sdist (4 passed each); the same with the published 0.3.0 at its tag.
- The workflow's tag check passes for v0.4.0 and fails for v0.3.0 and 0.4.0.

**Comparison**, `python -I docs/design/compare_builds.py KEPT BUILT`:

| BUILT or KEPT | Exit code |
|---|---|
| copy under umask 077; git checkout under 022 and under 077 | 0 |
| one byte of plugin.py changed | 1, names the file in both archives |
| published 0.3.0 against my build of 8655840 | 0 |
| the same against 41d5d18 (only documents changed) | 0 |
| the same against 92abc7f | 1 |
| built with setuptools 77.0.1, 78.1.1, 80.9.0, 82.0.0, 83.0.0 | 0, only `Generator` and its line differ |
| built with Python 3.11 | 0 |
| a file in tests/ that is in no commit | 1, as P:193 says |
| every file executable (chmod, as on a drive without Unix modes) | 1; the list of own mistakes does not name it |

**Faults:** 81 cases (3 controls) in wheel, sdist and directories, and 5 with wrong paths; 4 not as written (finding 15).
- 1, for example: changed bytes, members too many, missing or twice, links, a pipe, executable bits, another builder, `RECORD` not following, other file names, anything beside the files in BUILT.
- 2, for example: cut-off or damaged files, a missing file, a third archive in KEPT, the same directory twice.
- Script F/scripts/faults.py, output F/faults.log.

**Tag**, in F/tagclone with a local bare clone as origin:
- `git tag -a`, `git cat-file tag` (shows ID, `fixizer`, the message) and `git tag -d` work as written.
- On a tag that is not annotated, `git cat-file tag` ends with 128 ("bad file").
- The `git ls-remote`, `git show`, `git var` and `git tag -l` looks give what P:207-208 say.

# D. Not checked

- Everything on GitHub: the `gh` commands, a download while the tests run, approving, rejecting, running a job again.
- Any push, also a refused one.
- The full test suite and the full packaging test runs.
- Attestations and the rendered description.
- The "98 trials" and "61 changes" of P:214.
- Whether the mutation check allows a 0.4.0.
- Windows.

