#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/lib/addressing
# @desc:      外部入口「基域名」泛解析：**机器面**键 `BASE_DOMAIN` 的声明守卫、
#             解析配置内容生成、"内容一致即跳过"幂等判据、**配置内容**就绪判定，
#             以及不参与退出码的解析 advisory。
#             声明守卫含**自指一致性**：基域名若编码机器地址（如 <HOST>.nip.io），
#             所编码地址 [必须] 等于 `HOST`（规则见 norms/AGENTS-deploy.md §4.1）。
#             语义：`*.<BASE_DOMAIN>` -> 本机地址（`HOST`），使该机全部项目与分支的
#             环境名 `<ns>.<基域名>` 在配置层可按名寻址。
#             保障边界：配置在界内、解析结果在界外（见 norms/AGENTS-deploy.md §1.1）。
#             缺 `BASE_DOMAIN` 即**不就绪**，[禁止] 回落项目声明面
#             （`deploy/envs/`）或内置默认（见 norms/AGENTS-deploy.md §四「外部入口」）。
#             定义函数、不执行动作；经 am_pipe_payload 前置注入（与 netprep 同流）。
# @type:      lib
# ================================================================

# ---- 落点与常量（可被环境覆盖，便于测试）----
ADDR_PROBE_HOST="${ADDR_PROBE_HOST:-andops-probe}"
ADDR_CONF_FILE="${ADDR_CONF_FILE:-/etc/dnsmasq.d/99-andops-addressing.conf}"
ADDR_DNSMASQ_CONF="${ADDR_DNSMASQ_CONF:-/etc/dnsmasq.conf}"
ADDR_RESOLVED_FILE="${ADDR_RESOLVED_FILE:-/etc/systemd/resolved.conf.d/99-andops-addressing.conf}"
ADDR_CONFDIR_LINE='conf-dir=/etc/dnsmasq.d/,*.conf'
ADDR_CONFDIR_MATCH='^[[:space:]]*conf-dir=/etc/dnsmasq\.d/,\*\.conf'

# ---- 自指一致性：基域名若编码了目标机地址（以点分 IPv4 打头）-> 输出该地址；未编码 -> 空 ----
addressing_bound_address() { # $1=基域名
    printf '%s\n' "${1:-}" | grep -qE '^([0-9]{1,3}\.){3}[0-9]{1,3}(\.|$)' || return 0
    printf '%s\n' "${1:-}" | sed -E 's/^(([0-9]{1,3}\.){3}[0-9]{1,3})(\.|$).*/\1/'
}

# ---- 声明守卫：基域名存在且合法；缺失即非零并给可操作原因（[禁止] 回落）----
addressing_require_base_domain() {
    if [ -z "${BASE_DOMAIN:-}" ]; then
        printf '[addressing] 缺机器面键 BASE_DOMAIN（基域名）：无法供给外部入口泛解析；[禁止] 回落项目声明面或内置默认\n' >&2
        return 1
    fi
    case "${BASE_DOMAIN}" in
        *[!a-z0-9.-]*|.*|*.|*..*)
            printf '[addressing] BASE_DOMAIN 非法：%s（只允许小写字母 / 数字 / 点 / 连字符，且不以点起止、无连续点）\n' "${BASE_DOMAIN}" >&2
            return 1 ;;
    esac
    local bound
    bound="$(addressing_bound_address "${BASE_DOMAIN}")"
    if [ -n "${bound}" ] && [ -n "${HOST:-}" ] && [ "${bound}" != "${HOST}" ]; then
        printf '[addressing] 基域名自指不一致：BASE_DOMAIN=%s 编码地址 %s，HOST=%s；属声明失配，按不就绪处理\n' \
            "${BASE_DOMAIN}" "${bound}" "${HOST}" >&2
        return 1
    fi
    return 0
}

# ---- 内容生成（缺声明即输出空，保证"不回落"）----
addressing_mapping_content() {
    [ -n "${BASE_DOMAIN:-}" ] && [ -n "${HOST:-}" ] || return 0
    printf 'address=/%s/%s\n' "${BASE_DOMAIN}" "${HOST}"
}

