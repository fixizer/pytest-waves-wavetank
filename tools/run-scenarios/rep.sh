#!/bin/bash
# usage: rep.sh N VER SRC PROJECT [pytest args...] -> N runs; one compact line per run; full output of each run kept in logs/rep/
SP=$SP
T=$SP/r696/T
N=$1; VER=$2; MUT=$3; PROJ=$4; shift 4
mkdir -p $T/logs/rep
tag=$(basename $PROJ)-$VER-$MUT-$(echo "$*" | tr -c 'A-Za-z0-9=._-' '_' | cut -c1-80)
for i in $(seq 1 $N); do
  out=$T/logs/rep/$tag.$i.log
  start=$(date +%s.%N)
  $T/scripts/run.sh $VER $MUT $PROJ "$@" > $out 2>&1
  end=$(date +%s.%N)
  code=$(grep -a "^EXIT CODE" $out | tail -1 | awk '{print $3}')
  summary=$(grep -a -E "^=+ .*(passed|failed|error|no tests ran|skipped|deselected).* in [0-9.]+s" $out | tail -1 | sed -E 's/^=+ //; s/ =+$//; s/ in [0-9.]+s.*//')
  marks=""
  grep -a -q "Unexpectedly no active workers available" $out && marks="$marks [no active workers]"
  grep -a -q "INTERNALERROR" $out && marks="$marks [INTERNALERROR]"
  grep -a -q "AssertionError" $out && marks="$marks [AssertionError]"
  grep -a -q "KeyboardInterrupt" $out && marks="$marks [KeyboardInterrupt]"
  grep -a -q "keyboard-interrupt" $out && marks="$marks [keyboard-interrupt]"
  grep -a -q "pytest-waves runs no test" $out && marks="$marks [waves: runs no test]"
  m=$(grep -a -E "^!+ .* !+$" $out | sed -E 's/^!+ //; s/ !+$//' | tr '\n' '|'); [ -n "$m" ] && marks="$marks {$m}"
  e=$(grep -a -E "^ERROR: " $out | cut -c1-150 | tr '\n' '|'); [ -n "$e" ] && marks="$marks <$e>"
  printf "%s #%s exit=%s (%.1fs) %s%s\n" "$VER" "$i" "$code" "$(echo "$end - $start" | bc)" "$summary" "$marks"
done
