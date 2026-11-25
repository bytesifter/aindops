#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/provision
# @desc:      机器供给 / 修复（**合并**）——以【能力单元】表达（capabilities.tsv）：
#             每个单元带 pre（前置能力）与幂等语义；执行顺序由 pre 作**拓扑排序**
#             （偏序，AI 可规划），[禁止] 固化为线性脚本。
#             单步失败即停（供给是收敛过程，不盲目继续）；末段跑只读就绪判定 check。
#             修复 = 按同一能力集重新规划供给（幂等）。
#             机主闸门（G7）：计划含环境级单元（risk=env）时，执行任何单元前出确认单
#             （含租户证据）并以 HOLD 拒绝；放行须凭 --owner-confirm <回执码> 二次调用；
#             一段式 --yes 不构成放行。闸门 on 且回执放行时吸收能力集级确认（不双确认）。
# @type:      provision（写动作，须 --yes；环境级破坏须机主回执）
# @exit:      0 全部成功｜1 执行失败/未确认｜3 机主闸门 HOLD（零写流量）｜4 宿主基线低于下限（零写流量）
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
        --plan)    AM_PLAN=1; shift ;;   # 只打印拓扑序（不执行）
        --only)    AM_ONLY_SET=1; AM_ONLY="${2:-}"; shift 2 ;;  # 选择型供给（单元 + pre 闭包）
        --owner-confirm) AM_OWNER_CONFIRM="${2:-}"; shift 2 ;;  # 机主回执（G7 放行凭据）
        -h|--help) printf '用法: provision.sh [--machine <名>] [--repo <路径>] [--plan] [--only <单元>[,…]] [--yes] [--owner-confirm <码>] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器声明面 <声明面根>/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="provision"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

MANIFEST="${AM_CAPABILITIES:-${SCRIPT_DIR}/capabilities.tsv}"
[ -f "${MANIFEST}" ] || am_die "缺能力清单：${MANIFEST}"

# ---- 解析能力清单 ----
# risk 注记（可选第 4 列，闭集 {空, env}）：env=环境级破坏（机主闸门 G7）；缺省空=普通档（三列旧格式兼容）
declare -A CAP_PRE CAP_PAYLOAD CAP_RISK
caps=()
while IFS='|' read -r name pre payload risk; do
    name="${name%$'\r'}"; pre="${pre%$'\r'}"; payload="${payload%$'\r'}"; risk="${risk%$'\r'}"
    case "${name}" in ''|\#*) continue ;; esac
    case "${risk}" in ''|env) ;;
        *) am_die "能力 ${name} 的 risk 注记非法：${risk}（闭集：空|env）" ;;
    esac
    caps+=("${name}"); CAP_PRE["${name}"]="${pre}"; CAP_PAYLOAD["${name}"]="${payload}"; CAP_RISK["${name}"]="${risk}"
done < "${MANIFEST}"

# ---- 校验 pre 引用存在（DAG 节点完整）----
for c in "${caps[@]}"; do
    for p in ${CAP_PRE[$c]}; do
        [ -n "${CAP_PRE[$p]+x}" ] || am_die "DAG 非法：能力 ${c} 的前置 ${p} 未定义"
    done
done

# ---- 拓扑排序（Kahn）----
declare -A INDEG
queue=(); order=()
for c in "${caps[@]}"; do
    n=0; for p in ${CAP_PRE[$c]}; do n=$((n+1)); done; INDEG[$c]=$n
    [ "${n}" -eq 0 ] && queue+=("$c")
done
while [ "${#queue[@]}" -gt 0 ]; do
    c="${queue[0]}"; queue=("${queue[@]:1}"); order+=("$c")
    for d in "${caps[@]}"; do
        for p in ${CAP_PRE[$d]}; do
            if [ "${p}" = "${c}" ]; then
                INDEG[$d]=$((INDEG[$d]-1))
                [ "${INDEG[$d]}" -eq 0 ] && queue+=("$d")
            fi
        done
    done
done
[ "${#order[@]}" -eq "${#caps[@]}" ] || am_die "DAG 非法：能力清单存在环"

# ---- 断言拓扑序满足全部 pre ----
for c in "${order[@]}"; do
    for p in ${CAP_PRE[$c]}; do
        seen=0
        for x in "${order[@]}"; do [ "${x}" = "${c}" ] && break; [ "${x}" = "${p}" ] && seen=1; done
        [ "${seen}" -eq 1 ] || am_die "拓扑序违反 pre：${p} 未先于 ${c}"
    done
done

