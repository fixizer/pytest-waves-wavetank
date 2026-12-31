**Verdict:** the README is enough to use subwaves rightly. Every prediction about the new feature held, with the same outcome in one process and with `-n 2`. That covers all 36 runs of points 6 to 8 and all 19 entries of point 13. The README's two example blocks also work word for word. The one real gap is the advice on when to use subwaves (line 68).

F = `/root/pytest-waves-review-records/work/fifth/stage9/agents/reader`. `F/predictions.md` was written before the first run and is unchanged since (hash checked). My projects are in `F/projects`, my scripts in `F/tools`.

## 1. Differences between prediction and result

1. **Point 16, plan with a collection error.**
   - I predicted that it does not stop `--waves-plan`. It does (exit 2, no plan); only with `--continue-on-collection-errors` is the plan printed.
   - Cause: I misread line 89, "With `--continue-on-collection-errors`, `--collect-only` and `--waves-plan` are not stopped", as a list of three options. The README is right. The sentence is not one of the new parts.
2. **Point 18 with `-n 2`.**
   - I predicted that only a test already running finishes. The other worker also ran one more test of login; nothing of pages, logout or cleanup ran.
   - Cause: my guess about pytest-xdist. With `--no-waves`, tests also went on after the failure.
3. **Point 3, the prototype accepts more than the README says** (I had not predicted this).
   - An entry split over two strings of the TOML list, `"web/{login,", "pages, logout}"`, works. The README names only the multi-line string.
   - Side effect: with a forgotten brace, the error quotes a string that is in no file: `'web/{login, pages cleanup' is not a wave with its subwaves`.
4. **Point 16, form of the plan** (the README does not say).
   - I guessed `web/login`. It prints `wave web`, and indented below it `subwave login`. So the plan uses the short name, although line 66 says "Everywhere else, a subwave is named together with its wave".

## 2. What the README does not say

**Matters:**
- **Why divide a wave instead of declaring several.** With separate waves login, pages, logout and cleanup, I tried all 8 lists in `waves_continue_on_failure`. None gives "pages skipped, cleanup runs". That is the real reason for subwaves, but line 68 compares them only with a group.
- **When "a group with `stop_on_failure=True` is enough" holds.** It holds only if pytest's own order is the order of the steps. A named group over `test_login.py`, `test_pages.py` and `test_logout.py` ran logout before pages, without any message.

**Minor:**
- To let pages, logout and cleanup all run after a failure in login, list both `"web/login"` and `"web"`. I had to combine two examples to find that.
- A report does not show whether `web` is divided. With undivided waves `web/smoke` (listed) and `web`, a tool using "equal or begins with `web/`" also returns the failure of `web/smoke`. Exact name first, and the prefix only if there is none, works.
- Comments inside the braces: a line of its own works in an ini file. At the end of a line, or in a TOML string, it is an error that talks about a space in the name.
- How to run one wave or subwave alone (not new).
- For `--lf` after a failure in login, the advice "run all tests afterwards" is missing; it stands only at `--sw`. The run is green though pages never ran (not new).
- Point 17 (dividing existing `web/...` waves) can only be derived from line 79. It belongs in the changelog, which I did not read.
- Not said, but no obstacle:
  - exit code 4 for a configuration error
  - one subwave alone is allowed
  - two waves may both have a subwave `setup`
  - in an ini file the closing brace must be indented

## 3. The README as a text

- **Read twice:** lines 7, 9, 66 (from "apart from that"), 81, 87 (last subwave) and 112.
- **Answers a question nobody asks:**
  - line 79, "When an earlier wave blocks a divided wave, all its subwaves are blocked."
  - line 66, "and stays an ordinary wave"
  - line 87, "(the error lists its subwaves)"
- **Says the same thing twice:**
  - The last sentence of line 79 repeats the first sentence of that item plus line 7.
  - "Several groups, as with several waves" (line 68) repeats line 8 and "a different group" in line 81. Keep line 68 for the fixtures.
  - The insertions "in a divided wave ..." in lines 9 and 81 repeat the rule of line 7. The one in line 80 is needed.

Proposed wordings, with words now → proposed. All of them together: 336 → 298.

- **Line 7** (34 → 28): "A wave can be divided into **subwaves**, steps that run in order like waves: what this README says of waves holds for them too, unless it says otherwise."
- **Line 9** (18 → 16): "Different groups of the same wave (if divided, of the same subwave) may run in parallel."
- **Line 66** (23 → 21): "Commas separate the subwaves, in an ini file too; spaces and line breaks separate waves there, but not inside the braces."
- **Line 66** (41 → 29): "Beside `web/{login, pages, logout}`, no other wave can be named `web/...`; otherwise a `/` in a wave's name means nothing. No wave can have a brace in its name."
- **Line 68, the most important** (22 → 35, which uses the 13 words deleted in line 79): "Use subwaves when `cleanup` should run after a failed login but the pages should not, which separate waves cannot do; for steps in one module that need no parallelism, a group with `stop_on_failure=True` is enough."
  - Strictly not longer (21 words): "Separate waves cannot skip the rest of `web` but run `cleanup`; a group with `stop_on_failure=True` can, for steps in one module."
