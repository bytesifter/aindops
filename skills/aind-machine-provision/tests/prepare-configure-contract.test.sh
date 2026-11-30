#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/prepare-configure-contract
# @desc:      prepare↔configure 契约守卫（确定性、离线）——防「准备段静默 + 配置段破坏性前置」回归：
#             (a) 准备段失败 [禁止] 静默：prepare-*.sh 的 am_dl 失败不得以 `|| log` / `|| { log … }`
#                 吞掉（[必须] die）；「已缓存 / 机器已具备」是合法豁免；制品清单缺条目 [必须] die。
#                 注：自带看板下载失败按既有声明属「可降级」（`if am_dl …; then … else 警告` 形态），
#                     不属吞掉，不在本断言内。
#             (b) 配置段：稳定性校验（bl_cache_has / bl_satisfied）行序 [必须] 先于其破坏性动作
#                 （mt_stop_monitor / rm -f /usr/… / rm -rf /etc|/var）。
#             负向：注入「吞失败」或「校验后置」-> 守卫 [必须] 失败。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
PREP_DIR="${AM_PCC_PREP_DIR:-${SKILL}/scripts/provision}"
CFG="${AM_PCC_CONFIGURE:-${PREP_DIR}/configure-monitor.sh}"
fail=0

# ---- (a1) am_dl 失败不得被 log 吞掉 ----
a1=0
for f in "${PREP_DIR}"/prepare-*.sh; do
    [ -f "${f}" ] || continue
    n="$(basename "${f}")"
    bad="$(grep -nE 'am_dl.*\|\|[^|]*log' "${f}" || true)"
    if [ -n "${bad}" ]; then
        echo "FAIL  (a) ${n}：am_dl 失败被 log 吞掉（[必须] die）：${bad}"
        a1=1
    fi
done
[ "${a1}" -eq 0 ] && echo "PASS  (a) 准备段：am_dl 失败不静默（[必须] die）" || fail=1

# ---- (a2) 制品清单缺条目 [必须] die ----
a2=0
for f in "${PREP_DIR}"/prepare-*.sh; do
    [ -f "${f}" ] || continue
    n="$(basename "${f}")"
    if grep -q 'BIN_ARTIFACTS 无' "${f}" && ! grep -qE 'die "BIN_ARTIFACTS 无' "${f}"; then
        echo "FAIL  (a) ${n}：制品清单缺条目未 die（静默降级）"
        a2=1
    fi
done
[ "${a2}" -eq 0 ] && echo "PASS  (a) 准备段：清单缺条目即 die" || fail=1

# ---- (a3) prepare-monitor：node_exporter / prometheus 具备「已具备」豁免 ----
a3=0
pm="${PREP_DIR}/prepare-monitor.sh"
grep -q '机器已具备，免下载' "${pm}" \
    || { echo "FAIL  (a) prepare-monitor：node_exporter / prometheus 循环缺「已具备」豁免"; a3=1; }
grep -q 'bl_satisfied grafana' "${pm}" \
    || { echo "FAIL  (a) prepare-monitor：grafana 缺「已具备」豁免"; a3=1; }
[ "${a3}" -eq 0 ] && echo "PASS  (a) prepare-monitor：node_exporter / prometheus / grafana 均有「已具备」豁免" || fail=1

# ---- (b) 配置段：稳定性校验行序 [必须] 先于破坏性动作 ----
b=0
chk="$(grep -nE 'bl_cache_has|bl_satisfied' "${CFG}" 2>/dev/null | head -1 | cut -d: -f1)"
dstr="$(grep -nE 'mt_stop_monitor|rm -f /usr/|rm -rf /etc/|rm -rf /var/' "${CFG}" 2>/dev/null | head -1 | cut -d: -f1)"
if [ -z "${chk}" ]; then
    echo "FAIL  (b) configure-monitor 未找到稳定性校验（bl_cache_has / bl_satisfied）"; b=1
elif [ -z "${dstr}" ]; then
    echo "FAIL  (b) configure-monitor 未找到破坏性动作（形态漂移？）"; b=1
elif [ "${chk}" -gt "${dstr}" ]; then
    echo "FAIL  (b) 破坏性动作（L${dstr}）先于稳定性校验（L${chk}）——失败发生在破坏之后"; b=1
fi
[ "${b}" -eq 0 ] && echo "PASS  (b) 配置段：稳定性校验先于破坏性动作（校验 L${chk} < 破坏 L${dstr}）" || fail=1

# ---- 负向：[禁止] 的形态 [必须] 被守卫拒绝（仅顶层运行触发一次）----
if [ -z "${AM_PCC_PREP_DIR:-}" ] && [ -z "${AM_PCC_CONFIGURE:-}" ]; then
    TMP="$(mktemp -d)"
    # (1) 注入「吞失败」（回填 `|| log`）——准备段静默 -> [必须] 失败
    mkdir -p "${TMP}/prep"
    cp "${PREP_DIR}"/prepare-*.sh "${TMP}/prep/"
    printf '\nam_dl "http://x/" "/tmp/x" || log "吞掉"\n' >> "${TMP}/prep/prepare-helm.sh"
    if AM_PCC_PREP_DIR="${TMP}/prep" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：吞失败未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：吞失败被守卫拒绝"
    fi
    # (2) 注入「校验后置」（把破坏性动作挪到校验之前）-> [必须] 失败
    { printf 'mt_stop_monitor\n'; cat "${CFG}"; } > "${TMP}/configure-monitor.sh"
    if AM_PCC_CONFIGURE="${TMP}/configure-monitor.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：校验后置未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：校验后置被守卫拒绝"
    fi
    rm -rf "${TMP}"
fi

echo
[ "${fail}" -eq 0 ] && { echo "prepare-configure-contract.test: PASS"; exit 0; }
echo "prepare-configure-contract.test: FAIL"; exit 1