# ---- 选择型供给（--only）：选择集 = 指名单元 + `pre` 传递闭包 ----
# 语义（design D1–D3 / references/machine-standards.md §4.1）：
#   · 闭包保证收敛段完整（缺 pre 的单元在缺前置的机器上只会半截失败）；
#   · 拓扑序取**全集序的过滤**结果——不对新集合重排，先序不变量自动成立；
#   · 只能缩小、[禁止] 放大；未知名 / 空值一律 fail-closed（[禁止] 静默回落整集）。
if [ "${AM_ONLY_SET:-0}" = "1" ]; then
    [ -n "${AM_ONLY}" ] || am_die "--only 未给出能力单元（只接受 ${MANIFEST} 中的单元名）"
    declare -A SEL
    sel_queue=()
    for u in ${AM_ONLY//,/ }; do
        [ -n "${CAP_PRE[$u]+x}" ] || am_die "未知能力单元：${u}（--only 只接受 ${MANIFEST} 中的单元名）"
        sel_queue+=("$u")
    done
    [ "${#sel_queue[@]}" -gt 0 ] || am_die "--only 未给出能力单元（只接受 ${MANIFEST} 中的单元名）"
    while [ "${#sel_queue[@]}" -gt 0 ]; do
        u="${sel_queue[0]}"; sel_queue=("${sel_queue[@]:1}")
        [ -n "${SEL[$u]+x}" ] && continue
        SEL[$u]=1
        for p in ${CAP_PRE[$u]}; do sel_queue+=("$p"); done
    done
    filtered=()
    for c in "${order[@]}"; do [ -n "${SEL[$c]+x}" ] && filtered+=("$c"); done
    order=("${filtered[@]}")
    AM_SELECTED="$(printf '%s ' "${order[@]}")"
    AM_SELECTED="${AM_SELECTED% }"
else
    AM_SELECTED="(整集)"
fi

# ---- 环境级单元（risk=env）：机主闸门（G7）计划预检输入 ----
# 取值域 = **选择集**（design D2）：闭包保证环境级单元或其依赖无法被 --only 隐藏，
# 因此收窄取值域不产生绕闸门的机会；缺省（无 --only）时选择集即整集。
ENV_UNITS=()
for c in "${order[@]}"; do
    [ "${CAP_RISK[$c]}" = "env" ] && ENV_UNITS+=("${c}")
done

if [ "${AM_PLAN:-0}" = "1" ]; then
    printf '拓扑序（%d 能力）:\n' "${#order[@]}"
    for c in "${order[@]}"; do printf '  %-26s pre=[%s]\n' "${c}" "${CAP_PRE[$c]}"; done
    [ "${AM_ONLY_SET:-0}" = "1" ] && printf '供给范围（--only，含 pre 闭包）: %s\n' "${AM_SELECTED}"
    exit 0
fi

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# ---- 宿主基线门禁（只读；design D1–D4，规定见 references/machine-standards.md §4.15）----
# 位置 [必须] 在 `--plan` 之后（不合规机器仍可看拓扑序）、机主闸门之前
# （[禁止] 先向机主出示一张注定被拒的确认单）。全量路径不合规即零写流量退出 4；
# `--only` 定向修复只告警放行（否则「先在旧机上装监测」这类合法动作无法落地）。
baseline_advice() {
    printf '[and-machine-provision][基线] 出路（三选一）:\n' >&2
    printf '  1) 升级基线: 确认该版本组合可用后，改 norms/defaults/agents-defaults.yaml 的 machine.host_baseline（附实测依据）\n' >&2
    printf '  2) 重建机器: 按当前基线重建（环境级破坏，走机主闸门）\n' >&2
    printf '  3) 定向修复: provision --only <单元>[,…]（门禁对 --only 仅告警，不拦）\n' >&2
}
if ! am_host_baseline_gate; then
    deviations="$(printf '%s ' "${AM_BASELINE_DEVIATIONS[@]}")"; deviations="${deviations% }"
    if [ "${AM_ONLY_SET:-0}" = "1" ]; then
        am_warn "宿主基线低于下限，--only 定向修复放行（偏离: ${deviations}）"
        am_record "宿主基线" WARN "偏离: ${deviations}（--only 定向修复放行）"
    else
        am_record "宿主基线" FAIL "低于下限: ${deviations}"
        am_emit
        baseline_advice
        exit "${AM_EXIT_BASELINE}"
    fi
fi

# ---- 机主闸门（G7）：计划含环境级单元时，任何单元执行前出确认单并 HOLD（写流量零发出，design D3）----
if [ "${#ENV_UNITS[@]}" -gt 0 ]; then
    consequence="环境级单元:"
    for u in "${ENV_UNITS[@]}"; do consequence+=" ${u}（$(am_env_consequence "${u}")）"; done
    if ! am_owner_gate "机器供给/修复 ${AM_MACHINE} 将执行${consequence}" "${ENV_UNITS[@]}"; then
        am_record "机主闸门" HOLD "含${consequence}；确认单已出示，携 --owner-confirm <回执码> 复核后重跑"
        am_emit
        exit "${AM_EXIT_HOLD}"
    fi
    if [ "${OWNER_GATE:-on}" != "on" ]; then
        # 闸门 off：回退能力集级确认，但文案 [必须] 点名后果（[禁止] 以「幂等」掩盖）
        am_confirm "机器供给/修复 ${AM_MACHINE}（拓扑序执行；${consequence}）" || {
            am_record "provision" SKIP "未确认"
            am_emit; exit 0
        }
    fi
    # 闸门 on 且回执放行：吸收能力集级 am_confirm（不双确认，design D5）
else
    am_confirm "机器供给/修复 ${AM_MACHINE}（能力单元，拓扑序执行；幂等）" || {
        am_record "provision" SKIP "未确认"
        am_emit; exit 0
    }
fi
am_ssh_is_root || am_die "目标机需 root：$(am_ssh_target)"

HAS_SECRETS=0
[ -f "${AM_ROOT}/$(am_host_dir "${AM_ROOT}")/machines/${AM_MACHINE}.secrets.env.age" ] && HAS_SECRETS=1
AM_EXPORT="export NODE_IP='${HOST}' HOST='${HOST}' REGISTRY='${REGISTRY}' BUILD_HOST='${BUILD_HOST:-${HOST}}' HAS_SECRETS='${HAS_SECRETS:-0}' \
REGISTRY_UI='${REGISTRY_UI:-on}' \
$(am_machine_env_prefix)"

am_step() { # $1=名称  $2=payload 路径
    local prelude="" ok=0
    if [ ! -f "$2" ]; then
        am_record "$1" FAIL "payload 未落地：$(basename "$2")"
        return 1
    fi
    # 看板清单随 payload 前置（prepare-monitor 与 configure-monitor 共用同一张表；
    # 见 references/machine-standards.md §4.12 与 lib/monitor-dashboards.lib.sh）。
    case "$(basename "$2")" in
        prepare-monitor.sh|configure-monitor.sh) prelude="${SCRIPT_DIR}/../lib/monitor-dashboards.lib.sh" ;;
    esac
    if [ -n "${prelude}" ]; then
        am_pipe_payload "${AM_EXPORT}" < <(cat "${prelude}"; printf '\n'; cat "$2") && ok=1
    else
        am_pipe_payload "${AM_EXPORT}" < "$2" && ok=1
    fi
    if [ "${ok}" -eq 1 ]; then
        am_record "$1" PASS "完成"
    else
        am_record "$1" FAIL "目标机执行失败（见上方输出）"
        return 1
    fi
}

