Worker's report of the follow-up commit 46b05d6 (relayed by the user, 2026-12-10). Final part, verbatim:

The follow-up is committed as 46b05d6 and pushed to `stage-8-whole-group-selection`; main stays at 903aef4. The three document scripts pass, 520 tests pass, and CI passed in all 9 jobs (run 48497533618). I have not started the full mutation check.

## Places changed

- **Code**
  - `plugin.py`: `_whole` no longer reads whether the wrapper was entered; the flag is gone and the docstrings follow.
  - `classify.py`: `_asks` only lets a marker in a form shown ask (decision 21).
- **Tests** (`tests/test_whole.py`): 39 new cases. The collectstart log is now one file per process, read through a small helper.
- **Mutation list**: 296 entries, 27 new and 8 rewritten.
- **Architecture**
  - §2: how a whole collection is told, the C7 case, the limits, `shouldstop`, decisions 21–23, the path.
  - §4: a row for `Config.invocation_params.dir`, and what was learned about pluggy.
  - §6: the new cases.
  - §7: the removed-entry sentence corrected, and the review's record.
  - Introduction.
- **Open items**
  - Item 9: the missed condition, and what the path relies on.
  - Item 11: which error a parallel run reports when workers differ.
  - Item 21: decisions 21–23, "Undecided" replaced by a pointer, the boundary of five, `--fixtures`, the review's finding with rejected ways and limits, and my own runs.
- **Plan**: history corrected to 269, a new entry, §6 times and parts.
- **CLAUDE.md**: the time of a full run.
- **CHANGELOG.md**: `--waves-plan` shows which groups allow no partial selection.
- **README**: clause (ii) now reads "groups it by its class and has it".

## New tests and what each failed against

| Test (cases) | Failed against |
| --- | --- |
| `test_wrapper_that_raises_before_its_yield_and_is_caught_leaves_a_whole_collection` (2) | fc220a3 |
| `test_marker_in_a_form_not_shown_asks_for_nothing` (12) | fc220a3 |
| `test_pytest_main_called_while_an_exception_is_handled_with_a_hook_that_catches` (1, sequential) | note made when the wrapper completes, compared |
| `test_collector_whose_own_collection_failed_is_not_collected_again` (2) | X5 |
| `test_doctests_are_classified_where_only_the_functions_of_the_module_ask` (2) | X6, Y44 |
| `test_class_is_checked_only_through_a_selected_test_in_its_group_by_class` (2) | X7 |
| `test_keyword_false_written_out_is_the_default` (2) | Y7 |
| `test_path_in_the_error_is_from_the_directory_of_the_run_whatever_the_current_directory` (2) | Y33 |
| `test_class_is_checked_only_when_a_test_directly_in_it_asks` (2) | N1 |
| `test_error_says_how_to_run_a_nested_class_from_the_directory_of_the_run` (2) | N2, N3 |
| `test_error_names_the_tests_left_out_in_the_order_of_the_collection` (2) | N5, N6 (and N4) |
| `test_module_collected_twice_counts_with_the_children_of_its_last_report` (2) | N7 |
| `test_test_of_another_plugins_module_collector_is_a_test_of_the_modules_group` (2) | N8 (also X6, Y44) |
| `test_tests_of_any_collector_inside_the_module_are_tests_of_its_group` (2) | N9 |
| `test_error_with_exactly_five_and_with_six_tests_left_out` (2, literal strings) | X13, X14 |

Fourteen cases failed against fc220a3; the other 25 pass there and each fails against its change. The new tests also pass on Python 3.11.15 with pytest 9.0.0 and on pytest 26a3e48.

## Entries and what killed them

All 36 ran by name in three parts of 12 (76–77 minutes each) and all were killed.

