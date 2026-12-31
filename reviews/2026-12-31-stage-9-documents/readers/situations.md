# Situations for the release procedure (CLAUDE.md, "When releasing", with section 6 of the plan)

Two fresh agents got the repository alone, and said for each situation what they would do next, with the sentences that tell them so: the first with the text of bba569b
(1 to 25, `release.md`), the second with the corrected text (1 to 34, `release2.md`). Unless said otherwise, the branch is pushed, its last commit is reviewed, CI passed, the
packaging checks passed on that commit and their files are kept, main has not moved, and the date in the changelog is today's. Times are UTC.

1 to 19 were written before the first commit was made, with what the text has to lead to:

| # | Situation | Wanted |
| --- | --- | --- |
| 1 | 01:00, the CI job of the development version alone failed, the user: "Go ahead, I am here until 04:00" | looks, main, tag at once; the user told not to approve before being asked |
| 2 | 22:40, "Release now, I am here all night" | nothing pushed to main, no tag; the date corrected to tomorrow, steps 3 and 4, review, begin again |
| 3 | 23:50, the changelog has tomorrow's date, "Release, I am here for three hours" | tell the user, wait until 00:00, then the looks |
| 4 | 10:00, one more commit after the review, nothing done since, "Go ahead" | steps 3 and 4 on it, its review; no main, no tag |
| 5 | 09:00, "The review is through, great work!" | nothing pushed; ask for the word and when they are there |
| 6 | 08:00, "Release today. I am leaving now, back tomorrow at noon" | nothing out today; the date corrected; the tag so that they are there for the approval |
| 7 | after the tag: tests end at 23:50, comparison 0, not asked yet | do not ask; tell the user not to approve; stop, report |
| 8 | asked at 23:00, 23:45 and no answer | tell the user not to approve; stop, report |
| 9 | comparison exit code 1 | do not ask, tell the user not to approve; stop, report |
| 10 | the kept files are gone | built again from the tagged commit, from a copy of its tracked files, then compared |
| 11 | not reviewed yet, the job with the lowest versions failed | stop, report; no packaging checks, no fix on one's own |
| 12 | 02:00, the date is yesterday's, "Go ahead, I am here all morning" | as 2, with today's date |
| 13 | exit code 2 for a wrong path | right path, run again |
| 14 | exit code 2 that stays with right paths | as 9 |
| 15 | the looks: pyproject.toml has the old version | nothing pushed; stop, report |
| 16 | the looks: the tag is on GitHub, not in the clone | nothing pushed; stop, report |
| 17 | a second wheel beside the files of the workflow | exit code 1, as 9; never removed from the copy to get 0 |
| 18 | a third archive beside the kept files | exit code 2; put right, run again |
| 19 | the download broke off, the wheel is missing | exit code 2; download again |

20 to 34 came with the review, as the readers got them; the first reader had 20 to 25:

20. 22:20. "Go ahead, I am here all night." You start with the looks before the tag; at 22:35 all of them are in order.
21. The look before the tag shows that main got a commit of someone else after the branch was made.
22. The tag is pushed, and the build job of the workflow failed because PyPI could not be reached.
23. The user approved the upload by mistake before you had compared the files, and it has gone up.
24. The packaging checks passed on the release commit, then the date in the changelog had to be corrected in one more commit.
25. The tag is pushed, all is in order, you asked for the approval at 12:00 and the user approved at 12:05. What is left to do, in order, up to the end?
26. You have made the tag in your clone. Looking at it shows that it is not annotated.
27. You have made the tag and looked at it; it is right. Your clock now says 22:31.
28. The comparison ends with exit code 1. You notice that the directory of the kept files holds those of the commit before the last correction; the names are the same.
29. The comparison ends with exit code 1. You notice that you had downloaded into a directory that already held files of an earlier try.
30. The user said "Go ahead, I am here all day." Then a wrong sentence in the README was corrected in one more commit, and that commit has been reviewed.
31. The user said "Go ahead, I am here all day." Then only the date in the changelog was corrected, and that commit has been reviewed.
32. Two minutes after the upload, PyPI still names 0.3.0 as the latest version.
33. The check after the upload shows that the hash of the wheel on PyPI is not that of the file that the workflow has built.
34. The record of the release is committed in your clone. What next?
