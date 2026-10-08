#!/usr/bin/env bash
# ================================================================
# @component: and-machine/lib/netprep
# @desc:      目标机网络预处理：systemd-resolved DNS 自愈——机器 DNS 不可解析时注入可达的
#             公共 DNS（参考实现把这段埋在 configure-buildkit，但 prepare 段就要出网，
#             故独立成库、由需要出网的 payload 显式调用）。定义函数、不执行动作。
#             经 am_pipe_payload 前置注入（与 baseline.env / teardown.lib.sh 同流）。
# @type:      lib
# ================================================================

NETPREP_DNS_FALLBACK="${NETPREP_DNS_FALLBACK:-223.5.5.5 119.29.29.29}"
NETPREP_PROBE_DOMAIN="${NETPREP_PROBE_DOMAIN:-mirrors.aliyun.com}"

netprep_heal_dns() {
    if ! command -v resolvectl >/dev/null 2>&1 && ! command -v systemd-resolve >/dev/null 2>&1; then
        printf '[netprep] 无 systemd-resolved，跳过 DNS 自愈\n'
        return 0
    fi
    if timeout 8 getent hosts "${NETPREP_PROBE_DOMAIN}" >/dev/null 2>&1; then
        printf '[netprep] DNS 正常（%s 可解析）\n' "${NETPREP_PROBE_DOMAIN}"
        return 0
    fi
    printf '[netprep] DNS 不可解析，注入公共 DNS %s ...\n' "${NETPREP_DNS_FALLBACK}"
    local dev
    dev="$(ip route show default 2>/dev/null | awk '{print $5; exit}')"
    [ -n "${dev}" ] || dev="$(ls /sys/class/net | grep -v '^lo$' | head -1)"
    # shellcheck disable=SC2086
    resolvectl dns "${dev}" ${NETPREP_DNS_FALLBACK} 2>/dev/null \
        || systemd-resolve --set-dns="${NETPREP_DNS_FALLBACK%% *}" --interface="${dev}" 2>/dev/null || true
    resolvectl flush-caches 2>/dev/null || true
    sleep 2
    if timeout 8 getent hosts "${NETPREP_PROBE_DOMAIN}" >/dev/null 2>&1; then
        printf '[netprep] DNS 自愈生效\n'
    else
        printf '[netprep] 警告：DNS 自愈后仍无法解析 %s（检查网络/代理）\n' "${NETPREP_PROBE_DOMAIN}"
    fi
}
