# Review of 5825c89 "Decide subwaves (documents)"

F = /root/pytest-waves-review-records/work/fifth/stage9/agents/subs.
- README = F/repo/README.md
- concept, architecture, items, plan = F/repo/docs/design/pytest-waves-concept.md, -architecture.md, -architecture-open-items.md, -architecture-plan.md
- script = F/repo/docs/design/verify_interface.py

"Run N" is row N of the table below. My scripts are in F/tools, most outputs in F/tmp. All runs gave the same in both environments unless I say otherwise. The list in the runs is `["install", "web/{login, pages, logout}", "cleanup"]`, partly with `last` after it.

**Result.** I could not refute the form, the two-level policy, or any of points 1 to 25 as a rule. There are 13 findings:
- 1 and 8: contradictions
- 2 and 3: sentences that are wrong as they stand
- 4 and 5: gaps in the script and in the list of tests
- 6, 7, 9 and 10: missing rules
- 11: missing places
- 12: incomplete statements about pytest
- 13: left open

## Findings

**1. A failure reported late: the concept contradicts the architecture and point 25** (contradiction; no plugin known that reaches it)
- Concept L163: "failed if one of its subwaves failed, passed if none did." Point 10 (items L860) says the same.
- Architecture L73: "a failure that comes after that verdict counts for the wave if it comes before the verdict for what follows the wave (undecided: point 25 there)". Items L876 says the same.
- If `web/login` passes at its barrier and a failure of its test is reported later, no subwave has failed (concept L155: "Once decided, an outcome does not change."). By L163 web passed; by L73 and L876 it failed. So the concept follows the third alternative of point 25, although items L868 says that the documents follow the recommendations. Concept L158 ("at least one of its tests counts as a failure"), read for the whole wave, gives failed, so the concept also disagrees with itself.
- Ran (71, 79; failure reported when logout begins): pages and logout run, cleanup is skipped with cause web.
- Proposed, concept L163 and point 10: "failed if one of its subwaves failed, or if a failure of one of its tests came after the barrier of its subwave; passed otherwise". Or decide for the third alternative and drop that half from L73 and L876.

**2. The cause of a block** (wrong as it stands; README unclear)
- Concept L280: "The cause of a block within a divided wave is the subwave that failed; for the waves after it, and for their subwaves, it is the divided wave as a whole (§5.2)."
- Ran (3, 44b): install fails, and the cause of every subwave of web, and of what follows, is `install`. Ran (81b): continue `["web/login"]`, login and pages fail. Two subwaves failed, and the cause for logout is `web/pages`.
- Proposed: "Where a failed subwave blocks the subwaves after it, the cause is that subwave, the first that does not continue on failure. Where a failed wave blocks the waves after it, and their subwaves, the cause is that wave, a divided one as a whole (§5.2)."
- README L112: "the first failed wave among those not listed". Ran (81): continue `["web"]`, web/login and cleanup fail, and the cause of `last` is `cleanup`. But web/login is the first failed wave that is not listed, since L7 makes subwaves waves. Proposed: "for a subwave the first failed subwave before it in its own wave, if there is one; otherwise the first failed wave before it, a divided one as a whole; those listed in `waves_continue_on_failure` do not count".
- Architecture L74 is right.

**3. Files collected and run one after another** (wrong as it stands)
- Point 13 (items L863): "a failure blocks what it would block in one run, level by level." Architecture L295: "gets the same blocks as one run."
- Ran (66, t_cases13.py): login fails in the second file. In one run, `test_p1` and `test_c1` of the first file are blocked; file by file they have already passed. A test written from L295 with the failure in the second file would fail.
- Proposed: "a failure blocks, of the tests that come after it, those that it would block in one run, level by level", and L295 to match.

**4. The script passes four configuration errors, and no listed test runs the README's new blocks with the plugin** (missing test)
- Script L287 calls its check "every wave once, and the other settings name a wave of it". It passes when both blocks have one of these:
  - `web` beside `web/{…}`
  - `web` divided in two places
  - `web/extra` beside `web/{…}`
  - `["web/logout"]` alone in `waves_continue_on_failure`
