#!/bin/bash
# trials.sh NAME ...: each trial on four false machines (zero is the PC), each with a directory of the check made anew
T=${T:?the folder of the trial}; C=$T/check; P=$C/env/bin/python; S=$C/clone/tests/mutation_machines.py
on() { $T/fakessh root@$1.false "$2"; }
m() { echo "\$ mutation_machines.py FILE $*"; $P -B $S $T/false.toml "$@" 2>&1 | sed "s#$C#CHECK#g" | cut -c1-900 | sed 's/^/    /'; echo "    exit code ${PIPESTATUS[0]}"; }
fresh() { for n in zero one two three; do on $n "rm -rf $C/records $C/out $C/queue.* $C/stop /tmp/*"; done; rm -rf $C/gathered $T/m/*.cut; }
waits() { # until no queue runs, at most $1 s
  for i in $(seq ${1:-120}); do r=0; for n in zero one two three; do on $n "cd $C && [ -e queue.lock ] && ! flock -n queue.lock true" && r=1; done 2>/dev/null; [ $r = 0 ] && return; sleep 1; done; echo "still running"; }
ran() { echo "parts that started their check, over all machines:"; for n in zero one two three; do on $n "cat $C/records/*.txt 2>/dev/null"; done | grep -ao 'command: .*' | sed 's/.*mutation_check.py//' | sort | uniq -c; }
short() { grep -vE '^    (Package|---|execnet|inic|packaging|pip |plug|Pyg|pytest)' ; }

t_all() { fresh; m start | short; m look --wait 3 | tail -30; waits; m look; ran; }
t_stray() { fresh; on one 'touch /tmp/pytest.ini'; m start | short; waits; m look; on one 'rm /tmp/pytest.ini'; m start board-1 | tail -4; echo "part-4-of-6-again.txt env --part 4/6" >> $T/m/one/queue.txt; m start --dealt-with board-1 | tail -4; waits; m look; ran; }
t_restart() { fresh; m start | short; sleep 5; $T/false.sh down two; m look | head -12; $T/false.sh up two; m look; m start board-2 | tail -3
  on two "cd $C/clone && $P tests/mutation_part.py $C/records/part-5-of-6.txt --state 'after the part was cut off'"; m start --dealt-with board-2 | tail -3; waits; m look; ran; }
t_stop() { fresh; m start | short; sleep 2; m stop pc; waits; m look | head -4; m start pc | tail -3; waits; m look | tail -12; ran; }
t_term() { fresh; m start | short; sleep 4; g=$(on zero "grep -o 'process group [0-9]*' $C/queue.log | tail -1 | grep -o '[0-9]*'"); on zero "kill -s TERM -- -$g"; sleep 4; on zero "ls -d /tmp/*; ps ax | grep -c mutation_[cp]"; m look | head -20; m start pc | tail -3; on zero 'rm -rf /tmp/*'; m start --dealt-with pc | tail -3; waits; m look; ran; }
t_net() { fresh; m start | short; touch $T/m/three.cut $T/m/one.cut; m look | head -8; waits 60; rm $T/m/*.cut; waits; m look | head -12; ran; }
t_other() { fresh; on one "git -C $C/clone checkout -q HEAD~1"; on two "$P -m pip install -q --no-deps --no-index --find-links $T/wheels iniconfig==2.3.0"; on three "touch $C/clone/x.txt"; m start; on one "git -C $C/clone checkout -q -"; on two "$P -m pip install -q --no-deps --no-index --find-links $T/wheels iniconfig==2.3.1"; on three "rm $C/clone/x.txt"; m start | head -5; waits; m look | tail -12; ran; }
t_twice() { fresh; (m start | short) & (m start | short); wait; waits; ran; m look | tail -12; }
t_empty() { fresh; m start | short; waits; on three ": > $C/records/part-6-of-6.txt"; m look; on two "head -c 3000 $C/records/part-5-of-6.txt > $C/x; mv $C/x $C/records/part-5-of-6.txt"; on one "head -c 3000 /dev/zero >> $C/records/part-4-of-6.txt"; m look; m start; }
t_name() { fresh; m start | short; waits; echo "by-name-1.txt env --part 1/1 'worker reads the verdict' \"such as the file group of a module's check\"" >> $T/m/zero/queue.txt; m start pc | tail -3; waits; m look; ran; echo "nonsense" >> $T/m/zero/queue.txt; m start pc | tail -3; m look | head; }
t_cores() { fresh; sed 's/16-23/16-99/' $T/false.toml > $T/wrong.toml; $P -B $S $T/wrong.toml start | short; waits; m look | head; }
t_alone() { fresh; m start | short; sleep 4; on zero "kill -s KILL \$(pgrep -of 'here queue')"; on zero "ps ax | grep 'mutation_[mpc]' | cut -c1-150"; m look | head -3; m start pc | tail -3; on zero "cd $C/clone && $P tests/mutation_part.py $C/records/part-1-of-6.txt --state x"; waits; sleep 12; m start pc | tail -3; waits; m look; ran; }
t_full() { fresh; on one "mkdir -p $C/records; mount -t tmpfs -o size=4k tmpfs $C/records"; m start | short; waits; m look | head -20; on one "umount $C/records"; }
t_clock() { fresh; on three "echo 'import time; time.time = lambda now=time.time: now() + 40' > \$(echo $C/env/lib/python3*/site-packages)/zz.pth"; m start; on three "rm $C/env/lib/python3*/site-packages/zz.pth"; m start | head -5; waits; m look | tail -4; ran; }
t_wait() { fresh; m start | short; (sleep 6; on one 'touch /tmp/tox.ini'; echo "board-1 has a stray file now") & m look --wait 5 | head -8; wait; on one 'rm /tmp/tox.ini'; }
for t in "$@"; do echo "=== $t"; t_$t; done