- **Line 79** (33 → 27): "In a divided wave this holds level by level: a failed subwave blocks the subwaves after it, and it fails the wave, which blocks the later waves."
- **Line 79, end** (26 → 18): "With `["web/pages"]`, `web/logout` runs after a failure in `web/pages`, but `cleanup` does not, unless `"web"` is listed too." Delete the sentence after it.
- **Line 80** (21 → 18): "A failure does not stop the current wave (if divided, the current subwave): its other groups keep running, ..."
- **Line 81** (21 → 19): "The other groups of the wave (if divided, of the subwave) go on, and the wave fails as usual."
- **Line 87** (37 → 32): "a divided wave itself in a marker or in `waves_default`, the last subwave of a divided wave, but not the wave, in `waves_continue_on_failure` where another wave follows (it would have no effect),"
- **Line 108** (17 → 13): "the name of the test's wave, or of its subwave, as in `"web/login"`."
- **Line 112** (35 → 35): "In a divided wave, the failed subwave is the cause for the subwaves after it, and the whole wave, as in `"web"`, for the later waves: its tests are those whose `"wave"` begins with `"web/"`." The present text can be read as if `"web"` were a later wave.
- **Line 89, an older sentence** (8 → 7): "`--collect-only` and `--waves-plan` go on with `--continue-on-collection-errors`."

## 4. The points

"As predicted" means with and without `-n 2`.

| Point | Prediction | Result |
|---|---|---|
| 1 | `waves = ["install", "web/{login, pages, logout}", "cleanup"]`; ini files with one entry per line; pages parallel by module | as predicted, also `tox.ini`; two pages tests in one module do not overlap, with `by="function"` they do |
| 2 | same list in `[tool.pytest.ini_options]`; both tables are an error | as predicted; a string works there too |
| 3 | TOML `"""` string; indented lines in ini files | as predicted, plus difference 3 |
| 4 | `wave("web/pages")` at every level; a marker on the function beats that of the case | as predicted; the case then runs in the function's wave without a message |
| 5 | `"web"` is an error, `"web/pages"` right | as predicted, also when no test uses the default |
| 6 | unset: pages and logout skipped (cause `web/login`), cleanup skipped (cause `web`); `["web"]`: only cleanup runs; `["web/login"]`: pages and logout run, cleanup skipped; both: all run; `["web/pages"]`: as unset; `["web/logout"]`: error | as predicted |
| 7 | cleanup runs only with `"web"` listed; `["web/logout"]`: error | as predicted |
| 8 | everything after install skipped, cause `install` | as predicted |
| 9 | one process: once, or twice if another module runs in between; `-n 2`: once or twice; same group dict in both subwaves | as predicted |
| 10 | rest of db in login stopped; db in pages blocked, or runs with `["web/login"]` | as predicted |
| 11 | `-k`: only pages run; `--lf`: only the failed login test | as predicted |
| 12 | reason and cause: `web/login` for pages, `web` for cleanup; find failed tests by exact name, else by prefix | as predicted |
| 13 | right: `web/{login}`, `web/{login, pages,}`, `install/db`, `website/x`; the other 15 are errors | as predicted, all 19 |
| 14 | allowed, two different subwaves | as predicted |
| 15 | subwave for parallel steps, group without parallelism; own wave: README does not say | see section 2 |
| 16 | lists everything, runs nothing | as predicted, except differences 1 and 4 |
| 17 | cleanup no longer runs after a failure in the listed login; with `"web"` listed too it also runs after one in logout, so the old behavior cannot be had exactly | as predicted |
| 18 | run stops, later waves not reported, also with `["web"]` | as predicted, except difference 2 |

I also checked that these rules for waves hold for subwaves:
- a worker crash in a listed subwave ends the run
- a hook that reorders subwaves is an error
- `no_partial_selection` counts per subwave
- groups of the same name in two subwaves need not agree on `stop_on_failure`
- a skipped login does not block pages

## 5. Not checked

- Other versions than Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0; Windows; more than two workers.
- Other plugins (pytest-rerunfailures, pytest-split, pytest-reportlog, pytest-timeout) and JUnit XML.
- A real 0.3.0: the "before" of point 17 ran with undivided waves in the prototype.
- The entries of point 13 in a `pytest.ini` ran only with `--waves-plan`; the `pyproject.toml` ones also as real runs in both modes. The 8 lists of separate waves ran in one process only.
- The older parts of the README, except where a point touches them.
- The run header says `waves-0.2.1`, which is the environment's metadata. I confirmed that the code is loaded from the prototype. My own reporting plugin was loaded in every run; it only logs.

