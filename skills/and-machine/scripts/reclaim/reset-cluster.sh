#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/reset-cluster
# @desc:      集群档重置（回收档）——只重建控制面 / CNI / Ingress / 默认 StorageClass。
#             **不碰** runtime / 制品缓存 / 监控。实现 = 控制面 reset（kubeadm reset）
#             + 复用 provision 的集群配置段重建。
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
        -h|--help) printf '用法: reset-cluster.sh [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到 active"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:reset-cluster"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

# 前置：重建需要 provision 的集群配置段；缺则**在动手前**停下（避免把集群拆了却建不回来）
clu="${SCRIPT_DIR}/../provision/configure-k8s.sh"
if [ ! -f "${clu}" ]; then
    am_die "集群档重置需要 provision/configure-k8s.sh（本 change 当前未交付 provision 层）；已停止，未做任何改动"
fi
am_confirm "集群档重置 ${AM_MACHINE}（重建控制面/CNI/Ingress/StorageClass；不碰 runtime/缓存/监控）" || {
    am_record "reset-cluster" SKIP "未确认"
    am_emit
    exit 0
}
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# 只重置控制面（不碰 runtime / 监控 / 缓存）
if ! am_ssh_pipe "export CONTAINERD_ENDPOINT='${CONTAINERD_ENDPOINT}'" \
        < <(cat "${SCRIPT_DIR}/../lib/teardown.lib.sh"; printf '\nmt_stop_kubelet\nmt_reset_k8s\n'); then
    am_record "reset-cluster" FAIL "控制面 reset 失败（见上）"
    am_emit
    exit 1
fi
# 复用 provision 的集群配置段重建（同一 payload 契约：经 am_pipe_payload 注入基线清单）
AM_EXPORT="export NODE_IP='${HOST}' REGISTRY='${REGISTRY}' REGISTRY_REPO='${REGISTRY_REPO}' ARCH='${ARCH:-amd64}' \
CACHE_DIR='${CACHE_DIR}' REGISTRY_DATA_DIR='${REGISTRY_DATA_DIR}' CONTAINERD_ENDPOINT='${CONTAINERD_ENDPOINT}' \
K8S_VERSION='${K8S_VERSION:-}' HELM_VERSION='${HELM_VERSION:-}' MONITOR='${MONITOR:-on}' \
PROXY_ENABLE='${PROXY_ENABLE:-off}' PROXY='${PROXY:-}' BUILD_HOST='${BUILD_HOST:-${HOST}}'"
for p in configure-k8s configure-k8s-verify; do
    [ -f "${SCRIPT_DIR}/../provision/${p}.sh" ] || { am_record "reset-cluster" FAIL "集群重建缺 payload：${p}.sh"; am_emit; exit 1; }
    if ! am_pipe_payload "${AM_EXPORT}" < "${SCRIPT_DIR}/../provision/${p}.sh"; then
        am_record "reset-cluster" FAIL "集群重建失败于 ${p}（见上）"
        am_emit
        exit 1
    fi
done
am_record "reset-cluster" PASS "控制面/CNI/Ingress/StorageClass 已重建（runtime/缓存/监控未动）"
am_emit
am_overall || exit 1
