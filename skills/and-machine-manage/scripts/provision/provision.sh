#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/provision/provision
# @desc:      机器供给 / 修复（**合并**）——以【能力单元】表达（capabilities.tsv）：
#             每个单元带 pre（前置能力）与幂等语义；执行顺序由 pre 作**拓扑排序**
#             （偏序，AI 可规划），[禁止] 固化为线性脚本。
#             单步失败即停（供给是收敛过程，不盲目继续）；末段跑只读就绪判定 check。
#             修复 = 按同一能力集重新规划供给（幂等）。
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
        --plan)    AM_PLAN=1; shift ;;   # 只打印拓扑序（不执行）
        -h|--help) printf '用法: provision.sh [--machine <名>] [--repo <路径>] [--plan] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="provision"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

MANIFEST="${AM_CAPABILITIES:-${SCRIPT_DIR}/capabilities.tsv}"
[ -f "${MANIFEST}" ] || am_die "缺能力清单：${MANIFEST}"

# ---- 解析能力清单 ----
declare -A CAP_PRE CAP_PAYLOAD
caps=()
while IFS='|' read -r name pre payload; do
    name="${name%$'\r'}"; pre="${pre%$'\r'}"; payload="${payload%$'\r'}"
    case "${name}" in ''|\#*) continue ;; esac
    caps+=("${name}"); CAP_PRE["${name}"]="${pre}"; CAP_PAYLOAD["${name}"]="${payload}"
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

if [ "${AM_PLAN:-0}" = "1" ]; then
    printf '拓扑序（%d 能力）:\n' "${#order[@]}"
    for c in "${order[@]}"; do printf '  %-26s pre=[%s]\n' "${c}" "${CAP_PRE[$c]}"; done
    exit 0
fi

am_confirm "机器供给/修复 ${AM_MACHINE}（能力单元，拓扑序执行；幂等）" || {
    am_record "provision" SKIP "未确认"
    am_emit; exit 0
}
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"
am_ssh_is_root || am_die "目标机需 root：$(am_ssh_target)"

HAS_SECRETS=0
[ -f "${AM_ROOT}/.opencode/machines/${AM_MACHINE}.secrets.env.age" ] && HAS_SECRETS=1
AM_EXPORT="export NODE_IP='${HOST}' REGISTRY='${REGISTRY}' ARCH='${ARCH:-amd64}' \
CACHE_DIR='${CACHE_DIR}' REGISTRY_DATA_DIR='${REGISTRY_DATA_DIR}' CONTAINERD_ENDPOINT='${CONTAINERD_ENDPOINT}' \
K8S_VERSION='${K8S_VERSION:-}' HELM_VERSION='${HELM_VERSION:-}' MONITOR='${MONITOR:-on}' \
REGISTRY_UI='${REGISTRY_UI:-on}' REGISTRY_UI_PORT='${REGISTRY_UI_PORT:-5001}' \
PROXY_ENABLE='${PROXY_ENABLE:-off}' PROXY='${PROXY:-}' DNS_SERVERS='${DNS_SERVERS:-}' BUILD_HOST='${BUILD_HOST:-${HOST}}' HAS_SECRETS='${HAS_SECRETS:-0}' \
BASE_DOMAIN='${BASE_DOMAIN:-}'"

am_step() { # $1=名称  $2=payload 路径
    if [ ! -f "$2" ]; then
        am_record "$1" FAIL "payload 未落地：$(basename "$2")"
        return 1
    fi
    if am_pipe_payload "${AM_EXPORT}" < "$2"; then
        am_record "$1" PASS "完成"
    else
        am_record "$1" FAIL "目标机执行失败（见上方输出）"
        return 1
    fi
}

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
