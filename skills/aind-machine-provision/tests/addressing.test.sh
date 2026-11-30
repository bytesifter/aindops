#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/addressing
# @desc:      外部入口基域名派生 / 泛解析 / 寻址清单单元测试（离线，不需目标机）：
#               (1) 派生守卫：缺 HOST -> 非零且原因含键名；出现 BASE_DOMAIN -> 非零且报「已退役」；
#                   正常 -> 派生 `<HOST>.nip.io`，不回落内置默认；
#               (2) 就绪判定只看**配置内容**；解析失败不改变就绪结论（advisory）；
#               (3) 寻址清单：内容确定、幂等判据、缺位 fail-closed、与派生值 / 映射不一致均非零；
#               (4) 幂等：配置与清单生成确定、内容一致即跳过写、conf-dir 含行只补一次；
#               (5) 解析判定按 getent 结果与本机地址比对（getent 以函数桩替换）。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../scripts/lib/addressing.lib.sh
. "${HERE}/../scripts/lib/addressing.lib.sh"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
rc_of() { "$@" >/dev/null 2>&1; printf '%s' "$?"; }

HOST="192.168.56.101"
unset BASE_DOMAIN ADDR_BASE_DOMAIN
export HOST

echo "(1) 派生守卫：HOST 必填、BASE_DOMAIN 已退役、正常派生不回落"
t "缺 HOST -> 守卫非零" "1" "$(HOST= rc_of addressing_require_base_domain)"
t "缺 HOST -> 原因含键名" "1" "$(HOST= addressing_require_base_domain 2>&1 | grep -c 'HOST')"
t "缺 HOST -> 配置内容为空" "" "$(HOST= ADDR_BASE_DOMAIN= addressing_conf_content)"

BASE_DOMAIN="m101.lo"; export BASE_DOMAIN
t "出现 BASE_DOMAIN -> 守卫非零" "1" "$(rc_of addressing_require_base_domain)"
t "出现 BASE_DOMAIN -> 原因含「已退役」" "1" "$( addressing_require_base_domain 2>&1 | grep -c '已退役' )"
t "出现 BASE_DOMAIN -> 原因含键名" "1" "$( addressing_require_base_domain 2>&1 | grep -c 'BASE_DOMAIN' )"
unset BASE_DOMAIN

t "正常派生 -> 守卫放行" "0" "$(rc_of addressing_require_base_domain)"
addressing_require_base_domain                 # 同 shell 设置 ADDR_BASE_DOMAIN
t "派生值 = <HOST>.nip.io" "192.168.56.101.nip.io" "${ADDR_BASE_DOMAIN}"
t "映射行含派生域与本机地址" "address=/192.168.56.101.nip.io/192.168.56.101" "$(addressing_mapping_content)"
t "探针名形态" "andops-probe.192.168.56.101.nip.io" "$(addressing_probe_name)"

echo "(2) 就绪判定：配置内容在界内，解析结果只作 advisory"
TMP="$(mktemp -d)"
ADDR_CONF_FILE="${TMP}/99-andops-addressing.conf"
ADDR_MANIFEST_FILE="${TMP}/addressing.json"
addressing_require_base_domain
printf '%s' "$(addressing_conf_content)" > "${ADDR_CONF_FILE}"
printf '%s' "$(addressing_manifest_content)" > "${ADDR_MANIFEST_FILE}"

t "配置 + 清单一致 -> 配置判定通过" "0" "$(rc_of addressing_config_in_place)"
t "配置 + 清单一致 -> 就绪通过" "0" "$(rc_of addressing_ready)"
addressing_resolve_hosts() { printf '10.0.0.9  probe.192.168.56.101.nip.io\n'; }   # 桩：解析到别的地址
t "配置对 + 解析到非本机 -> 就绪仍通过" "0" "$(rc_of addressing_ready)"
t "配置对 + 解析到非本机 -> advisory 含未命中" "1" "$( addressing_ready_advisory 2>&1 | grep -c 'advisory.*未解析' )"
addressing_resolve_hosts() { return 2; }                                             # 桩：NXDOMAIN
t "配置对 + 不可解析 -> 就绪仍通过" "0" "$(rc_of addressing_ready)"
addressing_resolve_hosts() { printf '192.168.56.101  probe.192.168.56.101.nip.io\n'; }
t "配置对 + 解析到本机 -> 就绪通过" "0" "$(rc_of addressing_ready)"
t "配置对 + 解析到本机 -> advisory 含命中" "1" "$( addressing_ready_advisory 2>&1 | grep -c 'advisory.*解析到本机' )"

