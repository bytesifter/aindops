#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/observe/observe
# @desc:      机器域【只读观测】——以写地点全集为锚（静态根 + 服务自证根），采
#             **关系图证据**（服务↔数据 / 镜像↔pod / 路径↔持有者 / 来源线索），
#             对每个对象判定「域(机器/应用/git/未归类) → owner → 建议机制 + 可逆性」，
#             产出候选（机器域候选 + 非机器域只读清单，带 owner 标签）。
#             **只读**：全程不发任何写动作。[禁止] 依赖固定对象类型枚举；
#             未归类对象 [必须] 停下报告（[禁止] 臆断）。域判定 [必须] 复用 floor.lib.sh 的
#             `fl_owner_of_obj`（单一权威；[禁止] 本文件自带域规则，见 design D3）。
#             [禁止] 出口固定类型清单；起始根为"配方提示"，可扩。
#             有界与投影（change make-machine-observe-bounded）：默认模式尺寸采集按段界
#             `OBSERVE_SECTION_TIMEOUT` 包裹（超时记 `?`=未测得，计入 truncated）；
#             `--no-size` 投影模式跳过全部尺寸采集（秒级 path 集合，size 字段空串，shape 不变）。
# @type:      observe（只读）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"

repo="" machine="" AM_NO_SIZE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --no-size) AM_NO_SIZE=1; shift ;;
        -h|--help) printf '用法: observe.sh [--machine <名>] [--repo <路径>] [--no-size] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器声明面 <声明面根>/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="observe"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_NO_SIZE="${AM_NO_SIZE}" AM_ACTION

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# 目标侧：经 am_pipe_payload 取得 floor 前奏；采关系图证据；输出
#   domain|kind|path|size|owner|mech|rev|evidence
probe="$(cat <<'PROBE'
set -uo pipefail
# 段界与投影：缺段界键仅在有尺寸采集（默认模式）时 fail-fast；投影模式无尺寸采集不依赖
if [ "${AM_NO_SIZE:-0}" != "1" ]; then
    : "${OBSERVE_SECTION_TIMEOUT:?缺 OBSERVE_SECTION_TIMEOUT：见 norms/defaults/agents-defaults.yaml 的 machine.observe_section_timeout（由调用方注入）}"
fi
N_TRUNC=0
# 活 ns 快照（一次采集一个时点）：逐镜像归属判定经 fl_live_ns 读缓存，
# [禁止] 每镜像一条 kubectl（成本随镜像数单调上涨——历史 26 分钟观测的主因之一）
FL_LIVE_NS_CACHE="$(kubectl get ns -o name 2>/dev/null | sed 's|^namespace/||' || true)"
fl_build_protected_set
emit() { printf '%s|%s|%s|%s|%s|%s|%s|%s\n' "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8"; }
# 尺寸采集（段界包裹；投影模式短路空串；超时记 ? = 未测得，计入 N_TRUNC）
szof() {
    if [ "${AM_NO_SIZE:-0}" = "1" ]; then return 0; fi
    local s rc
    if command -v timeout >/dev/null 2>&1; then
        s="$(timeout "${OBSERVE_SECTION_TIMEOUT}" du -sh "$1" 2>/dev/null | awk '{print $1}')"; rc=$?
    else
        s="$(du -sh "$1" 2>/dev/null | awk '{print $1}')"; rc=$?
    fi
    if [ "${rc:-0}" -eq 124 ]; then N_TRUNC=$((N_TRUNC+1)); printf '?'; return 0; fi
    printf '%s' "${s}"
}
DIR="${ANDOPS_HOME:?缺 ANDOPS_HOME：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

# 1) 组件独占数据（保护集合；机器自证）——机器域
for d in "${FL_PROTECTED[@]:-}"; do
    [ -e "$d" ] || continue
    emit machine component "$d" "$(szof "$d")" 机器 runtime yes "组件独占数据(机器自证;禁fs直删)"
