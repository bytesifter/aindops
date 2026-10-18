#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/addressing
# @desc:      外部入口泛解析供给单元测试（离线，不需目标机）：
#               (1) 基域名缺声明 -> 守卫非零且原因含键名，且**不回落**内置默认；
#               (2) 就绪判定只看**配置内容**；解析失败不改变就绪结论（advisory）；
#               (3) 幂等：配置生成确定、内容一致即跳过写、conf-dir 含行只补一次；
#               (4) 解析判定按 getent 结果与本机地址比对（getent 以函数桩替换）
#               (5) 自指一致性：地址型基域名编码的地址 [必须] 等于 HOST（失配即不就绪）。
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
export HOST

echo "(1) 基域名缺声明：守卫非零 + 原因含键名 + 不回落"
unset BASE_DOMAIN
t "缺声明 -> 守卫非零" "1" "$(rc_of addressing_require_base_domain)"
t "缺声明 -> 原因含键名" "1" "$( addressing_require_base_domain 2>&1 | grep -c 'BASE_DOMAIN' )"
t "缺声明 -> 不回落（配置内容为空）" "" "$(addressing_conf_content)"
t "缺声明 -> resolved 内容为空" "" "$(addressing_resolved_content)"
t "缺声明 -> 就绪判定非零" "1" "$(rc_of addressing_ready)"
t "缺声明 -> 映射内容为空" "" "$(addressing_mapping_content)"

BASE_DOMAIN="bad_domain"; export BASE_DOMAIN
t "非法字符 -> 守卫非零" "1" "$(rc_of addressing_require_base_domain)"
BASE_DOMAIN=".m101.lo"; export BASE_DOMAIN
t "以点开头 -> 守卫非零" "1" "$(rc_of addressing_require_base_domain)"
BASE_DOMAIN="m101..lo"; export BASE_DOMAIN
t "连续点 -> 守卫非零" "1" "$(rc_of addressing_require_base_domain)"
BASE_DOMAIN="m101.lo"; export BASE_DOMAIN
t "合法 -> 守卫放行" "0" "$(rc_of addressing_require_base_domain)"

echo "(2) 就绪判定：配置内容在界内，解析结果只作 advisory"
TMP="$(mktemp -d)"
ADDR_CONF_FILE="${TMP}/99-andops-addressing.conf"
printf 'address=/%s/%s\n' "${BASE_DOMAIN}" "${HOST}" > "${ADDR_CONF_FILE}"
t "配置含映射行 -> 配置判定通过" "0" "$(rc_of addressing_config_in_place)"
addressing_resolve_hosts() { printf '10.0.0.9  probe.m101.lo\n'; }   # 桩：解析到别的地址
t "配置对 + 解析到非本机 -> 就绪仍通过" "0" "$(rc_of addressing_ready)"
t "配置对 + 解析到非本机 -> advisory 含未命中" "1" "$( addressing_ready_advisory 2>&1 | grep -c 'advisory.*未解析' )"
addressing_resolve_hosts() { return 2; }                             # 桩：NXDOMAIN
t "配置对 + 不可解析 -> 就绪仍通过" "0" "$(rc_of addressing_ready)"
addressing_resolve_hosts() { printf '192.168.56.101  probe.m101.lo\n'; }
t "配置对 + 解析到本机 -> 就绪通过" "0" "$(rc_of addressing_ready)"
t "配置对 + 解析到本机 -> advisory 含命中" "1" "$( addressing_ready_advisory 2>&1 | grep -c 'advisory.*解析到本机' )"
rm -f "${ADDR_CONF_FILE}"
t "配置缺 -> 就绪非零" "1" "$(rc_of addressing_ready)"
t "配置缺 -> 原因含缺映射行" "1" "$( addressing_ready 2>&1 | grep -c '缺映射行' )"
rm -rf "${TMP}"

echo "(3) 幂等：配置确定 + 内容一致即跳过 + 含行只补一次"
c1="$(addressing_conf_content)"; c2="$(addressing_conf_content)"
t "配置生成确定（两次一致）" "${c1}" "${c2}"
t "含泛解析行" "1" "$( printf '%s\n' "${c1}" | grep -c '^address=/m101\.lo/192\.168\.56\.101$' )"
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
t "resolved 路由本域到回环" "1" "$( printf '%s\n' "${r1}" | grep -c '^Domains=~m101\.lo$' )"
rm -rf "${TMP}"

echo "(4) 探针名与映射行"
t "探针名形态" "${ADDR_PROBE_HOST}.m101.lo" "$(addressing_probe_name)"
t "映射行含泛名与本机地址" "1" "$(addressing_mapping_content | grep -c "^address=/${BASE_DOMAIN}/${HOST}\$")"

echo "(5) 自指一致性：地址型基域名编码的地址须等于 HOST"
BASE_DOMAIN="192.168.56.101.nip.io"; HOST="192.168.56.101"; export BASE_DOMAIN HOST
t "地址型基域名与 HOST 一致 -> 放行" "0" "$(rc_of addressing_require_base_domain)"

BASE_DOMAIN="192.168.56.101.nip.io"; HOST="192.168.56.102"; export BASE_DOMAIN HOST
out="$(addressing_ready 2>&1)"; rc=$?
t "失配 -> 非零 + 原因含两值 + 不降级 advisory" "1|1|1|0" \
    "$( printf '%s|%s|%s|%s' "${rc}" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.101\.nip\.io' )" \
        "$( printf '%s\n' "${out}" | grep -c '192\.168\.56\.102' )" \
        "$( printf '%s\n' "${out}" | grep -c 'advisory' )" )"

echo
printf 'addressing.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
