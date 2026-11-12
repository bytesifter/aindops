#!/usr/bin/env bash
set -uo pipefail
rm -rf /tmp/p2t && mkdir -p /tmp/p2t
tar -xzf /tmp/p2.tar.gz -C /tmp/p2t
mkdir -p /tmp/p2t/dev-notes/test-reports
cd /tmp/p2t || exit 1
git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm p2
bash -n deploy/deploy.sh && echo "SYNTAX-OK deploy.sh"
for f in deploy/tests/*.test.sh; do
  bash -n "$f" && echo "SYNTAX-OK $f" || echo "SYNTAX-FAIL $f"
done
AM_CONTRACT_GUARD=1 bash deploy/tests/entry-contract.test.sh > /tmp/p2t/test.log 2>&1
rc=$?
echo "TEST-RC=$rc"
echo "PASS-COUNT=$(grep -c '^  PASS' /tmp/p2t/test.log || true)"
grep -A2 '^  FAIL' /tmp/p2t/test.log | head -40 || true
tail -6 /tmp/p2t/test.log