done
# 2) 机器自建中间物（provision 暂存 / 历史 prep）——机器域
for d in /root/andops-* /root/*-prep; do
    [ -e "$d" ] || continue
    case "$d" in *'*'*) continue ;; esac
    emit machine intermediate "$d" "$(szof "$d")" 机器 fs yes "机器自建暂存/prep(用完即弃)"
done
# 3) 制品缓存（二进制）+ 构建缓存（组件 GC）
if [ -d "${CACHE_DIR:?缺 CACHE_DIR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" ]; then
    emit machine cache "${CACHE_DIR}" "$(szof "${CACHE_DIR}")" 机器 fs yes "二进制制品缓存"
fi
if [ "${AM_NO_SIZE:-0}" != "1" ] && command -v buildctl >/dev/null 2>&1; then
    tot="$(timeout "${OBSERVE_SECTION_TIMEOUT}" buildctl du 2>/dev/null | awk '/^Total:/{print $2}' | head -1)"
    emit machine cache /var/lib/buildkit "${tot:-?}" 机器 runtime yes "构建缓存(buildctl prune)"
fi
# 4) 系统日志（机器域）——经服务自证根 systemd/journald
for d in /var/log/journal /var/log/syslog /var/log/kern.log /var/log/auth.log /var/log/apt /var/log/dmesg; do
    [ -e "$d" ] || continue
    emit machine log "$d" "$(szof "$d")" 机器 service yes "系统日志(journalctl 等)"
done
# 4b) 应用域日志（pod 输出）——只读交出
for d in /var/log/pods /var/log/containers; do
    [ -e "$d" ] || continue
    emit app app-log "$d" "$(szof "$d")" 入口 - - "pod/容器日志(应用域)"
done
# 5) git 域（目标机目录约定）——base clone / worktree
if [ -d "${DIR}/repos" ]; then
    for r in "${DIR}"/repos/*; do
        [ -e "$r" ] || continue
        emit git git-repo "$r" "$(szof "$r")" 看管 git - "base clone(D7: 机器域仅退役清)"
    done
fi
if [ -d "${DIR}/worktrees" ]; then
    for wt in "${DIR}"/worktrees/*/*; do
        [ -d "$wt" ] || continue
        br="$(git -C "$wt" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
        if [ -n "${br}" ] && [ "${br}" != "HEAD" ] && git -C "$wt" show-ref --verify --quiet "refs/heads/${br}" 2>/dev/null; then
            emit git git-worktree "$wt" "$(szof "$wt")" 看管 git - "有主(分支 ${br})"
        else
            emit git git-worktree "$wt" "$(szof "$wt")" 看管 git yes "无主(分支不存在;可 orphan)"
        fi
    done
fi
# 6) registry 仓库（应用/基线镜像；清理归入口）
cat="$(curl -fsS -m 5 http://127.0.0.1:5000/v2/_catalog 2>/dev/null)"
repos="$(printf '%s' "$cat" | sed -n 's/.*"repositories"[[:space:]]*:[[:space:]]*\[\(.*\)\].*/\1/p' | tr ',' '\n' | sed -e 's/^[[:space:]]*"//' -e 's/"[[:space:]]*$//' -e '/^$/d')"
for repo in ${repos}; do
    emit app registry "registry:${repo}" "" 入口 - - "registry 仓库(镜像清理归入口)"
done
# 7) 镜像引用 —— 域判定 [必须] 复用执行面同一函数（单一权威 floor.lib.sh，见 design D3）
if command -v nerdctl >/dev/null 2>&1; then
    for img in $(nerdctl -n k8s.io images --format '{{.Name}}' 2>/dev/null); do
        case "$(fl_owner_of_obj runtime rmi "${img}")" in
            machine) emit machine image "${img}" "" 机器 runtime yes "悬空镜像(无 tag;机器自证)" ;;
            app)     emit app image "${img}" "" 入口 - - "节点镜像(应用/基线;清理归入口)" ;;
            *)       emit unknown unknown "${img}" "" 人 - ? "镜像引用无法判定域(未归类->停下报告)" ;;
        esac
    done
