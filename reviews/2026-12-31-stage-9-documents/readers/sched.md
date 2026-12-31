# Review of a8e6aee: the error for another plugin's scheduler (open item 29)

## Result

- **The rule works.** Where another scheduler takes the place of that of pytest-waves, the run ends with exit code 4, no test runs, and the class is named. I ran six ways to give a scheduler, in all three environments.
- **The text around it does not hold everywhere.** Nine statements are wrong, or right only for some hooks or cases (section 1).
- **The core of the rule has no listed test**: that it asks for *that* worker (section 5).
- **The README paragraph** does not tell users which case they are in (section 6).

I recommend keeping the rule, correcting the sentences, and letting the user decide on one tried addition that closes the third limit (section 3).

**How to read this**
- F is the folder of the task. The documents are in `F/repo/docs/design`; I call them concept, architecture, open-items and plan.
- Line numbers are those of the checkout (5825c89). Those at a8e6aee are in brackets where I noted a difference.
- "3.9.0" is side/env, "lowest" is low311, "dev" is dev2.
- "Asked first" means a plain or `tryfirst` hook that pytest-xdist takes before that of pytest-waves, so pytest-waves never makes a scheduler.
- "Wrapper" means a hook wrapper that replaces the scheduler that pytest-waves has already made.
- My scripts are in F/notes and run with `python3 -B`. I ran everything unless I say "read".

## 1. Wrong statements

**1.1 A scheduler around that of pytest-waves that hands everything on can still get the error.**
- **Where:** architecture:126 [116] ("Nothing changes where another plugin ... puts one of its own around it that hands everything on to it"; "so a scheduler that does not have the worker there is not in use"), open-items:832 and :833, architecture:306 [287].
- **What is wrong:** it also has to hand on each worker at once and as the same object. Otherwise the check does not find the worker, although the waves hold.
- **Evidence:** `t07b_around.py 390,low,dev`, `-n2`. I tried one stand-in that gives a worker only together with its test list, and one that gives it in an object of its own.
  - 0.3.0: "8 passed" in wave order; with a failure in the first wave "1 failed, 2 passed, 6 skipped".
  - Prototype: exit 4, "another plugin or a hook gives out the tests in a way of its own, with the scheduler conftest.Around, so they cannot run in waves".
- **How bad:** wrong statement and a missing limit, but no known plugin is harmed. pytest-threadlanes 0.2.0, the only wrapping plugin I found, has both shapes (read: `LaneMux.add_node` and `add_node_collection` in its `controller.py`), and its waves do not hold anyway:
  - I added the missing attribute `numnodes` to throwaway copies (`t33_lanes_numnodes.py`, pytest-xdist 3.8.0).
  - 0.3.0 then ran the first two tests over and over, until my 40 s limit. The plugin calls `schedule()` repeatedly, and pytest-waves plans anew each time (item 26).
  - The prototype ended that run with exit 4, naming `LaneMux`. The strict rule is right there.
- **Proposed:** "... that hands each call on to it at once and with the same worker". For the second sentence: "is not in use, or stands behind one that changes what it gets". New limit: "A scheduler around that of pytest-waves that gives it a worker only with its test list, or in an object of its own, gets the error although its waves could hold (tried with stand-ins)."

**1.2 "exit code 5" where a worker goes down before any test list.**
- **Where:** architecture:143 [133], open-items:831.
- **What is wrong:** right only for a hook that is asked first. With any wrapper it is exit 1 with an error for the worker.
- **Evidence:** `t03b_down.py 390,low,dev proto,030`, the same with 0.3.0 and the prototype. Asked first: "no tests ran", exit 5. Wrapper (new kind, old kind, `tryfirst` registered later): "ERROR gw0 - worker gw0 went down with no test running on it", exit 1.
- **How bad:** wrong statement.
- **Proposed:** "that run ends with exit code 5 where pytest-waves was not asked for its scheduler, and with exit code 1 and the error for the worker where a wrapper has replaced it".

**1.3 "0.3.0 passes without a test" where a worker goes down after the first list.**
- **Where:** open-items:829, architecture:306 ("which passed without a test before"), and the commit message.
- **What is wrong:** true only for a hook that is asked first. With each wrapper 0.3.0 ends with exit 1 and the error for the worker.
- **Evidence:** same script, all three environments.
- **How bad:** wrong statement.
- **Proposed:** add "and the hook is asked before that of pytest-waves".

