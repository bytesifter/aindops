#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/lib/common
# @desc:      公共层：仓库根定位 / 机器配置加载 / 日志 / 确认门禁 / 机器可读结果。
#             被 machine.sh、checks/*、reclaim/*、provision/* source。
#             机器名取机器声明面 `<声明面根>/machines/active`（回退 andops.yaml 的 active）；机器参数取
#             `<声明面根>/machines/<machine>.env`（机器面；[禁止] 项目派生项，见 design D14）。
# @type:      lib（定义函数与变量，不执行动作；不设 set -e）
# ================================================================

# ---- 本文件所在目录（lib/）----
AM_LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---- 声明面根探测（宿主无关，与 Python 侧同一规则；规则正文见 _shared/references/base-definition.md §六）----
AM_SKILLS_DIR="$(cd "${AM_LIB_DIR}/../../.." && pwd)"
AM_HOST_DIR=""
# shellcheck source=/dev/null
. "${AM_SKILLS_DIR}/_shared/declaration_root.sh"

# ---- 机器出网事实：DNS 解析器键（声明面键，由调用方经 agents-defaults.yaml 注入）----
# 出网/网络预处理（DNS 自愈）应用的唯一权威在本 skill（见 references/machine-standards.md §四）。
# [禁止] 在此提供兜底字面值：值来源唯一在 norms/agents-defaults.yaml 的 machine 段。
: "${DNS_SERVERS:?缺 DNS_SERVERS：见 norms/agents-defaults.yaml 的 machine.dns_servers（由调用方注入）}"
export DNS_SERVERS

# ---- 日志 ----
am_log()  { printf '[aind-machine-provision] %s\n' "$*"; }
am_warn() { printf '[aind-machine-provision][WARN] %s\n' "$*" >&2; }
am_die()  { printf '[aind-machine-provision][ERROR] %s\n' "$*" >&2; exit 1; }

# ---- 仓库根：AM_REPO_ROOT 覆盖 > 自 $PWD 上溯找声明面（.opencode/ 或 .dsh/ 下的 andops.yaml）----
# 注意：命令替换里赋值无法回传父 shell，宿主的目录名用 am_host_dir 另取。
am_repo_root() {
    local d p
    if [ -n "${AM_REPO_ROOT:-}" ]; then
        ad_declaration_root "${AM_REPO_ROOT}" >/dev/null 2>&1 || return 1
        printf '%s' "${AM_REPO_ROOT}"; return 0
    fi
    d="${PWD}"
    while [ -n "${d}" ] && [ "${d}" != "/" ]; do
        if ad_declaration_root "${d}" >/dev/null 2>&1; then printf '%s' "${d}"; return 0; fi
        p="$(dirname "${d}")"; [ "${p}" = "${d}" ] && break; d="${p}"
    done
    return 1
}

# ---- 声明面根（宿主目录名，如 .opencode / .dsh）----
am_host_dir() { ad_declaration_root "$1"; }

