#!/bin/bash
# checkdist.sh RUN DIR: the files that the release workflow has built, beside those that the reviewer built.  Reads only.
set -e
mkdir -p "$2"; [ -z "$(ls -A "$2")" ] || { echo "$2 is not empty"; exit 2; }
gh run download "$1" -R fixizer/pytest-waves -n dist -D "$2"
(cd "$2" && sha256sum *)
python3 -I cmpdist.py $SP/build030/dist "$2"
