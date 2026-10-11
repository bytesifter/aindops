#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/hygiene
# @desc:      机器自建中间物回收（回收档）——清 provision 暂存 / 历史 prep 等
#             **一次性中间物**（白名单显式：/root/andops-*、/root/*-prep）。
#             [禁止] 触碰白名单外路径、隐藏项（.kube/.ssh/.docker）与运行态基线。
#             白名单与域判定见 references/machine-standards.md §七.2 / §五。
# @type:      reclaim（破坏性，须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"

repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        -h|--help) printf '用法: hygiene.sh [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:hygiene"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "机器自建中间物回收 ${AM_MACHINE}（白名单：/root/andops-* 与 /root/*-prep）" || {
    am_record "hygiene" SKIP "未确认"
    am_emit
    exit 0
}
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

probe="$(cat <<'PROBE'
set -uo pipefail
# 白名单显式：机器自建一次性中间物（provision 暂存 / 历史 prep）。
# 只在 /root 下、按固定章匹配；[禁止] 通配越界。
found=0
for d in /root/andops-* /root/*-prep; do
    [ -e "$d" ] || continue
    case "$d" in *'*'*) continue ;; esac          # 未展开的字面 glob 跳过
    [ "${d}" = "/root" ] && continue
    found=1
    if rm -rf "$d" 2>/dev/null; then
        printf 'reclaimed|%s\n' "$d"
    else
        printf 'failed|%s\n' "$d"
    fi
done
[ "${found}" = "0" ] && printf 'empty|\n'
exit 0
PROBE
)"

out="$(am_ssh_pipe "" <<<"${probe}")"
rc=$?
if [ "${rc}" -ne 0 ]; then
    am_record "hygiene" FAIL "目标机执行失败（rc=${rc}）"
    am_emit
    exit 1
fi

n=0
while IFS='|' read -r kind path; do
    case "${kind}" in
        reclaimed) am_record "已回收:中间物" PASS "${path}"; n=$((n+1)) ;;
        failed)    am_record "已回收:中间物" FAIL "${path}（失败，见目标机）" ;;
        empty)     : ;;
    esac
done <<<"${out}"
[ "${n}" -eq 0 ] && am_record "hygiene" PASS "未发现机器自建中间物（白名单为空）"
am_emit
am_overall || exit 1
