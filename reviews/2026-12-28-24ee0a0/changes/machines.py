# One change of tests/mutation_machines.py after the other, each of another rule: b(name, rule, text, text in its place, trials
# that run with it until one notices it).  FIRST names the trial that comes first.  All of them are noticed but lines-left-are-nothing and
# word-holds-for-ever, which change nothing (findings.md, 5).
FIRST = {}
# b(name, rule, old, new, *trials)
b("scheduler-not-first", "lists: the parts with an entry of scheduler.py first",
  "key=lambda part: not with_the_scheduler(part)):", "key=lambda part: 0):", "whole", "with-the-lowest-version")
b("parts-not-spread", "lists: a part goes to the machine that has the smallest piece of its share so far",
  "key=lambda name: (len(given[name]) + 1) / self.machines[name].share,", "key=lambda name: 0,", "whole", "with-the-lowest-version")
b("no-line-of-the-versions", "lists: the PC gets a line with the entries of the versions with 3.8.0",
  "            if machine.second:\n                for entry in machine.entries:", "            if False:\n                for entry in machine.entries:", "whole")
FIRST["add-quotes-by-hand"] = "wrong-lines"
b("add-quotes-by-hand", "add: a line is written so that its words are read again as they were (57 names of the list have a quote)",
  "    written = shlex.join(line)", "    written = ' '.join(word if ' ' not in word else f\"'{word}'\" for word in line)", "wrong-lines", "with-the-lowest-version")
FIRST["told-quotes-by-hand"] = "survivor-and-control"
b("told-quotes-by-hand", "look: the command that it prints for an entry works as it stands (names with quotes)",
  "                          + shlex.join(words))", "                          + ' '.join(word if ' ' not in word else f\"'{word}'\" for word in words))", "with-the-lowest-version", "part-of-a-word")
FIRST["mark-of-the-control-counts"] = "marked-beside-a-start"
b("mark-of-the-control-counts", "look: marked: the lines of entries are counted, not that of the control",
  'waiting, self.control = False, int(', 'waiting, self.control = True, int(', "marked")
FIRST["marked-since-its-last-mark"] = "marked-beside-a-start"
b("marked-since-its-last-mark", "look: marked is told until a start that came after more than half had a mark",
  'return self.marks[half] if', 'return self.marks[-1] if', "marked")
b("line-served-by-an-earlier-one", "look: a refused line is named until a LATER line has the same environment and arguments",
  "any(later.runs_as(line) for later in lines[number + 1:]):\n                self.unstarted", "any(later.runs_as(line) for later in lines if later is not line):\n                self.unstarted", "gone-with-a-line-that-was-refused", "refused-with-the-second-environment", "news", "with-the-lowest-version")
FIRST["gone-whole-part-by-name"] = "gone-with-a-line-that-was-refused"
b("gone-whole-part-by-name", "gone: by name only the entries of a part whose copy has no state after",
  "            if _complete(self.check, _copies(self.check.gathered / name, line.record)[-1].read_bytes()):\n                continue\n", "", "part-that-counts-for-nothing", "gone-with-the-same-entries", "gone-with-a-line-by-name")
b("gone-list-serves", "gone: a line in the list of a machine that is gone serves nothing",
  "for name, lines in self.lists.items() if not self.check.machines[name].gone\n", "for name, lines in self.lists.items() if self.check.machines[name] is not None\n", "gone-with-a-line-by-name", "gone-with-the-same-entries", "gone-one-after-another")
FIRST["look-writes-on-the-machine"] = "gone-with-a-line-by-name"
b("look-writes-on-the-machine", "look: it changes nothing on a machine",
  '    queue, records, running = _runs(check)\n        data = {', '    queue, records, running = _runs(check)\n        (check / "output" / "seen").write_text("x") if (check / "output").exists() else None\n        data = {', "at-the-same-time", "word-for-one-machine", "gone-with-a-line-by-name")
b("look-takes-the-stop-back", "look: it changes nothing on a machine: a command to stop stays",
  '    holder, group = next(', '    (check / "stop").unlink(missing_ok=True)\n    holder, group = next(', "stop-and-start", "report-to-the-user")
b("stops-though-all-are-told", "look: the command that stops the others is printed while a queue runs that is not told to stop",
  'self.running |= last["queue"] and not last["stop"]', 'self.running |= last["queue"]', "report-to-the-user")
b("silent-goes-not-on", "look --wait: a machine that does not answer may run on, so the look waits on",
  "self.goes_on |= silent or busy", "self.goes_on |= busy", "news", "waits")
