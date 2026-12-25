**Audit of blocks/handover-v5.txt** (2026-12-25, 23:02 to 23:14 KST). I only read files and ran nothing of pytest. Where I say "by reading", I derived the behaviour from the code and nobody has run it.

**Result: 6 errors, all in 2.1, and 5 improvements.** Everything else is right. Two of the errors (1 and part of 2) come from wording I proposed in my last report.

Paths:
- R6 = /root/pytest-waves-check/r6
- result--N = R6/rev18/result--N.json
- "State read" = the code that rev18 read (R6/wsl/n6/tree59)
- "Newest code" = R6/wsl/n6/tree66, which has code49 to code52 applied

## Errors

**1. The first sentence of 2.1 contradicts its list.**
- Words: "by the rules as D3 has them (points 1 to 6 stay)".
- The list calls finding 2 of result--1 wrong. By D3's rules it is right: "But the documents settle the pass, and the code follows them" (result--2, verdict 2, on architecture.md:38).
- Wording: "Points 1 to 6 stay, and 7.1 to 7.8 hold. For the rest, 322bc21 and 0.2.1 say what is right, also where a sentence of D3 says otherwise:"

**2. Finding 3 of result--1: one named case is no regression, and most of the others still pass with the newest code.**
- Words: "a collector with the node id of the class or the path of its file, given in another file or at the end".
- **Node id of the class:** by reading, 322bc21 lets this pass too. Its `children()` returns nothing once a collector with that node id has reported ("if collector.nodeid in self._reported: return []").
- **The others:** the table of result--2, verdict 3 (R6/rev18/docs/work/verify/f3.txt) has 30 shapes by class. 24 of them pass on the state read and are the error on 322bc21. By module there are none.
- By reading `_through`, the newest code makes only 4 of the 24 the error again: those where the directory is the parent of both the collector and the module. tests41.py tries only this form.
- 20 still pass. In 10 the collector is the parent of the module; in the other 10 the collector is inside test_n.py.
- Your choice: D3 could treat the second 10 as a copy in another file (point 4). If they may stay, the block should say so.
- Wording: see the full text of 2.1 below.

**3. Finding 2 of result--4 is missing, and the worker would take out a condition that a regression needs.**
- Words: "findings 1, 3 (by class), 6 and 7 of result--4".
- Its project asks by module and passes on 86f3cea. So "run it on 322bc21 first" would very likely make it an older case.
- By class it is a regression:
  - All 24 shapes by class with a collector in another directory that leaves out a test pass on the state read (R6/rev18/code/work/tells-new-env390.*, rows `c-...-otherdir-own-leaves`).
  - By reading, 322bc21 collects such a class itself and gives the error.
- The condition `in_place` in `_through` is what cures it.
- Wording: "findings 1, 2 and 3 (each by class), 6 and 7 of result--4".

**4. "the module class that takes its tests with session.genitems (finding 1 of result--1) is one, refused on 322bc21 as well" is true only where it leaves a test out.**
- The worker's table R6/wsl/n6/reach/out-65.txt has module classes that make the tests anew, or give their own children, after session.genitems. Their whole run passes in the first column and is refused in the second.
- The columns have no names. By the code, the first is 322bc21 or 86f3cea and the second is the state read.
- code52 was written for these shapes. By the block's words it would count as "for another case alone" and come out.

**5. "What you have already written for another case alone comes out again" has no limit.**
- By the letter it also covers code that rev18 has read, such as `other_directory` (code47). On 322bc21 the command in those cases ran "a part of the group" (result--2, verdict 6), so it was not right there either.
- The same bullet list wants findings 1 and 2 of result--3 put right in that very function.
- Taking it out would mean removing reviewed code with its tests and entries, and 2.2 allows no further review round.
- Wording: "What you have written since rev18 read the code (code49 to code52, with their tests and entries) for another case alone comes out again; what rev18 read stays."

**6. The numbers can be counted from 0.**
- The worker does this: pass9/code51.py line 1 calls "findings 3, 5 and (docstrings) 4" what are findings 4, 6 and 5 of result--4 counted from 1.
- Read that way, the list names other cases and a finding 7 that does not exist. "The second case of also_found" becomes the one "BY MODULE, a regression against rev16 only".
- Wording: "(all numbers here count from 1)", and "the silent pass by class in also_found".

### 2.1 with all six corrected

