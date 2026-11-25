#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-logging
# @desc:      配置·系统日志容量策略：为 journald 写容量上限（自管理收敛），与既有
#             buildkit GC 策略对称（「无界增长对象 → 供给期策略 + 显式回收兜底」）。
#             幂等：内容一致即跳过写入。目标侧 payload：由 provision 注入（前置 lib/baseline.env）。
#             [禁止] 直删 /var/log/journal（回收经组件原语 journalctl --vacuum-*）。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

JOURNAL_MAX_USE="${JOURNAL_MAX_USE:?缺 JOURNAL_MAX_USE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
conf="/etc/systemd/journald.conf.d/99-andops.conf"

command -v systemctl >/dev/null || die "缺少 systemd"
mkdir -p /etc/systemd/journald.conf.d

want="$(printf '# 由 and-machine-provision 写入：系统日志容量自管理\n[Journal]\nSystemMaxUse=%s\n' "${JOURNAL_MAX_USE}")"
if [ -f "${conf}" ] && [ "$(cat "${conf}")" = "${want}" ]; then
    log "[configure-logging] journald 容量策略已就绪（内容一致，跳过写入）"
else
    printf '%s\n' "${want}" > "${conf}"
    log "[configure-logging] 已写入 ${conf}（SystemMaxUse=${JOURNAL_MAX_USE}）"
fi

systemctl restart systemd-journald 2>/dev/null || true
if command -v journalctl >/dev/null 2>&1; then
    log "[configure-logging] $(journalctl --disk-usage 2>/dev/null | head -1)"
fi