# ---- 活跃机器名：优先 `<声明面根>/machines/active`（机器声明面指针），回退 andops.yaml 的 active ----
am_machine_name() {
    local root="$1" host="" name="" f
    host="$(ad_declaration_root "${root}" 2>/dev/null)" || return 1
    f="${root}/${host}/machines/active"
    if [ -f "${f}" ]; then
        name="$(sed -n 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; /^$/d; p' "${f}" | head -n1)"
    fi
    if [ -z "${name}" ]; then
        # 声明面：新名 aindops.yaml 优先；旧名 andops.yaml 兼容读（产品更名 AINDops 过渡期）
        f="${root}/${host}/aindops.yaml"
        [ -f "${f}" ] || f="${root}/${host}/andops.yaml"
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
    local root="$1" machine="$2" host
    host="$(ad_declaration_root "${root}" 2>/dev/null)" || am_die "未找到声明面（${root} 下缺 .opencode/andops.yaml 或 .dsh/andops.yaml）"
    local envf="${root}/${host}/machines/${machine}.env"
    [ -f "${envf}" ] || am_die "机器配置不存在：${envf}（机器名取自机器声明面 ${host}/machines/active）"
    # shellcheck disable=SC1090
    . "${envf}"
    AM_ROOT="${root}"; AM_MACHINE="${machine}"
    [ -n "${HOST:-}" ] || am_die "机器配置 ${envf} 缺 HOST"
    # 机器域其余值：来源唯一在 norms/agents-defaults.yaml 的 machine 段（由调用方注入）；
    # [禁止] 在此提供兜底字面值（那会把"值来源"变成两处）。
    SSH_USER="${SSH_USER:?缺 SSH_USER：见 norms/agents-defaults.yaml 的 machine.ssh_user（由调用方注入）}"
    REGISTRY="${REGISTRY:-${HOST}:${REGISTRY_PORT:?缺 REGISTRY_PORT：见 norms/agents-defaults.yaml 的 machine.registry_port（由调用方注入）}}"
    CACHE_DIR="${CACHE_DIR:?缺 CACHE_DIR：见 norms/agents-defaults.yaml 的 machine.cache_dir（由调用方注入）}"
    REGISTRY_DATA_DIR="${REGISTRY_DATA_DIR:?缺 REGISTRY_DATA_DIR：见 norms/agents-defaults.yaml 的 machine.registry_data_dir（由调用方注入）}"
    # 应用宿主数据落点（孤儿回收判定用；属应用域、这里只读不写）
    LOCAL_PATH_DIR="${LOCAL_PATH_DIR:?缺 LOCAL_PATH_DIR：见 norms/agents-defaults.yaml 的 machine.local_path_dir（由调用方注入）}"
    CONTAINERD_ENDPOINT="${CONTAINERD_ENDPOINT:?缺 CONTAINERD_ENDPOINT：见 norms/agents-defaults.yaml 的 machine.containerd_endpoint（由调用方注入）}"
    STORAGE_CLASS="${STORAGE_CLASS:?缺 STORAGE_CLASS：见 norms/agents-defaults.yaml 的 machine.storage_class（由调用方注入）}"
    # 宿主基线四键（下限语义：判据为「实测 >= 下限」，见 references/machine-standards.md §4.15）：
    # 值来源唯一在 norms/agents-defaults.yaml 的 machine.host_baseline；此处只做 fail-fast。
    HOST_BASELINE_OS_FAMILY="${HOST_BASELINE_OS_FAMILY:?缺 HOST_BASELINE_OS_FAMILY：见 norms/agents-defaults.yaml 的 machine.host_baseline.os_family（由调用方注入）}"
    HOST_BASELINE_OS_MIN="${HOST_BASELINE_OS_MIN:?缺 HOST_BASELINE_OS_MIN：见 norms/agents-defaults.yaml 的 machine.host_baseline.os_min（由调用方注入）}"
    HOST_BASELINE_KERNEL_MIN="${HOST_BASELINE_KERNEL_MIN:?缺 HOST_BASELINE_KERNEL_MIN：见 norms/agents-defaults.yaml 的 machine.host_baseline.kernel_min（由调用方注入）}"
    HOST_BASELINE_APPARMOR_MIN="${HOST_BASELINE_APPARMOR_MIN:?缺 HOST_BASELINE_APPARMOR_MIN：见 norms/agents-defaults.yaml 的 machine.host_baseline.apparmor_min（由调用方注入）}"
    # 外部入口基域名不再声明：由 HOST 派生（= <HOST>.nip.io），见 lib/addressing.lib.sh。
    # 机器面若残留 BASE_DOMAIN，目标侧守卫会报「已退役」——[禁止] 在此静默丢弃。
    export AM_ROOT AM_MACHINE HOST SSH_USER REGISTRY
    export CACHE_DIR REGISTRY_DATA_DIR LOCAL_PATH_DIR CONTAINERD_ENDPOINT
    export HOST_BASELINE_OS_FAMILY HOST_BASELINE_OS_MIN HOST_BASELINE_KERNEL_MIN HOST_BASELINE_APPARMOR_MIN
    export K8S_VERSION HELM_VERSION BUILD_HOST PROXY_ENABLE PROXY MONITOR DNS_SERVERS
}