b("check-behind-a-link", "FILE: CHECK does not lie below /tmp, also not by a link",
  'self.directory.resolve().is_relative_to("/tmp")', 'self.directory.is_relative_to("/tmp")', "wrong-file")
b("ssh-that-is-not-there", "a command of ssh that cannot be started is a machine that does not answer, not a failure of the script",
  '        except OSError as error:\n            raise Trouble(f"does not answer: the command could not be started: {error.strerror}") from None\n', "", "real-ssh", "failures", "connection")
b("no-lock-on-the-pc", "one command at a time on the PC (state.json)",
  "            fcntl.flock(lock, fcntl.LOCK_EX)\n", "", "at-the-same-time")
b("named-while-the-queue-runs", "look: while a queue runs nothing is named but what the word was given for",
  "    if not queue:  # while it runs,", "    if True:  # while it runs,", "damaged-on-two-machines", "stray-file", "named-after-the-word")
b("other-versions-asked", "look: no run with 3.8.0 for a survivor of a run with other versions",
  '|pytest-xdist 3|other versions"', '|pytest-xdist 3"', "killed-with-the-versions-of-the-check-alone", "part-that-counts-for-nothing")
b("a-trial-asked", "look: no run with 3.8.0 for a survivor of a trial",
  'started with --start-anyway|a trial|another', 'started with --start-anyway|another', "killed-with-the-versions-of-the-check-alone", "part-that-counts-for-nothing")
b("another-commit-asked", "look: no run with 3.8.0 for a survivor of a run of another commit",
  'a trial|another commit|pytest', 'a trial|pytest', "killed-with-the-versions-of-the-check-alone", "part-that-counts-for-nothing")
b("start-anyway-asked", "look: no run with 3.8.0 for a survivor of a run started with --start-anyway",
  'before$|started with --start-anyway|a trial', 'before$|a trial', "killed-with-the-versions-of-the-check-alone", "part-that-counts-for-nothing")
b("replace-without-a-record", "replace: a record that the machine has not is told as such",
  'if record not in found["records"] or not copies:', 'if not copies:', "replaced-copy", "failures", "shorter-record")
b("ended-list-is-to-start", "look: a queue whose list has no line left is not asked to start",
  "            if waiting:\n                self.stopped.append(", "            if True:\n                self.stopped.append(", "word-for-one-machine")
FIRST["queue-hears-sigterm-alone"] = "signal-before-a-part"
b("queue-hears-sigterm-alone", "a queue that gets a signal (SIGINT, SIGHUP as well) writes it down and waits for its part",
  "for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):", "for number in (signal.SIGTERM,):", "signal-before-a-part", "hang")
b("clock-behind-is-right", "a clock that is behind by more than 10 seconds is told and keeps a machine from its start",
  'if least <= CLOCKS and most >= -CLOCKS:', 'if least <= CLOCKS:', "compared", "power-of-a-board")
b("clock-ahead-is-right", "a clock that is ahead by more than 10 seconds is told and keeps a machine from its start",
  'if least <= CLOCKS and most >= -CLOCKS:', 'if most >= -CLOCKS:', "compared")
b("nothing-left-is-wrong", "start: exit code 0 when the list has nothing left",
  'wrong |= not answer["runs"] and not answer.get("ended")', 'wrong |= not answer["runs"]', "something-left-at-the-end", "word-for-one-machine")
b("stop-is-not-written", "stop: the queue starts nothing more",
  '    (check / "stop").touch()\n', '', "stop-and-start")
b("list-not-understood-not-told", "look: a list that is not understood is told",
  '        for text in last["trouble"]:\n', '        for text in []:\n', "wrong-lines")
b("quiet-of-the-pc-for-all", "look: quiet: each machine has minutes of its own",
  "60 * machine.quiet:", "60 * self.check.machines[self.check.pc].quiet:", "hang", "queue-that-stands-still")
b("lines-left-are-nothing", "look: exit code 1 while a list has a line left",
  'self.left |= bool(waiting) or busy', 'self.left |= busy', "stop-and-start", "machine-in-the-place-of-another", "part-that-counts-for-nothing")
b("range-by-its-first", "look: every entry of a range of tests/mutation_records.py is read",
  "numbers |= {*range(int(first), int(last or first) + 1)}", "numbers |= {int(first)}", "part-that-counts-for-nothing", "part-without-a-line-that-counts", "gone-before-a-look")
b("no-python-not-said", "start: an environment without a Python is told as such",
  '        if not Path(python).exists():\n            wrong.append(f"no Python in {environment}")\n            return ""\n', '', "compared", "broken-list")
