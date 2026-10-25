#!/usr/bin/env bash
# ================================================================
# @component: andops-deploy-domain/tests/entry-contract
# @desc:      部署域入口动词契约校验（spec：deploy-domain / 场景逐一对应）：
#             (1) build   空清单幂等成功、零镜像产出；
#             (2) up      仅幂等建 ns、无工作负载；
#             (3) check   就绪读面 JSON 契约（overall / fail 必带 reason）；
#             (4) unit    独立于 build/up 执行（recycle 后自举 ns）并产出证据两件套；
#             (5) recycle 幂等重入 rc=0；
#             (6) e2e     全动词演练产出整项目一份证据。
#             [必须] 在目标机执行（kubectl + 本地 registry 可达）；非目标机环境
#             快速失败（属执行条件缺失，非契约失败）。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENTRY="${DEPLOY_ENTRY:-${HERE}/../deploy.sh}"
REPO_ROOT="$(cd "${HERE}/../.." && pwd)"
BRANCH="${DEPLOY_TEST_BRANCH:-contract-$(date +%s)}"
NS_PREFIX_NS="andops-${BRANCH}"   # 与入口派生一致（namespace=andops、ns_prefix 空）

pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1));
      else printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
jqf() { python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d.get('$2',''))" "$1" 2>/dev/null; }

command -v kubectl >/dev/null 2>&1 || { echo "非目标机（缺 kubectl）：契约校验须在目标机执行"; exit 1; }
[ -x "${ENTRY}" ] || { echo "入口不存在或不可执行：${ENTRY}"; exit 1; }

cleanup() { bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1 || true; }
trap cleanup EXIT

# ---- (1) build：空清单幂等成功 ----
rc=0; bash "${ENTRY}" build >/dev/null 2>&1 || rc=$?
t "(1) build rc=0" "0" "${rc}"
rc2=0; bash "${ENTRY}" build >/dev/null 2>&1 || rc2=$?
t "(1) build 重复执行 rc=0（幂等）" "0" "${rc2}"

# ---- (2) up：仅建 ns、无工作负载、幂等 ----
rc=0; bash "${ENTRY}" up --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(2) up rc=0" "0" "${rc}"
t "(2) ns 存在" "1" "$(kubectl get ns "${NS_PREFIX_NS}" >/dev/null 2>&1 && echo 1 || echo 0)"
loads="$(kubectl get deploy,sts,ds,pod -n "${NS_PREFIX_NS}" --no-headers 2>/dev/null | grep -c . || true)"
t "(2) ns 内零工作负载" "0" "${loads}"
rc=0; bash "${ENTRY}" up --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(2) up 重复执行 rc=0（幂等）" "0" "${rc}"

# ---- (3) check --json 契约 ----
out="$(mktemp)"; bash "${ENTRY}" check --json >"${out}" 2>/dev/null
overall="$(jqf "${out}" overall)"
t "(3) check overall ∈ {pass,fail}" "1" "$([ "${overall}" = "pass" ] || [ "${overall}" = "fail" ] && echo 1 || echo 0)"
if [ "${overall}" = "fail" ]; then
    r="$(jqf "${out}" reason)"
    t "(3) fail 时 reason 非空" "1" "$([ -n "${r}" ] && echo 1 || echo 0)"
else
    t "(3) fail 时 reason 非空" "1" "1"
fi

# ---- (4) unit 独立于 build/up（recycle 后自举 ns）+ 证据两件套 ----
bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1
t "(4) 前置：ns 已被回收" "1" "$(kubectl get ns "${NS_PREFIX_NS}" >/dev/null 2>&1 && echo 0 || echo 1)"
rc=0; bash "${ENTRY}" test --layer unit --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(4) unit 未 build/up 先行执行 rc=0" "0" "${rc}"
FEATDIR="$(printf '%s' "${BRANCH}" | sed 's#^feature/##; s#/#-#g')"
latest="${REPO_ROOT}/dev-notes/test-reports/${FEATDIR}/latest/unit/andops"
t "(4) summary.json 存在" "1" "$([ -f "${latest}/summary.json" ] && echo 1 || echo 0)"
t "(4) report.md 存在" "1" "$([ -f "${latest}/report.md" ] && echo 1 || echo 0)"
if [ -f "${latest}/summary.json" ]; then
    t "(4) layer=unit app=andops" "unit|andops" "$(jqf "${latest}/summary.json" layer)|$(jqf "${latest}/summary.json" app)"
    st="$(jqf "${latest}/summary.json" status)"
    t "(4) status ∈ {pass,fail,not_executed}" "1" \
        "$([ "${st}" = "pass" ] || [ "${st}" = "fail" ] || [ "${st}" = "not_executed" ] && echo 1 || echo 0)"
    fp="$(jqf "${latest}/summary.json" code_fingerprint)"
    t "(4) code_fingerprint 非空" "1" "$([ -n "${fp}" ] && echo 1 || echo 0)"
fi

# ---- (5) recycle 幂等重入 ----
rc=0; bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
rc2=0; bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc2=$?
t "(5) recycle 首次 rc=0" "0" "${rc}"
t "(5) recycle 重入 rc=0" "0" "${rc2}"

# ---- (6) e2e 全动词演练 ----
rc=0; bash "${ENTRY}" test --layer e2e --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(6) e2e rc=0" "0" "${rc}"
t "(6) e2e 证据存在" "1" "$([ -f "${REPO_ROOT}/dev-notes/test-reports/${FEATDIR}/latest/e2e/andops/summary.json" ] && echo 1 || echo 0)"

echo
printf 'entry-contract.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
