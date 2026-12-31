#!/bin/bash
# watchci.sh RUN: waits until a run of CI has ended (looks every two minutes, two hours at most) and prints its jobs.
for i in $(seq 1 59); do
  s=$(gh run view "$1" -R fixizer/pytest-waves --json status --jq .status 2>/dev/null)
  [ "$s" = completed ] && break
  sleep 120
done
date '+%F %T'
gh run view "$1" -R fixizer/pytest-waves --json status,conclusion,headSha,startedAt,updatedAt,jobs --jq '"\(.headSha[0:7]) \(.status) \(.conclusion) \(.startedAt) \(.updatedAt)", (.jobs[] | "   \(.name): \(.status) \(.conclusion) \(.startedAt) \(.completedAt)")'