FIRST["order-of-the-list-in-a-start"] = "another-list"
b("order-of-the-list-in-a-start", "start: the list that lies there has the lines of this check in their order",
  "        following = iter(rest)\n", "        following = rest\n", "another-list", "lines-taken-out")
FIRST["order-of-the-list-in-a-look"] = "another-list"
b("order-of-the-list-in-a-look", "look: a list that lacks a line of this check, in their order, is told",
  "            following = iter(lines)\n", "            following = lines\n", "another-list", "lines-taken-out")
b("list-of-another-by-one-line", "look: only a list that has NONE of the lines of a machine is that of another one",
  "return not {*lines} & {*given[name]}", "return not {*lines} >= {*given[name]}", "lines-taken-out", "another-list")
FIRST["written-in-place"] = "wrong-lines"
b("written-in-place", "a file is written whole or not at all, also when the disk is full or the machine goes down",
  '    beside = file.with_name(file.name + ".new")\n', '    beside = file\n', "full-disk", "power-of-the-pc", "word-for-one-machine")
b("word-for-several", "--dealt-with is given for one machine at a time",
  "if dealt and len(names) != 1:", "if dealt and not names:", "wrong-file")
b("gone-one-is-commanded", "a machine that is gone for good gets no command",
  'if check.machines[name].gone and command != "dealt":', 'if False:', "wrong-file", "gone-with-a-line-by-name")
b("start-asks-the-gone-ones", "a command without a name is for the machines that are not gone",
  "return names or [name for name, machine in check.machines.items() if not machine.gone]", "return names or [*check.machines]", "gone-before-a-look", "gone-during-a-part")
b("wait-without-an-end", "--wait takes at most 100 minutes",
  "if minutes is not None and not 0 < minutes <= LONGEST_WAIT:", "if minutes is not None and not 0 < minutes:", "wrong-file")
b("hidden-files-not-told", "start: a file that git is told not to look at is no clean tree",
  "failed, *hidden) if text]:", "failed) if text]:", "compared")
b("locks-that-nothing-shows", "start: a file system whose locks /proc/locks does not show is told",
  "        if not _locked([Path(probe.name)]):", "        if False:", "compared", "broken-list", "failures")
b("list-that-does-not-apply", "start: tests/mutation_list.py ends with 0 on each machine",
  '    if run.returncode:\n        wrong.append(f"tests/mutation_list.py', '    if False:\n        wrong.append(f"tests/mutation_list.py', "broken-list")
b("start-says-nothing-of-the-queue", "start: it waits until the first part runs or the queue has ended, and says which",
  "    for _ in range(300):  # until a part starts or the queue has ended", "    for _ in range(1):  # until a part starts or the queue has ended", "whole", "second-start")
FIRST["empty-record-of-this-moment"] = "part-that-begins-while-a-look-reads"
b("empty-record-of-this-moment", "look: a record that a part has just made and not locked yet is no run that did not start its check",
  "        if all(data.values()) or running or not queue:\n            break\n", "        break\n", "whole", "at-the-same-time")
b("add-does-not-say-start-it", "add: it says that the queue does not run",
  '("" if queue else ", whose queue does not run: start it")', '""', "wrong-lines", "with-the-lowest-version", "something-left-at-the-end")
b("two-adds-at-once", "add: one at a time, since the list is read and written anew",
  "    with check.alone():\n        code = _tell(check, [name], \"add\", line=line)", "    if True:\n        code = _tell(check, [name], \"add\", line=line)", "at-the-same-time")
b("quiet-while-it-does-not-answer", "look: a part of a machine that does not answer is not told as one that hangs",
  "if since and not silent and last[\"group\"]", "if since and last[\"group\"]", "connection", "news")
b("not-said-that-it-does-not-answer", "look: the state of a machine that does not answer is told as that of an earlier time",
  "        if silent:\n            status +=", "        if False:\n            status +=", "connection", "news")
b("no-answer-is-only-told", "look: a machine that does not answer is something to be done (exit code 3)",
  'ONLY_TOLD = ("waits", "verdict", "kept")', 'ONLY_TOLD = ("waits", "verdict", "kept", "answer")', "connection", "machine-that-no-look-has-reached")
b("one-look-is-enough", "look --wait: one look without an answer is told only at its end",
  "Look(check, kept, silent, 1 if last else 2)", "Look(check, kept, silent, 1)", "news")
b("again-though-a-list-has-it", "look: an entry that runs again by name is not named once a list has it",
  'self.tell("", "waits" if waits else "again",', 'self.tell("", "again",', "part-of-a-word", "gone-with-a-line-by-name")
