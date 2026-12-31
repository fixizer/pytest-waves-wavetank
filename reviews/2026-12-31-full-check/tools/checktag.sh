#!/bin/bash
# checktag.sh: what GitHub has for the release of 0.3.0: main, the tag, the runs that they started.  Reads only.
ID=8655840edd3746de17a9c4d63846284824bc2333fca62806ba6ad3d2f5d910d5
R=$SP/rev
date '+%F %T'; date -u '+%F %T UTC'
git -C $R fetch -q --tags origin 2>/dev/null; git -C $R fetch -q origin
echo "main:  $(git -C $R rev-parse origin/main)  $([ "$(git -C $R rev-parse origin/main)" = $ID ] && echo right || echo 'NOT the reviewed commit')"
if git -C $R rev-parse -q --verify refs/tags/v0.3.0 >/dev/null; then
  echo "tag:   $(git -C $R cat-file -t v0.3.0) on $(git -C $R rev-parse 'v0.3.0^{commit}')  $([ "$(git -C $R rev-parse 'v0.3.0^{commit}')" = $ID ] && echo right || echo 'NOT the reviewed commit')"
  git -C $R cat-file tag v0.3.0
  echo "remote: $(git ls-remote https://github.com/fixizer/pytest-waves 'refs/tags/v0.3.0*' | tr '\n' ' ')"
else echo "tag:   none yet"; fi
gh run list -R fixizer/pytest-waves --limit 6 --json databaseId,workflowName,headBranch,headSha,status,conclusion,createdAt --jq '.[] | "\(.databaseId) \(.workflowName) \(.headBranch) \(.headSha[0:7]) \(.status) \(.conclusion) \(.createdAt)"'
