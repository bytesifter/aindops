#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/version-defaults
# @desc:      机制甲（单一来源）单元测试：B 类【版本 / 镜像】键在供给脚本中
#             [禁止] 自带字面默认——缺失即非零退出，且提示含键名与规范默认值落点。
#             对脚本中【真实的那一行】做行为断言（`env -u` 取消该键后执行该行），
#             故无需 root / 目标机工具链。
#             `SANDBOX_VERSION` 为**空默认**（有意的可选覆盖口），不在本测试范围。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS="${HERE}/../scripts"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

check_key() { # $1=脚本路径(相对 scripts/)  $2=键名
    local rel="$1" v="$2" f line out rc
    f="${SCRIPTS}/${rel}"
    line="$(grep -m1 "^${v}=" "${f}" || true)"
    if [ -z "${line}" ]; then
        t "${rel}: ${v} 有赋值行" "1" "0"
        return
    fi
    out="$(env -u "${v}" bash -c "${line}" 2>&1)"; rc=$?
    t "${rel}: ${v} 缺失即非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
    case "${out}" in
        *"${v}"*) t "${rel}: ${v} 提示含键名" "1" "1" ;;
        *)        t "${rel}: ${v} 提示含键名" "1" "0" ;;
    esac
    case "${out}" in
        *agents-defaults.yaml*) t "${rel}: ${v} 提示指向规范默认值落点" "1" "1" ;;
        *)                       t "${rel}: ${v} 提示指向规范默认值落点" "1" "0" ;;
    esac
}

echo "版本键：缺失即 die（机制甲）"
check_key provision/configure-helm.sh HELM_VERSION
check_key provision/configure-buildkit.sh BUILDKIT_VERSION
check_key provision/configure-k8s.sh K8S_VERSION
check_key provision/configure-k8s.sh CALICO_VERSION
check_key provision/configure-k8s.sh INGRESS_CONTROLLER_TAG
check_key provision/configure-k8s.sh INGRESS_WEBHOOK_TAG
check_key provision/configure-k8s.sh LPP_VERSION
check_key provision/prepare-k8s.sh K8S_VERSION
check_key provision/prepare-k8s.sh CALICO_VERSION
check_key provision/prepare-k8s.sh INGRESS_VERSION
check_key provision/prepare-k8s.sh LPP_VERSION
check_key provision/configure-monitor.sh KSM_VERSION
check_key provision/configure-runtime.sh K8S_VERSION

echo "镜像引用键：缺失即 die（机制甲）"
check_key provision/configure-runtime.sh REGISTRY_IMAGE
check_key provision/configure-runtime.sh REGISTRY_UI_IMAGE
check_key provision/prepare-runtime.sh REGISTRY_IMAGE

echo "反例：内置字面默认已撤（无 \${X:-<值>} 形式）"
lit="$(grep -rEn '^(K8S_VERSION|CALICO_VERSION|HELM_VERSION|BUILDKIT_VERSION|LPP_VERSION|INGRESS_CONTROLLER_TAG|INGRESS_WEBHOOK_TAG|INGRESS_VERSION|KSM_VERSION|REGISTRY_IMAGE|REGISTRY_UI_IMAGE)="\$\{[A-Z0-9_]+:-[^}]' "${SCRIPTS}/provision" || true)"
t "B 类键无内置字面默认" "0" "$(printf '%s' "${lit}" | grep -c . || true)"

echo
printf 'version-defaults.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
