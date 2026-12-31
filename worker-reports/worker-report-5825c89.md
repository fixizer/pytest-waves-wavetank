The implementer's report on bba569b, a8e6aee and 5825c89, the documents of 0.4.0, as the user relayed it to the reviewer on 2026-12-31. Its notes from the work before the report are left out.

The three commits with the documents of 0.4.0 are pushed on `stage-9-subwaves`; main is still at 41d5d18. The three document scripts and all 2,450 tests pass on each commit. CI passed on the first two. The run on the third is still going, and I will tell you how it ends.

After the push I found a few incomplete lists of sections. For example, concept §5.4 does not name §5.3 among the sections with configuration errors. No rule is affected. The fix is ready but not committed (see the end).

## What changed
- **bba569b, release procedure:** `CLAUDE.md` has the text of 2.1 word for word. `docs/design/compare_builds.py` is new, and the plan and open item 15 follow.
- **a8e6aee, error for another plugin's scheduler:** open item 29, with the README, concept, architecture and plan.
- **5825c89, subwaves:** open item 30 (stage 9), in the same documents, and a new check in `verify_interface.py`.

After the review, main can go to bba569b alone if you say so. The other two wait for their code.

## To confirm: release procedure (open item 15)
1. **Text of `CLAUDE.md`.** These points are new:
   - CI has to pass on a release branch before the packaging checks.
   - Main and the tag are pushed only on your word for that release, while you are there.
   - You approve the upload only when asked, before 23:45 UTC.
   - A wrong changelog date is corrected, or waited for, without asking you.
2. **Rules of the script.** Only these may differ: times, the owner in the sdist, read and write permissions, and the setuptools version in `WHEEL` with its line in `RECORD`. Any other difference gives exit code 1; 2 means it could not compare. Stricter than the block: anything beside the two kept files gives 2, except `SHA256SUMS`.
3. **Packaging checks** run in a copy of the tracked files, outside the checkout.
4. **Kept files that are gone** are built again from the tagged commit.
5. **Two more looks before the tag:** `pyproject.toml` has the version, and GitHub has no such tag yet.

## To confirm: the scheduler error (open item 29)
- **Rule:** where `waves` is declared and pytest-xdist uses another scheduler, the run ends before any test with exit code 4. The error names the scheduler's class if it can, and says to leave that plugin or hook out or to use `--no-waves`. It comes before a worker's own configuration error and before the stop for collection errors.
- **When pytest-xdist ends the run first,** nothing is said of the scheduler: collection errors that reach `-x` or `--maxfail`, Ctrl-C, or a worker that goes down before any test list.
- **No change** where the other plugin only looks, gives no scheduler, is asked later, or wraps ours and hands everything on. The same goes for `--no-waves`, `--waves-plan`, runs without `-n` and runs without waves.
- **Limits:**
  - pytest-threadlanes with `-n` and `--lanes` still ends with an internal error.
  - With `--lanes` alone it gets the new error, without a class.
  - A scheduler that wraps ours but hands out the tests itself is not noticed.
- **Rejected:** forcing our scheduler, a warning alone, and a wrapper around `pytest_xdist_make_scheduler`.
- **Tests I added to the list:** a worker's own configuration error, a module that fails to import, and the error without a class.

## To confirm: rules for subwaves (open item 30)
- **6.** Subwaves run one after another, with a barrier between them. Only groups of the same subwave may run in parallel.
- **7.** `wave("web")` and `waves_default = "web"` are errors that list the subwaves.
- **8.** With `["web"]` in `waves_continue_on_failure`, `cleanup` runs after a failure in `web`. Inside `web`, the later subwaves stay blocked.
- **9.** With `["web/pages"]`, `web/logout` runs after a failure in `web/pages`. `cleanup` stays blocked unless `web` is named too.
- **10.** The outcome of a divided wave is decided once, after its last subwave. An earlier wave that blocks it blocks all its subwaves and is the cause they name.
- **11.** One module or name in two subwaves makes two groups, as in two waves.
- **12.** A wave, or a subwave within its wave, is declared only once. `web/login` beside `web/{login}` counts as twice.
- **13.** The order of subwaves counts like that of waves. A failure that a rerun takes back counts on neither level.
- **14.** Today's configurations keep their meaning, except names with a brace. Turning `web/login` and `web/logout` into `web/{login, logout}` narrows what continue on failure reaches. The changelog has to say both.
- **15.** Any other use of a brace in `waves` is an error. White space around the names in braces does not count. A TOML list whose entry is split beside a comma or just inside a brace is accepted.
- **16.** Braces are allowed in `waves` only.
- **17.** The plan shows the subwaves under their wave, with continue on failure for each.

## Questions
The documents follow the recommendations for 18 to 25. The script does not have the check of the last row yet.

| Point | Question | Recommended | Otherwise |
|---|---|---|---|
| 18 | Cause of a block | `web` for later waves, `web/login` inside `web` | always the first failed subwave |
| 19 | `report.waves["wave"]` in a subwave | `"web/login"`, no new key | also a key such as `"parent"` |
| 20 | A wave `web/extra` beside `web/{login}` | error; **this narrows your decision of 2026-12-22** | an ordinary wave |
| 21 | `web/{login pages}` | error that asks for commas | one name |
| 22 | Comma after the last subwave | allowed | error |
| 23 | A single subwave, `web/{login}` | allowed | error |
| 24 | Only the last subwave in `waves_continue_on_failure`, though a wave follows | error, since it has no effect | no error, a sentence in the README |
| 25 (mine) | A plugin reports or takes back a failure after its subwave ended, without pytest-xdist | the wave fails if the subwave had failed when it ended, or if a failure comes before the wave ends | only what still counts when the wave ends, or only the subwaves' outcomes |
| Item 15 (mine) | Should the script check the hash of `WHEEL` in `RECORD`? | yes, on both sides | check every line, or leave it |

I know of no plugin that does what 25 describes. If you take that recommendation, concept §5.1 gets one more clause.

## What the block did not foresee
- **Nested TOML values:** pytest refuses them only in `[tool.pytest]` and `pytest.toml`. In `[tool.pytest.ini_options]` they end in an internal error, as with 0.3.0.
- **A number in that list** passes with 0.3.0 but breaks with the prototype. Item 30 says that the code must leave it as it is.
- **The plan's README table** has no row for "With pytest-xdist", so I extended the row "Behavior".
- **The trial script of `compare_builds.py`** is not in the project: `/root/pytest-waves-check/s9/compare/trials.py`.

I repeated the review's trials with its prototypes, with the same results. Subwaves were not tried on Windows.

The fix for the lists changes five lines in the concept, the open items and the plan: `/root/pytest-waves-check/s9/edits/fix/lists.patch`. Your word was for three commits, so I left it out; otherwise it can go in with the review's corrections.

Do you want me to commit this fix as a fourth commit on `stage-9-subwaves` and push that branch?

CI also passed on the third commit, 5825c89: all ten jobs, including the two with the development version of pytest-xdist. So all three commits on `stage-9-subwaves` are green, and the branch is ready for the reviewer.

Main is still at 41d5d18, and I have not committed the fix for the incomplete lists. Your answers to the questions in my report are open too, and I start no code before your word.

Do you want me to commit the fix for the lists as a fourth commit on `stage-9-subwaves` and push that branch?
