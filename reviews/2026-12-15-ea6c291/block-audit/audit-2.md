CHECK OF THE REVISED BLOCK (sha256 3d60751b…)

I diffed the revision against ea6c291-followup-before-audit.txt. I checked the new expected results by running the records script of ea6c291 with the proposed changes applied in memory only (helpers and outputs in $SP/rea6/A/: tools/patched_records2.py, tools/p21.json, p21-*.out, w11-trial-patched.out, cdl-*.out, z04-patched.out). Nothing was written into any checkout.

**(1) Findings 1 to 21**

Every finding is resolved except for these leftovers:
- **Finding 7 (1.3):** "as plan line 210 accepts" should be line 211. Line 210 is "How a name is passed"; the 1.5 s stop is accepted in line 211.
- **Finding 11 (1.6, r1 point):** "(line 812)" should be line 814. Line 812 is `text = _plain(...)`; the verdict test is at 814.
- **Finding 21 (2.1 quote):** the quoted words "The cause is found and the part runs again" are attributed to "plan lines 200 and 223". Line 200 actually says "find the cause and run the part again". Write "(plan line 223; line 200: 'find the cause and run the part again')".
- **Finding 20 (2.5):** the new expected results are wrong; see (3).
- **Wave tank:** the re-copied records now keep their command lines and contain no session path. They are still uncommitted, so the GitHub paths in the block do not resolve yet.

**(2) What the revision made wrong or contradictory**

- **2.1, the new definition of "missing because cut off":** it is right against the code and plan lines 199, 200 and 223.
  - "No exit code" covers exactly two of `_control_text`'s texts: "cut off before the line of its control" and "no control line, and no exit code: the part was killed before it".
  - C14's text, "the check ended with exit code N", goes with failed controls.
  - The fourth text ("selects no entry, or refuses its arguments") has no held entries, so neither line 1287 nor lines 1235 to 1244 touch it.
  - With both places changed in memory:
    - N05 with its run by name: nothing to deal with, nothing to run again, exit code 0.
    - N05 without that run: entries 68 to 78 are named and "find the cause" is not.
    - The worker's 2.12a: entries 2 and 3 are named, nothing to deal with, exit code 1.
    - C14 and M04: output identical to now.
  - Two corners are left open:
    - **Script failures:** under "none and no exit code", a run whose script failed before its control also counts as cut off. That covers exit code 3 with a "tests/mutation_part.py failed" line, and a failure at lines 767 to 770, which leaves only the `command:` line. Either say so, or count such runs as a failed control.
    - **Runs by name:** "no longer name such a run" can be read as covering runs by name cut off before their control. The cases do not tell the two readings apart. Say which.
- **1.5 against `_fail` and the handler:** consistent as a change.
  - Today `_fail` writes no state after; the Wanted adds one, written after the failure line, which is the handler's order ("cut off", then the state).
  - "Where it can be written" also covers the case where the failure is in the state after itself, provided the retry is guarded.
  - Against 1.1's ordering: 1.5 does not say that, at a failure, the lines the reading thread has read and the held "this run" line come before the failure line, as 1.1 requires at a cut-off. Today `_fail` drops both: it sets `owner`, and `pending` is written only by the handler. The last entry's line is then left without its "this run" line. That is the safe side, since such a line does not count, but one sentence would align 1.5 with 1.1.
- **1.3, prctl against plan line 211:** consistent. The parent-death signal leaves the commands in their own process group. Two caveats in the docstring would help:
  - It reaches the command itself, not what that command starts (git, pip and df start nothing here).
  - Setting it from `preexec_fn` is documented by Python as unsafe while other threads run, and the sampling and reading threads do run during the handler's state. A wrapper such as `setpriv --pdeathsig KILL` avoids this.
- **4.2 against sections 1 and 2:** "the points of 1.6" now includes the N3 point (control characters refused; `git status` writing to its error output counts as "not read"). Those are the implementer's decisions, which 3.1 and 3.5 mark as theirs. The list also includes plain corrections by settled rules: exit code 120 becoming 2, `python3.15t`, and the docstring of the handler before the check starts. Proposed: "the first, fourth and last points of 1.6". The rest of the list matches sections 1 and 2.

**(3) Expected results that are wrong by the rules**

- **2.5:** "W11 gives exit code 0 and names nothing; c-deadlock read alone names nothing" is wrong on "names nothing".
  - I ran both with every helper run taken as a trial. W11 gives 0 and c-deadlock gives 1, with nothing to run again in either.
  - Both still name "its state after shows a directory of a check, /tmp/… (the part's own, left by the cut-off): remove it". What a trial's states show of the machine stays named (records docstring lines 68 to 71; plan line 216).
  - Proposed: "W11 gives exit code 0 and has nothing to run again by name; c-deadlock read alone has nothing to run again by name (exit code 1 stays); in both, the directory that the trial's cut-off left is still named."
- Every other expected result I checked holds:
  - 2.1: N05, 2.12a, C14 and M04 as above.
  - 2.4: Z04 has nothing to deal with when the arguments after `--` are compared.
  - 1.4: x4 names only the two files under `--exclude-from=.gitignore`.
  - x3, m3-blockmark, m-blocked, Z01/Z02 and Z07a/b: as analysed in the first audit.
