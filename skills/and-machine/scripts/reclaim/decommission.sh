#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/decommission
# @desc:      机器软拆（回收档）——停 kubelet / 监控 / 运行时 + kubeadm reset + 删控制面状态，
#             回到"未部署、可再 provision"态。**保留**制品缓存（CACHE_DIR）、registry 数据
#             （REGISTRY_DATA_DIR）与已装二进制；**不清**应用宿主数据（由项目侧回收）。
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
        -h|--help) printf '用法: decommission.sh [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:decommission"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "机器软拆 ${AM_MACHINE}（停 kubelet/监控/运行时 + kubeadm reset；保留缓存与 registry）" || {
    am_record "decommission" SKIP "未确认"
    am_emit
    exit 0
}

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"
# 前缀注入 teardown 原语后在目标机执行；失败 [必须] 记 FAIL（标准 §六）
if am_ssh_pipe "export CONTAINERD_ENDPOINT='${CONTAINERD_ENDPOINT}' REGISTRY_DATA_DIR='${REGISTRY_DATA_DIR}'" \
        < <(cat "${SCRIPT_DIR}/../lib/teardown.lib.sh"; printf '\nmt_teardown_machine\n'); then
    am_record "decommission" PASS "已软拆（保留制品缓存 ${CACHE_DIR} 与 registry ${REGISTRY_DATA_DIR}；应用数据未动）"
else
    am_record "decommission" FAIL "目标机侧软拆失败（见上方输出）"
fi
am_emit
am_overall || exit 1
