#!/bin/bash
# q5.sh: three narrowed parts of seven entries, part 1 run again into the same record, and one entry again by name
SP=$SP
cd $SP/r696/P
export NARROW_ENTRIES=4,5,6,7,8,9,10 NARROW_TESTS="tests/test_failure.py"
for k in 1 2 3; do tools/part.sh q5-part$k --nice -10 --cores 4-7 -- --part $k/3 > out/q5-part$k-stdout.txt 2>&1; echo "part $k/3: exit $?"; done
tools/part.sh q5-part1 --nice -10 --cores 4-7 -- --part 1/3 >> out/q5-part1-stdout.txt 2>&1; echo "part 1/3 again, same record: exit $?"
tools/part.sh q5-byname --nice -10 --cores 4-7 -- "reports not counted" > out/q5-byname-stdout.txt 2>&1; echo "by name: exit $?"
