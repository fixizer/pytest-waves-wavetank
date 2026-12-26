AUDIT OF THE FIRST PART ($W/rev/part1-new.txt, state of 2026-12-26 15:40:08, 83 lines)

**Result: I found nothing that blocks and nothing serious.** There are nine small findings. F1 is the only one likely to cost a question. "D3" is the clean clone at bb9cd80; REVIEW is as in the text.

**F1. "Where they go", second bullet (2.7 and 2.9 into plan section 6): it does not say when.** Small, fairly certain.
- Problem: the bullet stands in section 2, which has to be committed in this part (5.1, 5.3). But "beside 7.5 and 7.6 ... and with them (5.5 there)" points to a commit that only the second part makes.
- Evidence:
  - 7.5 and 7.6 stand in no plan text yet. The plan at D3 has no date from 2026-12-23 on, and none of the five commits touches that file.
  - The waiting texts do not have them either. The diff of the checkout is identical to /root/pytest-waves-check/r6/commit-C-texts.patch, which has no hit for "-n 4" or "second look".
  - Plan line 209, the bullet they belong to and whose heading 5.5 dates, is itself one of the waiting lines. By 1.1 those stay uncommitted in the commits of sections 2 to 4.
  - The second part names neither 7.5 and 7.6 nor 5.5 of the block in force.
  - "items line 689 names them" is ambiguous. That line says only that the user decided on 2026-12-23 how the check runs "(the plan document, §6)".
- Words: "2.7 and 2.9, which say how the check runs, go into plan section 6 with the documents of the second part, together with 7.5 and 7.6 of the block in force (5.5 there), which stand in no document yet; so does the dated note at plan line 195 ("Before the review, the new and changed entries of the stage run by name"). In this part only items line 689, which points there, gets these two decisions with their date."

**F2. 3.5, first parenthesis: the list of readers lacks whole4.txt.** Small, certain.
- Evidence:
  - 9298 is explained only in REVIEW/readers/whole4.txt, 5.
  - 7935, 7966, 8412, 9337, 9622 and 9650 are explained only in whole4.txt, 6.
  - findings.md says "7935 (four cases)" but not which. whole4.txt, 6 does: the three `module` cases and `[beside others, with it as the parent-class]`. It also says that only the Ctrl-C half of 9337 is meant.
  - The docstring point (9448, 9457, 9467) is whole1.txt, 6.
- Words: "(what is wrong with each stands in REVIEW/readers/: whole1.txt, 5 and 6; whole2.txt, 4 to 6 and "Minor"; whole3.txt, F4 to F6; whole4.txt, 5 and 6, which also says which cases of 7935 and which half of 9337 are meant; others.txt, 2 to 5)".

**F3. 0.2: the list of wrong endings is incomplete.** Small. The gap is certain; its weight is moderate, since the implementer may copy this list into the record of the round.
- Evidence: findings.md, H6, says that items 715 to 719 have none of its shapes. In my runs four of the five shapes with a test pass on 322bc21 with `pytest` and are refused on D3. H9, 3 is a selection that passes in silence. findings.md line 7 has the same gap.
- Words: "Wrong endings beyond your points: H2. Beyond the lines of your table (items 715 to 718): H5 in two directions, the six shapes of H6, and 3 of H9, which become limits (4.1)."

**F4. 3.5, last bullet: wrong line.** Small, certain.
- Evidence: the sentence "It keeps the order of the plugin's reports" is in line 25 of tests/test_reruns.py. others.txt, 5 has the same slip.
- Words: "tests/test_reruns.py lines 25 to 30".

**F5. The dated notes are asked for twice.** Small, certain.
- Evidence: items lines 357 and 603 are asked for in 2.5 and 2.3, and 706 in "Where they go". The second part, 1.10, asks for all three again, "besides those of the first part".
- Words, in the second part: "items lines 357, 603 and 706, which have their notes from the first part, only for what the code adds".

**F6. 3.3: "there" can be read as Windows.** Very small.
- Words: "The test runs also below a directory `api::v1` (a case that does not exist on Windows, and that has no run of the example alone, since pytest takes no path with `::`; REVIEW/readers/others.txt, 1 has the form that was tried), with a class ..."

**F7. 3.6 and H9, 3: one more place is not named.** Very small, certain.
- Evidence: architecture line 129 says "so its module and its file are read from `listchain`", while plugin.py:847 asks the test for its file. docs.txt, 2 says so; findings.md names only items 700.
- Words, after "3 of H9 is a limit as well (4.1)": "; architecture line 129 gets the narrower words as well".

**F8. 3.4: "each entry that the old forms notice" has no list to check against.** Very small.
- Evidence: REVIEW/h7 has only the patch.
- Words: "so the sweep has to show every entry killed; only entry 365 goes for this (417 and 480 go by 3.7)".

**F9. Wording.** Very small.
- Head: "it follows there when" should be "it follows in the wave tank when".
- Section 3, second sentence: "and what to do for the others" should be "and what to do for H8 and H9 (H5 is in section 4)".
- 3.7: "the empty line before the plan (plugin.py:1106)" should be "that -q leaves out the empty line before the plan (plugin.py:1106)". The gap is only the condition on -q.
- 5.4: name the open item that gets the lines for a later round.

**Side notes on REVIEW, not on the text**
- findings.md, H6, 1: the assertion is at line 6913, not 6914.
- README.md names `audits/`, which is not there yet.
- point-7/projects has 36 folders; README.md and the second part say 23.

**Checked and found right**
- **References:** I looked up the line numbers that the text gives for D3 (items, architecture, plan, concept, README, CHANGELOG, src, tests), the section numbers of both earlier blocks, and the REVIEW files it names. They lead where they should but for F4.
- **"Where they go":** complete. A search for every "undecided" or "for the user to confirm", and for every note dated 2026-12-24 to 26 outside item 28, gives only lines that the text names or rightly leaves.
- **Decisions:** 2.1 to 2.10 agree with the end of points.md, and the quotations in 2.8 with the documents.
- **Push and CI:** the two "do not push" sentences that 1.3 replaces exist, and the draft of the user's message gives the word for the push. The 20 minutes stand only in tests.yml:28 and plan lines 178 and 191.
- **Patches and entries:** both patches apply to D3. The entry numbers in 3.7 and H10 fit the list of 928, and list C has fifteen lines with sixteen entries.
- **4.1, by small runs:** all 23 runs of the five shapes of H6 end with exit code 4 on D3, the one that the error names included, and again with -n 2. The sixth shape is refused in every run with a test of the group that I tried but `pytest checks/checks.py` (3 passed). On 322bc21 `pytest` passes in all but the shape of 6534.
- **Order of the steps:** it can be carried out, and I found no contradiction with CLAUDE.md that the text does not name itself (3.7).

**Not reached**
- I ran no whole suite, no sweep and no mutation check.
- I judged Windows and CI by reading only.
- I compared times and counts with notes.md and findings.md but did not measure them again.
- I did not try the replacement entries of H10.
- I did not repeat the items on your "already checked" list, except a rerun of the H6 projects.
- I read the second part only for what the first leaves to it.

I wrote only below $W/agents/audit-p1-f. D3 is unchanged, and none of my processes is running.