# ---- 机器域值的 env 前缀（payload / AM_EXPORT 统一复用）----
# 单一来源：值由调用方（AI）自 norms/agents-defaults.yaml 的 machine 段读入、经 env 注入宿主侧；
# 本函数只做【转发】——把机器域键原样带给**目标机侧**（守卫 floor*.sh / 供给脚本 provision/*）。
# [禁止] 在本函数提供兜底字面值：那会把"值来源"变成两处（见 change align-machine-domain-value-flow）。
AM_MACHINE_ENV_KEYS="SSH_USER ARCH REGISTRY_PORT REGISTRY_UI_PORT REGISTRY_UI CACHE_DIR REGISTRY_DATA_DIR LOCAL_PATH_DIR ANDOPS_HOME CONTAINERD_ENDPOINT BUILDKITD_ADDR DEPLOY_KEY_PATH MONITOR_NS GRAFANA_DATASOURCE_URL GRAFANA_DASHBOARDS_DIR GRAFANA_DASHBOARD_REVISIONS PROXY_ENABLE PROXY MONITOR POD_SUBNET SERVICE_CIDR STORAGE_CLASS CLOCK_OFFSET_THRESHOLD JOURNAL_MAX_USE DNS_SERVERS DNS_FALLBACK DNS_PROBE_DOMAIN NETPREP_DNS_FALLBACK NETPREP_PROBE_DOMAIN NETPREP_NETPLAN_FILE GH_MIRROR DOCKER_MIRROR K8S_IMAGE_MIRROR K8S_VERSION CALICO_VERSION HELM_VERSION BUILDKIT_VERSION LPP_VERSION INGRESS_CONTROLLER_TAG INGRESS_WEBHOOK_TAG INGRESS_VERSION KSM_VERSION SANDBOX_VERSION BUILDKIT_MAX_USED_SPACE BUILDKIT_RESERVED_SPACE BUILDKIT_DEBUG_ADDR BUILDKIT_CPU_QUOTA CONTAINERD_METRICS_ADDR REGISTRY_METRICS_PORT REGISTRY_IMAGE REGISTRY_UI_IMAGE REGISTRY_TITLE MACHINE_SCOPE_UNITS MACHINE_SCOPE_PACKAGES MACHINE_BASELINE_NS OWNER_GATE SAMPLE_MACHINE SAMPLE_WINDOW_TTL_SECONDS OBSERVE_SECTION_TIMEOUT BUILDKIT_KEEP_DURATION RUNNER_PYTHON_BASE RUNNER_NODE_BASE RUNNER_GO_BASE RUNNER_PYTHON_IMAGE RUNNER_NODE_IMAGE RUNNER_GO_IMAGE HOST_BASELINE_OS_FAMILY HOST_BASELINE_OS_MIN HOST_BASELINE_KERNEL_MIN HOST_BASELINE_APPARMOR_MIN INGRESS_ROLLOUT_TIMEOUT"
am_machine_env_prefix() { # 输出 `NAME='value' NAME='value'`（未设者输出空值，由目标机侧 fail-safe 处理）
    local k out=""
    for k in ${AM_MACHINE_ENV_KEYS}; do
        out="${out}${k}='${!k:-}' "
    done
    printf '%s' "${out% }"
}
export AM_MACHINE_ENV_KEYS

# ---- 确认门禁：破坏性动作须 AM_YES=1；否则需 TTY 输入 yes ----
am_confirm() { # $1=动作描述
    if [ "${AM_YES:-0}" = "1" ]; then return 0; fi
    [ -t 0 ] || am_die "非交互环境需 --yes 确认：$1"
    local ans
    read -r -p "[aind-machine-provision] 确认 $1 ? 输入 yes 继续: " ans
    [ "${ans}" = "yes" ] || return 1
}

