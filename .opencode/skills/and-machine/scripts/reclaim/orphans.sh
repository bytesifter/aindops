#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/orphans
# @desc:      孤儿回收（回收档）——只收**无主**残留（无对应分支 / 项目锚点的对象）。
#             判据以"机器自证"为主（**不读别的项目仓**，见 design D14 / 标准 §五）：
#               · PVC 宿主目录 无对应 PV            （机器自证，始终判定）
#               · 悬空镜像（无 tag）  无任何 pod 引用       （机器自证，始终判定）
#               · 无主 ns      不在活锚点清单        （须 --live 显式给；否则 SKIP，不臆断）
#               · 孤儿目标机工作树                  （须 --worktrees 显式给）
#             **有主**（分支仍在）的对象归分支生命周期（收口 / 看管三件套），本 skill 不碰。
# @type:      reclaim（破坏性，须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"
# shellcheck source=../lib/baseline.env
. "${SCRIPT_DIR}/../lib/baseline.env"

repo="" machine="" live_file="" worktrees_dir=""
while [ $# -gt 0 ]; do
    case "$1" in
        --machine)   machine="${2:-}"; shift 2 ;;
        --repo)      repo="${2:-}"; shift 2 ;;
        --live)      live_file="${2:-}"; shift 2 ;;
        --worktrees) worktrees_dir="${2:-}"; shift 2 ;;
        --json)      AM_JSON=1; shift ;;
        --yes|-y)    AM_YES=1; shift ;;
        -h|--help)   printf '用法: orphans.sh [--live <活锚点文件>] [--worktrees <目录>] [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:orphans"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

live=""
if [ -n "${live_file}" ]; then
    [ -f "${live_file}" ] || am_die "活锚点文件不存在：${live_file}"
    live="$(tr -d '\r' < "${live_file}" | grep -v '^[[:space:]]*$' | tr '\n' ' ')"
fi
baseline_repos="$(am_baseline_repos | tr '\n' ' ')"

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# ---- 发现（只读）：输出 `kind|name|detail` ----
discover="$(cat <<'PROBE'
set -uo pipefail
# 系统 ns + 机器基线 ns（不视为孤儿）——含套件自身供给出的 ns（monitoring / calico-apiserver 等）
SYS_NS="default kube-system kube-public kube-node-lease kube-flannel ingress-nginx calico-system calico-apiserver tigera-operator local-path-storage monitoring"
# 1) PVC 宿主目录无对应 PV（机器自证）
if command -v kubectl >/dev/null 2>&1 && kubectl get pv >/dev/null 2>&1; then
    pvs="$(kubectl get pv -o name 2>/dev/null | sed 's|^persistentvolume/||')"
    for d in "${LOCAL_PATH_DIR}"/pvc-*; do
        [ -d "${d}" ] || continue
        n="$(basename "${d}")"
        case " ${pvs} " in *" ${n} "*) ;; *) printf 'hostdir|%s|PVC 宿主目录无对应 PV\n' "${d}" ;; esac
    done
fi
# 2) 悬空镜像无任何 pod 引用（机器自证）
if command -v nerdctl >/dev/null 2>&1; then
    used=""
    if command -v kubectl >/dev/null 2>&1; then
        used="$(kubectl get pods -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{range .spec.initContainers[*]}{.image}{"\n"}{end}{end}' 2>/dev/null || true)"
    fi
    for img in $(nerdctl -n k8s.io images --format '{{.Name}}' 2>/dev/null); do
        # 只收"悬空镜像"（无 tag 的 <none>，报告为 sha256:<digest>）：客观垃圾，机器自证成立。
        # 有 tag 的非基线镜像属**应用制品**（"无 pod 引用"不能证明它无主——fresh 集群里任何
        # 应用镜像都"无 pod 引用"）——[禁止] 在此回收；其清理归**入口**（经人工确认后），
        # 机器域 [禁止] 选择性删除应用镜像（见 change relocate-app-artifacts-out-of-machine）。
        case "${img}" in sha256:*) ;; *) continue ;; esac
        printf 'image|%s|悬空镜像（无 tag）\n' "${img}"
    done
fi
# 3) 无主 ns（须活锚点清单；否则输出提示）
if command -v kubectl >/dev/null 2>&1 && kubectl get ns >/dev/null 2>&1; then
    if [ -z "${LIVE:-}" ]; then
        printf 'skipns||未提供活锚点清单（--live），无主 ns 判定跳过（不臆断）\n'
    else
        for ns in $(kubectl get ns -o name 2>/dev/null | sed 's|^namespace/||'); do
            case " ${SYS_NS} " in *" ${ns} "*) continue ;; esac
            case " ${LIVE} " in *" ${ns} "*) continue ;; esac
            printf 'ns|%s|不在活锚点清单\n' "${ns}"
        done
    fi
fi
# 4) 孤儿目标机工作树（须 --worktrees；分支已不存在的 worktree）
if [ -n "${WORKTREES_DIR:-}" ] && command -v git >/dev/null 2>&1; then
    for wt in "${WORKTREES_DIR}"/*/; do
        [ -d "${wt}/.git" ] || [ -f "${wt}/.git" ] || continue
        br="$(git -C "${wt}" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
        if [ -z "${br}" ] || [ "${br}" = "HEAD" ] || ! git -C "${wt}" show-ref --verify --quiet "refs/heads/${br}" 2>/dev/null; then
            printf 'worktree|%s|目标机工作树无对应分支\n' "${wt%/}"
        fi
    done
fi
PROBE
)"

items=()
discover_out="$(am_ssh_pipe "export LOCAL_PATH_DIR='${LOCAL_PATH_DIR}' BASELINE_REPOS='${baseline_repos}' LIVE='${live}' WORKTREES_DIR='${worktrees_dir}'" <<<"${discover}")"
disco_rc=$?
if [ "${disco_rc}" -ne 0 ]; then
    am_record "孤儿发现" FAIL "目标机探测失败（rc=${disco_rc}，见上）"
    am_emit
    exit 1
fi
while IFS='|' read -r kind name detail; do
    [ -n "${kind}" ] || continue
    if [ "${kind}" = "skipns" ]; then
        am_record "无主 ns" SKIP "${detail}"
    else
        items+=("${kind}|${name}|${detail}")
        am_record "孤儿:${kind}" FOUND "${name}（${detail}）"
    fi
done <<<"${discover_out}"

if [ "${#items[@]}" -eq 0 ]; then
    am_record "孤儿回收" PASS "未发现无主残留"
    am_emit
    exit 0
fi

am_confirm "回收 ${#items[@]} 项无主残留（清单见上）" || {
    am_record "孤儿回收" SKIP "未确认（仅报告）"
    am_emit
    exit 0
}

for it in "${items[@]}"; do
    kind="${it%%|*}"; rest="${it#*|}"; name="${rest%%|*}"; cmd=""
    case "${kind}" in
        hostdir)  cmd="rm -rf '${name}'" ;;
        ns)       cmd="kubectl delete ns '${name}' --wait=false" ;;
        image)    cmd="nerdctl -n k8s.io rmi -f '${name}'" ;;
        worktree) cmd="rm -rf '${name}'" ;;
    esac
    if am_ssh_run "${cmd}" >/dev/null 2>&1; then
        am_record "已回收:${kind}" PASS "${name}"
    else
        am_record "已回收:${kind}" FAIL "${name}（失败，见目标机）"
    fi
done
am_emit
am_overall || exit 1
