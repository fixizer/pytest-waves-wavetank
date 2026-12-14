#!/bin/bash
# part.sh NAME [options of mutation_part.py] -- [arguments of the check]: a narrowed part through the unchanged script
SP=$SP
name=$1; shift
exec $SP/x39/venv/bin/python $SP/r696/P/repo/tests/mutation_part.py /root/pytest-waves-review-records/P/$name.txt "$@"
