#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/lib/addressing
# @desc:      外部入口「基域名」派生与泛解析：**由机器面键 `HOST` 派生**
#             `BASE_DOMAIN = <HOST>.nip.io`（[禁止] 独立声明 `BASE_DOMAIN`），
#             并生成解析配置内容、"内容一致即跳过"幂等判据、**配置内容**就绪判定、
#             机器寻址清单（机制中立的只读观测），以及不参与退出码的解析 advisory。
#             声明守卫：缺 `HOST` 即不就绪；出现 `BASE_DOMAIN` 键即报「已退役」。
#             清单缺位 / 与派生值 / 与解析映射不一致 → 就绪判定非零（fail-closed）。
#             语义：`*.<基域名>` -> 本机地址（`HOST`），使该机全部项目与分支的
#             环境名 `<ns>.<基域名>` 在配置层可按名寻址。
#             保障边界：配置在界内、解析结果在界外（见 norms/flow/AGENTS-deploy.md §1.1）。
#             定义函数、不执行动作；经 am_pipe_payload 前置注入（与 netprep 同流）。
# @type:      lib
# ================================================================

# ---- 落点与常量（可被环境覆盖，便于测试）----
ADDR_PROBE_HOST="${ADDR_PROBE_HOST:-andops-probe}"
ADDR_CONF_FILE="${ADDR_CONF_FILE:-/etc/dnsmasq.d/99-andops-addressing.conf}"
ADDR_DNSMASQ_CONF="${ADDR_DNSMASQ_CONF:-/etc/dnsmasq.conf}"
ADDR_RESOLVED_FILE="${ADDR_RESOLVED_FILE:-/etc/systemd/resolved.conf.d/99-andops-addressing.conf}"
ADDR_MANIFEST_FILE="${ADDR_MANIFEST_FILE:-/etc/andops/addressing.json}"
ADDR_MANIFEST_SCHEMA_VERSION="${ADDR_MANIFEST_SCHEMA_VERSION:-1}"
ADDR_CONFDIR_LINE='conf-dir=/etc/dnsmasq.d/,*.conf'
ADDR_CONFDIR_MATCH='^[[:space:]]*conf-dir=/etc/dnsmasq\.d/,\*\.conf'

# ---- 派生（唯一实现）：基域名 = <HOST>.nip.io ----
addressing_derive_base_domain() { printf '%s.nip.io' "${HOST:-}"; }

# ---- 声明守卫：`BASE_DOMAIN` 已退役；`HOST` 必填；派生并校验合法 ----
# 成功时设置 `ADDR_BASE_DOMAIN`（供同 shell 的后续函数使用；调用方 [禁止] 在子 shell 里调用后再读它）。
addressing_require_base_domain() {
    if [ -n "${BASE_DOMAIN:-}" ]; then
        printf '[addressing] BASE_DOMAIN 已退役：基域名由 HOST 派生（= <HOST>.nip.io），请删除机器面该键\n' >&2
        ADDR_BASE_DOMAIN=""
        return 1
    fi
    if [ -z "${HOST:-}" ]; then
        printf '[addressing] 缺机器面键 HOST：基域名由 HOST 派生，无 HOST 即无法派生；[禁止] 回落项目声明面或内置默认\n' >&2
        ADDR_BASE_DOMAIN=""
        return 1
    fi
    ADDR_BASE_DOMAIN="$(addressing_derive_base_domain)"
    case "${ADDR_BASE_DOMAIN}" in
        *[!a-z0-9.-]*|.*|*.|*..*)
            printf '[addressing] 派生基域名非法：%s（由 HOST=%s 派生；只允许小写字母 / 数字 / 点 / 连字符）\n' \
                "${ADDR_BASE_DOMAIN}" "${HOST}" >&2
            ADDR_BASE_DOMAIN=""
            return 1 ;;
    esac
    return 0
}

# ---- 内容生成（未派生即输出空，保证"不回落"）----
addressing_mapping_content() {
    [ -n "${ADDR_BASE_DOMAIN:-}" ] && [ -n "${HOST:-}" ] || return 0
    printf 'address=/%s/%s\n' "${ADDR_BASE_DOMAIN}" "${HOST}"
}

# dnsmasq 本域配置：只监听回环与本机地址（不抢 systemd-resolved 的 127.0.0.53:53）
addressing_conf_content() {
    [ -n "${ADDR_BASE_DOMAIN:-}" ] && [ -n "${HOST:-}" ] || return 0
    printf '# 由 aind-machine-provision addressing 供给（外部入口泛解析）；请勿手工编辑\n'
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
    [ -n "${ADDR_BASE_DOMAIN:-}" ] || return 0
    printf '# 由 aind-machine-provision addressing 供给（本域路由到本机泛解析）；请勿手工编辑\n'
    printf '[Resolve]\n'
    printf 'DNS=127.0.0.1\n'
    printf 'Domains=~%s\n' "${ADDR_BASE_DOMAIN}"
}

