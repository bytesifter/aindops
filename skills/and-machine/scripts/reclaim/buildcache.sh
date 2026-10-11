#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/buildcache
# @desc:      构建缓存回收（回收档）——经**组件 GC 接口** `buildctl prune` 回收构建缓存。
#             [禁止] 直删底层数据目录（/var/lib/buildkit 由 daemon 独占 + 引用一致）。
#             保守度：保留上限 --keep-storage（默认 10GB=10240MB）+ 保留龄期 --keep-duration
#             （默认 336h=14天）；合并语义 = 保留 max(10GB, 近14天)。无 dry-run，靠
#             buildctl du 前后对比复评。见 references/machine-standards.md §七.3。
# @type:      reclaim（破坏性，须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"

BUILDKIT_KEEP_STORAGE="${BUILDKIT_KEEP_STORAGE:-10240}"   # MB（10GB）
BUILDKIT_KEEP_DURATION="${BUILDKIT_KEEP_DURATION:-336h}"  # 14 天

repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        -h|--help) printf '用法: buildcache.sh [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:buildcache"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "构建缓存回收 ${AM_MACHINE}（buildctl prune；keep-storage ${BUILDKIT_KEEP_STORAGE}MB / keep-duration ${BUILDKIT_KEEP_DURATION}）" || {
    am_record "buildcache" SKIP "未确认"
    am_emit
    exit 0
}
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

probe="$(cat <<PROBE
set -uo pipefail
command -v buildctl >/dev/null 2>&1 || { printf 'nobuildctl|\n'; exit 0; }
before="\$(buildctl du 2>/dev/null | awk '/^Total:/{print \$2}' | head -1)"
buildctl prune --keep-storage ${BUILDKIT_KEEP_STORAGE} --keep-duration ${BUILDKIT_KEEP_DURATION} >/dev/null 2>&1
rc=\$?
after="\$(buildctl du 2>/dev/null | awk '/^Total:/{print \$2}' | head -1)"
printf 'result|%s|%s|%s\n' "\${rc}" "\${before:-?}" "\${after:-?}"
PROBE
)"

out="$(am_ssh_pipe "" <<<"${probe}")"
prc=$?
if [ "${prc}" -ne 0 ]; then
    am_record "buildcache" FAIL "目标机执行失败（rc=${prc}）"
    am_emit
    exit 1
fi

while IFS='|' read -r kind rc before after; do
    case "${kind}" in
        nobuildctl) am_record "buildcache" FAIL "目标机无 buildctl（buildkit 未就绪）" ;;
        result)
            if [ "${rc}" = "0" ]; then
                am_record "构建缓存回收" PASS "buildctl du Total：${before} -> ${after}（keep-storage ${BUILDKIT_KEEP_STORAGE}MB / keep-duration ${BUILDKIT_KEEP_DURATION}）"
            else
                am_record "构建缓存回收" FAIL "buildctl prune 失败（rc=${rc}）"
            fi
            ;;
    esac
done <<<"${out}"
am_emit
am_overall || exit 1