fi
# 8) /root 下非机器自建、非隐藏项 —— 依【应用域】定义分两类：
#     部署/运维日志、应用源码/产物(目录/归档) -> 应用域(owner=入口)；
#     无来源线索的散落脚本 -> 未归类（停下报告）。
for d in /root/*; do
    [ -e "$d" ] || continue
    case "$d" in *'*'*) continue ;; esac
    n="$(basename "$d")"
    case "$n" in andops-*|*-prep|.*) continue ;; esac
    case "$n" in
        *.log)                        emit app app-log     "$d" "$(szof "$d")" 入口 - - "部署/运维日志(应用域)" ;;
        *.tar.gz|*.tgz|*.tar|*.zip)   emit app app-src     "$d" "$(szof "$d")" 入口 - - "应用源码/产物快照(应用域)" ;;
        *.sh|*.py|*.json|*.yaml|*.yml) emit unknown unknown "$d" "$(szof "$d")" 人 - ? "无来源线索的散落脚本(未归类->停下报告)" ;;
        *)
            if [ -d "$d" ]; then
                emit app app-artifact "$d" "$(szof "$d")" 入口 - - "应用/部署产物目录(应用域)"
            else
                emit unknown unknown "$d" "$(szof "$d")" 人 - ? "无来源线索(未归类->停下报告)"
            fi ;;
    esac
done
PROBE
)"

t0="$(date +%s)"
out="$(am_pipe_payload "export $(am_machine_env_prefix) AM_NO_SIZE='${AM_NO_SIZE}'" <<<"${probe}")"
rc=$?
[ "${rc}" -eq 0 ] || am_die "目标机观测失败（rc=${rc}）"
elapsed=$(( $(date +%s) - t0 ))
# truncated 本地计数：第 4 段（size）为 `?` 的行（[|]/[?] 括号形式——MSYS grep 的 ERE `\|` 语义不稳）
n_trunc="$(printf '%s\n' "${out}" | grep -cE '^([^|]*[|]){3}[?]([|]|$)' || true)"
mode="full"; [ "${AM_NO_SIZE}" = "1" ] && mode="no-size"

# ---- 本地汇整 ----
cand_json=""; ro_json=""; n_cand=0; n_ro=0
# [禁止] 命令替换/进程孵化进逐字段路径：`$(esc ...)` 每字段 fork 一次 subshell，
# 数百对象 × 8 字段在 Git Bash/MSYS 上是分钟级（模拟 fork ~70ms/次）——汇总曾是
# 观测 26 分钟黑盒的主因。转义用 printf -v 纯内建（零 fork）。
esc_into() { # $1=目标变量名  $2=原值
    local s="$2"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    printf -v "$1" '%s' "${s}"
}
add() { # $1=bucket(machine|other) $2..=fields
    local e1 e2 e3 e4 e5 e6 e7 e8 e9 j
    esc_into e1 "$2"; esc_into e2 "$3"; esc_into e3 "$4"; esc_into e4 "$5"
    esc_into e5 "$6"; esc_into e6 "$7"; esc_into e7 "$8"; esc_into e8 "$9"
    j="{\"domain\":\"${e1}\",\"kind\":\"${e2}\",\"path\":\"${e3}\",\"size\":\"${e4}\",\"owner\":\"${e5}\",\"mechanism\":\"${e6}\",\"reversible\":\"${e7}\",\"evidence\":\"${e8}\"}"
    if [ "$1" = "machine" ]; then
        [ "${n_cand}" -gt 0 ] && cand_json="${cand_json},"
        cand_json="${cand_json}${j}"; n_cand=$((n_cand+1))
    else
        [ "${n_ro}" -gt 0 ] && ro_json="${ro_json},"
        ro_json="${ro_json}${j}"; n_ro=$((n_ro+1))
    fi
}
n_unknown=0
while IFS='|' read -r domain kind path size owner mech rev evidence; do
    [ -n "${domain}" ] || continue
    case "${domain}" in
        machine) add machine "${domain}" "${kind}" "${path}" "${size}" "${owner}" "${mech}" "${rev}" "${evidence}" ;;
        app|git) add other  "${domain}" "${kind}" "${path}" "${size}" "${owner}" "${mech}" "${rev}" "${evidence}" ;;
        *)       add other  "unknown" "${kind}" "${path}" "${size}" "人" "-" "?" "未归类 → 停下报告（[禁止]臆断）"; n_unknown=$((n_unknown+1)) ;;
    esac
done <<<"${out}"

if [ "${AM_JSON:-0}" = "1" ]; then
    esc_into esc_machine "${machine}"
    printf '{"machine":"%s","action":"observe","meta":{"mode":"%s","elapsed_sec":%d,"truncated":%d},"candidates":[%s],"readonly":[%s],"unclassified":%d}\n' \
        "${esc_machine}" "${mode}" "${elapsed}" "${n_trunc}" "${cand_json}" "${ro_json}" "${n_unknown}"
else
    printf 'and-machine-provision 只读观测：%s\n' "${machine}"
    printf '机器域候选（%d）:\n' "${n_cand}"
    while IFS='|' read -r domain kind path size owner mech rev evidence; do
        case "${domain}" in machine) printf '  [%-12s] %-28s %-7s owner=%s mech=%s rev=%s（%s）\n' "${kind}" "${path}" "${size}" "${owner}" "${mech}" "${rev}" "${evidence}" ;; esac
    done <<<"${out}"
    printf '只读清单（应用/git，%d）:\n' "${n_ro}"
    while IFS='|' read -r domain kind path size owner mech rev evidence; do
        case "${domain}" in app|git) printf '  [%s/%s] %-40s owner=%s（%s）\n' "${domain}" "${kind}" "${path}" "${owner}" "${evidence}" ;; esac
    done <<<"${out}"
    if [ "${n_trunc}" -gt 0 ]; then
        printf '警告：%d 处尺寸采集超段界，记 ?=未测得（meta.truncated=%d）\n' "${n_trunc}" "${n_trunc}"
    fi
    if [ "${n_unknown}" -gt 0 ]; then
        printf '未归类（停下报告，%d）:\n' "${n_unknown}"
        while IFS='|' read -r domain kind path size owner mech rev evidence; do
            case "${domain}" in unknown) printf '  [!] %-40s %-7s（%s）\n' "${path}" "${size}" "${evidence}" ;; esac
        done <<<"${out}"
    fi
fi
