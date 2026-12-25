#!/bin/bash
# rounds.sh OUT NICE CORES N TIMES: rounds of scale.sh without a pause between them, for the load and for failures by chance.
here=$(dirname "$(readlink -f "$0")")
for round in $(seq "$5"); do "$here/scale.sh" "$1" "$2" "$3" "$4"; done