# ---- 机主闸门（G7，环境级破坏）：确认单 + 回执（两段式）----
# 语义唯一权威：openspec spec「环境级破坏动作机主闸门」+ references/machine-standards.md G7 节。要点：
#   · 环境级破坏动作执行前 [必须] 出确认单（含现场租户证据）并拒绝执行（HOLD，调用方以 AM_EXIT_HOLD 退出）
#   · 放行 [必须] 凭绑定计划范围的回执码二次调用（--owner-confirm <码>）；一段式 --yes 不构成放行
#   · 证据取不到记「未观测（原因）」仍 HOLD（fail-closed）；闸门 on 时吸收能力集级 am_confirm（不双确认）
#   · [禁止] 未向人出示确认单前计算或猜测回执码（G7 红线，正文见 machine-standards.md）
AM_EXIT_HOLD=3   # HOLD 退出码：闸门拦截（零写流量）与一般失败的区分位
AM_EXIT_BASELINE=4   # 宿主基线低于下限：入口门禁拒绝（零写流量）
AM_EXIT_SAMPLE_REJECT=4   # 样本窗口预检拒绝（零写流量；与基线门禁共用码值 4，区分于 HOLD=3）

# 回执码：引用 floor 纯函数 fl_owner_receipt（machine + 计划范围要素 + 当日日期 短哈希）。
# 仅确认单产出流程内调用（见上方红线）。
am_owner_receipt() { # $1..=计划范围要素（环境级单元名，按计划序传入）
    command -v fl_owner_receipt >/dev/null 2>&1 || . "${AM_LIB_DIR}/floor.lib.sh"
    fl_owner_receipt "$@"
}

# 现场租户证据（ssh 只读）：非基线 ns / PVC 宿主占用；每行「栏目|内容」。
# $1=附加扣除 ns（空格分隔，可空）：样本窗口传 `--sample-ns`，使被测分支的派生 ns 不被算作租户。
# [禁止] 任何写动作；取不到 [禁止] 编造——记「未观测（原因）」，调用方仍 HOLD。
am_owner_evidence() {
    command -v fl_owner_receipt >/dev/null 2>&1 || . "${AM_LIB_DIR}/floor.lib.sh"
    local raw rc ns x skip found list exclude="${1:-}"
    raw="$(am_ssh_run "kubectl get ns -o name" 2>&1)"; rc=$?
    if [ "${rc}" -ne 0 ]; then
        printf '非基线命名空间|未观测（kubectl 不可得：%s）\n' "$(printf '%s\n' "${raw}" | head -n1)"
    else
        found=0; list=""
        for ns in ${raw}; do
            ns="${ns#namespace/}"; [ "${ns}" = "namespace/" ] && continue
            skip=0
            for x in ${FL_BASELINE_NS} ${exclude}; do [ "${x}" = "${ns}" ] && { skip=1; break; }; done
            [ "${skip}" -eq 0 ] && { list="${list} ${ns}"; found=$((found+1)); }
        done
        if [ "${found}" -gt 0 ]; then
            printf '非基线命名空间|%d 个:%s\n' "${found}" "${list}"
        else
            printf '非基线命名空间|无（观测到的均为基线 ns）\n'
        fi
    fi
    if am_ssh_run "test -d '${LOCAL_PATH_DIR}'" >/dev/null 2>&1; then
        raw="$(am_ssh_run "ls -lt '${LOCAL_PATH_DIR}' | head -n 6")"
        printf 'PVC 宿主占用（%s 最近占用）|\n' "${LOCAL_PATH_DIR}"
        printf '%s\n' "${raw}"
    else
        printf 'PVC 宿主占用|未观测（%s 不存在或不可达）\n' "${LOCAL_PATH_DIR}"
    fi
}

# 确认单（人面向，stderr；--json 模式下 stdout 保留给机器可读结果）：
# 机器、计划范围、后果、现场租户证据、回执码、放行方式。回执码随单印出——出示前 [禁止] 在别处计算/使用。
am_owner_sheet() { # $1=后果声明  $2..=计划范围要素（环境级单元名）
    am_owner_sheet_ex "" "$@"
}