- Ran (t_readme_plugin.py): all four end with exit 4 under the prototype, from both blocks. `run_order` returns only full names, so a divided name that is declared twice is not seen.
- Architecture L290–296 lists no test with these blocks, and tests/test_registration.py runs only the first toml and python block.
- Proposed for L290: "The README's toml and ini blocks with a divided wave run as they stand there, under the strict options." In addition, check the declared names in the script, or say in its docstring and in plan L175 that it does not know points 12, 20 and 24.

**5. Gaps in the list of tests** (architecture L289–296, L320)
- Ran: "an entry without braces keeps its own, as before" (point 15) has no test. A prototype that strips such names passes all 2,450 present tests, and L290 names no such name. Add "with white space at its ends, in TOML".
- Ran (t_undiv.py): L293 "two divided waves and one that is not" is met by undivided, divided, divided. Then no undivided wave follows a divided one, which is the README's own case. I broke the policy for such a wave: 0 of 105 cases differ in that arrangement, and 43 of 75 in the README's. Write "two divided waves, and one that is not before and after them".
- Read only; these have no listed test:
  - white space at the ends of a one-line entry with braces
  - the same subwave name in two waves (concept L120)
  - errors of the declaration, and of the last subwave alone, in a run that selects no test (L41; L292 has it only for `waves_default`)
  - a broken declaration with `--no-waves`
  - web in `waves_continue_on_failure` when web itself is blocked
  - the cause after two failed divided waves of which the first continues
  - a worker crash with everything on continue (L320 "nothing of a later subwave runs" is also true of a mere block)
- The row of stage 9 in §7 (L347) matches L320.

**6. Late reports with pytest-xdist** (missing rule and missing argument, items L876)
- It speaks of "a run without pytest-xdist" and of a worker's report. A plugin can also log one in the controller, without an error (architecture L105).
- Ran (80): login fails and the plugin takes it back when logout begins. In one process cleanup and last run; with `-n 2` they are blocked by web, since the scheduler closes a test's failures when it ends. With undivided waves and 0.3.0, both modes block there (83). So with the prototype's alternative the modes differ, against concept L265. With the recommendation they agree.
- At the moment the very next wave begins, the modes already differ in 0.3.0 (83). That is not from this commit.
- Proposed for L876: "in a run without pytest-xdist, or from a plugin in the controller of a run with it", plus this result as a reason.

**7. README L45: "list them in braces, in run order"** (missing rule)
- L87 makes "a form … not allowed above" an error, but nothing above says that no white space may stand between name, "/" and brace. Ran: `web /{login}` and `web/ {login}` are errors from TOML and from ini.
- Proposed: "list them in braces directly after its name and a `/`, in run order".

**8. Which error comes first** (contradiction, small)
- Architecture L41 states as a rule that these errors come "before two files with one node id are looked for". L34 says of that order "not promised and have no test", and items L635 "Nothing promises the order".
- Ran (72b–d): the order holds in the prototype. No listed test covers it.
- Proposed for L41: add "(this order is not promised, above)", or list a test.

**9. Comments inside an entry** (missing rule)
- README L66 offers the multi-line TOML string. Ran in the prototype:

| Written in the entry | Result |
|---|---|
| TOML, a line `# pages,` | exit 4, "has a space in its name: separate the subwaves with commas" |
| TOML, a line `#pages,` | exit 0, with a subwave named `#pages` |
| ini, a line `# pages,` | left out, works |
| ini, `login,  # first` | exit 4, asks for commas |

- Proposed: "in TOML as a multi-line string (`"""`), in which a `#` begins no comment", and a sentence in point 15.

**10. README L66: "Everywhere else, a subwave is named together with its wave"** (unclear)
- The prototype's plan prints `wave web (continue on failure)` and `subwave login`. Point 17 and architecture L151 and L296 do not say under which name the plan shows it.
- Proposed: "In markers, in the other settings and in reports, …", or fix the plan's form in architecture §3.

