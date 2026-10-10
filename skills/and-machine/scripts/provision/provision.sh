#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/provision
# @desc:      机器供给编排（幂等）：prepare 段（下载制品 → seed 镜像）→ configure 段
#             （运行时/registry → k8s 集群 → 集群验证 → 监控 → buildkit）→ 就绪判定（只读）。
#             目标侧每步为 provision/*.sh payload，经 am_pipe_payload 注入（前置 lib/baseline.env）。
#             任一步失败即停（供给是有序过程，不盲目继续）。
# @type:      provision（写动作，须 --yes）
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
        -h|--help) printf '用法: provision.sh [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到 active"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="provision"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "机器供给 ${AM_MACHINE}（下载制品 + seed 镜像 + 配运行时/集群/监控/buildkit；幂等）" || {
    am_record "provision" SKIP "未确认"
    am_emit
    exit 0
}
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"
am_ssh_is_root || am_die "目标机需 root：$(am_ssh_target)"

# 本机是否存在该机器的密钥文件（决定目标机是否须校验部署密钥）
HAS_SECRETS=0
[ -f "${AM_ROOT}/.opencode/machines/${AM_MACHINE}.secrets.env.age" ] && HAS_SECRETS=1

# 目标侧环境前缀（payload 依赖；机器面参数）
AM_EXPORT="export NODE_IP='${HOST}' REGISTRY='${REGISTRY}' REGISTRY_REPO='${REGISTRY_REPO}' ARCH='${ARCH:-amd64}' \
CACHE_DIR='${CACHE_DIR}' REGISTRY_DATA_DIR='${REGISTRY_DATA_DIR}' CONTAINERD_ENDPOINT='${CONTAINERD_ENDPOINT}' \
K8S_VERSION='${K8S_VERSION:-}' HELM_VERSION='${HELM_VERSION:-}' MONITOR='${MONITOR:-on}' \
PROXY_ENABLE='${PROXY_ENABLE:-off}' PROXY='${PROXY:-}' DNS_SERVERS='${DNS_SERVERS:-}' BUILD_HOST='${BUILD_HOST:-${HOST}}' HAS_SECRETS='${HAS_SECRETS:-0}'"

# 执行一个 payload；缺失/失败即记 FAIL 并返回非零
am_step() { # $1=名称  $2=payload 路径
    local name="$1" payload="$2"
    if [ ! -f "${payload}" ]; then
        am_record "${name}" FAIL "payload 未落地：$(basename "${payload}")（本 change 待落）"
        return 1
    fi
    if am_pipe_payload "${AM_EXPORT}" < "${payload}"; then
        am_record "${name}" PASS "完成"
    else
        am_record "${name}" FAIL "目标机执行失败（见上方输出）"
        return 1
    fi
}

# ---- prepare 段 ----
for p in prepare-runtime prepare-k8s prepare-helm prepare-buildkit prepare-monitor prepare-base-images; do
    am_step "prepare:${p}" "${SCRIPT_DIR}/${p}.sh" || break
done

# ---- configure 段 ----
if am_overall; then
    for p in configure-runtime configure-k8s configure-k8s-verify configure-helm configure-buildkit configure-monitor; do
        am_step "configure:${p}" "${SCRIPT_DIR}/${p}.sh" || break
    done
fi

# ---- 就绪判定（只读） ----
if am_overall; then
    if bash "${SCRIPT_DIR}/../checks/check.sh" --machine "${AM_MACHINE}" --repo "${AM_ROOT}"; then
        am_record "就绪判定" PASS "所有判定项通过"
    else
        am_record "就绪判定" FAIL "存在未达标项（见上）"
    fi
fi

am_emit
am_overall || exit 1
