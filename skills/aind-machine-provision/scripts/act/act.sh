#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/act/act
# @desc:      机器域【执行面】—— 结构化动作 (机制, 操作, 目标) + 不变量地板护栏。
#             机制 [必须] 属闭集：fs / service / package / runtime / cluster / git；
#             mech+op 派生命令（[禁止] 外部拼 shell）。动作 [必须] 先过 G1–G7：
#             命中 DENY 即不动并报告；不可逆(G2) 交人；破坏性(G4) 须 --yes；
#             环境级破坏(G7) 须机主回执（--owner-confirm，HOLD 出确认单）。
#             每个动作产出留痕记录 {对象, owner, 可逆性, 机制, 操作, 目标, 依据, 结果}(G6)。
# @type:      act（写动作，破坏性须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"
# shellcheck source=../lib/floor.lib.sh
. "${SCRIPT_DIR}/../lib/floor.lib.sh"   # 本地取 fl_record_ok（G6 留痕校验；纯函数）

MECHS="fs service package runtime cluster git"
declare -A MECH_OPS=(
    [fs]="rm"
    [service]="stop disable vacuum-journal"
    [package]="purge"
    [runtime]="rmi prune"
    [cluster]="reset"
    [git]="worktree-remove"
)
DESTRUCTIVE="rm rmi reset purge disable"

usage() {
    cat <<EOF
aind-machine-provision act（结构化执行；机制闭集 + 护栏）

  --mech <机制>     $(printf '%s ' ${MECHS})
  --op <操作>       机制对应操作：
$(for m in ${MECHS}; do printf '                      %-8s %s\n' "${m}" "${MECH_OPS[$m]}"; done)
  --target <对象>   目标（路径 / 单元 / 包名 / 镜像 / worktree；ns 非机器域，无删除动作）
  --intent <文本>   意图（用于 G1：如 decommission / orphan）
  --arg <值>        机制参数（如 service:vacuum-journal 的尺寸，默认 200M）
  --machine <名>    目标机（缺省取 <声明面根>/machines/active）
  --repo <路径>     仓库根
  --yes             破坏性动作确认（必需）
  --owner-confirm <码>  机主回执（G7 环境级破坏放行凭据；确认单印出）
  --json            机器可读结果
EOF
}

mech="" op="" target="" intent="" arg="" repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --mech)    mech="${2:-}"; shift 2 ;;
        --op)      op="${2:-}"; shift 2 ;;
        --target)  target="${2:-}"; shift 2 ;;
        --intent)  intent="${2:-}"; shift 2 ;;
        --arg)     arg="${2:-}"; shift 2 ;;
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --yes|-y)  AM_YES=1; shift ;;
        --owner-confirm) AM_OWNER_RECEIPT="${2:-}"; shift 2 ;;  # 机主回执（G7 环境级破坏放行凭据）
        --json)    AM_JSON=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) am_die "未知参数：$1（用 --help）" ;;
    esac
done

# 机制/操作合法性（闭集校验）
case " ${MECHS} " in *" ${mech} "*) ;; *) am_die "未知机制：${mech}（限 ${MECHS}）" ;; esac
case " ${MECH_OPS[$mech]} " in *" ${op} "*) ;; *) am_die "机制 ${mech} 未知操作：${op}（限 ${MECH_OPS[$mech]}）" ;; esac
[ -n "${target}" ] || am_die "缺 --target"

[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器声明面 <声明面根>/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="act:${mech}:${op}"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

# G4 本地确认：破坏性动作须确认（不可逆动作由远端 G2 拒绝并交人）
if case " ${DESTRUCTIVE} " in *" ${op} "*) true ;; *) false ;; esac; then
    am_confirm "执行 ${mech}:${op} 于 ${target}（${machine}）" || {
        am_record "act" SKIP "未确认"
        am_emit; exit 0
    }
fi

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

payload="$(cat <<'PROBE'
set -uo pipefail
fl_build_protected_set
mech="$MECH"; op="$OP"; tgt="$TGT"; intent="$INTENT"; arg="$ARG"
# 选择型前置：git worktree 仅【无主】可移（有主 -> 拒；[禁止] -D/--force）
if [ "$mech:$op" = "git:worktree-remove" ]; then
    br="$(git -C "$tgt" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
    if [ -n "$br" ] && [ "$br" != "HEAD" ] && git -C "$tgt" show-ref --verify --quiet "refs/heads/$br" 2>/dev/null; then
        printf 'GUARD|DENY|G1|有主 worktree（分支 %s 仍存在），[禁止] 触碰\n' "$br"
        exit 0
    fi
