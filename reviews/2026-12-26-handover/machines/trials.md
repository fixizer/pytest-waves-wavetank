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