# dnsmasq 本域配置：只监听回环与本机地址（不抢 systemd-resolved 的 127.0.0.53:53）
addressing_conf_content() {
    [ -n "${BASE_DOMAIN:-}" ] && [ -n "${HOST:-}" ] || return 0
    printf '# 由 and-machine-manage addressing 供给（外部入口泛解析）；请勿手工编辑\n'
    printf 'listen-address=127.0.0.1,%s\n' "${HOST}"
    printf 'bind-interfaces\n'
    printf 'no-hosts\n'
    printf 'no-resolv\n'
    local s
    for s in ${DNS_SERVERS:-}; do printf 'server=%s\n' "${s}"; done
    printf 'cache-size=1000\n'
    addressing_mapping_content
}

# systemd-resolved 本域路由：本域查询交给本机 dnsmasq，其余解析不受影响
addressing_resolved_content() {
    [ -n "${BASE_DOMAIN:-}" ] || return 0
    printf '# 由 and-machine-manage addressing 供给（本域路由到本机泛解析）；请勿手工编辑\n'
    printf '[Resolve]\n'
    printf 'DNS=127.0.0.1\n'
    printf 'Domains=~%s\n' "${BASE_DOMAIN}"
}

addressing_confdir_include_line() { printf '%s\n' "${ADDR_CONFDIR_LINE}"; }

# 幂等判据：dnsmasq.conf 已含 conf-dir 行 -> 1（不需追加）；否则 0（需追加）
addressing_confdir_include_needed() { # $1=现有 dnsmasq.conf 文本
    printf '%s\n' "${1:-}" | grep -qE "${ADDR_CONFDIR_MATCH}" && return 1
    return 0
}

# 幂等判据：文件存在且内容与期望逐字一致 -> 0（跳过写）
addressing_in_sync() { # $1=文件  $2=期望内容
    [ -f "$1" ] || return 1
    [ "$(cat "$1")" = "$2" ]
}

addressing_probe_name() { printf '%s.%s' "${ADDR_PROBE_HOST}" "${BASE_DOMAIN:-}"; }

# 解析原语（独立函数：测试可整体替换为桩）
addressing_resolve_hosts() { # $1=名
    timeout 8 getent hosts "$1" 2>/dev/null
}

# 本机侧判定：探针名可解析且解析到本机地址
addressing_probe_resolves() {
    local out ip
    [ -n "${BASE_DOMAIN:-}" ] || return 1
    out="$(addressing_resolve_hosts "$(addressing_probe_name)")" || return 1
    [ -n "${out}" ] || return 1
    ip="$(printf '%s\n' "${out}" | awk '{print $1; exit}')"
    [ "${ip}" = "${HOST:-}" ]
}

# 配置内容判定：映射行（address=/<基域名>/<HOST>）已落盘 -> 0；缺失 -> 1
addressing_config_in_place() {
    local expected
    expected="$(addressing_mapping_content)"
    [ -n "${expected}" ] || return 1
    [ -f "${ADDR_CONF_FILE}" ] || return 1
    grep -qxF "${expected}" "${ADDR_CONF_FILE}" 2>/dev/null
}

# advisory：解析探测（DNS / 网络属基础设施结果，[禁止] 改变就绪结论）
addressing_ready_advisory() {
    [ -n "${BASE_DOMAIN:-}" ] || return 0
    if addressing_probe_resolves; then
        printf '[addressing] advisory: %s 解析到本机地址 %s\n' "$(addressing_probe_name)" "${HOST:-}"
    else
        printf '[addressing] advisory: %s 未解析到本机地址 %s（DNS / 网络属基础设施结果，不影响就绪）\n' "$(addressing_probe_name)" "${HOST:-}"
    fi
    return 0
}

# 就绪读面：基域名已声明 且 泛解析**配置内容**就位；否则非零 + 可读原因
addressing_ready() {
    addressing_require_base_domain || return 1
    if ! addressing_config_in_place; then
        printf '[addressing] 泛解析配置未就位：%s 缺映射行 %s\n' "${ADDR_CONF_FILE}" "$(addressing_mapping_content)" >&2
        return 1
    fi
    return 0
}
