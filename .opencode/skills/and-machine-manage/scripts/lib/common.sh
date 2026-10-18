#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/lib/common
# @desc:      公共层：仓库根定位 / 机器配置加载 / 日志 / 确认门禁 / 机器可读结果。
#             被 machine.sh、checks/*、reclaim/*、provision/* source。
#             机器名取机器层 `.opencode/machines/active`（回退 andops.yaml 的 active）；机器参数取
#             `.opencode/machines/<machine>.env`（机器面；[禁止] 项目派生项，见 design D14）。
# @type:      lib（定义函数与变量，不执行动作；不设 set -e）
# ================================================================

# ---- 本文件所在目录（lib/）----
AM_LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---- 机器出网事实：DNS 解析器键（声明面键，可被 .opencode/machines/<machine>.env 覆盖）----
# 默认值为空格分隔的多值；出网/网络预处理（DNS 自愈）应用的唯一权威在本 skill
# （见 references/machine-standards.md §四）。
: "${DNS_SERVERS:=223.5.5.5 114.114.114.114}"
export DNS_SERVERS

# ---- 日志 ----
am_log()  { printf '[and-machine-manage] %s\n' "$*"; }
am_warn() { printf '[and-machine-manage][WARN] %s\n' "$*" >&2; }
am_die()  { printf '[and-machine-manage][ERROR] %s\n' "$*" >&2; exit 1; }

# ---- 仓库根：AM_REPO_ROOT 覆盖 > 自 $PWD 上溯找 .opencode/andops.yaml ----
am_repo_root() {
    if [ -n "${AM_REPO_ROOT:-}" ]; then printf '%s' "${AM_REPO_ROOT}"; return 0; fi
    local d="${PWD}" p
    while [ -n "${d}" ] && [ "${d}" != "/" ]; do
        if [ -f "${d}/.opencode/andops.yaml" ]; then printf '%s' "${d}"; return 0; fi
        p="$(dirname "${d}")"; [ "${p}" = "${d}" ] && break; d="${p}"
    done
    return 1
}

# ---- 活跃机器名：优先 `.opencode/machines/active`（机器声明面指针），回退 `.opencode/andops.yaml` 的 active ----
am_machine_name() {
    local root="$1" name="" f
    f="${root}/.opencode/machines/active"
    if [ -f "${f}" ]; then
        name="$(sed -n 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; /^$/d; p' "${f}" | head -n1)"
    fi
    if [ -z "${name}" ]; then
        f="${root}/.opencode/andops.yaml"
        [ -f "${f}" ] || return 1
        name="$(sed -n 's/^[[:space:]]*active[[:space:]]*:[[:space:]]*//p' "${f}" | head -n1)"
        name="${name%%#*}"
        name="$(printf '%s' "${name}" | tr -d '[:space:]')"
        name="${name%\"}"; name="${name#\"}"; name="${name%\'}"; name="${name#\'}"
    fi
    [ -n "${name}" ] || return 1
    printf '%s' "${name}"
}

# ---- 加载机器配置（机器面）到环境 ----
am_load_machine() { # $1=仓库根  $2=机器名
    local root="$1" machine="$2" envf="${1}/.opencode/machines/${2}.env"
    [ -f "${envf}" ] || am_die "机器配置不存在：${envf}（机器名取自机器层 .opencode/machines/active）"
    # shellcheck disable=SC1090
    . "${envf}"
    AM_ROOT="${root}"; AM_MACHINE="${machine}"
    [ -n "${HOST:-}" ] || am_die "机器配置 ${envf} 缺 HOST"
    SSH_USER="${SSH_USER:-root}"
    REGISTRY="${REGISTRY:-${HOST}:5000}"
    # 机器落点默认（可被机器配置覆盖）
    CACHE_DIR="${CACHE_DIR:-/var/cache/andops-prep}"
    REGISTRY_DATA_DIR="${REGISTRY_DATA_DIR:-/srv/registry}"
    # 应用宿主数据落点（孤儿回收判定用；属应用域、这里只读不写）
    LOCAL_PATH_DIR="${LOCAL_PATH_DIR:-/opt/local-path-provisioner}"
    CONTAINERD_ENDPOINT="${CONTAINERD_ENDPOINT:-unix:///run/containerd/containerd.sock}"
    # 外部入口基域名（机器面键）：[禁止] 内置默认（未声明即不就绪，见 lib/addressing.lib.sh）
    BASE_DOMAIN="${BASE_DOMAIN:-}"
    export AM_ROOT AM_MACHINE HOST SSH_USER REGISTRY
    export CACHE_DIR REGISTRY_DATA_DIR LOCAL_PATH_DIR CONTAINERD_ENDPOINT
    export K8S_VERSION HELM_VERSION BUILD_HOST PROXY_ENABLE PROXY MONITOR DNS_SERVERS BASE_DOMAIN
}

# ---- 确认门禁：破坏性动作须 AM_YES=1；否则需 TTY 输入 yes ----
am_confirm() { # $1=动作描述
    if [ "${AM_YES:-0}" = "1" ]; then return 0; fi
    [ -t 0 ] || am_die "非交互环境需 --yes 确认：$1"
    local ans
    read -r -p "[and-machine-manage] 确认 $1 ? 输入 yes 继续: " ans
    [ "${ans}" = "yes" ] || return 1
}

# ---- 目标机 ssh 原语（见 lib/ssh.sh）----
# 把「机器基线清单 + 网络预处理 + 回收原语 + 目标侧脚本（stdin）」合成后送目标机执行。
# 目标机无需仓库 checkout：清单/原语随脚本走（不依赖目标机上的固定 checkout）。
am_pipe_payload() { # $1=env 前缀  < 目标侧脚本（stdin）
    am_ssh_pipe "${1:-}" < <(cat "${AM_LIB_DIR}/baseline.env"; printf '\n'; \
        cat "${AM_LIB_DIR}/netprep.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/addressing.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/teardown.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/floor.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/floor-set.sh"; printf '\n'; cat)
}

AM_ITEMS=()
am_record() { AM_ITEMS+=("${1}|${2}|${3}"); }

am_emit() {
    if [ "${AM_JSON:-0}" = "1" ]; then
        printf '{"machine":"%s","action":"%s","items":[' "${AM_MACHINE:-}" "${AM_ACTION:-}"
        if [ "${#AM_ITEMS[@]}" -gt 0 ]; then
            local first=1 i n r d
            for i in "${AM_ITEMS[@]}"; do
                n="${i%%|*}"; r="${i#*|}"; r="${r%%|*}"; d="${i##*|}"
                [ "${first}" = "1" ] || printf ','
                first=0
                printf '{"name":"%s","result":"%s","detail":"%s"}' "${n}" "${r}" "${d}"
            done
        fi
        printf ']}\n'
    else
        if [ "${#AM_ITEMS[@]}" -gt 0 ]; then
            local i n r d
            for i in "${AM_ITEMS[@]}"; do
                n="${i%%|*}"; r="${i#*|}"; r="${r%%|*}"; d="${i##*|}"
                printf '  %-4s %s' "${r}" "${n}"
                [ -n "${d}" ] && printf '（%s）' "${d}"
                printf '\n'
            done
        fi
    fi
}

# 任一项 FAIL 则整体非零（就绪判定的返回值）
am_overall() {
    local i
    if [ "${#AM_ITEMS[@]}" -gt 0 ]; then
        for i in "${AM_ITEMS[@]}"; do
            case "${i#*|}" in FAIL\|*) return 1 ;; esac
        done
    fi
    return 0
}
