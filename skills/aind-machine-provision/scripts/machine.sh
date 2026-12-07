#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/scripts/machine
# @desc:      aind-machine-provision 唯一入口：解析参数 → 定位仓库根 → 加载机器配置 →
#             分派 provision / repair / observe / act / retire / sample（样本窗口须显式 --machine）
#             → 机器可读结果。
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
aind-machine-provision <action> [选项]

action:
  provision   机器供给（runtime+registry → k8s → 集群验证 → 监控 → buildkit → age）
  repair      修复（= 按同一能力集重新规划供给；见 capabilities.tsv）
  observe     机器域只读观测（写地点锚 → 关系图 → 域/owner/机制 → 候选 + 只读清单；无写动作）
  act         机器域执行（结构化 机制/操作/目标 + 护栏；破坏性须 --yes）
  retire      机器退役/软拆（环境级破坏：机主闸门确认单 + 回执；集群重置与控制面下电）
  sample      专用样本机的有界样本窗口（open / close / status；环境级破坏：G7 + 租户证据）
                 open   只读 preflight → G7 HOLD（rc=3）→ 凭 --owner-confirm 停 kubelet + 定时回退
                 close  幂等启回 kubelet + 清态 + 末段只读 check
                 status 只读窗口状态
               样本窗口 [必须] 显式 --machine（[禁止] 缺省取 machines/active）

选项:
  --machine <名>  机器名（缺省取机器声明面 <声明面根>/machines/active；sample 必填）
  --repo <路径>   仓库根（缺省自 $PWD 上溯找声明面（.opencode/ 或 .dsh/ 下的 andops.yaml））
  --sample-ns <ns> sample open 的被测命名空间（租户证据扣除项；必填）
  --ttl <秒>      sample open 的窗口 TTL（必填，≤ 声明面 SAMPLE_WINDOW_TTL_SECONDS）
  --cache           制品销毁（purge）：只清二进制制品缓存（应用镜像清理归入口）
  --plan           provision / repair 只打印拓扑序（不执行）
  --only <单元>[,…] provision / repair 选择型供给：选择集 = 指名单元 + pre 传递闭包
                   （只能缩小计划；闭包含 risk=env 单元仍过机主闸门）
  --live <文件>     孤儿回收（orphans）的活锚点清单（分支 / ns）
  --worktrees <目录> 孤儿回收的目标机工作树搜索根（可选）
  --yes           跳过交互确认（破坏性动作必需）
  --json          机器可读结果（JSON）
  -h|--help       本帮助
EOF
}

main() {
    local action="" repo="" machine="" extra=()
    while [ $# -gt 0 ]; do
        case "$1" in
            provision|repair|observe|act|retire|sample) action="$1"; shift ;;
            open|close|status) extra+=("$1"); shift ;;  # sample 子命令
            --machine)   machine="${2:-}"; shift 2 ;;
            --repo)      repo="${2:-}"; shift 2 ;;
            -h|--help)   if [ -z "${action}" ]; then usage; return 0; else extra+=("$1"); shift; fi ;;
            --yes|-y)    AM_YES=1; shift ;;
            --json)      AM_JSON=1; shift ;;
            --no-size)   extra+=("$1"); shift ;;
            --cache)     extra+=("$1"); shift ;;
            --plan)      extra+=("$1"); shift ;;
            --only)      extra+=("$1" "${2:-}"); shift 2 ;;
            --live)      extra+=("$1" "${2:-}"); shift 2 ;;
            --worktrees) extra+=("$1" "${2:-}"); shift 2 ;;
            --mech|--op|--target|--intent|--arg|--owner-confirm) extra+=("$1" "${2:-}"); shift 2 ;;
            --sample-ns|--ttl) extra+=("$1" "${2:-}"); shift 2 ;;
            *) am_die "未知参数：$1（用 --help）" ;;
        esac
    done
    [ -n "${action}" ] || { usage; return 1; }

    [ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
    AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（缺声明面 andops.yaml）；用 --repo 指定"
AM_HOST_DIR="$(am_host_dir "${AM_ROOT}")" || am_die "声明面根解析失败：${AM_ROOT}（.opencode/ 与 .dsh/ 下均无 andops.yaml，或两者同时存在）"

    # sample：显式机器纪律由 sample.sh 判定（[禁止] 在此缺省取 machines/active）；
    # 不预加载机器配置 / 不预探测可达（预检失败须以 rc=4 零写流量返回）。
    if [ "${action}" = "sample" ]; then
        local sfwd=(--repo "${AM_ROOT}")
        [ -n "${machine}" ] && sfwd+=(--machine "${machine}")
        [ -f "${SCRIPT_DIR}/sample/sample.sh" ] || am_die "sample 层尚未落地"
        bash "${SCRIPT_DIR}/sample/sample.sh" "${sfwd[@]}" "${extra[@]}"
        return
    fi

    [ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" \
        || am_die "未从 ${AM_ROOT}/${AM_HOST_DIR}/machines/active 读到当前机器（机器名）"
    am_load_machine "${AM_ROOT}" "${machine}"
    export AM_YES="${AM_YES:-0}" AM_JSON="${AM_JSON:-0}" AM_ACTION="${action}"

    am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)（检查 HOST/网络/ssh 密钥）"

    # 分派到子脚本：透传 --machine / --repo（否则子脚本回退解析会丢机器名），再附本档特有参数
    local fwd=(--machine "${machine}" --repo "${AM_ROOT}")
    case "${action}" in
        provision)
            [ -f "${SCRIPT_DIR}/provision/provision.sh" ] \
                || am_die "provision 层尚未落地"
            bash "${SCRIPT_DIR}/provision/provision.sh" "${fwd[@]}" "${extra[@]}"
            ;;
        repair)
            # 修复 = 按同一能力集重新规划供给（幂等）；provision/repair 已合并
            [ -f "${SCRIPT_DIR}/provision/provision.sh" ] \
                || am_die "provision 层尚未落地"
            bash "${SCRIPT_DIR}/provision/provision.sh" "${fwd[@]}" "${extra[@]}"
            ;;
        observe)
            [ -f "${SCRIPT_DIR}/observe/observe.sh" ] \
                || am_die "observe 层尚未落地"
            bash "${SCRIPT_DIR}/observe/observe.sh" "${fwd[@]}" "${extra[@]}"
            ;;
        act)
            [ -f "${SCRIPT_DIR}/act/act.sh" ] \
                || am_die "act 层尚未落地"
            bash "${SCRIPT_DIR}/act/act.sh" "${fwd[@]}" "${extra[@]}"
            ;;
        retire)
            [ -f "${SCRIPT_DIR}/reclaim/retire.sh" ] \
                || am_die "回收层尚未落地"
            bash "${SCRIPT_DIR}/reclaim/retire.sh" "${fwd[@]}" "${extra[@]}"
            ;;
    esac
}

main "$@"