echo "(3) 寻址清单：确定、幂等、缺位 fail-closed、不一致非零"
m="$(addressing_manifest_content)"
t "清单含 host" "1" "$( printf '%s\n' "${m}" | grep -c '"host": "192.168.56.101"' )"
t "清单含 base_domain" "1" "$( printf '%s\n' "${m}" | grep -c '"base_domain": "192.168.56.101.nip.io"' )"
t "清单内容确定（两次一致）" "${m}" "$(addressing_manifest_content)"
t "清单内容一致 -> 跳过写" "0" "$(rc_of addressing_manifest_in_sync)"
printf '{}\n' > "${ADDR_MANIFEST_FILE}"
t "清单内容不同 -> 需写" "1" "$(rc_of addressing_manifest_in_sync)"
rm -f "${ADDR_MANIFEST_FILE}"
t "清单缺位 -> 就绪非零" "1" "$(rc_of addressing_ready)"
t "清单缺位 -> 原因含「缺位」" "1" "$( addressing_ready 2>&1 | grep -c '缺位' )"

printf '{\n  "schema_version": 1,\n  "host": "192.168.56.101",\n  "base_domain": "m101.lo"\n}\n' > "${ADDR_MANIFEST_FILE}"
out="$(addressing_ready 2>&1)"; rc=$?
t "清单与派生值不一致 -> 非零 + 两值" "1|1|1" \
    "$( printf '%s|%s|%s' "${rc}" \
        "$( printf '%s\n' "${out}" | grep -c 'm101\.lo' )" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.101\.nip\.io' )" )"

printf '{\n  "schema_version": 1,\n  "host": "192.168.56.102",\n  "base_domain": "192.168.56.101.nip.io"\n}\n' > "${ADDR_MANIFEST_FILE}"
out="$(addressing_ready 2>&1)"; rc=$?
t "清单主机不一致 -> 非零 + 两值" "1|1|1" \
    "$( printf '%s|%s|%s' "${rc}" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.102' )" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.101' )" )"

printf 'address=/other.example/192.168.56.101\n' > "${ADDR_CONF_FILE}"
printf '%s' "$(addressing_manifest_content)" > "${ADDR_MANIFEST_FILE}"
out="$(addressing_manifest_ready 2>&1)"; rc=$?
t "清单与解析映射不一致 -> 非零 + 两值" "1|1|1" \
    "$( printf '%s|%s|%s' "${rc}" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.101\.nip\.io' )" \
        "$( printf '%s\n' "${out}" | grep -c 'other\.example' )" )"

printf '%s' "$(addressing_conf_content)" > "${ADDR_CONF_FILE}"
printf '%s' "$(addressing_manifest_content)" > "${ADDR_MANIFEST_FILE}"
t "配置 + 清单恢复一致 -> 就绪通过" "0" "$(rc_of addressing_ready)"
rm -f "${ADDR_CONF_FILE}"
t "配置缺 -> 就绪非零" "1" "$(rc_of addressing_ready)"
t "配置缺 -> 原因含未就位" "1" "$( addressing_ready 2>&1 | grep -c '未就位' )"
rm -rf "${TMP}"

echo "(4) 幂等：配置确定 + 内容一致即跳过 + 含行只补一次"
c1="$(addressing_conf_content)"; c2="$(addressing_conf_content)"
t "配置生成确定（两次一致）" "${c1}" "${c2}"
t "含泛解析行" "1" "$( printf '%s\n' "${c1}" | grep -c '^address=/192\.168\.56\.101\.nip\.io/192\.168\.56\.101$' )"
t "监听本机地址与回环" "1" "$( printf '%s\n' "${c1}" | grep -c '^listen-address=127\.0\.0\.1,192\.168\.56\.101$' )"
TMP="$(mktemp -d)"
printf '%s\n' "${c1}" > "${TMP}/conf"
t "内容一致 -> 跳过写" "0" "$(rc_of addressing_in_sync "${TMP}/conf" "${c1}")"
printf 'x\n' > "${TMP}/conf"
t "内容不同 -> 需写" "1" "$(rc_of addressing_in_sync "${TMP}/conf" "${c1}")"
t "文件不存在 -> 需写" "1" "$(rc_of addressing_in_sync "${TMP}/nope" "${c1}")"
t "含 conf-dir -> 不需追加" "1" "$(rc_of addressing_confdir_include_needed 'conf-dir=/etc/dnsmasq.d/,*.conf')"
t "缺含行 -> 需追加" "0" "$(rc_of addressing_confdir_include_needed 'port=53')"
t "含行形态确定" "conf-dir=/etc/dnsmasq.d/,*.conf" "$(addressing_confdir_include_line)"
r1="$(addressing_resolved_content)"; r2="$(addressing_resolved_content)"
t "resolved 内容确定（两次一致）" "${r1}" "${r2}"
t "resolved 路由本域到回环" "1" "$( printf '%s\n' "${r1}" | grep -c '^Domains=~192\.168\.56\.101\.nip\.io$' )"
rm -rf "${TMP}"

echo
printf 'addressing.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
