#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/reclaim/retire
# @desc:      机器退役 / 软拆（回收档）：软拆控制面 / 监控 / 运行时并 kubeadm reset
#             （mt_teardown_machine）；制品缓存与二进制保留，应用宿主数据不动。
#             **环境级破坏（控制侧直标，不入 capabilities.tsv，design D2）**：执行前
#             [必须] 过机主闸门（G7：确认单含租户证据 + 回执两段式）；回执不符
#             以 HOLD 拒绝（写流量零发出）。闸门 on 且回执放行时不再索 --yes 之外的确认。
# @type:      reclaim（破坏性写动作；--yes + 机主回执）
# @exit:      0 执行完成｜1 失败/未确认｜3 机主闸门 HOLD（零写流量）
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
        --owner-confirm) AM_OWNER_CONFIRM="${2:-}"; shift 2 ;;  # 机主回执（G7 放行凭据）
        -h|--help) printf '用法: retire.sh [--machine <名>] [--repo <路径>] [--yes] [--owner-confirm <码>] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器声明面 <声明面根>/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="retire"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

[ "${AM_YES:-0}" = "1" ] || am_die "退役/软拆为破坏性动作，须 --yes"
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# ---- 机主闸门（G7）：范围直标 machine-retire，任何写流量发出前出确认单并 HOLD ----
CONSEQUENCE="软拆控制面 / 监控 / 运行时并 kubeadm reset（抹除全部 ns/workload/PVC 对象）；制品缓存与二进制保留，应用宿主数据不动"
if ! am_owner_gate "${CONSEQUENCE}" "machine-retire"; then
    am_record "机主闸门" HOLD "环境级破坏：机器退役/软拆；确认单已出示，携 --owner-confirm <回执码> 复核后重跑"
    am_emit
    exit "${AM_EXIT_HOLD}"
fi

am_ssh_is_root || am_die "目标机需 root：$(am_ssh_target)"

if am_pipe_payload "$(am_machine_env_prefix)" \
    < <(cat "${AM_LIB_DIR}/teardown.lib.sh"; printf '\nmt_teardown_machine\n'); then
    am_record "机器软拆" PASS "完成（集群重置 + 控制面/监控/运行时下电；制品缓存保留）"
else
    am_record "机器软拆" FAIL "目标机执行失败（见上方输出）"
fi

am_emit
am_overall || exit 1
exit 0
