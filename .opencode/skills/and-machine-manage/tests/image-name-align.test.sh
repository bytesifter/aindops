#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/image-name-align
# @desc:      组件镜像【本地名一致性】守卫（确定性、离线）：
#             (a) 静态：configure-k8s 的改名规则 [禁止] 出现「吃段」模式（<域>/<org>/ 整体替换），
#                 且 [必须] 为域级替换（仅换源域，保留规范路径）。
#             (b) 映射：对 baseline.env 的每个组件镜像，域级改写(src) [必须] == <REGISTRY>/<seed 本地名>。
#             可执行负向：`AM_K8S_SCRIPT=<非法脚本> bash image-name-align.test.sh` 应失败。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
RFILE="${ROOT}/skills/and-machine-manage/scripts/provision/configure-k8s.sh"
BASELINE="${ROOT}/skills/and-machine-manage/scripts/lib/baseline.env"
SCRIPT="${AM_K8S_SCRIPT:-${RFILE}}"
R="192.168.56.101:5000"
fail=0

# ---- (a) 静态：禁「吃段」、必须域级 ----
for bad in 'docker.io/calico/' 'quay.io/calico/' 'registry.k8s.io/ingress-nginx/'; do
    if grep -qF "${bad}" "${SCRIPT}"; then echo "FAIL  静态：仍含吃段模式 ${bad}"; fail=1; fi
done
grep -qF 's|docker.io/|${IMAGE_REPOSITORY}/|' "${SCRIPT}"    || { echo "FAIL  静态：缺 docker.io 域级替换"; fail=1; }
grep -qF 's|quay.io/|${IMAGE_REPOSITORY}/|' "${SCRIPT}"      || { echo "FAIL  静态：缺 quay.io 域级替换"; fail=1; }
grep -qF 's|registry.k8s.io/|${IMAGE_REPOSITORY}/|' "${SCRIPT}" || { echo "FAIL  静态：缺 registry.k8s.io 域级替换"; fail=1; }
grep -qF '${IMAGE_REPOSITORY}/rancher/local-path-provisioner' "${SCRIPT}" || { echo "FAIL  静态：local-path 未保留 rancher/ 段"; fail=1; }
[ "${fail}" -eq 0 ] && echo "PASS  静态：域级替换、无吃段"

# ---- (b) 映射：改写(src) == <R>/<seed 本地名> ----
# shellcheck disable=SC1090
. <(tr -d '\r' < "${BASELINE}")
rw() { sed -e "s|docker.io/|${R}/|g" -e "s|quay.io/|${R}/|g" -e "s|registry.k8s.io/|${R}/|g"; }
n=0; bad=0
for e in "${DEPLOY_IMAGES[@]}"; do
    src="${e%%|*}"; tgt="${e##*|}"
    got="$(printf '%s' "${src}" | rw)"
    want="${R}/${tgt}"
    if [ "${got}" != "${want}" ]; then
        echo "FAIL  映射：${src} -> ${got}  != ${want}"; bad=1
    fi
    n=$((n+1))
done
[ "${bad}" -eq 0 ] && echo "PASS  映射：${n} 个组件镜像，改写 == seed 本地名" || fail=1

# ---- 负向：注入「吃段」应失败 ----
if [ -z "${AM_K8S_SCRIPT:-}" ]; then
    TMP="$(mktemp -d)"
    sed -e 's#s|docker.io/|#s|docker.io/calico/|#' -e 's#s|quay.io/|#s|quay.io/calico/|#' "${RFILE}" > "${TMP}/bad.sh"
    if AM_K8S_SCRIPT="${TMP}/bad.sh" bash "${BASH_SOURCE[0]}" >/dev/null 2>&1; then
        echo "FAIL  负向：吃段改名未被守卫拒绝"; fail=1
    else
        echo "PASS  负向：吃段改名被守卫拒绝"
    fi
    rm -rf "${TMP}"
fi

echo
[ "${fail}" -eq 0 ] && { echo "image-name-align.test: PASS"; exit 0; }
echo "image-name-align.test: FAIL"; exit 1
