#!/bin/bash
# left.sh RECORD [remove]: what a part left: processes of a check or of its runs, directories of a check in /tmp;
# with "remove", the directories that the LAST state of RECORD names are removed (only those, and only below /tmp/tmp*).
rec=$1
echo "-- processes naming mutation_ or --no-waves:"; pgrep -af "mutation_|--no-waves" | grep -v "pgrep\|left.sh" | cut -c1-200 || true
echo "-- processes whose TMPDIR lies beside a control/:"
for p in /proc/[0-9]*; do t=$(tr '\0' '\n' < $p/environ 2>/dev/null | grep -m1 '^TMPDIR=' | cut -c8-); [ -n "$t" ] && [ -d "$(dirname "$t")/control" ] && echo "   ${p#/proc/} $(tr '\0' ' ' < $p/cmdline | cut -c1-120)"; done
echo "-- directories with control/ in /tmp:"; ls -d /tmp/*/control 2>/dev/null
if [ "$2" = remove ]; then
  dirs=$(grep "directories of a check in the temporary directory:" "$rec" | tail -1 | sed 's/.*directory: //; s/, / /g')
  for d in $dirs; do case "$d" in /tmp/tmp*) [ -d "$d/control" ] && rm -rf "$d" && echo "removed $d";; esac; done
fi
