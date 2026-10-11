#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/purge
# @desc:      制品销毁（回收档）——只清**机器自证**制品缓存（二进制缓存 CACHE_DIR）。
#             应用制品（应用镜像 / 构建镜像）的清理归**入口**（经人工确认后）；
#             本档 [禁止] 选择性删除 registry 镜像——不再按"非基线命名空间"判据扫射应用镜像。
#             见 change relocate-app-artifacts-out-of-machine。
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
        --cache)   shift ;;
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        -h|--help) printf '用法: purge.sh [--cache] [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:purge"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "制品销毁 ${AM_MACHINE}（只清机器自证制品缓存；不碰应用镜像）" || {
    am_record "purge" SKIP "未确认"
    am_emit
    exit 0
}

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

if am_ssh_run "rm -rf ${CACHE_DIR}/* 2>/dev/null || true"; then
    am_record "清二进制缓存" PASS "${CACHE_DIR}（下次 provision 将重新下载）"
else
    am_record "清二进制缓存" FAIL "目标机执行失败"
fi

am_emit
am_overall || exit 1