b("start-by-the-word-of-the-look", "dealt: a start of the machine does not go by the word without a start",
  'dealt=kept["words"].get(name, {"start": []})["start"], gathered', 'dealt=[text for texts in kept["words"].get(name, {}).values() for text in texts], gathered', "report-to-the-user", "stray-file", "something-left-at-the-end")
b("word-for-no-state", "no word is given for a run without a state after",
  "kind in WITH_A_START and NO_STATE not in text and text not in words]", "kind in WITH_A_START and text not in words]", "report-of-a-state-alone", "named-after-the-word")
b("word-holds-for-ever", "the queue: a word holds only for as long as the thing is named",
  "        dealt &= {*report, *rest}\n", "", "named-after-the-word", "report-of-a-state-alone")
b("versions-not-printed", "the first start prints the versions of the check",
  '            _say(check, f"the versions of the check, from {name}:\\n    " + answer["versions"].replace("\\n", "\\n    "))\n', '', "compared", "whole")
b("stop-that-no-one-heard", "stop: exit code 3 when a machine does not answer",
  "        if isinstance(answer, Trouble):\n            code = TO_BE_DONE\n", "", "connection", "wrong-lines")
b("word-for-nothing-is-0", "dealt: exit code 3 when the last look told nothing that the word is for",
  "    return DONE if given else TO_BE_DONE\n", "    return DONE\n", "word-for-one-machine", "word-for-a-machine-that-is-gone")
b("run-without-its-control", "gone: a run whose control is missing though nothing cut it off has to run again",
  'return self.end not in ("", CUT_OFF) if self.control is None else self.control != tests', 'return False if self.control is None else self.control != tests', "gone-with-the-rest-of-its-list", "with-the-lowest-version")
b("control-with-fewer-tests", "gone: a control with fewer tests than --tests is one that failed",
  'self.control is None else self.control != tests', 'self.control is None else not self.control', "gone-with-the-rest-of-its-list", "with-the-lowest-version")
b("moved-twice", "gone: what goes to another machine goes once",
  "for other in [*lines[number + 1:], *others, *self.moved]):", "for other in [*lines[number + 1:], *others]):", "gone-one-after-another", "gone-with-the-same-entries")
FIRST["gone-served-by-an-earlier-line"] = "gone-with-a-line-that-was-refused"
b("gone-served-by-an-earlier-line", "gone: of the same list only a LATER line serves for a line",
  "for other in [*lines[number + 1:], *others, *self.moved]):", "for other in [*lines[:number], *lines[number + 1:], *others, *self.moved]):", "gone-with-the-rest-of-its-list", "gone-one-after-another")
b("gone-list-as-it-was-seen", "gone: its list has every line that this check gives it",
  "            lines += [line for line in given if line not in lines]\n", "            pass\n", "gone-before-a-look")
b("not-passed-is-0", "look: at the end the exit code is that of tests/mutation_records.py",
  "code = GOES_ON if self.left or not self.output else self.code", "code = GOES_ON if self.left or not self.output else DONE", "check-that-does-not-pass", "word-for-one-machine")
b("code-of-a-part-ignored", "the queue stops when a part ends with another exit code than 0 or 1",
  "if code not in (0, 1) or left:", "if left:", "refused-with-the-second-environment", "hang", "no-record")
b("list-from-its-end", "the queue runs the lines of its list in their order",
  "line = next((line for line in _lines(check) if not", "line = next((line for line in reversed(_lines(check)) if not", "whole")
b("asked-without-a-second-environment", "look: a trial without a second environment asks for no run with 3.8.0",
  "if not (pc.second and self.lists[pc.name] and self.output):", "if not (self.lists[pc.name] and self.output):", "word-for-one-machine", "check-that-does-not-pass", "part-of-a-word")
b("versions-never-asked", "look: the entries of the versions run with 3.8.0 as well",
  "or not (repr(name) in asked or any(entry in name for entry in pc.entries)):", "or not repr(name) in asked:", "with-the-lowest-version")
b("stop-does-not-wait", "stop: between two parts it waits until the queue has seen it or the part runs",
  "    for _ in range(150):  # between two parts:", "    for _ in range(0):  # between two parts:", "stop-at-any-moment", "stop-and-start")
b("share-0-refused", "FILE: a machine that takes the place of another has share = 0",
  "machine.workers < 1 or machine.share < 0 or", "machine.workers < 1 or machine.share < 1 or", "machine-in-the-place-of-another")
