#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/provision/configure-addressing
# @desc:      外部入口「基域名」泛解析供给（目标机侧 payload，幂等）：
#             以机器面键 `HOST` 派生 `BASE_DOMAIN = <HOST>.nip.io`，使 `*.<基域名>`
#             解析到本机，令该机全部项目 / 分支的环境名 `<ns>.<基域名>` 无需逐条 hosts
#             记录即可解析。[禁止] 独立声明 `BASE_DOMAIN`（出现即报「已退役」）。
#             机制：dnsmasq 只监听回环 + 本机地址（不抢 systemd-resolved 的 127.0.0.53:53），
#             并把本域路由进 systemd-resolved（其余解析不受影响）。
#             缺 `HOST` 即失败退出（[禁止] 回落项目声明面或内置默认）。
#             同次写入**机器寻址清单**（机制中立的只读观测；清单缺位 / 不一致即不就绪）。
#             幂等：配置 / 清单内容一致即跳过写入与重启；重复执行结果一致。
#             依赖 payload 前置注入的 lib/addressing.lib.sh（由 am_pipe_payload 送）。
# @type:      provision（写动作；由 provision 拓扑序驱动）
# ================================================================
set -uo pipefail

# 直接调用（非子 shell）：守卫在成功时设置 ADDR_BASE_DOMAIN，供本脚本后续使用
addressing_require_base_domain || die "外部入口泛解析前置失败（原因见上）"
log "供给外部入口泛解析：*.${ADDR_BASE_DOMAIN} -> ${HOST}"

# ---- 1) dnsmasq（泛解析服务端；缺失即装，幂等）----
if ! command -v dnsmasq >/dev/null 2>&1; then
    log "安装 dnsmasq（泛解析供给依赖）"
    DEBIAN_FRONTEND=noninteractive apt-get update -qq || log "警告：apt-get update 失败，继续尝试安装"
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq dnsmasq || die "dnsmasq 安装失败（检查 apt 源 / 出网）"
fi

changed=0

# ---- 2) dnsmasq.conf 含 conf-dir（只补一次；幂等）----
if [ -f "${ADDR_DNSMASQ_CONF}" ]; then
    if addressing_confdir_include_needed "$(cat "${ADDR_DNSMASQ_CONF}")"; then
        printf '%s\n' "$(addressing_confdir_include_line)" >> "${ADDR_DNSMASQ_CONF}" \
            && { changed=1; log "已在 ${ADDR_DNSMASQ_CONF} 追加 conf-dir 含行"; }
    fi
fi

# ---- 3) 本域配置（内容一致即跳过）----
mkdir -p "$(dirname "${ADDR_CONF_FILE}")"
want="$(addressing_conf_content)"
if addressing_in_sync "${ADDR_CONF_FILE}" "${want}"; then
    log "addressing 配置已就绪（内容一致，跳过写入）：${ADDR_CONF_FILE}"
else
    printf '%s' "${want}" > "${ADDR_CONF_FILE}" || die "写入失败：${ADDR_CONF_FILE}"
    changed=1; log "已写入 ${ADDR_CONF_FILE}"
fi

# ---- 4) systemd-resolved 本域路由（内容一致即跳过）----
rchanged=0
mkdir -p "$(dirname "${ADDR_RESOLVED_FILE}")"
rwant="$(addressing_resolved_content)"
if addressing_in_sync "${ADDR_RESOLVED_FILE}" "${rwant}"; then
    log "resolved 本域路由已就绪（内容一致，跳过写入）：${ADDR_RESOLVED_FILE}"
else
    printf '%s' "${rwant}" > "${ADDR_RESOLVED_FILE}" || die "写入失败：${ADDR_RESOLVED_FILE}"
    rchanged=1; log "已写入 ${ADDR_RESOLVED_FILE}"
fi

# ---- 4.5) 机器寻址清单（与解析映射同次写入；清单是观测，不是第二份声明）----
mkdir -p "$(dirname "${ADDR_MANIFEST_FILE}")"
mwant="$(addressing_manifest_content)"
if addressing_manifest_in_sync; then
    log "寻址清单已就绪（内容一致，跳过写入）：${ADDR_MANIFEST_FILE}"
else
    printf '%s' "${mwant}" > "${ADDR_MANIFEST_FILE}" || die "写入失败：${ADDR_MANIFEST_FILE}"
    log "已写入 ${ADDR_MANIFEST_FILE}"
fi

# ---- 5) 生效（仅在内容变化时重启）----
systemctl enable dnsmasq >/dev/null 2>&1 || true
if [ "${changed}" = "1" ]; then
    systemctl restart dnsmasq || die "dnsmasq 重启失败（检查 53 端口占用）"
fi
systemctl is-active --quiet dnsmasq || { systemctl start dnsmasq || die "dnsmasq 启动失败"; }
if [ "${rchanged}" = "1" ]; then
    systemctl restart systemd-resolved 2>/dev/null || true
fi
resolvectl flush-caches 2>/dev/null || true
sleep 1

# ---- 6) 结果校验（只判结果，不判机制）----
reason="$(addressing_ready 2>&1)" || die "泛解析校验失败：${reason}"
log "外部入口泛解析就绪：*.${ADDR_BASE_DOMAIN} -> ${HOST}"