**1.4 The third limit fails "with an internal error".**
- **Where:** open-items:837.
- **What is wrong:** that is one shape of four.
- **Evidence:** `t08b_third.py 390,low,dev`, 0.3.0 and prototype alike.
  - Handing on `add_node` alone, or also `remove_node`, or also `add_node_collection`: exit 1 with the errors for a missing verdict ("wave 'web' has no verdict, so the test was not run (pytest-waves malfunction)").
  - Handing on the finished tests too: exit 3, `ValueError: list.remove(x): x not in list`.
  - None passed, and none names the scheduler.
- **How bad:** wrong statement.
- **Proposed:** "With stand-ins the run failed all the same: with the errors for a missing verdict, or, where the finished tests are handed on too, with an internal error. Neither names the scheduler."

**1.5 Sentences that the third limit contradicts.**
- **Where and what:**
  - architecture:126 "No wave gets a verdict then." is false for a wrapper that hands everything on, which the same bullet names at its end.
  - architecture:123 [113] and :145 [135] say that another scheduler leads to a missing verdict "until the error of open item 29 is implemented".
  - open-items:61 and the parenthesis in :810 say that in 0.4.0 such a run ends with the configuration error.
- **Evidence:** `t32_third_text.py`: with the prototype, both kinds of missing-verdict errors still come through the third limit, in all three environments.
- **How bad:** contradiction.
- **Proposed:** "Where that one hands out the tests itself, no wave gets a verdict." For the others, add "but for the third limit of item 29".

**1.6 "where no worker starts (without `-n`; the second limit below is an exception)".**
- **Where:** open-items:832.
- **What is wrong:** workers also start without `-n`, and the exception applies to `--waves-plan` as well.
- **Evidence:**
  - `t09_options.py` (3.9.0): `-d --tx 2*popen` and `--dist each --tx 2*popen` give exit 4. `-n0` starts no worker and passes.
  - `t11_plugins2.py` (pytest-xdist 3.8.0): `--lanes=2 --waves-plan` gives exit 3 with 0.3.0, and exit 4 with the new error with the prototype.
- **How bad:** wrong in part.
- **Proposed:** "with `--waves-plan`, and where pytest-xdist starts no worker, as without `-n` and `--tx` or with `-n 0` (the second limit below is an exception to both)".

**1.7 "They tell it whatever the plugin did".**
- **Where:** open-items:833, architecture:126.
- **What is wrong:** a plugin that replaces `dsession.sched` after the worker was added goes unnoticed with `-n1`.
- **Evidence:** `t21_swap.py`, all three: exit 1, 8 errors, as with 0.3.0. With `-n2` the second worker shows it (exit 4).
- **How bad:** wrong statement, minor. I found no plugin that does this.
- **Proposed:** "whatever hook the plugin used", and a limit for this case.

**1.8 pluggy: "the one that is registered later stands outside, unless only the first is `tryfirst`".**
- **Where:** open-items:843.
- **What is wrong:** a later `trylast` wrapper stands inside too, with the first one plain or `trylast`.
- **Evidence:** `t12_pluggy.py`, pluggy 1.7.0, Python 3.15.2 and 3.11.15, old and new wrappers mixed. The conclusion drawn from the sentence is right.
- **How bad:** wrong statement, minor.
- **Proposed:** add "or the later one is `trylast`".

**1.9 "§1 to §4, §6 and §8".**
- **Where:** open-items:830, plan:85.
- **What is wrong:** §5 is changed and marked too (architecture:219 [208]). The commit message has it right.
- **Proposed:** "§1 to §6 and §8".

## 2. Cases the rule covers badly or says too little about

**2.1 The new error hides more than the two things named** (open-items:831). Missing case. It also comes before, or in place of:

| Case, with another scheduler | 0.3.0 | Prototype |
|---|---|---|
| Wrong node id, `-n2 test_a_install.py::nope` | 3.9.0, dev: exit 4, "not found: ...::nope". Lowest: exit 5 without an error, also without another scheduler | exit 4, only the scheduler error |
| A hook raises `pytest.UsageError` in `pytest_collection_modifyitems` | 3.9.0: exit 4 with its text. Lowest: exit 3 | exit 4, only the scheduler error |
| No test selected (`-k nothing_matches`) | exit 5 | exit 4 |
| Workers collected different tests | exit 1 | exit 4 |

The order is defensible, because the other error shows once the plugin is out.
Proposed: "It comes before everything that the worker's collection has found: a configuration error, a usage error of pytest or of a hook, collection errors, test lists that differ; and also where no test is selected."

