#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/observe-consistency
# @desc:      观测↔执行一致性守卫（design D3）：域判定规则 [必须] 只存在于 floor.lib.sh 一处。
#             (a) 静态：观测模块不得自带域分类（无镜像/域硬编码分支），[必须] 调用共用判定；
#             (b) 行为：观测面用的判定入口与执行面 G1 对同一对象给出同一域（不得自相矛盾）。
#             离线（不连目标机）。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
MODULE="${ROOT}/skills/and-machine-manage/scripts/observe/observe.sh"
# shellcheck source=../scripts/lib/floor.lib.sh
. "${ROOT}/skills/and-machine-manage/scripts/lib/floor.lib.sh"

FL_PROTECTED=("/var/lib/buildkit" "/var/lib/containerd" "/var/log/journal")
FL_RETIRE_ONLY=("/root/.andops/repos/")
export AM_MACHINE="101"
pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s\n        expect=%s actual=%s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }

echo "(a) 静态：观测面不自带域规则"
t "观测面调用共用判定 fl_owner_of_obj" "1" \
    "$( grep -c 'fl_owner_of_obj' "${MODULE}" | awk '{print ($1>0)?1:0}' )"
# 反证：若有人把镜像分类重新写回观测面（本 change 删掉的那段），本断言失败
t "观测面无镜像域硬编码分支" "0" \
    "$( grep -cE 'sha256:[^)]*\)[[:space:]]*emit[[:space:]]+(machine|app)' "${MODULE}" )"

echo "(b) 行为：同一对象，观测域 == 执行面 G1 域"
DANGLING="sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
TAGGED="docker.io/library/busybox:latest"

t "悬空镜像：观测面域 = machine" "machine" "$( fl_owner_of_obj runtime rmi "${DANGLING}" )"
t "悬空镜像：执行面不被 G1 拦" "1" \
    "$( case "$( AM_YES=0 fl_guard runtime rmi "${DANGLING}" orphan )" in DENY\|G1*) echo 0 ;; *) echo 1 ;; esac )"
t "带 tag 镜像：观测面域 = app" "app" "$( fl_owner_of_obj runtime rmi "${TAGGED}" )"
t "带 tag 镜像：执行面按 G1 拒" "1" \
    "$( case "$( fl_guard runtime rmi "${TAGGED}" )" in DENY\|G1*) echo 1 ;; *) echo 0 ;; esac )"

echo
printf 'observe-consistency.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
