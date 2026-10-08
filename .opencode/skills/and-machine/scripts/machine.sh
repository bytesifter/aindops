#!/usr/bin/env bash
# ================================================================
# @component: and-machine/scripts/machine
# @desc:      and-machine 唯一入口：解析参数 → 定位仓库根 → 加载机器配置 →
#             分派 provision / repair / reclaim（回收须显式 --tier）→ 机器可读结果。
#             只读判定在 checks/；写动作在 provision/（幂等）与 reclaim/（破坏性，须 --yes）。
# @type:      entry
# @env:       目标机 Ubuntu LTS / amd64 / root；本机需 ssh
# ================================================================
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
. "${SCRIPT_DIR}/lib/common.sh"
# shellcheck source=lib/ssh.sh
. "${SCRIPT_DIR}/lib/ssh.sh"

usage() {
    cat <<'EOF'
and-machine <action> [选项]

action:
  provision   机器供给（runtime+registry → k8s → 集群验证 → 监控 → buildkit → age → 基础镜像 seed）
  repair      修复（制品补齐 → 集群重建 → 自启保证 → 就绪判定）
  reclaim     机器回收（显式，破坏性）—— 须 --tier

选项:
  --tier <档>     reclaim 档位：reset-cluster | decommission | purge | cleanup-legacy | orphans
  --machine <名>  机器名（缺省取 .opencode/andops.yaml 的 active）
  --repo <路径>   仓库根（缺省自 $PWD 上溯找 .opencode/andops.yaml）
  --cache|--images  制品销毁（purge）的靶子；缺省两者
  --live <文件>     孤儿回收（orphans）的活锚点清单（分支 / ns）
  --worktrees <目录> 孤儿回收的目标机工作树搜索根（可选）
  --yes           跳过交互确认（破坏性动作必需）
  --json          机器可读结果（JSON）
  -h|--help       本帮助
EOF
}

main() {
    local action="" tier="" repo="" machine="" extra=()
    while [ $# -gt 0 ]; do
        case "$1" in
            provision|repair|reclaim) action="$1"; shift ;;
            --tier)      tier="${2:-}"; shift 2 ;;
            --machine)   machine="${2:-}"; shift 2 ;;
            --repo)      repo="${2:-}"; shift 2 ;;
            -h|--help)   usage; return 0 ;;
            --yes|-y)    AM_YES=1; shift ;;
            --json)      AM_JSON=1; shift ;;
            --cache|--images) extra+=("$1"); shift ;;
            --live)      extra+=("$1" "${2:-}"); shift 2 ;;
            --worktrees) extra+=("$1" "${2:-}"); shift 2 ;;
            *) am_die "未知参数：$1（用 --help）" ;;
        esac
    done
    [ -n "${action}" ] || { usage; return 1; }

    [ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
    AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（缺 .opencode/andops.yaml）；用 --repo 指定"
    [ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" \
        || am_die "未从 ${AM_ROOT}/.opencode/andops.yaml 读到 active（机器名）"
    am_load_machine "${AM_ROOT}" "${machine}"
    export AM_YES="${AM_YES:-0}" AM_JSON="${AM_JSON:-0}" AM_ACTION="${action}"

    am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)（检查 HOST/网络/ssh 密钥）"

    case "${action}" in
        provision)
            [ -f "${SCRIPT_DIR}/provision/provision.sh" ] \
                || am_die "provision 层尚未落地（本 change 当前交付：只读判定 checks/ + 回收 reclaim/）"
            if [ "${#extra[@]}" -gt 0 ]; then
                bash "${SCRIPT_DIR}/provision/provision.sh" "${extra[@]}"
            else
                bash "${SCRIPT_DIR}/provision/provision.sh"
            fi
            ;;
        repair)
            [ -f "${SCRIPT_DIR}/provision/repair.sh" ] \
                || am_die "repair 层尚未落地（本 change 当前交付：只读判定 checks/ + 回收 reclaim/）"
            if [ "${#extra[@]}" -gt 0 ]; then
                bash "${SCRIPT_DIR}/provision/repair.sh" "${extra[@]}"
            else
                bash "${SCRIPT_DIR}/provision/repair.sh"
            fi
            ;;
        reclaim)
            [ -n "${tier}" ] || am_die "reclaim 须显式 --tier（reset-cluster|decommission|purge|cleanup-legacy|orphans）"
            [ -f "${SCRIPT_DIR}/reclaim/${tier}.sh" ] || am_die "未知 reclaim 档位：${tier}"
            if [ "${#extra[@]}" -gt 0 ]; then
                bash "${SCRIPT_DIR}/reclaim/${tier}.sh" "${extra[@]}"
            else
                bash "${SCRIPT_DIR}/reclaim/${tier}.sh"
            fi
            ;;
    esac
}

main "$@"