**2.2 The error text can be of little use.**
- For a conftest that gives a scheduler of pytest-xdist, it names only `xdist.scheduler.load.LoadScheduling`, which does not say who gave it. pluggy knows: `config.hook.pytest_xdist_make_scheduler.get_hookimpls()` gave the path of the conftest, `pytest_timing` and `load_test_plugin` (`t26_names.py`, 3.9.0). Naming the givers is an option for the user.
- "leave that plugin or hook out" asks too much for pytest-timing: leaving out the option, the ini setting or the environment variable is enough. Proposed: "that plugin, hook or option".
- Exotic: where a wrapper asks the hook a second time, the text names `pytest_waves.scheduler.WaveScheduling` as the other scheduler (`t20_dsession.py`).

**2.3 Two notes, no change needed.**
- Whether the error comes can depend on the arguments. A `tryfirst` hook in `suite/deep/conftest.py` is not loaded in the controller with `pytest -n2` (8 passed), but is with `pytest -n2 suite/deep` (exit 4).
- With `-f -n2` (`--looponfail`) the error ends the loop with a traceback, as every configuration error does.

## 3. An addition for the user to decide

I tried a second check besides the proposed one. It raises the same error when a test starts, or when a worker reports a left-out test, although the scheduler of pytest-waves has planned nothing (`_unfinished is None`). The code is in F/both.

| Case | Prototype | With the second check |
|---|---|---|
| Third limit, all four shapes | exit 1 or 3, scheduler not named | exit 4, named |
| `dsession.sched` replaced, `-n1` | exit 1 | exit 4, named |
| Every other stand-in, option and plugin I ran | | same as the prototype |
| Tests of the project (3.9.0) | the 4 known cases fail | the same 4, nothing else |

- No test body ran in any run that ended with the error.
- **Recommendation:** take it. It closes the third limit and makes most of 1.5 true.
- **Still unnoticed (reasoned, not tried):** a scheduler that lets pytest-waves plan and hands out tests besides. A controller plugin that logs a test start by itself before the tests are planned could trigger the check wrongly.
- **Not recommended:** the late check *instead of* the proposed one (F/alt). It lets the stand-ins of 1.1 pass, but would let pytest-threadlanes with `numnodes` run without end.

## 4. Missing places

- **open-items:59 to :73 (item 4):** lists the exceptions to "no checks during the run" and says which can stop a run by mistake. The new check is one more, and can do so (1.1), but has only a parenthesis there. Unclear.
- **README:102:** "an error is reported for the worker if no test was running" is not so where the other hook is asked first and the worker goes down before any list (1.2). pytest-xdist still prints "worker gw0 crashed". Minor.
- **concept:278:** "the waves do not hold either" is not true of the shapes in 1.1. Minor.
- I found no further place in the README, CHANGELOG, CONTRIBUTING, CLAUDE.md, the review document or the scripts. The changelog entry comes with the code.

## 5. The listed tests (architecture:306)

I ran the listed scenarios against 12 changed versions of the check (`t24_mutants.py`, 3.9.0).

**Rules without a listed test**
1. **"that worker".** With `not self._scheduler.nodes` in place of `node not in self._scheduler.nodes`, no listed test fails. A stand-in that gives pytest-waves only the first worker tells them apart: exit 4 against exit 3 after all 8 tests ran (`t25_differ.py`, all three).
2. **The text.** Only the class is asked for. A text without `--no-waves`, or with another reason, goes unnoticed. Assert the whole line.
3. A worker that goes down before the first list (the statement is wrong as well, 1.2).
4. `--maxfail` and Ctrl-C. `tests/test_parallel.py:116` has the parameters for the other configuration errors, so a case fits there.
5. Old-kind wrappers, `-n 1`, a wrapper together with a worker that goes down, an empty selection.

**Listed tests that prove less than they seem to**
- `-x`, `--no-waves`, `--waves-plan` and "without `-n`" pass even with `if True: raise` as the check.
- The undeclared wave has exit code 4 with 0.3.0 too, so the test must assert which error comes.
- The worker that goes down must use a hook that is asked first; otherwise 0.3.0 does not pass there.

## 6. What a README user would get wrong (README:98 [73])

