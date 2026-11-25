#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/cpu-quota-default
# @desc:      构建组件算力上限的【声明面】守卫（确定性、离线）：
#             (a) 静态：configure-buildkit 的 CPU 上限 [必须] 走「声明面注入 + 缺失即失败」形式
#                 （`${BUILDKIT_CPU_QUOTA:?…}`）；[禁止] 内联字面缺省——缺省唯一权威在
#                 norms/defaults/agents-defaults.yaml 的 machine.buildkit_cpu_quota；
#                 且 [必须] 把该值写进 systemd unit 的 [Service]（见 machine-standards.md §4.11）。
#             (b) 语义：声明面键**存在**时取声明值；**缺失**时立即失败（不回落字面默认）。
#             可执行负向：`AM_BUILDKIT_SCRIPT=<带内联字面缺省的脚本> bash cpu-quota-default.test.sh` 应失败。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
RFILE="${SKILL}/scripts/provision/configure-buildkit.sh"
SCRIPT="${AM_BUILDKIT_SCRIPT:-${RFILE}}"
fail=0

# ---- (a) 静态：声明面注入 + 缺失即失败 + 写入 unit ----
ASSIGN="$(grep -m1 '^BUILDKIT_CPU_QUOTA=' "${SCRIPT}" || true)"
if printf '%s' "${ASSIGN}" | grep -qF '${BUILDKIT_CPU_QUOTA:?'; then
    echo "PASS  静态：声明面注入形式 \${BUILDKIT_CPU_QUOTA:?...}（缺失即失败）"
else
    echo "FAIL  静态：BUILDKIT_CPU_QUOTA 未走 \${VAR:?…} 形式（缺省不得写死在脚本内）"; fail=1
fi
if printf '%s' "${ASSIGN}" | grep -qE ':-'; then
    echo "FAIL  静态：BUILDKIT_CPU_QUOTA 使用内联字面缺省（\${VAR:-…}），与单一权威冲突"; fail=1
else
    echo "PASS  静态：无内联字面缺省"
fi
if grep -qF 'CPUQuota=${BUILDKIT_CPU_QUOTA}' "${SCRIPT}"; then
    echo "PASS  静态：unit [Service] 写入 CPUQuota"
else
    echo "FAIL  静态：unit 未写入 CPUQuota（算力上限不会生效）"; fail=1
fi
if grep -qF 'mkdir -p /sys/fs/cgroup/buildkit' "${SCRIPT}"; then
    echo "PASS  静态：quota 脚本主动创建 executor 根 cgroup（不靠等待）"
else
    echo "FAIL  静态：quota 脚本未主动创建 /sys/fs/cgroup/buildkit（首次构建前必然等不到）"; fail=1
fi

# ---- (b) 语义：键存在取声明值 / 键缺失立即失败 ----
if [ -z "${ASSIGN}" ]; then
    echo "FAIL  语义：未找到 BUILDKIT_CPU_QUOTA 赋值行"; fail=1
else
    got="$(BUILDKIT_CPU_QUOTA=800% bash -c "${ASSIGN}; printf %s \"\${BUILDKIT_CPU_QUOTA}\"" 2>/dev/null)"
    if [ "${got}" = "800%" ]; then
        echo "PASS  语义：键存在 -> 取声明值 ${got}"
    else
        echo "FAIL  语义：键存在 -> ${got}（期望 800%）"; fail=1
    fi
    if ( unset BUILDKIT_CPU_QUOTA; bash -c "${ASSIGN}" ) >/dev/null 2>&1; then
        echo "FAIL  语义：键缺失未被拒绝（存在字面兜底或静默空值）"; fail=1
    else
        echo "PASS  语义：键缺失 -> 立即失败（fail-fast）"
    fi
fi

# ---- 负向：把「缺失即失败」换成内联字面缺省应失败 ----
if [ -z "${AM_BUILDKIT_SCRIPT:-}" ]; then
    TMP="$(mktemp -d)"
    sed -e 's#${BUILDKIT_CPU_QUOTA:?[^}]*}#${BUILDKIT_CPU_QUOTA:-400%}#' "${RFILE}" > "${TMP}/with-default.sh"
    if AM_BUILDKIT_SCRIPT="${TMP}/with-default.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：内联字面缺省未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：内联字面缺省被守卫拒绝"
    fi
    rm -rf "${TMP}"
fi

echo
[ "${fail}" -eq 0 ] && { echo "cpu-quota-default.test: PASS"; exit 0; }
echo "cpu-quota-default.test: FAIL"; exit 1
