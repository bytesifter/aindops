#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/cpu-quota-default
# @desc:      构建组件算力上限的【声明面缺省】守卫（确定性、离线）：
#             (a) 静态：configure-buildkit 的 CPU 上限 [必须] 走「声明面可覆盖 + 内联缺省」形式，
#                 且 [必须] 把该值写进 systemd unit 的 [Service]（见 machine-standards.md §4.7）。
#             (b) 语义：声明面键**缺失**时取标准缺省；**存在**时取声明值（直接求值脚本内的赋值行）。
#             可执行负向：`AM_BUILDKIT_SCRIPT=<无内联缺省的脚本> bash cpu-quota-default.test.sh` 应失败。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
RFILE="${ROOT}/skills/and-machine-manage/scripts/provision/configure-buildkit.sh"
SCRIPT="${AM_BUILDKIT_SCRIPT:-${RFILE}}"
DEFAULT_EXPECT="${CPU_QUOTA_DEFAULT:-400%}"
fail=0

# ---- (a) 静态：声明面可覆盖 + 内联缺省 + 写入 unit ----
if grep -qF "BUILDKIT_CPU_QUOTA=\"\${BUILDKIT_CPU_QUOTA:-${DEFAULT_EXPECT}}\"" "${SCRIPT}"; then
    echo "PASS  静态：缺省形式 \${BUILDKIT_CPU_QUOTA:-${DEFAULT_EXPECT}}"
else
    echo "FAIL  静态：缺 BUILDKIT_CPU_QUOTA 的「声明面可覆盖 + 内联缺省」形式"; fail=1
fi
if grep -qF 'CPUQuota=${BUILDKIT_CPU_QUOTA}' "${SCRIPT}"; then
    echo "PASS  静态：unit [Service] 写入 CPUQuota"
else
    echo "FAIL  静态：unit 未写入 CPUQuota（算力上限不会生效）"; fail=1
fi

# ---- (b) 语义：键缺失取缺省 / 键存在取声明值 ----
ASSIGN="$(grep -m1 '^BUILDKIT_CPU_QUOTA=' "${SCRIPT}" || true)"
if [ -z "${ASSIGN}" ]; then
    echo "FAIL  语义：未找到 BUILDKIT_CPU_QUOTA 赋值行"; fail=1
else
    got="$(BUILDKIT_CPU_QUOTA='' bash -c "${ASSIGN}; printf %s \"\${BUILDKIT_CPU_QUOTA}\"")"
    if [ "${got}" = "${DEFAULT_EXPECT}" ]; then
        echo "PASS  语义：键缺失 -> 缺省 ${got}"
    else
        echo "FAIL  语义：键缺失 -> ${got}（期望 ${DEFAULT_EXPECT}）"; fail=1
    fi
    got="$(BUILDKIT_CPU_QUOTA=800% bash -c "${ASSIGN}; printf %s \"\${BUILDKIT_CPU_QUOTA}\"")"
    if [ "${got}" = "800%" ]; then
        echo "PASS  语义：键存在 -> 取声明值 ${got}"
    else
        echo "FAIL  语义：键存在 -> ${got}（期望 800%）"; fail=1
    fi
fi

# ---- 负向：剥掉内联缺省应失败 ----
if [ -z "${AM_BUILDKIT_SCRIPT:-}" ]; then
    TMP="$(mktemp -d)"
    sed -e "s#:-${DEFAULT_EXPECT}}#}#" "${RFILE}" > "${TMP}/no-default.sh"
    if AM_BUILDKIT_SCRIPT="${TMP}/no-default.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：缺内联缺省未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：缺内联缺省被守卫拒绝"
    fi
    rm -rf "${TMP}"
fi

echo
[ "${fail}" -eq 0 ] && { echo "cpu-quota-default.test: PASS"; exit 0; }
echo "cpu-quota-default.test: FAIL"; exit 1