| Entry | Killed by |
| --- | --- |
| a collection checked whatever ended it | `x_stops`, `ctrl_c` (6) |
| told by `session.shouldfail` alone | `ctrl_c`, `a_plugin_stops`, `hook_that_raises_after` (4) |
| told by the pending exception alone | both `pytest_main_called…` tests (2) |
| pending exception not compared | `ctrl_c`, `hook_that_raises_after` (3) |
| `session.shouldfail` not read (new) | `x_stops` (2) |
| note when the wrapper completes, compared | `…with_a_hook_that_catches` alone (1) |
| note when the wrapper completes, not compared (own flag) | `hook_that_raises_after`, `hook_that_catches`, C9, C7 (5) |
| check only where the wrapper was entered (new) | C7 test, both modes (2) |
| X5 own collection failed, collected again | `own_collection_failed` (2) |
| N7 first report kept | `collected_twice` (2) |
| N6 module collectors in reverse order | `order_of_the_collection` (2) |
| N8 only pytest's own module collectors | `another_plugins_module_collector` (2) |
| collected without the hooks of `collect_one_node` (new) | `not_collected_again`, `fails_to_collect`, … (6) |
| `--keep-duplicates` (rerun, its test changed) | `node_id_has_a_report` (2) |
| True on a marker of any kind asks | `does_not_count…not_checked` cases, … (8) |
| what asks compared with the wave | `trigger_does_not_look_at_the_wave` (2) |
| decision 21: name beside `by=` / unknown keyword / `stop_on_failure=1` (3 entries) | its 4 cases of `form_not_shown` each |
| X6 only the collectors that ask classified; Y44 only if all ask | `another_plugins_module_collector`, `doctests_are_classified` (4 each) |
| a module checked for any selected test (new) | `check_that_another_plugin_collects`, `by_class_in_the_module`, … (6) |
| X7 class of a test of any kind of group | `class_is_checked_only_through…` (2) |
| N1 a nested class asks | `…directly_in_it_asks` (2) |
| Y7 False counts as True | `false_written_out` (2) |
| a group without a selected test (new) | `group_is_its_wave_its_kind_and_its_key` (2) |
| decision 23: disagreement after the partial selection | `groups_by_class`, `another_plugins_module_collector`, … (8) |
| decision 23: own-marker errors after a partial selection | 10 cases of `counts_with_its_own_errors` |
| N5 own tests first | `order_of_the_collection` (2) |
| N9 only modules and classes searched | `any_collector_inside` (2) |
| N4 first five by node id (new) | `whatever_selects_it`, `last_failed`, … (10) |
| X13 "and 0 other"; X14 "others" | `exactly_five` (2 each) |
| Y33 path from the current directory | `whatever_the_current_directory` (2) |
| N2 last name only; N3 node id from the root directory | `nested_class_from` (2 each) |

The entries marked "new" without a review letter come from changes the review found already detected (X1, X4, X9, X10, X15, N4) and from decision 23's first order. I added them because they state rules the list lacked.

## Count and time

- The list has 296 entries.
- One run of the 520 tests takes about 5.9 minutes.
- A full run takes about 1750 minutes: 22 parts (`--part 1/22` to `22/22`) of 13 or 14 entries, at most about 88 minutes each.

## Where running differed from the review

- **S26b is wrong only sequentially.** The bare re-raise after the yield gives the partial-selection error (4) where pytest gives 3 in a sequential run; with `-n 2` it ends with pytest's 3. The limit is recorded that way.
- **More entries went stale than the review listed.** The review named five in `plugin.py`; "note made when the wrapper completes, compared" also held the removed flag, so six went stale. Its change stays the same, and it is killed by C9 alone, as the review said. Rewriting `_asks` for decision 21 made two more stale ("True on a marker of any kind asks", "what asks compared with the wave"); both were rewritten and killed.
- **The chdir-worker limit needed an absolute argument to reproduce.** pytest-xdist refuses a relative one ("not relative to an rsync root"). The error then ended with `pytest proj/sub/test_m.py`, the path from the worker's directory.

Everything else held as the review states. That includes the 22 case projects on pytest 9.0.0, 9.2.0 and 26a3e48 in both modes, the four rejected ways, and the source lines for the directory of the run. The 224 scenario runs still give 0 differences with the new code.
