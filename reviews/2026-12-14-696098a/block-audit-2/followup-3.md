# Micro-check of 3.4 (first sentence) and 3.10, `696098a-followup.txt` sha256 `7aa541e0...`, against `...-before-audit2c.txt`

**b1 to b7:** all resolved. One small thing is left of b4: the item "a file of the eight names or a directory of a check that a state shows" has no "until". The committed last output would still name it. Proposed: "... and a file or a directory until a later state before no longer shows it" (1.3 refuses a start while it is there, so any later run proves it).

**Exit code 0 although line 192 is not met:** nothing beyond what the script itself says it does not check (that the versions of the part that started first are those of CI's latest job).

But 3.4's new clause reads as a definition, and it contradicts line 199 and 4.2, where the versions of the check are those of CI's latest job. Proposed: "... got with the versions of the check (line 199), which the script reads from the part that started first: its version of Python and its whole `pip list`". "Version of Python" also matches 3.10, which 3.4's "the Python" does not.

**Exit code 1 for ever although line 192 is met:** one case. The part that started first is the reference, and its record stays among those read at the end (3.11). If that run is the faulty one, every later run differs from it, "no line counts", and no run again can change that. Two ways to get there:
- a wrong environment is found after the first part, and the check goes on in the corrected one;
- an earlier trial of a part on the same commit is left among the records.

Proposed, in 3.10 and for plan §6: "A check that is started again after a report (another environment) is a new check: the records of the attempt before it are kept apart and are not given to the script, nor are records of trials."

Otherwise: nothing.