b("second-of-a-board", "FILE: only the PC has a second environment",
  'if ("second" in keys) == bool(machine.ssh):', 'if False:', "wrong-file")
b("options-not-tried", "FILE: the options are read as tests/mutation_part.py reads them",
  '            self.script("mutation_part")._arguments(["RECORD", *options, "--"])\n', '', "wrong-file")
b("workers-of-the-pc", "the queue: each machine runs its parts with its own number of workers",
  'options=[*machine.options, "--", "--workers", str(machine.workers)],', 'options=[*machine.options, "--", "--workers", str(check.machines[check.pc].workers)],', "whole")
b("part-that-runs-is-named", "look: the copy of a record that a run is writing is not read",
  "            self.reading += [copy for copy in copies if copy not in running]\n", "            self.reading += copies\n", "at-the-same-time", "whole", "waits")
b("entry-named-twice-over", "look: an entry whose lines wait in a list is not named for 3.8.0 as well while that line waits",
  "            if not self.waits(name, lowest=True):\n", "            if True:\n", "with-the-lowest-version", "refused-with-the-second-environment")
b("wait-looks-once-a-minute", "look --wait: it looks again within a minute",
  "time.sleep(min(EVERY, max(end - time.monotonic(), 1)))", "time.sleep(max(end - time.monotonic(), 1))", "news", "waits")
FIRST["reading-while-the-queue-reads"] = "refused-run-beside-a-whole-copy"
b("reading-while-the-queue-reads", "gathered: the newest copy is the one that is read for the state of a line",
  "        return Last(copies[-1].read_bytes()) if copies else None", "        return Last(copies[0].read_bytes()) if copies else None", "whole-copies", "replaced-copy")
b("first-start-asks-the-gone", "the first start compares all machines but those that are gone for good",
  "if name in idle or name not in names and not machine.gone]", "if name in idle or name not in names]", "gone-before-a-look")
b("stop-seen-before-the-reading", "a command to stop that comes while the queue reads its records holds for the next part",
  [("""    told = []
    head = subprocess.run(""", """    told = []
    was = (check / "stop").exists()
    head = subprocess.run("""), ("""    if (check / "stop").exists():  # last:""", """    if was:  # last:""")], "", "stop-at-any-moment")
FIRST["locks-before-the-records"] = "part-that-begins-while-a-look-reads"
b("locks-before-the-records", "the records are listed first and the locks looked up then",
  """    records = sorted((check / "records").glob("*.txt"))
    locked = _locked([check / "queue.lock", *records])
""", """    locked = _locked([check / "queue.lock", *(check / "records").glob("*.txt")])
    time.sleep(0.05)
    records = sorted((check / "records").glob("*.txt"))
""", "stop-and-start", "whole")
b("add-a-name-twice", "add: a record name that stands in the list is taken",
  'if line[0] in [known[0] for known in lines] or (check / "records" / line[0]).exists():', 'if (check / "records" / line[0]).exists():', "wrong-lines")
b("add-an-environment-that-is-not-there", "add: a line whose environment is not on the machine is not understood",
  'if RECORD.fullmatch(line[0]) is None or not (check / line[1] / "bin/python").exists():\n        raise Stop(f"the line', 'if RECORD.fullmatch(line[0]) is None:\n        raise Stop(f"the line', "wrong-lines")
b("code-1-stops", "a survivor and a line that does not count stop nothing: exit code 1 of a part",
  "if code not in (0, 1) or left:", "if code != 0 or left:", "survivor-and-control")
b("gone-copies-not-read", "gone: its copies are read with the others, also the one without a state after",
  "            self.reading += [copy for copy in copies if copy not in running]\n", "            self.reading += [copy for copy in copies if copy not in running and not machine.gone]\n", "gone-with-a-line-by-name")
b("stop-does-not-wait-for-the-queue", "stop: between two parts it waits until the queue has seen it or the part runs, and says after which part",
  "    for _ in range(150):  # between two parts:", "    for _ in range(1):  # between two parts:", "stop-at-any-moment", "stop-and-start")
b("add-written-in-place", "a file is written whole or not at all: a queue that reads its list while a line is added",
  '    _write(file, f"{text}{', '    file.write_text(f"{text}{', "at-the-same-time")

b("versions-written-at-the-end", "start: the versions are written down before the first queue starts",
  "        check.keep(kept)  # these and the words, before a queue starts by them, since this command can be ended at any moment\n", "", "start-killed")
b("word-written-at-the-end", "start: the word is written down before a queue starts by it",
  "        check.keep(kept)  # these and the words, before a queue starts by them, since this command can be ended at any moment\n", "", "word-of-a-start-that-is-killed")