"- 2.1 Take in what rev17 and rev18 found (all numbers here count from 1). Points 1 to 6 stay, and 7.1 to 7.8 hold. For the rest, 322bc21 and 0.2.1 say what is right, also where a sentence of D3 says otherwise:
  - A run, or the command of an error, that is right there and wrong on the state that rev18 read, you put right in the code. That is at least:
    - result--1: findings 2 and 3, each by class (a test given in the report of a directory that the hook makes the parent of its module; a collector that has the path or the node id of the file, or is the parent of the module, given in another file or at the end); finding 4; of finding 1, the tests taken with session.genitems and given in the report of another directory. For finding 3, run the shapes by class of result--2, verdict 3 (docs/work/verify/f3.txt) on your last code.
    - result--3: the command in findings 1 and 2; that the run by the path is refused is point 3 and stays.
    - result--4: findings 1, 2 and 3, each by class, 6 and 7.
    - rev17/verify-code.json: verdict 2, and the silent pass by class in also_found.
    - Your table wsl/n6/reach/out-65.txt: the whole runs that pass on 322bc21 and are refused on that state.
    - Where a finding compares with tree47 or 86f3cea only, run it on 322bc21 first, by module and by class. What no small change puts right goes on the list of points, as something that this round made worse.
  - For every other case add no code of its own. What the code for a case above puts right with it stays, with its tests and entries, and the report says so: a module class that leaves out one of the tests it takes with session.genitems (finding 1 of result--1) is one, refused on 322bc21 as well, and no plugin that you know does it. What you have written since rev18 read the code (code49 to code52, with their tests and entries) for another case alone comes out again; keep it as a patch in r6/ beside its point. What rev18 read stays. [from "Let no sentence of D3 promise" on as it is]"

## Your question 2: the newest code against this 2.1, by reading

- **Stays:** `_through`, `_collect_in`, `type(one) is pytest.Module`, `_in_the_run` (code52), code50, and the `try` round `commonpath` in code51.
- **Comes out:** `in_another` in code51 (finding 4 of result--4). 322bc21 names `test_m.py::TestK` too (`_argument` in its classify.py), so the command is "not found" there as well. No regression needs it.
- **Comes out, unless you let it stay:** the class flag in `_typed`, which only the node id of a class needs. tests41.py has already turned a D3 test round for it ("..._says_which_tests_the_class_has" is now "..._does_not_say_which_tests_it_has").

## Improvements

**7. 2.1, "goes to the head of the list of points"** contradicts 3.2, "the heaviest first".
- Finding 2 of result--3 would lead the list, though no known plugin does it and no small change cures it. Of the commands its reader tried, only one with `--keep-duplicates` ran both tests, and its proposed fix is a recorded limit.
- The wording above has this. 2.3 can stay as it is.

**8. Section 4 leaves out the number of parts at once.** This one is costly.
- Words: "with the cores, the number of workers and the limit of the load that the user has confirmed by then".
- Read as complete, 6.2 runs one part at a time even if the user has confirmed more. By the worker's figures (588 entries, 4 to 4.5 minutes each) that is about 40 hours.
- Wording: "with the cores, the number of workers, the parts at once and the limit of the load that the user has confirmed by then; what he has not confirmed stays as the prompt has it. Where the code of tests/mutation_part.py has changed by then, 6.3 is every trial of plan line 235."

**9. 3.2 against 3.5 for points 13 to 15.**
- 3.2 wants alternatives and a recommendation for each point. 3.5 wants only what was seen. The prompt for this machine (lines 19 and 20) also asks for a recommendation.
- Wording, 3.5: "For points 13 to 15 ..., in place of 3.2 and of what the prompt asks: what you have measured and seen so far, and what not."

**10. 3.3, "those of 2.1"** (my wording) also covers the regressions put right, on which the user decides nothing. Wording: "(1 to 6, the one of 1.2 and what 2.1 lets stay)".

**11. 2.1, "What the code ... puts right with it stays"** does not say whether its tests stay. Without them, entries for that code could go undetected. The wording above has "with its tests and entries".

## Found right

- **My earlier findings:**
  - Correctly taken in: errors 1, 4 and 10, and improvements 14, 16, 17 and 18.
  - Error 2 is taken in but for 3, 4 and 6 above; error 3 but for 1; error 11 but for 10; improvement 13 but for 2.
  - Improvements 12 and 15 went with the second block.
- **Cases in 2.1 that are right on 322bc21 and wrong on a state of this round:**
  - Shown by runs: finding 2 of result--1 by class; its finding 4; the other-directory part of its finding 1; findings 1, 3 (by class) and 7 of result--4; verdict 2 and the silent pass by class in verify-code.json.
  - By reading: finding 6 of result--4 (322bc21 has no `commonpath`).
  - For the command only: findings 1 and 2 of result--3.
- **The rest of the block:** introduction, 1.1, 1.2, 2.2, 2.3, 2.4, 3.1, 3.4 and 3.6. The points named in 3.5 match decisions.md. No reference to the second block is left. Nothing in the block can be read as leave to push, to start 6.2 or 6.3 early, or to take back points 1 to 6.