- They cannot tell whether their plugin "has no effect" or "is a configuration error", because that depends on which one pytest-xdist uses.
- "A plugin that puts its own way around that of pytest-waves" reads like a workaround, with no example and no outcome.
- "Leave such a hook, option or setting out" also covers those without effect. A plain hook in the root conftest, pytest-smoke, pytest-balance and pytest-node-dependency all ran with the waves intact.
- "`--dist` has no effect" is not so with pytest-timing: `--timing-cpus` with `--dist loadscope` passes, with `load` or `worksteal` it is the error.

**Proposed:** "Where another plugin or a hook distributes the tests to the workers in a way of its own, that has no effect as a rule. Where pytest-xdist uses it in place of that of pytest-waves, as it can with `--timing-schedule`, `--timing-cpus` and `--timing-memory` of pytest-timing, the run ends with a configuration error before any test runs: leave such a hook, option or setting out, or run with `--no-waves`. A plugin that changes how pytest-waves distributes the tests, as pytest-threadlanes does with `--lanes`, can make the run fail."

README:87 [62] is right.

## 7. Comments and docstrings that change with the code

- `src/pytest_waves/plugin.py`:
  - :10-20, module docstring
  - :487-503, `leave_out`: "nothing gives one"
  - :1353-1364, `pytest_xdist_make_scheduler`
  - :1374-1392, `pytest_xdist_node_collection_finished`: "End the run with the configuration error that the worker found, if any"
  - :1470-1485, `pytest_runtestloop`: "or a hook has given pytest-xdist another scheduler"; "unless the scheduler is another one"
- `tests/test_parallel.py`: :865-905 and :908-945, with their comments.
- `tests/test_changes.py`: :1567-1576, comment at :1572.
- `tests/mutation_check.py`: the entry at :5513-5517 stays, as item 29 says. New entries are needed.

## 8. Checked and right

- **Order of events (read):** `add_node` comes before the hook in 3.8.0, 3.9.0 and e9e1e42, and the source lines cited in architecture §4 are right.
- **Hooks that change nothing (all three):** only looks, gives none, asked after, `trylast`, plain hook in the root conftest: 8 passed. A wrapper that gives None: exit 3, as with 0.3.0.
- **With `-p` (3.9.0):** a plain hook in the module passes; `tryfirst`, or a plain hook registered in `pytest_configure`, gives the error.
- **No class to name:** with `sched` or "dsession" taken away, the error names none (all three).
- **Stops:** import error alone, with `--continue-on-collection-errors` or `--maxfail=2`: exit 4. `-x`, `--maxfail=1` and Ctrl-C: exit 2, nothing on the scheduler.
- **Options with another scheduler (3.9.0):**
  - Exit 4: `-n1`, every `--dist` mode with `-n2`, `-n auto --maxprocesses 2`, `--max-worker-restart`.
  - Pass: no `-n`, `-n0`, `-p no:xdist`, `--no-waves`, no `waves` setting. `--waves-plan` prints the plan (exit 0).
  - No worker is replaced in a run with waves.
- **Plugins:** pytest-timing 0.4.0, pytest-xdist-load-testing 0.2.4, pytest-rerunfailures 16.7 and pytest-threadlanes 0.2.0 do what item 29 says.
- **open-items:842:** both replacements for today's tests pass with 0.3.0 and the prototype in all three. With the condition cut to `if not self._crashed:` the second fails, as it says.
- **Tests of the project (3.9.0, `-n 8`):** "2450 passed" at a8e6aee. With the prototype 2446 pass, and the four named cases fail.
- **The three document scripts** pass at a8e6aee and at 5825c89.
- **"no plugin is known that does so":** holds after a scan of the latest release of 2,736 PyPI packages with "pytest" or "xdist" in the name. Five more than open-items:811 lists have the hook, all asked after pytest-waves: pytest-sources, pytest-appium-scheduler, pytest-custom-scheduling, pytest-lisa, pytest-node-dependency.

## 9. Not checked, and side effects

- **Only read:** pytest-custom-scheduling and pytest-lisa; pytest-persistence, pytest-xstress and pytest-boorst with waves.
- **Not checked:** Python 3.15.3 (I had 3.15.2), the date of e9e1e42, workers on other machines, Windows and macOS, projects outside PyPI, the mutation check of the project, the subwaves commit, and the user's decision of 2026-12-29 beyond what the documents record.
- **Side effects outside F:** pip used its default cache in /root/.cache/pip. A few early `python` calls in the side environments ran without `PYTHONDONTWRITEBYTECODE`, so they may have written bytecode there. I installed nothing into them.
- F/repo is clean, F/prototypes is unchanged, and no process of mine is left.