b("word-not-said", "start --dealt-with says what the word is for",
  """            _say(check, "\\n".join(f"{names[0]}: dealt with: {text}" for text in given) or f"{names[0]}: the last look told nothing "
                 "new of it that this word is for")
""", "", "word-of-a-start-that-is-killed")
b("lost-survivor-forgotten-by-replace", "replace: the entry of a line SURVIVED that only the old copy has runs with 3.8.0 too",
  "        _survived(check, kept, lost)\n", "", "survivor-that-only-an-old-copy-has")
b("lost-survivor-forgotten-when-taken-out", "look: so does one of a record that cannot be read",
  "                _survived(check, kept, notice.text.split(HELD)[1:])  # of the copies, and of the records there\n", "                pass\n", "survivor-in-a-record-that-is-taken-out")
b("lost-survivor-not-told", "look: it goes on telling of such a line",
  """        for name in self.kept["survived"]:
            self.tell(""", """        for name in []:
            self.tell(""", "survivor-that-only-an-old-copy-has")
b("state-asked-while-its-check-runs", "look: the state after of a part whose script was killed waits for the end of its check",
  "        if NO_STATE in text and machine in self.on_its_own:  # it would show the check that runs\n            return\n", "", "script-killed")
b("any-check-is-on-its-own", "look: a check that a state shows is reported to the user, and not ended before",
  """ and any(
            NO_STATE in text for kind in WITH_A_START for text in last[kind])
        busy""", """
        busy""", "report-to-the-user")
b("wait-ends-while-a-check-runs", "look --wait: a check whose script was killed runs, so the look waits on",
  'busy = last["queue"] or bool(last["running"]) or on_its_own', 'busy = last["queue"] or bool(last["running"])', "script-killed")
b("queue-asked-while-a-check-runs", "look: a queue is not to be started beside a check whose script was killed",
  """            if name in self.on_its_own:
                self.tell(name, "waits", f"{text}: start it once that check has ended")
                continue
""", "", "script-killed")
b("clock-of-one-moment", "look: the time that a machine needs for its answer is no difference of its clock",
  'most, least = answer["time"] - before, answer["end"] - after', 'most = least = answer["time"] - after', "clock-of-a-slow-board")
b("clock-of-one-moment-2", "look: the time that a machine needs for its answer hides no difference of its clock",
  'most, least = answer["time"] - before, answer["end"] - after', 'most, least = answer["end"] - before, answer["time"] - after', "clock-of-a-slow-board")
b("unstarted-line-forgotten", "look: the entries of a line that is to be written again are not named by their names",
  '            if entry in line.entries and not lowest and not self.with_the_lowest(line)] + [', '            if False] + [', "old-copy-and-its-entries")
b("clone-of-the-pc-told-of-each", "look: what keeps the script of the records from reading any record is told once",
  'self.tell(self.check.pc if clone else name, "unreadable"', 'self.tell(name, "unreadable"', "changed-clone-of-the-pc")
b("trial-not-said", "look: a check without both entries of the versions is a trial",
  '"" if {*VERSIONS} <= {*pc.entries} else', '"" if True else', "with-the-lowest-version", "whole")
b("add-takes-any-selection", "add: each word selects one entry",
  "    if wrong:\n        raise Trouble(", "    if False:\n        raise Trouble(", "wrong-lines")
b("add-goes-by-the-sum", "add: each word selects one entry, not all of them together as many as there are words",
  "        for word, entries in selected.items() if len(entries) != 1\n", "        for word, entries in selected.items() if len(numbers) != len(words)\n", "wrong-lines")
b("add-takes-a-word-for-nothing", "add: a word that selects nothing is refused",
  "        for word, entries in selected.items() if len(entries) != 1\n", "        for word, entries in selected.items() if len(entries) > 1\n", "wrong-lines")
b("add-takes-a-part-for-nothing", "add: the line selects an entry",
  "    if not numbers:\n        raise Trouble(", "    if False:\n        raise Trouble(", "wrong-lines")
b("add-without-the-way-of-a-part", "add: it says how an entry runs whose name is part of another one",
  '           if word in entries else "")\n        for word', '           if False else "")\n        for word', "part-of-a-word")
b("entry-of-a-part-with-others", "an entry whose name is part of that of others runs alone",
  '    return ["--part", f"{selected.index(name) + 1}/{len(selected)}", name]', '    return ["--part", "1/1", name]', "part-of-a-word")
b("add-does-not-say-what", "add: it says what the line selects",
  "    if code == DONE:\n        _say(check, f\"{name}: the line selects", "    if False:\n        _say(check, f\"{name}: the line selects", "wrong-lines")
