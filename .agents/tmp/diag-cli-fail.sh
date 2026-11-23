#!/bin/bash
cd ~/.andops/worktrees/andops/feature/converge-fingerprint-exclude-face
f=$(find dev-notes/feature/2026.11.23-converge-fingerprint-exclude-face/test-reports/runs -path "*cli*" -name "junit.xml" | head -1)
echo "== $f"
grep -c "<testcase" "$f" || true
grep -B1 -A8 "<failure" "$f" | head -24 || true
echo "===latest cli report 尾部==="
tail -12 "dev-notes/feature/2026.11.23-converge-fingerprint-exclude-face/test-reports/latest/unit/cli/report.md"