# 同 am_owner_sheet，额外扣除 ns（样本窗口用：租户证据中排除 --sample-ns）。
# $1=附加扣除 ns（空格分隔，可空）  $2=后果声明  $3..=计划范围要素
am_owner_sheet_ex() {
    local excludes="${1:-}"; shift || true
    local consequence="${1:-}"; shift || true
    local code line
    code="$(am_owner_receipt "$@")"
    {
        printf '[aind-machine-provision][机主闸门] ====== 环境级破坏动作确认单 ======\n'
        printf '  机器: %s\n' "${AM_MACHINE:-?}"
        printf '  计划范围: %s\n' "$*"
        printf '  后果: %s\n' "${consequence}"
        printf '  现场租户证据（只读取证）:\n'
        while IFS= read -r line; do printf '    %s\n' "${line}"; done < <(am_owner_evidence "${excludes}")
        printf '  回执码: %s\n' "${code}"
        printf '  放行方式: 机主复核上列范围与后果后，携 --owner-confirm %s 重跑同一命令\n' "${code}"
        printf '  回执码与计划范围、当日绑定（范围或日期变化即失效）；一段式 --yes 不构成放行。\n'
        printf '==============================================\n'
    } >&2
}

# 机主闸门两段式判定（控制侧；provision / 回收 / 样本窗口档共用）：
#   返回 0 → 放行（闸门 off，或回执与计划范围一致）
#   返回 1 → HOLD：确认单已出示；调用方 [必须] 记留痕（am_record … HOLD 机主闸门）并以 AM_EXIT_HOLD 退出（零写流量）
am_owner_gate() { # $1=后果声明  $2..=环境级单元（按计划序传入）
    am_owner_gate_ex "" "$@"
}

# 同 am_owner_gate，确认单的租户证据额外扣除 ns（样本窗口传 --sample-ns）。
# $1=附加扣除 ns（空格分隔，可空）  $2=后果声明  $3..=计划范围要素
am_owner_gate_ex() {
    local excludes="${1:-}"; shift || true
    local consequence="${1:-}"; shift || true
    [ "${OWNER_GATE:-on}" = "on" ] || return 0
    [ "${AM_OWNER_CONFIRM:-}" = "$(am_owner_receipt "$@")" ] && return 0
    am_owner_sheet_ex "${excludes}" "${consequence}" "$@"
    return 1
}

# 环境级单元 → 后果声明（点名操作与后果；[禁止] 以「幂等」替代后果表述）。
# 闭集对应 capabilities.tsv 的 risk=env；新增环境级单元 [必须] 在此登记后果；未登记输出空（[禁止] 编造）。
# 入口级档（如 `stale-sample-window`）同样登记在这里，保证确认单文案单点维护。
am_env_consequence() { # $1=单元名 / 入口级档名 → 后果文本
    case "$1" in
        ensure-k8s) printf '将 kubeadm reset 并重建集群，抹除全部 ns/workload/PVC 对象' ;;
        stale-sample-window) printf '将停止 kubelet 并冻结该机全部集群工作负载，直到窗口 close 或 TTL 到点自动启回；窗口内同机全部租户不可用，仅限机主声明的专用样本机' ;;
        *) printf '' ;;
    esac
}

