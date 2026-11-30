#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/registry-ui-surface
# @desc:      registry UI 面的【四闭合守卫】（确定性、离线）——防「未声明表面」回归：
#             (a) 声明面：provision.sh 传递 REGISTRY_UI；机器声明面（machines/active）声明该键
#             (b) 构造：configure-registry-ui.sh 为【同源代理】（含 NGINX_PROXY_PASS_URL，[禁止] REGISTRY_URL=）
#             (c) 能力单元：capabilities.tsv 含 ensure-registry-ui 且 pre=ensure-runtime
#             (d) 判定：check.sh 含 registry-ui 功能性判定项（回环 :${REGISTRY_UI_PORT}/v2/_catalog）
#             (e) 播报与判定同源：同一端口常量（REGISTRY_UI_PORT），且播报为条件式
#             (f) 镜像清单：baseline.env 的 DEPLOY_IMAGES 含 UI 镜像且 pin（[禁止] :latest）
#             负向可执行：注入跨源构造 / 删除判定项 时守卫 [必须] 失败。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"

PROVISION="${AM_RUI_PROVISION:-${SKILL}/scripts/provision/provision.sh}"
UI="${AM_RUI_UI:-${SKILL}/scripts/provision/configure-registry-ui.sh}"
CAPS="${AM_RUI_CAPS:-${SKILL}/scripts/provision/capabilities.tsv}"
CHECK="${AM_RUI_CHECK:-${SKILL}/scripts/checks/check.sh}"
BASELINE="${AM_RUI_BASELINE:-${SKILL}/scripts/lib/baseline.env}"

# 机器声明面：当前宿主面（.opencode / .dsh）下的 machines/active 解析当前机器名；
# 宿主面由声明面解析唯一权威给出（skills/_shared/declaration_root.sh），[禁止] 写死某一面。
fail=0
if [ -n "${AM_RUI_MACHINES:-}" ]; then
    MACHINES_DIR="${AM_RUI_MACHINES}"   # 覆盖口：夹具 / 负向自调用可注入
else
    # shellcheck source=../../_shared/declaration_root.sh
    . "${ROOT}/skills/_shared/declaration_root.sh"
    HOST_DIR="$(ad_declaration_root "${ROOT}")" \
        || { echo "FAIL  (a) 声明面不可解析（${ROOT} 下缺 andops.yaml）"; HOST_DIR=""; fail=1; }
    MACHINES_DIR="${ROOT}/${HOST_DIR}/machines"
fi

# ---- (a) 声明面 ----
grep -q 'REGISTRY_UI=' "${PROVISION}" \
    || { echo "FAIL  (a) provision.sh 未传递 REGISTRY_UI（声明面未生效）"; fail=1; }
mach=""
[ -f "${MACHINES_DIR}/active" ] \
    && mach="$(tr -d '\r' < "${MACHINES_DIR}/active" | sed -n 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; /^$/d; p' | head -n1)"
if [ -n "${mach}" ] && [ -f "${MACHINES_DIR}/${mach}.env" ]; then
    grep -qE '^[[:space:]]*REGISTRY_UI=' "${MACHINES_DIR}/${mach}.env" \
        || { echo "FAIL  (a) 机器声明面 ${mach}.env 未声明 REGISTRY_UI"; fail=1; }
else
    echo "FAIL  (a) 未解析到机器声明面（${MACHINES_DIR}/active）"; fail=1
fi
[ "${fail}" -eq 0 ] && echo "PASS  (a) 声明面：provision 传递 + 机器 env 声明"

# ---- (b) 构造：同源代理（[禁止] 直连 + CORS）----
b=0
if [ -f "${UI}" ]; then
    grep -q 'NGINX_PROXY_PASS_URL' "${UI}" \
        || { echo "FAIL  (b) 未以同源代理构造（缺 NGINX_PROXY_PASS_URL）"; b=1; }
    grep -q 'REGISTRY_URL=' "${UI}" \
        && { echo "FAIL  (b) 仍为直连模式（含 REGISTRY_URL=）"; b=1; }
else
    echo "FAIL  (b) 缺 configure-registry-ui.sh"; b=1