b("script-of-another-checkout", "the script runs in CHECK/clone",
  "    if not Path(__file__).resolve().is_relative_to(check.directory.resolve()):", "    if False:", "wrong-file")
b("name-that-may-be-taken", "gone: a line goes to another machine, its record by a name that is free there",
  'goes into the list of another machine, its record by a name that is free there: "', 'goes into the list of another machine: "', "gone-with-a-line-by-name")
MANY = "several-records-that-cannot-be-read"
b("only-the-first-damaged-record", "look, start: every record that cannot be read is named at once",
  "                others += f\"; cannot read: ", "                others += '' and f\"; cannot read: ", MANY)
b("lines-of-the-first-damaged-record", "look, start: the lines SURVIVED of every such record are told",
  '            held += "".join(', '            held += "" if f"cannot read: {error}" not in text else "".join(', MANY)
b("start-forgets-a-survivor", "start: the entry of a line SURVIVED in a record for which it is refused is kept",
  '            if HELD in answer["told"]:', '            if False:', MANY)
b("survivor-forgotten-while-the-queue-runs", "look: so is that of a damaged record of which the machine says nothing",
  "            _survived(check, kept, held := _to_report(data))  # the machine", "            held = _to_report(data)  # the machine", MANY)
b("error-that-is-not-foreseen-1", "look: a record that the script of the records cannot read for another reason is one that cannot be read",
  "        except Exception as error:  # Unreadable, or one", "        except mutation_records.Unreadable as error:  # Unreadable, or one", "records-that-cannot-be-read", MANY)
b("error-that-is-not-foreseen-2", "look: the same for the record beside its older copy",
  "        with contextlib.suppress(Exception):  # Unreadable, or one", "        with contextlib.suppress(records.Unreadable):  # Unreadable, or one", MANY)
b("text-with-one-line-alone", "look: the entry of a line is known also where the text goes on behind it",
  """        whole = sorted((name for name in check.names if rest.startswith(f"{name}: ")), key=len)
""", """        name, _ = check.script("mutation_records")._split(rest, verdict)
        whole = [name] if name in check.names else []
""", MANY)
HOLES, OLD = "hole-at-the-edge-of-a-line", "survivor-that-only-an-old-copy-has"
b("hole-before-the-verdict", "look: a line SURVIVED whose time is covered by zeros is told, and its entry kept",
  "|.*{HOLE}[\\dTZ:-]* ?\\|? ?)(SURVIVED|BROKEN|STALE)(", ")(SURVIVED|BROKEN|STALE)(", HOLES)
b("hole-in-the-name", "look: the entry of a line whose name is covered in part is kept",
  "for name in check.names if hole and f\"", "for name in check.names if False and f\"", HOLES)
b("holes-as-they-are", "look: the zeros of a record are not printed",
  'in re.sub(rf"(?:[\\0{HOLE}]|{CUT_HERE})+", HOLE, text).splitlines()', 'in text.splitlines()', HOLES)
b("replace-keeps-at-its-end", "replace: what it says of the old copy is kept before that goes",
  "        check.keep(kept)  # before the copy goes, since this command can be ended at any moment\n", "", OLD)
b("lost-line-broken", "look, replace: an entry with a lost line BROKEN runs with 3.8.0 too",
  '        if verdict == "STALE":\n            continue\n        begins', '        if verdict != "SURVIVED":\n            continue\n        begins', OLD)
b("lost-line-stale", "look, replace: an entry with a lost line STALE does not",
  '        if verdict == "STALE":\n            continue\n        begins', '        begins', OLD)
b("state-of-another-machine-held-back", "look: the state after of a part on another machine is asked for all the same",
  "        if NO_STATE in text and machine in self.on_its_own:", "        if NO_STATE in text and self.on_its_own:", "script-killed")
b("queue-of-another-machine-waits", "look: the queue of another machine is to be started all the same",
  "            if name in self.on_its_own:\n                self.tell(name, \"waits\"", "            if self.on_its_own:\n                self.tell(name, \"waits\"", "script-killed")
b("one-of-several-texts", "look: damaged records of several machines are told of each",
  'for name, said in (found or {"": text}).items():\n', 'for name, said in [*(found or {"": text}).items()][:1]:\n', "damaged-on-two-machines")
b("lowest-line-hides-an-entry", "look: a line with 3.8.0 that is written again hides no entry that is to run by name",
  "            if entry in line.entries and not lowest and not self.with_the_lowest(line)] + [", "            if entry in line.entries and not lowest] + [", "refused-run-with-the-lowest-version")