# ---- 宿主基线门禁（只读；设计 D1–D3，规定见 references/machine-standards.md §4.15）----
# 按 lib/host-baseline.env 的静态子集一次取回实测值（架构 / OS 家族与下限 / 内核 / AppArmor），
# 比较一律在控制侧做（ge 走 am_version_ge；两端同一实现）。**只读**：不发任何写动作。
#   返回 0 → 全部达标；返回 1 → 存在偏离（偏离项入 AM_BASELINE_DEVIATIONS，供调用方记 WARN / 出路）。
# 逐项输出「期望 vs 实测」，使拒绝本身可诊断。缺注入键即 fail-fast（[禁止] 静默按达标处理）。
AM_BASELINE_DEVIATIONS=()
am_host_baseline_gate() {
    local manifest="${AM_LIB_DIR}/host-baseline.env"
    [ -f "${manifest}" ] || am_die "缺宿主基线断言清单：${manifest}"
    command -v am_version_ge >/dev/null 2>&1 || . "${AM_LIB_DIR}/version-compare.lib.sh"

    local name probe how key want have script="" raw rc=0 ok
    AM_BASELINE_DEVIATIONS=()
    while IFS=$'\t' read -r name probe how key; do
        name="${name%$'\r'}"; probe="${probe%$'\r'}"; how="${how%$'\r'}"; key="${key%$'\r'}"
        case "${name}" in ''|\#*) continue ;; esac
        script="${script}printf '%s\\t' '${name}'; { ${probe}
} 2>/dev/null | head -n1
"
    done < "${manifest}"

    if ! raw="$(am_ssh_run "${script}")"; then
        am_warn "宿主基线探测失败：目标机不可达（$(am_ssh_target)）"
        return 1
    fi

    local -A HAVE=()
    while IFS=$'\t' read -r name have; do
        [ -n "${name}" ] && HAVE["${name}"]="${have}"
    done <<< "${raw}"

    while IFS=$'\t' read -r name probe how key; do
        name="${name%$'\r'}"; how="${how%$'\r'}"; key="${key%$'\r'}"
        case "${name}" in ''|\#*) continue ;; esac
        want="${!key:-}"
        [ -n "${want}" ] || am_die "缺注入键 ${key}：见 norms/agents-defaults.yaml 的 machine 段（宿主基线门禁需要）"
        have="${HAVE[${name}]:-}"
        ok=0
        if [ -n "${have}" ]; then
            case "${how}" in
                eq) [ "${have}" = "${want}" ] && ok=1 ;;
                ge) am_version_ge "${have}" "${want}" && ok=1 ;;
                *)  am_die "断言清单 ${name} 的比较方式非法：${how}（闭集 ge|eq）" ;;
            esac
        fi
        if [ "${ok}" = "1" ]; then
            am_log "宿主基线 ${name}: 期望${how} ${want}，实测 ${have} — OK"
        else
            AM_BASELINE_DEVIATIONS+=("${name}|${want}|${have}")
            am_warn "宿主基线 ${name}: 期望${how} ${want}，实测 ${have:-未测得} — 偏离"
            rc=1
        fi
    done < "${manifest}"
    return "${rc}"
}

# ---- 目标机 ssh 原语（见 lib/ssh.sh）----
# 把「机器基线清单 + 网络预处理 + 回收原语 + 目标侧脚本（stdin）」合成后送目标机执行。
# 目标机无需仓库 checkout：清单/原语随脚本走（不依赖目标机上的固定 checkout）。
am_pipe_payload() { # $1=env 前缀  < 目标侧脚本（stdin）
    am_ssh_pipe "${1:-}" < <(cat "${AM_LIB_DIR}/baseline.env"; printf '\n'; \
        cat "${AM_LIB_DIR}/version-compare.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/netprep.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/addressing.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/teardown.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/floor.lib.sh"; printf '\n'; \
        cat "${AM_LIB_DIR}/floor-set.sh"; printf '\n'; cat)
}

AM_ITEMS=()
am_record() { AM_ITEMS+=("${1}|${2}|${3}"); }

# JSON 字符串转义（detail 里可能出现引号：如 OS版本 的 VERSION_ID="26.04"）；
# 不转义会让 --json 输出不是合法 JSON，机器侧无法直接解析。
_am_json_esc() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\t'/\\t}"
    printf '%s' "${s}"
}

am_emit() {
    if [ "${AM_JSON:-0}" = "1" ]; then
        printf '{"machine":"%s","action":"%s","items":[' "$(_am_json_esc "${AM_MACHINE:-}")" "$(_am_json_esc "${AM_ACTION:-}")"
        if [ "${#AM_ITEMS[@]}" -gt 0 ]; then
            local first=1 i n r d
            for i in "${AM_ITEMS[@]}"; do
                n="${i%%|*}"; r="${i#*|}"; r="${r%%|*}"; d="${i##*|}"
                [ "${first}" = "1" ] || printf ','
                first=0
                printf '{"name":"%s","result":"%s","detail":"%s"}' "$(_am_json_esc "${n}")" "$(_am_json_esc "${r}")" "$(_am_json_esc "${d}")"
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