fi
[ "${b}" -eq 0 ] && echo "PASS  (b) 构造：同源代理（禁直连）" || fail=1

# ---- (c) 能力单元 ----
c=0
grep -qE '^ensure-registry-ui\|ensure-runtime\|' "${CAPS}" \
    || { echo "FAIL  (c) capabilities.tsv 缺 ensure-registry-ui(pre=ensure-runtime)"; c=1; }
grep -qE '^ensure-registry-ui\|ensure-runtime\|.*configure-registry-ui' "${CAPS}" \
    || { echo "FAIL  (c) ensure-registry-ui 的 payload 未含 configure-registry-ui"; c=1; }
[ "${c}" -eq 0 ] && echo "PASS  (c) 能力单元：ensure-registry-ui(pre=ensure-runtime)" || fail=1

# ---- (d) 判定项：功能性（非仅容器/进程活性）----
d=0
grep -q 'registry-ui' "${CHECK}" \
    || { echo "FAIL  (d) check.sh 缺 registry-ui 判定项"; d=1; }
grep -q 'REGISTRY_UI_PORT' "${CHECK}" \
    || { echo "FAIL  (d) 判定项未以 REGISTRY_UI_PORT 回环判定"; d=1; }
grep -qE '"registry-ui" +PASS.*v2/_catalog' "${CHECK}" \
    || { echo "FAIL  (d) 判定项非功能性（PASS 分支未绑定同源取目录）"; d=1; }
[ "${d}" -eq 0 ] && echo "PASS  (d) 判定项：registry-ui 功能性（回环取目录）" || fail=1

# ---- (e) 播报与判定同源（同一端口常量）+ 条件播报 ----
e=0
grep -q 'REGISTRY_UI_PORT' "${UI}" \
    || { echo "FAIL  (e) 构造未使用同一端口常量 REGISTRY_UI_PORT（播报与判定脱节）"; e=1; }
grep -q 'UI 就绪' "${UI}" \
    || { echo "FAIL  (e) 缺「就绪」分支（播报非条件式）"; e=1; }
grep -q 'UI 未就绪' "${UI}" \
    || { echo "FAIL  (e) 缺「未就绪」分支（播报非条件式）"; e=1; }
[ "${e}" -eq 0 ] && echo "PASS  (e) 播报与判定同源且条件式" || fail=1

# ---- (f) 镜像清单：收录且 pin ----
if grep -qE 'joxit/docker-registry-ui:[[:alnum:]][[:alnum:]._-]*' "${BASELINE}"; then
    if grep -qE 'joxit/docker-registry-ui:latest' "${BASELINE}"; then
        echo "FAIL  (f) UI 镜像未 pin（仍为 :latest）"; fail=1
    else
        echo "PASS  (f) 镜像清单含 UI 镜像且已 pin"
    fi
else
    echo "FAIL  (f) baseline.env 镜像清单未收录 UI 镜像"; fail=1
fi

# ---- 负向：[禁止] 的行为 [必须] 被守卫拒绝（仅顶层运行触发一次）----
if [ -z "${AM_RUI_UI:-}" ] && [ -z "${AM_RUI_CHECK:-}" ]; then
    TMP="$(mktemp -d)"
    # (1) 注入跨源构造（回填直连模式）→ [必须] 失败
    printf '%s\n' 'REGISTRY_URL="http://reg:5000"' | cat - "${UI}" > "${TMP}/cross-origin.sh"
    if AM_RUI_UI="${TMP}/cross-origin.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：跨源构造未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：跨源构造被守卫拒绝"
    fi
    # (2) 删除判定项 → [必须] 失败
    grep -v 'registry-ui' "${CHECK}" > "${TMP}/no-verdict.sh"
    if AM_RUI_CHECK="${TMP}/no-verdict.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：删除判定项未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：删除判定项被守卫拒绝"
    fi
    rm -rf "${TMP}"
fi

echo
[ "${fail}" -eq 0 ] && { echo "registry-ui-surface.test: PASS"; exit 0; }
echo "registry-ui-surface.test: FAIL"; exit 1
