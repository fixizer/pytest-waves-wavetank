# The trials of the prototype `mutation_machines.py`

`mutation_machines.py` is a trial of the script for the check on several machines, on bb9cd80 with
`../workers-option/prototype.patch` and `records-by-machine.patch`. It replaces a first one that gave the parts out one after
another over ssh and had to live as long as the check: with a queue on each machine nothing depends on a connection, on a
session or on the PC while the parts run.

## On four false machines

`false-machines/`: `false.sh up zero one two three` makes four machines of one PC, each with its own processes, its own `/tmp` in
memory and its own directory of the check at one path; `fakessh` takes the place of ssh and fails as ssh does when a machine
is down or cut off. `T=DIRECTORY trials.sh NAME ...` runs the trials; T holds `check/` (the clone and the environment),
`false.toml`, `fakessh` and `false.sh`. The check was narrowed to 6 entries and 30 tests, in 6 parts: 3 on the false PC with
`--workers 8`, 1 on each false board with `--workers 4`.

| Trial | What happened |
| --- | --- |
| `all`: nothing goes wrong | each part ran once, on its machine; every entry has its line |
| `stray`: a `pytest.ini` in `/tmp` of a board at the start | its part was refused, that queue stopped, the others went on to their end. Started again with the file still named by its record: refused. After the file was removed, with a further line `part-4-of-6-again.txt env --part 4/6` and `--dealt-with`: the part ran |
| `restart`: a board goes down while its part runs | `look` says that it does not answer; when it is up again, that it has stopped, that the record has no state after, and the entry that runs again by name. After `--state` and `start --dealt-with` it goes on |
| `stop`: the command `stop` during the first of three parts | that part ran to its end, nothing after it started; `start` went on with the second |
| `term`: SIGTERM to the process group of the queue | the part ended the check, wrote its state after and named the directory it left; the queue stopped. After the directory was removed, `--dealt-with`: the second part |
| `net`: two boards cut off while their parts run | they ran on to their end; `look` said that they do not answer, and gathered their records when the connection was there again |
| `other`: a board at another commit, one with another version of a package, one with a file in its tree | `start` names all three and starts nothing, on no machine |
| `clock`: a board whose clock is 40 s ahead | named, nothing started |
| `twice`: `start` twice at the same time | the second is told that the queue of each machine runs already; each part ran once |
| `empty`: an empty record, one cut in its middle, one with zeros at its end | read; the entries of the first two are without a line that counts, the second is named for its state after |
| `name`: a further line with entries by name, in quotes | ran with these words. A line that is not understood stops the queue and is told |
| `cores`: cores that the machine does not have | the part was refused before it began, no record came into being, and the queue stopped with what it said |
| `alone`: SIGKILL to the queue alone | the part ran on. `start` during that time: refused, no state after. `--state` during that time: refused as well. After the end of the part: it goes on with the second |
| `full`: no room left for the record on a board | that queue stopped with the record named, the others ran on |
| `wait`: `look --wait` while a queue stops | answers within the minute after it |

What the trials changed in the script: the record of a part that still runs is left out by `look`, since the reader would name
it as cut off; a queue whose lines have all run is not one that has stopped; a record is named by its machine and its path
there (`board-2:CHECK/records/part-5-of-6.txt`), since what the reader says to do with it is done on that machine and not with
the copy on the PC.

## On the PC and the three boards

With the same narrowed check, over ssh, one part at a time on each machine, `--nice -10`, the PC with `--cores 16-31` and
`--workers 8`, the boards with `--cores 0-7` and `--workers 4`: six parts, each once, every entry with its line, no trouble.
`start` took 9 s, `look` 3 s.

## What has not been tried

* A part of the real check on the PC with `--workers 8`, with the length that is planned.
* A machine that goes down for real, with its disk: the false one keeps its files whatever was not yet written.
* How long `start` and `look` take with all the records of a check (about 4.5 MB).

## Where it does not do what the block asks

`blocks/bb9cd80-after-handover-2.txt`, 2.3 and 2.4, was written after an audit had run the prototype. It differs in these points:

* `look` stops every machine when something is to be reported to the user, each time again, also after that was dealt with, and
  when it cannot read the records; the block has it change nothing, and has `stop` as a step of its own.
* `start --dealt-with` passes over a run without a state after, so that the `--state` form comes too late.
* A later `start` compares only the machines that it names with each other. Nothing is written down to compare with, and the tree
  is read with `git status` alone, which does not show an ignored file.
* The command for the `--state` form is printed with the name of the machine inside the path. Given as it stands, it writes a new
  file into the clone.
* Which part runs is read from the last line of `queue.log`. A `start` beside a queue that runs writes another line there, and
  `look` then names the part in progress as cut off.
* A list that an earlier check left on a machine is taken as it is.
* The file with the machines is not checked as a whole before something starts: with a machine that has no `workers` the script
  ends with a KeyError after it has started those named before it.
* One machine that is not as it has to be keeps all machines that a later `start` names from starting.
* A `start` compares also a machine whose queue runs, and when something differs there, a command to stop stays.
* The second environment, with pytest-xdist 3.8.0, is compared with nothing, and the two entries that run with it stand in no list.
* The copies are made anew at every `look`: a record that is gone from its machine is gone from the PC as well. The lists are not
  gathered, so what a machine that is gone had yet to run is not known.
* A line of a list whose run was refused is not named: its record exists, so it does not run again, and only "missing" tells it.
* What `tests/mutation_records.py` says that it does not check is left out, as is what it printed before each part.
* What ssh says is passed on; a name or an address that only the configuration of ssh knows is not taken out of it.
* `look --wait` tells only what is new since it was called, and says nothing before its end.
* A part that hangs reads like one that works.
* When a queue is killed alone, its part runs on, and `look` reads the record of that part as one without a state after.
* A record name that stands twice in a list is not noticed; the second line never runs.
* A failure of the script ends with exit code 1, as a check that has not passed yet, and records that cannot be read with the code
  of a check in which something is to be done.
* It names long runs itself, by the times of the machine so far; the block puts that rule into `tests/mutation_records.py`.
* `start --dealt-with` holds for whatever is named at that moment, also for what no look has told yet, and there is no such word for
  a machine that is gone.
* A part most of whose lines do not count is not named, and its machine goes on.
* The clock of the PC is taken as right, also when the PC itself was down.
