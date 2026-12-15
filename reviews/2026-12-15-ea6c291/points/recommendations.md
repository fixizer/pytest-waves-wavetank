# The reviewer's recommendations on the points of the block's 4.2, and the user's answer

On 2026-12-15 the user asked for a review of the points with which the block of ea6c291 settled what the rules
left open, from several sides. Three reviewers judged each point independently: correctness and alternatives
(`M-report-1-correctness.md`), implementation risk and testability (`M-report-2-risk.md`, with its toys in
`risk-toys/`), and rules, necessity and attribution (`M-report-3-rules.md`). The reviewer weighed the three and
recommended the following. The user answered "권장안으로 진행" (proceed with the recommendations) the same day.
`blocks/ea6c291-followup.txt` carries them out as the user's decisions of 2026-12-15 (its 4.2), and lists the
plain corrections apart (its 4.3).

| Point | Recommendation | Why |
|---|---|---|
| 1.1 blocked output | Replace the mechanism: the script never waits for its output; a line that the output cannot take is left out of the output, never out of the record. The loop, the queue and the threads stay. | Both cases are fixed (shown with the real loop and a stand-in check). Timing and writing from the reading thread would change the order of the locks of three threads on the planned path (a silent deadlock estimated in about 2 % of full checks). The correctness review kept the block's way; the risk review replaced it; the rules review noted that it rewrote the planned path for an off-path defect. |
| 1.2 newline in a name | Confirm, as a correction: made visible per item; command lines exact; U+0085, U+2028, U+2029 refused. | |
| 1.3 state commands | Confirm with: a generous limit (the implementer's value), expiry ends the command's process group, `setpriv --pdeathsig KILL` started from the waiting thread, `setpriv` a needed tool (a refusal of its own without it), the moment before the signal is set documented, the records script with the limit but without the wrapper. | |
| 1.4 hidden files | The stricter way: a clean tree has no untracked file, ignored or not, but below `__pycache__/` and `src/pytest_waves.egg-info/`. | The root `.gitignore` hides `*.egg-info/`, and pytest collects a test file below `tests/x.egg-info/` (tried). |
| 1.5 failures of the script | Confirm with: from the `command:` line on; after the check has ended nothing is ended; the handler and `_fail` end a part once; `_fail` never waits for the output; a failure of the reading thread raised by the loop. | Two latent defects reproduced with the real `_fail`. |
| 1.6, first point | Confirm, as a correction. | |
| 1.6, fourth point | Document instead of changing the code. | No verdict and no mark changes; changing it would copy the check's line forms into the part script. The reviews split; with 1.1 replaced, the loop is not rewritten. |
| 1.6, last point | Confirm, for all three scripts. | |
| 1.7 helper runs | Confirm; the refusal trial made so that it cannot write into `/tmp` or `/`. | |
| 2.1 cut off before the control | Confirm with: it needs 1.5 from the `command:` line on; a run with pytest-xdist 3.8.0 that is cut off stays named; a failure of the script before the control is a failed control (the stricter way). | |
| 2.3 order in one second | Confirm; the rank by path out of every order. | |
| 2.4 "did not start" | Compare the whole first line but RECORD; only a run neither with the option nor a trial clears it. | Comparing the arguments alone would let a run with 3.9.0 clear one with 3.8.0. |
| 2.6 STALE | First half a correction; second half (STALE of another commit only listed) confirmed, said to loosen the wording. | |
| 2.7 | Corrections. | |

Added to the decisions on the same recommendation: `git status` that writes to its error output counts as "not
read"; a Python that runs the helper is told in the list of processes (the stricter way); a failure of the script
after the control is reported, and the work stops until the cause is found, its earlier lines counting; the
handlers kept until the state after of a normal end is written; the clone of the check holds no
`.claude/settings.local.json`, which the global ignore file of git on the machine of the check hides; and, offered
as optional and included, `-c core.fsmonitor=false` for the git commands that read the clone.
