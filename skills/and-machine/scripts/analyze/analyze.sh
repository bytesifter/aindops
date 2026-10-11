#!/usr/bin/env bash
# ================================================================
# @component: and-machine/analyze/analyze
# @desc:      机器域【只读分析】——L0 采集（ssh 取数：写地点占用 / systemd / kubectl /
#             nerdctl / registry catalog / buildkit du）+ L1 分类（机械已知锚：
#             机器自建中间物 / 缓存 / 无主；应用域只读清单）→ 候选清单。
#             **只读**：全程不发任何写动作（无 rm / 无 kubectl apply / 无 prune）。
#             L1 的「域 → 类型 → 建议原语」判据的唯一权威为 references/machine-standards.md §七；
#             本脚本对【已知锚】做机械分类，未归类对象交 AI 依该节判定，[禁止] 臆断。
#             应用域 / 目标机 git / 机器基线：只进只读清单，清理归入口 / ops 三件套。
# @type:      analyze（只读）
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
        -h|--help) printf '用法: analyze.sh [--machine <名>] [--repo <路径>] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="analyze"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

probe="$(cat <<'PROBE'
set -uo pipefail
CACHE_DIR="${CACHE_DIR:-/var/cache/andops-prep}"
emit() { printf '%s|%s|%s|%s|%s|%s\n' "$1" "$2" "$3" "$4" "$5" "$6"; }
szof() { du -sh "$1" 2>/dev/null | awk '{print $1}'; }

# 机器·中间物：本 skill 暂存 / 历史 prep（/root 下白名单章）
for d in /root/andops-* /root/*-prep; do
    [ -e "$d" ] || continue
    case "$d" in *'*'*) continue ;; esac
    emit machine intermediate "$d" "$(szof "$d")" hygiene "机器自建暂存 / 历史 prep（用完即弃）"
done

# 机器·缓存：构建缓存（组件 GC）+ 二进制制品缓存
if command -v buildctl >/dev/null 2>&1; then
    tot="$(buildctl du 2>/dev/null | awk '/^Total:/{print $2}' | head -1)"
    emit machine cache "/var/lib/buildkit" "${tot:-?}" buildcache "buildctl du Total（经组件 GC 回收）"
fi
[ -d "$CACHE_DIR" ] && emit machine cache "$CACHE_DIR" "$(szof "$CACHE_DIR")" purge "二进制制品缓存"

# 机器·无主：悬空镜像（无 tag）
if command -v nerdctl >/dev/null 2>&1; then
    for img in $(nerdctl -n k8s.io images --format '{{.Name}}' 2>/dev/null); do
        case "$img" in sha256:*) emit machine orphan "$img" "" orphans "悬空镜像（无 tag）";; esac
    done
fi

# 只读：/root 下非机器自建、非隐藏项（疑似应用/未知残留）
for d in /root/*; do
    [ -e "$d" ] || continue
    case "$d" in *'*'*) continue ;; esac
    n="$(basename "$d")"
    case "$n" in andops-*|*-prep|.*) continue ;; esac
    emit app readonly "$d" "$(szof "$d")" - "非机器自建项（应用/未知）→ 只读，交人"
done

# 只读：registry 仓库（应用/基线；镜像清理归入口）
cat="$(curl -fsS -m 5 http://127.0.0.1:5000/v2/_catalog 2>/dev/null)"
repos="$(printf '%s' "$cat" | sed -n 's/.*"repositories"[[:space:]]*:[[:space:]]*\[\(.*\)\].*/\1/p' | tr ',' '\n' | sed -e 's/^[[:space:]]*"//' -e 's/"[[:space:]]*$//' -e '/^$/d')"
for repo in $repos; do
    emit app readonly "registry:${repo}" "" - "registry 仓库（镜像清理归入口）"
done

# 只读：节点内有 tag 镜像
if command -v nerdctl >/dev/null 2>&1; then
    for img in $(nerdctl -n k8s.io images --format '{{.Name}}' 2>/dev/null); do
        case "$img" in sha256:*) continue ;; esac
        emit app readonly "image:${img}" "" - "节点镜像（应用/基线；清理归入口）"
    done
fi
PROBE
)"

out="$(am_ssh_pipe "export CACHE_DIR='${CACHE_DIR}'" <<<"${probe}")"
rc=$?
if [ "${rc}" -ne 0 ]; then
    am_die "目标机分析探测失败（rc=${rc}）"
fi

# ---- 本地汇整：machine -> candidates；app/git -> readonly ----
cand_json=""; ro_json=""; n_cand=0; n_ro=0
esc() { printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }
add_cand() { # domain|kind|path|size|tier|evidence
    local j; j="{\"domain\":\"$(esc "$1")\",\"kind\":\"$(esc "$2")\",\"path\":\"$(esc "$3")\",\"size\":\"$(esc "$4")\",\"suggest_tier\":\"$(esc "$5")\",\"evidence\":\"$(esc "$6")\"}"
    [ "${n_cand}" -gt 0 ] && cand_json="${cand_json},"
    cand_json="${cand_json}${j}"; n_cand=$((n_cand+1))
}
add_ro() {
    local j; j="{\"domain\":\"$(esc "$1")\",\"kind\":\"$(esc "$2")\",\"path\":\"$(esc "$3")\",\"size\":\"$(esc "$4")\",\"evidence\":\"$(esc "$6")\"}"
    [ "${n_ro}" -gt 0 ] && ro_json="${ro_json},"
    ro_json="${ro_json}${j}"; n_ro=$((n_ro+1))
}
while IFS='|' read -r domain kind path size tier evidence; do
    [ -n "${domain}" ] || continue
    case "${domain}" in
        machine) add_cand "${domain}" "${kind}" "${path}" "${size}" "${tier}" "${evidence}" ;;
        app|git) add_ro   "${domain}" "${kind}" "${path}" "${size}" "${tier}" "${evidence}" ;;
        *)       add_ro   "unclassified" "${kind}" "${path}" "${size}" "${tier}" "未归类 → 停下报告" ;;
    esac
done <<<"${out}"

if [ "${AM_JSON:-0}" = "1" ]; then
    printf '{"machine":"%s","action":"analyze","candidates":[%s],"readonly":[%s]}\n' \
        "$(esc "${machine}")" "${cand_json}" "${ro_json}"
else
    printf 'and-machine 只读分析：%s\n' "${machine}"
    printf '机器域候选（%d）:\n' "${n_cand}"
    while IFS='|' read -r domain kind path size tier evidence; do
        case "${domain}" in machine) printf '  [%-12s] %s (%s) -> %s\n' "${kind}" "${path}" "${size}" "${tier}" ;; esac
    done <<<"${out}"
    printf '只读清单（应用/git，%d）:\n' "${n_ro}"
    while IFS='|' read -r domain kind path size tier evidence; do
        case "${domain}" in app|git|unclassified) printf '  [%s/%s] %s\n' "${domain}" "${kind}" "${path}" ;; esac
    done <<<"${out}"
fi