**11. Missing places** (read)
- a. Items L44: the position in the names of the verdict files. Architecture L130 got the note on subwaves, L44 did not.
- b. Architecture L107 lists "a failure that comes once a test of a later wave has run" as a limit "recorded without a test". In a divided wave this is point 25 and has tests (L293). Items L768 got the note, L107 did not.
- c. Plan L86 leaves out the README's introduction (L7 and L9 changed), and the row at plan L137 is not marked.
- d. README L87 and L88 keep "in different groups or waves" and "put both in one group of one wave", while concept L278 now says "groups, waves or subwaves". Ran (37): both tests are in group test_m.py of web and get that advice. Proposed: "groups, waves or subwaves" and "one group of one wave or subwave". The error text needs the same with the code.
- e. README L8 "a set of tests in one wave" is unchanged where concept L57 and L61 were changed.

**12. What pytest gives** (architecture L159, items L885; incomplete)
- Every value in `[tool.pytest.ini_options]` that is not a list arrives as its `str()` (findpaths.py:185-186 in 9.2.0, :147-148 in 9.0.0). So a table in place of the list, `waves = {web = ["login", "pages"]}`, is split as a string. 0.3.0 reads three waves from it; the prototype gives a configuration error. Neither place says so.
- "ends the run with an internal error, with 0.3.0" holds only where no other configuration error comes first. Without a marker and a default it is exit 4.
- A number between the pieces of a split entry is an internal error in the prototype. L290 covers only a number that stands alone.

**13. Help texts** (left open)
- No document says whether `pytest --help` ("Wave names in run order.", src/pytest_waves/plugin.py L104) or the marker's text changes.

## verify_interface.py in detail (ran)
- It uses `sys.executable -m pytest` with PYTHONPATH set to its stub, so it tests the pytest of the interpreter that runs it. As it is: exit 0, same output in both environments.
- It noticed 54 of 66 faults. These 12 it did not notice:
  - the four of finding 4
  - a file comment that does not fit the table, twice (`# pytest.toml` over `[tool.pytest]`, `# setup.cfg` over `[pytest]`)
  - two wrong comments
  - four places where the prose no longer fits the blocks
- It refused 12 of 33 right forms:
  - no white space after the commas
  - a single subwave
  - setup.cfg
  - pytest.toml
  - a string in `ini_options`
  - a multi-line string over several lines (the form README L66 names; two misleading messages)
  - another toml block with a brace
  - a second divided toml block
  - the first toml block divided
  - a wave name with a space, quoted in ini
  - another order in `waves_continue_on_failure`
  - no default
- Plan L175 "(tried)" is right: the script of a8e6aee passes with an open brace.

## Configurations
"Clear" means that the documents settle it. "b:X" means skipped, blocked, cause X. All ran on the prototype, in one process and with `-n 2` where both apply.

