#!/bin/bash
# Show a record with the pip lists elided and long lines cut.
for f in "$@"; do echo "######## $f"; awk '
/^    [A-Za-z0-9_.-]+ +[0-9][^ ]*( +\/.*)?$/ && inpip { n++; next }
/^    python -m pip list:/ { inpip=1; print; next }
/^    Package / && inpip { next }
/^    -----/ && inpip { next }
{ if (inpip && n) { print "    [.. " n " pip lines ..]"; n=0 } inpip=0; print }' "$f" | cut -c1-${CUT:-260}; done
