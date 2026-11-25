#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/lib/netprep
# @desc:      目标机网络预处理：DNS 自愈——机器 DNS 不可解析时**持久化**注入声明面
#             `DNS_SERVERS`（独立 netplan 文件声明 nameservers + `dhcp4-overrides.use-dns: false`
#             压制 DHCP 下发的 DNS；无 netplan 退化 networkd drop-in；两者皆无退化运行时
#             `resolvectl` 并警告）。保持"先探测、不可解析才注入、
#             幂等"语义：目标文件与期望一致即跳过写入；可解析时不改机器既有 DNS。
#             参考实现把这段埋在 configure-buildkit，但 prepare 段就要出网，
#             故独立成库、由需要出网的 payload 显式调用。定义函数、不执行动作。
#             经 am_pipe_payload 前置注入（与 baseline.env / teardown.lib.sh 同流）。
# @type:      lib
# ================================================================

# 声明面键 `DNS_SERVERS` 优先（由 common.sh 导出并经 payload env 前缀传入）；
# NETPREP_DNS_FALLBACK 保留为**实现内**兜底默认（非声明面契约，可覆盖）。
NETPREP_DNS_FALLBACK="${NETPREP_DNS_FALLBACK:?缺 NETPREP_DNS_FALLBACK：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
NETPREP_PROBE_DOMAIN="${NETPREP_PROBE_DOMAIN:?缺 NETPREP_PROBE_DOMAIN：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DNS_SERVERS="${DNS_SERVERS:-${NETPREP_DNS_FALLBACK}}"

# 持久化落点（独立文件；不改 subiquity 生成的既有 netplan 文件，见 change design D1）
NETPREP_NETPLAN_FILE="${NETPREP_NETPLAN_FILE:?缺 NETPREP_NETPLAN_FILE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

netprep_resolvable() { timeout 8 getent hosts "${NETPREP_PROBE_DOMAIN}" >/dev/null 2>&1; }

netprep_default_dev() {
    local dev
    dev="$(ip route show default 2>/dev/null | awk '{print $5; exit}')"
    [ -n "${dev}" ] || dev="$(ls /sys/class/net | grep -v '^lo$' | head -1)"
    printf '%s' "${dev}"
}

# 期望的 netplan 内容：独立文件、只声明该网卡的 nameservers（不碰地址/路由）
netprep_netplan_content() { # $1=dev
    printf '# 由 and-machine-provision netprep 持久化注入（DNS 自愈）；请勿手工编辑\nnetwork:\n  version: 2\n  ethernets:\n    %s:\n      dhcp4-overrides:\n        use-dns: false\n      dhcp6-overrides:\n        use-dns: false\n      nameservers:\n        addresses: [%s]\n' \
        "$1" "$(printf '%s' "${DNS_SERVERS}" | sed 's/[[:space:]]\+/, /g')"
}

# 持久化·优先：独立 netplan 文件。成功（含"内容一致跳过"）返回 0；不可用/失败返回 1。
netprep_persist_netplan() { # $1=dev
    command -v netplan >/dev/null 2>&1 || return 1
    [ -d /etc/netplan ] || return 1
    local dev="$1" want
    want="$(netprep_netplan_content "${dev}")"
    if [ -f "${NETPREP_NETPLAN_FILE}" ] && [ "$(cat "${NETPREP_NETPLAN_FILE}")" = "${want}" ]; then
        printf '[netprep] netplan 已就绪（内容一致，跳过写入）\n'
        return 0
    fi
    ( umask 077; printf '%s\n' "${want}" > "${NETPREP_NETPLAN_FILE}" ) || return 1
    if netplan apply 2>/dev/null; then
        printf '[netprep] 已写入并应用 netplan：%s（nameservers=%s）\n' "${NETPREP_NETPLAN_FILE}" "${DNS_SERVERS}"
        return 0
    fi
    printf '[netprep] 警告：netplan apply 失败，回滚 %s\n' "${NETPREP_NETPLAN_FILE}" >&2
    rm -f "${NETPREP_NETPLAN_FILE}"
    netplan apply 2>/dev/null || true
    return 1
}

# 持久化·兜底：networkd drop-in（挂在既有 *.network 文件下；UseDNS=no 压制 DHCP 下发的 DNS；无则返回 1）
netprep_persist_networkd() { # $1=dev
    [ -d /etc/systemd/network ] || return 1
    local dev="$1" base want f
    base="$(ls /etc/systemd/network/*.network 2>/dev/null | head -1)"
    [ -n "${base}" ] || return 1
    f="${base}.d/99-andops-dns.conf"
    want="$(printf '[Network]\nDNS=%s\n\n[DHCPv4]\nUseDNS=no\n\n[DHCPv6]\nUseDNS=no\n' "${DNS_SERVERS}")"
    if [ -f "${f}" ] && [ "$(cat "${f}")" = "${want}" ]; then
        printf '[netprep] networkd drop-in 已就绪（内容一致，跳过写入）\n'
        return 0
    fi
    mkdir -p "${base}.d" || return 1
    printf '%s\n' "${want}" > "${f}" || return 1
    systemctl restart systemd-networkd 2>/dev/null || true
    printf '[netprep] 已写入 networkd drop-in：%s（DNS=%s）\n' "${f}" "${DNS_SERVERS}"
    return 0
}

netprep_heal_dns() {
    if ! command -v resolvectl >/dev/null 2>&1 \
       && ! command -v systemd-resolve >/dev/null 2>&1 \
       && ! command -v netplan >/dev/null 2>&1; then
        printf '[netprep] 无 systemd-resolved / netplan，跳过 DNS 自愈\n'
        return 0
    fi
    if netprep_resolvable; then
        printf '[netprep] DNS 正常（%s 可解析）\n' "${NETPREP_PROBE_DOMAIN}"
        return 0
    fi
    local dev
    dev="$(netprep_default_dev)"
    printf '[netprep] DNS 不可解析（%s），持久化注入 %s ...\n' "${NETPREP_PROBE_DOMAIN}" "${DNS_SERVERS}"
    if netprep_persist_netplan "${dev}" || netprep_persist_networkd "${dev}"; then
        # 持久配置已应用：清除该网卡上可能存在的陈旧运行时 per-link override（resolvectl dns），
        # 否则它会在 netplan apply 后继续遮盖持久配置（真实故障为 DHCP 层，无此 override；这里做健壮性兜底）。
        resolvectl revert "${dev}" 2>/dev/null || true
    else
        printf '[netprep] 警告：无 netplan / networkd，退化运行时注入（非持久）\n' >&2
        # shellcheck disable=SC2086
        resolvectl dns "${dev}" ${DNS_SERVERS} 2>/dev/null \
            || systemd-resolve --set-dns="${DNS_SERVERS%% *}" --interface="${dev}" 2>/dev/null || true
    fi
    resolvectl flush-caches 2>/dev/null || true
    sleep 2
    if netprep_resolvable; then
        printf '[netprep] DNS 自愈生效\n'
    else
        printf '[netprep] 警告：DNS 自愈后仍无法解析 %s（检查网络/代理）\n' "${NETPREP_PROBE_DOMAIN}"
    fi
}