| Run | Configuration | Documents | Prototype |
|---|---|---|---|
| 1 | nothing fails | clear | order of the list |
| 2, 4, 5, 6 | failure in call, teardown, setup; first, middle, last subwave | clear | later subwaves b:that subwave, cleanup b:web |
| 3, 75, 81d | install fails, also with web and all its subwaves on continue | finding 2 | all b:install |
| 7, 8 | continue web, web/pages, both, all, install, cleanup; one or two failures | clear | as documented |
| 9, 13b, 73 | last subwave without web in continue; a single one; before a divided wave | clear | exit 4, says to name web |
| 9b, 9c, 74 | the same in the last wave | clear (point 9) | no error |
| 10 | continue `["web", "web"]` | not said | accepted, as for waves |
| 10, 11, 57–60 | `login`, `web/nope`, `web/*`, `web/`, `web/{login}`, `web/ pages`; `wave("web", "login")` | clear | exit 4 |
| 11, 13, 35 | web as default, marker, module marker | clear | exit 4, lists the subwaves |
| 12, 54, 55 | no default; only continue set; only a marker | clear | exit 4 |
| 14–17, 61 | `-k`, `--deselect`, node ids, `-m` | clear | policy over the selected tests |
| 18, 19 | `-x`, `--maxfail=2` | clear | ends at the limit; below it the policy holds |
| 20, 21, 23 | `--lf`, `--ff`, `--nf` | clear | order inside each subwave |
| 22 | `--sw` | clear (README L86) | passes although later tests never ran, as L86 warns |
| 24 | `--waves-plan`, an empty subwave | finding 10 | the empty subwave has its line |
| 24b, 25b, 56, 72 | errors with plan, `--collect-only`, no test selected, two files with one node id | finding 8 | exit 4 |
| 25 | `--no-waves`, open brace | clear | exit 0 |
| 26 | `-o waves=...` | clear | works |
| misc | the same without quotes in bash | not said | the shell expands the braces, exit 4 |
| 27 | `-o` in `addopts` | not said (pytest's) | works; from ini no effect with 9.0.0, as with 0.3.0 |
| 28 | two configuration files | pytest's | pytest.ini wins |
| 29, 40 | a module and its fixture over three subwaves | clear (README L68) | three groups; fixture set up again |
| 30, 31 | named group with stop over two subwaves, or in one only | clear | stop stays in its subwave |
| 32, 33, 77 | `no_partial_selection` by module, by class | clear | judged in each subwave |
| 34, 36 | module, class, function and case markers | clear | closest wins |
| 37 | one node id in two subwaves | finding 11d | exit 4 |
| 38, 39 | strict xfail that passes; xfail, skip; subtest | clear | counts; do not count; counts |
| 41–43 | fixtures: module teardown, session teardown, module setup | clear | last test of login; last test of the run; first test |
| 44, 45, 81c | two divided waves, same subwave name | clear | levels kept apart |
| 46–48 | all tests in one subwave; empty waves | clear | as documented |
| 49, 68 | worker crash, all on continue | clear (README L102) | exit 1, nothing later |
| 50, 51 | `we'b/{lo:gin, #p, a=b, "q", -x, [z], é}`, `clean/up`, `c,d`; enum names | clear | work |
| 52 | waves login and install beside `web/{login, install}` | clear in concept L120, not in README | separate waves |
| 53 | list added by a conftest | not said | works |
| 62, 63 | run loop in another order | clear | exit 4, names both waves |
| 64 | run again (stand-in): passes, fails twice | clear | blocks nothing; both levels |
| 65, 66 | file after file | finding 3 | see there |
| 67, 69 | `-n 3` with time stamps; named group over two subwaves | clear | overlap only within a subwave |
| 70, 71, 78–80, 83 | late reports: one process, worker, controller | findings 1, 6 | a worker's: exit 3 |
| 76 | open brace before another divided wave | clear | error shows all it takes in |
| 81, 81b | causes with two failures | finding 2 | see there |
| 82 | 0.3.0, five waves, late reports | items L884 | confirmed |
| misc, number | comments and quotes; values that are no strings | findings 9, 12 | see there |

Besides these:
- 82 ways to write `waves` (TOML, ini) gave what points 5, 12, 15, 16 and 20–23 say.
- 240 random projects in one process, and 120 with `-n 2`, showed no difference from a model written from points 3, 6–10 and 18.
- Prototype and documents differ in a number in a list and in the first half of point 25, both named in item 30, and in run 80.

## Checked and right
**By running**
- The three document scripts, in both environments.
- All 2,450 tests at 5825c89 (new environment, `-n 8`).
- Items L884 and L885, apart from finding 12.
- Exit 3 for a worker's late report.

**In pytest's source**
- Every line that architecture L159 names, in both versions, and the "separated as in a shell" quotation.

**By reading only**
- The section lists in items L848 and plan L86, apart from the introduction.
- The notes in items 4, 5, 6, 7, 11, 14, 17, 19, 21, 28 and 29.
- Every "point N" reference (check_docs.py does not look at them).
- Plan L100, L138–140 and L175.
- CONTRIBUTING.md and the docstrings in docs/design.
- The unchanged sentences on waves in both readings, apart from the findings.

## Not checked
- Windows, macOS, pytest 9.1.x and development versions.
- pytest-rerunfailures itself (I used a stand-in), Ctrl-C, the timings in items L889, the mutation check.
- The authors' own trial cases; I ran only mine.
- The long evidence lists of architecture §6 and §7 and items 12–24, 26 and 27: searched, not read sentence by sentence.

Nothing outside F changed, F/repo is clean, and no process of mine is running.

