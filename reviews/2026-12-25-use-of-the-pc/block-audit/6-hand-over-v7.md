**Audit of blocks/handover-v7.txt** (2026-12-25, 23:12 to 23:17 KST). I only read files and ran nothing of pytest.

**The worker is already running again, without the block.** pass9/tests41.py and tests43.py changed at 23:12:43, wsl/n6/tree66 was rebuilt at 23:12:44, and a test run was under way at 23:13. It is probably writing more code for hook shapes now, and its runs fall into your time measurement. "And what came after" in 2.1 covers the new files, but the block should go out soon.

**Result: 4 errors, all in 2.1, and 5 improvements.** The new approach holds and removes the contradictions of version 5. All paths below are under /root/pytest-waves-check/r6.

## Errors

**1. The two exceptions contradict 2.4.**
- Words: "Two kinds you still put right, where a small change does it: a run that ends with an internal error, and a case that pytest alone or a plugin that you know brings about."
- Point 7 is exactly this. It comes from rev17 (NOTES.md, 19:42) and has schemathesis and anyio. With `-n 2` such a run "ends with an internal error (`KeyError`, exit code 3)", and two changes of "about 15 lines" repair it (report/decisions.md, lines 29 to 33).
- 2.4 says of points 7 to 12: "no code and no changed sentence before the decision".
- Wording: "Two kinds you still put right, where a small change does it and none of points 7 to 12 has it: ..."

**2. "What it should give" has no measure, and the two tables named use opposite ones.**
- In both, a hook adds all but one of a file's tests at the end:
  - rev18 calls it wrong when such a run passes (f3.txt, "added at the end").
  - wsl/n6/reach/reach.py says "the whole run has to pass". Its row "added at the end, without one" is refused and marked `<--`, as wrong.
- By D3's own sentences, passing is right for many of the f3 shapes ("the code is consistent", result--2, verdict 3). A worker who measures by them leaves out the 20 shapes by class that, by my reading, still pass. Those are the cases the table is for.
- Wording: "The measure is the tests, not D3's sentences: a group has those that the whole run and a run of its file alone have of it with --no-waves. Wrong is a run that passes without one of them, a refusal of a run that has them all, and a command that pytest refuses or that does not run them all."

**3. "Every case of rev17 and rev18 and of your own tables" can mean thousands of runs.**
- One table of rev18 alone has 1,164 shapes (rev18/code/work/tells-new-env390.*). One series of the worker's random projects has 60 x 100. The user could not read the result either.
- Wording: "the cases that the findings of rev17 and rev18 describe, the 60 shapes of rev18/docs/work/verify/f3.txt and the 84 rows of wsl/n6/reach, and no random projects. Shapes that go wrong in the same way are one line, with their number."

**4. The CLAUDE.md quotation begins with an order that 2.1 forbids.**
- "implement the simplest behavior" stands against "keep the code that you have written" and "Take nothing out". Read as an order, it means rewriting the rule now, while 3.3 asks for the simplest rule only as an alternative.
- Wording: quote only "record it in the open items list as undecided together with the alternatives".

## Improvements

**5. A failing test leaves no way out.** The worker writes tests before code. If a test of a hook shape fails on the code that stays, it may neither write code nor take the test out, and 6.1 cannot pass. Add: "only a test of such a shape that fails on this code goes out, and its case into the table."

**6. Exception 1 needs a limit and one known case.**
- Limit: the reach row "looked at, for another directory" ends with an internal error with `--no-waves` too, so pytest-waves is not the cause. Say "a run that ends with an internal error, but not with --no-waves".
- Known case: result--4 names one under `checked`, not as a finding, so it is easily missed: "a plain pytest.Collector with a str as its path ends every run with an AttributeError in _collector_of_file, ... while 86f3cea runs it". The newest code still calls `one.path.is_dir()` there.

**7. "Record these cases in open item 28"** would be a long list. Say "these kinds of cases".

**8. Section 4, "(cores, workers, limit of the load)"** has no number of parts at once. If you dropped that on purpose, it is fine. If it is still possible, add it, or 6.2 runs one part at a time.

**9. Paths:** 1.1 and 2.3 write "r6/...", 2.1 does not. Add "(all below r6/)".

## 2.1 with these corrections

"- 2.1 For what rev17 and rev18 found, keep the code that you have written when you read this (pass9/code49.py to code52.py, and what came after; all paths here are below r6/), with its tests and entries. Then write no more code for shapes that only a hook or a collector of a project makes: every review has found more of them in the newest code, and whether points 3 and 4 stay, and in which form, is the user's to decide. Take nothing out for this either; only a test of such a shape that fails on this code goes out, and its case into the table.
  - What is still wrong on that code goes to the user as a table beside points 3 and 4 and not into src/: the cases that the findings of rev17 and rev18 describe, the 60 shapes of rev18/docs/work/verify/f3.txt and the 84 rows of wsl/n6/reach, and no random projects, run on your last code by module and by class. Shapes that go wrong in the same way are one line, with their number. The measure is the tests, not D3's sentences: a group has those that the whole run and a run of its file alone have of it with --no-waves. Wrong is a run that passes without one of them, a refusal of a run that has them all, and a command that pytest refuses or that does not run them all. For each line: what the run gives, what it should give, and what 322bc21 gives (and 0.2.1, where the case needs no no_partial_selection). Mark those that are right there: this round made them worse.
  - Two kinds you still put right, where a small change does it and none of points 7 to 12 has it: a run that ends with an internal error, but not with --no-waves (one is under `checked` in rev18/result--4.json: a str as the path of a collector), and a case that pytest alone or a plugin that you know brings about. Where no small change does it, the case is a point of its own.
  - Let no sentence of D3 promise what a case of the table breaks, and record these kinds of cases in open item 28 as undecided with their alternatives, as CLAUDE.md has it: "record it in the open items list as undecided together with the alternatives". Missing tests and entries, and sentences that say something false of a behaviour that stays, you put right as before."

## Your question 2: the paths

All of them exist.
- **f3.txt** has 60 shapes, 30 by module and 30 by class, each with the results of the state that rev18 read, 86f3cea and 322bc21. Its column "new" is not the newest code, so "run on your last code" is needed and stands in the block.
- **wsl/n6/reach** is a directory with reach.py, out-65.txt and out-66.txt: 84 rows, which are 42 shapes by module and by class. The columns have no names.
- **pass9/code49.py to code52.py** are there and all applied in wsl/n6/tree66, with tests41 to tests43 and entries32. I found no documents for them yet; try43.sh, which builds that tree, says "without documents".

## Found right

- 2.1 otherwise has no contradiction with the block in force, its section 7, CLAUDE.md or the prompt for this machine.
- The other changed sentences are right: the new one in 2.2; 2.3 without "the head of"; the table in 3.2; the simplest rule for points 3 and 4 in 3.3; 3.5 "in place of 3.2 and of what the prompt for this machine asks"; and in section 4 the settings that stay and plan line 235.
- Nothing in them can be read as leave to push, to start 6.2 or 6.3 early, or to take back points 1 to 6.