am_record "供给范围" SCOPE "${AM_SELECTED}"

for c in "${order[@]}"; do
    payload="${CAP_PAYLOAD[$c]}"
    case "${payload}" in
        netprep)
            if am_pipe_payload "${AM_EXPORT}" < <(printf 'netprep_heal_dns\n'); then
                am_record "能力:${c}" PASS "DNS 自愈"
            else
                am_record "能力:${c}" FAIL "DNS 自愈失败"; break
            fi ;;
        kubelet-autostart)
            if am_pipe_payload "${AM_EXPORT}" < <(cat "${SCRIPT_DIR}/../lib/teardown.lib.sh"; printf '\nmt_enable_kubelet\n'); then
                am_record "能力:${c}" PASS "kubelet 自启"
            else
                am_record "能力:${c}" FAIL "kubelet 自启失败"; break
            fi ;;
        *)
            fail=0
            for p in ${payload}; do
                am_step "能力:${c}:${p}" "${SCRIPT_DIR}/${p}.sh" || { fail=1; break; }
            done
            [ "${fail}" -eq 0 ] || break ;;
    esac
done

# ---- 就绪判定（只读）----
if am_overall; then
    if bash "${SCRIPT_DIR}/../checks/check.sh" --machine "${AM_MACHINE}" --repo "${AM_ROOT}"; then
        am_record "就绪判定" PASS "所有判定项通过"
    else
        am_record "就绪判定" FAIL "存在未达标项（见上）"
    fi
fi

am_emit
am_overall || exit 1