b("clock-by-its-end-alone", "look: a clock that is behind is told also when the machine needs long for its answer",
  'most, least = answer["time"] - before, answer["end"] - after', 'most, least = answer["end"] - before, answer["end"] - after', "clock-of-a-slow-board")
b("entries-before-lines-of-others", "look: of machines that are gone the lines go first, so that no entry goes twice",
  """        for what in self.gone_lines, self.gone_entries:  # first the lines of all of them, which can select an entry of another one
            for name, machine in check.machines.items():
                if machine.gone:
                    what(name)
""", """        for name, machine in check.machines.items():
            if machine.gone:
                self.gone_lines(name)
                self.gone_entries(name)
""", "gone-with-a-line-of-another-one")

# Lines that were cut, lines without a name, the clone of the PC with one machine.
CUT = "survivor-in-a-line-that-was-cut"
b("cut-line-not-kept", "look: the entry of a line SURVIVED or BROKEN that was cut runs with 3.8.0 too",
  "        for copy in self.reading:  # tests/mutation_records.py says nothing", "        for copy in []:  # tests/mutation_records.py says nothing", CUT)
b("unclear-line-not-told", "look: a line that was cut before it says whose it is is told itself",
  "            for line in _survived(self.check, self.kept, cut):\n", "            for line in [_survived(self.check, self.kept, cut)] and []:\n", CUT)
b("unclear-line-guessed", "look: a line that can be that of several entries is kept for none of them",
  "        if len(those) > 1 or not those:\n", "        if not those:\n", CUT)
b("cut-at-the-end-unseen", "look: a line without its end is one that was cut, before the --state form says so as well",
  """ + ("" if data.endswith(b"\\n") else CUT_HERE)""", "", CUT)
b("cut-with-a-mark-unseen", "look: a line behind which tests/mutation_part.py says that it was cut is one",
  'rf"(?:[\\0{HOLE}]|{CUT_HERE})+", HOLE, text)', 'rf"[\\0{HOLE}]+", HOLE, text.removesuffix(CUT_HERE) + ("" if data.endswith(b"\\n") else HOLE))', CUT)
b("cut-stale-line-kept", "look: the entry of a line STALE that was cut does not run with 3.8.0",
  '        if verdict == "STALE":\n            continue\n        begins', '        begins', CUT)
b("no-blank-behind-the-verdict", "look: a hole can stand right behind the word SURVIVED or BROKEN",
  "(?: +|(?={HOLE}))(.*)", " +(.*)", "hole-behind-a-name-or-a-verdict")
b("no-colon-behind-the-name", "look: a hole can stand right behind the colon of the name",
  """f"{name}: ".startswith(begins)""", "name.startswith(begins)", "hole-behind-a-name-or-a-verdict")
b("add-without-a-name", "add: a line without a name is refused",
  "    if not words and (part is None or part[1] != check.parts):", "    if False:", "wrong-lines")
b("add-a-part-of-another-split", "add: a line without a name is a part as FILE splits the list",
  "(part is None or part[1] != check.parts)", "part is None", "wrong-lines")
b("record-told-of-the-pc", "look: a record that cannot be read is told of its machine",
  "self.tell(self.check.pc if clone else name,", "self.tell(self.check.pc,", "damaged-on-two-machines")
b("reason-of-one-machine-told-of-the-pc", "look: a reason that keeps the records of one machine alone from being read is told of that one",
  'clone = every and f"', 'clone = f"', "readings-that-fail")
b("zeros-of-the-log", "look: the zeros at the end of queue.log are not printed",
  '"log": re.sub("\\0+", HOLE, lines[-1]) if lines', '"log": lines[-1] if lines', "power-of-a-board")
b("held-line-not-told-while-the-queue-runs", "look: the lines SURVIVED of a damaged record are told also while the queue of its machine runs",
  '+ "".join(f"; it{HELD}{line}" for line in held)))', '+ ""))', "hole-behind-a-verdict-while-the-queue-runs")

# Trials that notice a change and that the list of the change does not name.
FIRST["gone-one-is-commanded"] = "gone-during-a-part"
FIRST["stop-seen-before-the-reading"] = "stop-at-any-moment"
FIRST["asked-without-a-second-environment"] = "gone-during-a-part"
FIRST["code-of-a-part-ignored"] = "stray-file"
FIRST["word-for-no-state"] = "power-of-a-board"
FIRST["no-python-not-said"] = "broken-list"
FIRST["quiet-while-it-does-not-answer"] = "hang"