# ---- 机器寻址清单（机制中立；与解析配置同次写入；不是第二份声明）----
addressing_manifest_content() {
    [ -n "${ADDR_BASE_DOMAIN:-}" ] && [ -n "${HOST:-}" ] || return 0
    printf '{\n  "schema_version": %s,\n  "host": "%s",\n  "base_domain": "%s"\n}\n' \
        "${ADDR_MANIFEST_SCHEMA_VERSION}" "${HOST}" "${ADDR_BASE_DOMAIN}"
}

# 读取清单字段（字符串字段）；缺失 / 无该字段 -> 空
addressing_manifest_field() { # $1=字段名
    [ -f "${ADDR_MANIFEST_FILE}" ] || return 1
    sed -n "s/.*\"$1\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p" "${ADDR_MANIFEST_FILE}" | head -n1
}

# 清单内容是否与期望逐字一致（幂等写判据）
addressing_manifest_in_sync() {
    addressing_manifest_content >/dev/null || return 1
    [ -f "${ADDR_MANIFEST_FILE}" ] || return 1
    [ "$(cat "${ADDR_MANIFEST_FILE}")" = "$(addressing_manifest_content)" ]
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

addressing_probe_name() { printf '%s.%s' "${ADDR_PROBE_HOST}" "${ADDR_BASE_DOMAIN:-}"; }

# 解析原语（独立函数：测试可整体替换为桩）
addressing_resolve_hosts() { # $1=名
    timeout 8 getent hosts "$1" 2>/dev/null
}

# 本机侧判定：探针名可解析且解析到本机地址
addressing_probe_resolves() {
    local out ip
    [ -n "${ADDR_BASE_DOMAIN:-}" ] || return 1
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

# 解析配置里实际写入的基域名（清单与映射同源性判据）
addressing_config_base_domain() {
    [ -f "${ADDR_CONF_FILE}" ] || return 1
    sed -n 's/^address=\/\([^/]*\)\/.*$/\1/p' "${ADDR_CONF_FILE}" | head -n1
}

# 清单核对（fail-closed）：存在 且 host=HOST 且 base_domain=派生值 且 与解析映射一致
addressing_manifest_ready() {
    local derived mhost mbd conf_bd
    derived="$(addressing_derive_base_domain)"
    if [ ! -f "${ADDR_MANIFEST_FILE}" ]; then
        printf '[addressing] 寻址清单缺位：%s（机器未重新供给；清单缺位按不就绪处理）\n' "${ADDR_MANIFEST_FILE}" >&2
        return 1
    fi
    mhost="$(addressing_manifest_field host)"
    mbd="$(addressing_manifest_field base_domain)"
    if [ -z "${mhost}" ] || [ -z "${mbd}" ]; then
        printf '[addressing] 寻址清单缺字段：%s（需要 host / base_domain）\n' "${ADDR_MANIFEST_FILE}" >&2
        return 1
    fi
    if [ "${mhost}" != "${HOST}" ]; then
        printf '[addressing] 寻址清单主机不一致：清单 host=%s，机器面 HOST=%s\n' "${mhost}" "${HOST}" >&2
        return 1
    fi
    if [ "${mbd}" != "${derived}" ]; then
        printf '[addressing] 寻址清单与派生值不一致：清单 base_domain=%s，派生=%s（HOST=%s）\n' \
            "${mbd}" "${derived}" "${HOST}" >&2
        return 1
    fi
    conf_bd="$(addressing_config_base_domain)"
    if [ "${conf_bd}" != "${mbd}" ]; then
        printf '[addressing] 寻址清单与解析映射不一致：清单 base_domain=%s，映射=%s\n' \
            "${mbd}" "${conf_bd:-缺}" >&2
        return 1
    fi
    return 0
}

# advisory：解析探测（DNS / 网络属基础设施结果，[禁止] 改变就绪结论）
addressing_ready_advisory() {
    [ -n "${ADDR_BASE_DOMAIN:-}" ] || return 0
    if addressing_probe_resolves; then
        printf '[addressing] advisory: %s 解析到本机地址 %s\n' "$(addressing_probe_name)" "${HOST:-}"
    else
        printf '[addressing] advisory: %s 未解析到本机地址 %s（DNS / 网络属基础设施结果，不影响就绪）\n' \
            "$(addressing_probe_name)" "${HOST:-}"
    fi
    return 0
}

# 就绪读面：派生成功 且 泛解析**配置内容**就位 且 寻址清单一致；否则非零 + 可读原因
addressing_ready() {
    addressing_require_base_domain || return 1
    if ! addressing_config_in_place; then
        printf '[addressing] 泛解析配置未就位：%s 缺映射行 %s\n' "${ADDR_CONF_FILE}" "$(addressing_mapping_content)" >&2
        return 1
    fi
    addressing_manifest_ready || return 1
    return 0
}