fi
res="$(fl_guard "$mech" "$op" "$tgt" "$intent")"
printf 'GUARD|%s\n' "$res"
case "$res" in ALLOW) ;; *) exit 0 ;; esac
case "$mech:$op" in
    fs:rm)                  rm -rf -- "$tgt"; rc=$? ;;
    service:vacuum-journal) journalctl --vacuum-size="${arg:-200M}" 2>&1 | tail -1; rc=${PIPESTATUS[0]} ;;
    service:stop)           systemctl stop "$tgt"; rc=$? ;;
    service:disable)        systemctl disable "$tgt"; rc=$? ;;
    package:purge)          apt-get purge -y "$tgt"; rc=$? ;;
    runtime:rmi)            nerdctl -n k8s.io rmi -f "$tgt"; rc=$? ;;
    runtime:prune)          buildctl prune; rc=$? ;;
    cluster:reset)          kubeadm reset -f; rc=$? ;;
    git:worktree-remove)    git worktree remove "$tgt"; rc=$? ;;
    *)                      printf 'ERR|未知机制:操作 %s:%s\n' "$mech" "$op"; exit 0 ;;
esac
printf 'DONE|%s\n' "${rc:-1}"
PROBE
)"

out="$(am_pipe_payload "export AM_MACHINE='${machine}' AM_YES='${AM_YES:-0}' AM_OWNER_RECEIPT='${AM_OWNER_RECEIPT:-}' MECH='${mech}' OP='${op}' TGT='${target}' INTENT='${intent}' ARG='${arg}' $(am_machine_env_prefix)" <<<"${payload}")"
prc=$?
[ "${prc}" -eq 0 ] || am_die "目标机执行失败（rc=${prc}）"

# ---- 汇总 + G6 留痕 ----
owner="机器"
verb="已执行"
detail=""
deny=0
hold=0
while IFS='|' read -r k rest; do
    case "${k}" in
        GUARD) detail="${rest}" ;;
        DONE)  [ "${rest}" = "0" ] && verb="已执行" || verb="执行失败(rc=${rest})" ;;
    esac
done <<<"${out}"

if [ -z "${detail}" ]; then
    am_record "act:${mech}:${op}" FAIL "目标机无判定输出"
elif [ "${detail#DENY}" != "${detail}" ]; then
    am_record "act:${mech}:${op}" DENY "${detail}（${target}）"
    deny=1
elif [ "${detail#NEED_CONFIRM}" != "${detail}" ]; then
    am_record "act:${mech}:${op}" SKIP "${detail}（补 --yes 重试）"
elif [ "${detail#HOLD}" != "${detail}" ]; then
    # G7 机主闸门：远端判 HOLD —— 控制侧出确认单（租户证据现采现印），留痕后以 HOLD 码退出
    consequence="$(am_env_consequence "${mech}:${op}")"
    [ -n "${consequence}" ] || consequence="环境级破坏动作 ${mech}:${op}"
    am_owner_sheet "执行 ${mech}:${op} 于 ${target}（${machine}）—— ${consequence}" "${mech}:${op}"
    am_record "act:${mech}:${op}" HOLD "${detail}（确认单已出示，补 --owner-confirm <回执码> 重试）"
    hold=1
else
    # G6：字段齐备方记 PASS
    if fl_record_ok "${target}" "${owner}" "reversible" "${mech}" "${op}" "${target}" "${intent:-未声明}" "${verb}"; then
        am_record "act:${mech}:${op}" PASS "${verb} ${target}（owner=${owner} mech=${mech}${intent:+ intent=${intent}}${AM_OWNER_RECEIPT:+ owner-confirm=${AM_OWNER_RECEIPT}}）"
    else
        am_record "act:${mech}:${op}" FAIL "留痕字段不全（G6）"
    fi
fi

am_emit
am_overall || exit 1
[ "${deny}" -eq 1 ] && exit 2
[ "${hold}" -eq 1 ] && exit "${AM_EXIT_HOLD}"
exit 0
