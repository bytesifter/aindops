#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/ingress-config-declared
# @desc:      ingress 显式面静态断言（design D6 / machine-standards §4.15）：
#             (a) patch 文件含三键（hostNetwork / dnsPolicy / appArmorProfile）；
#             (b) 用 --patch-file（inline JSON 在部分环境随机报 invalid JSON patch）；
#             (c) rollout 超时不再静默降级（无 `|| log` 吞错），超时即 die；
#             (d) 超时值 >= 优雅期下限（300s），且由声明面注入（脚本内无字面默认）。
#             静态只读，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
K8S="${HERE}/../scripts/provision/configure-k8s.sh"
DEFAULTS="${ROOT}/norms/defaults/agents-defaults.yaml"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
cnt() { grep -c -e "$1" "$2" 2>/dev/null || true; }
has() { [ "$(cnt "$1" "$2")" -gt 0 ] && echo 1 || echo 0; }

echo "(a) patch 文件三键"
t "hostNetwork: true" "1" "$(has 'hostNetwork: true' "${K8S}")"
t "dnsPolicy: ClusterFirstWithHostNet" "1" "$(has 'dnsPolicy: ClusterFirstWithHostNet' "${K8S}")"
t "appArmorProfile 段" "1" "$(has 'appArmorProfile:' "${K8S}")"
t "appArmorProfile 取值 Unconfined" "1" "$(has 'type: Unconfined' "${K8S}")"

echo "(b) 用 --patch-file 而非 inline JSON"
t "含 --patch-file" "1" "$(has '\-\-patch-file' "${K8S}")"
t "不再有 inline -p '{\"spec\"" "0" "$(cnt "\-p '{\"spec\"" "${K8S}")"
t "patch 文件落在 STAGE_DIR（随暂存一并清理）" "1" \
    "$(has 'STAGE_DIR}/ingress-controller-patch.yaml' "${K8S}")"

echo "(c) rollout 失败即 die（不静默降级）"
t "rollout status 存在" "1" "$(has 'rollout status deployment/ingress-nginx-controller' "${K8S}")"
t "无 || log 吞错" "0" "$(grep -Ec 'rollout status.*\|\|[[:space:]]*log' "${K8S}" || true)"
t "超时即 die" "1" \
    "$(awk '/rollout status deployment\/ingress-nginx-controller/{f=1} f&&/die/{print 1; exit}' "${K8S}")"
t "无写死 120s" "0" "$(cnt 'timeout=120s' "${K8S}")"

echo "(d) 超时值（>= 优雅期 300s，来自声明面）"
tmo="$(sed -n 's/^[[:space:]]*ingress_rollout_timeout:[[:space:]]*\([0-9][0-9]*\).*/\1/p' "${DEFAULTS}" | head -n1)"
t "声明面有 ingress_rollout_timeout" "1" "$([ -n "${tmo}" ] && echo 1 || echo 0)"
t "超时值 >= 300" "1" "$([ -n "${tmo}" ] && [ "${tmo}" -ge 300 ] && echo 1 || echo 0)"
t "脚本经键注入（无字面默认）" "1" \
    "$(has 'INGRESS_ROLLOUT_TIMEOUT="${INGRESS_ROLLOUT_TIMEOUT:?' "${K8S}")"

echo
printf 'ingress-config-declared.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
