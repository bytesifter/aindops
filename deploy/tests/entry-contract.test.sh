#!/usr/bin/env bash
# ================================================================
# @component: andops-deploy-domain/tests/entry-contract
# @desc:      部署域入口动词契约校验（宿主侧执行；AM_CONTRACT_GUARD=1 防递归）：
#             (5)  recycle 契约五场景矩阵 —— 假 kubectl / 假 curl 桩（临时目录 PATH
#                  注入，离线确定性，不依赖集群；判据 norms/AGENTS-deploy.md §3.2）：
#                  a 幂等重入 rc=0（已不存在）/ b 正常回收 rc=0（已回收）/
#                  c 仍被引用 rc=0（附引用方）/ d 删除失败 rc=1 / e 快照全停 rc=2（零删除），
#                  + --json 机器读面可解析与四态 / 聚合退出码断言；
#             (5r) recycle 真集群幂等重入（仅目标机，桩外部效度补足）；
#             (1)  build   空清单幂等成功、零镜像产出；
#             (2)  up      仅幂等建 ns、无工作负载；
#             (3)  check   就绪读面 JSON 契约（overall / fail 必带 reason）；
#             (6)  e2e     全动词演练产出整项目一份证据（latest/e2e/，无 app 段）；
#                          无迭代目录时证据回落根 dev-notes/test-reports/<执行单元>/，
#                          已建迭代目录时证据落 dev-notes/<YYYY.MM>-<feat_dir>/test-reports/；
#             (6n) 迭代目录页脚守卫（离线）：同名目录页脚与当前分支不符 -> 非零退出（fail-closed）。
#             （原 (4) unit 自举场景已删除：自举语义由真实 unit 层每轮覆盖——验证管线偏序 unit 先于 build/up。）
#             [必须] 五场景矩阵任意环境可跑且绿（桩离线）；(1)(2)(3)(5r)(6) 依赖目标机
#             （kubectl + 本地 registry 可达）——无 kubectl 环境显式 SKIP（执行条件缺失，
#             非契约失败，不计 fail）。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENTRY="${DEPLOY_ENTRY:-${HERE}/../deploy.sh}"
REPO_ROOT="$(cd "${HERE}/../.." && pwd)"
BRANCH="${DEPLOY_TEST_BRANCH:-contract-$(date +%s)}"
NS_PREFIX_NS="andops-${BRANCH}"   # 与入口派生一致（namespace=andops、ns_prefix 空）

pass=0; fail=0; skip=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1));
      else printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
sk() { printf '  SKIP  %s\n' "$1"; skip=$((skip+1)); }
PY="$(command -v python3 || command -v python)"
jqf() { "${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));print(d.get('$2',''))" "$1" 2>/dev/null; }

WORK="$(mktemp -d)"
ITER_DIR=""      # (6i) 临时迭代目录（cleanup 兜底，防中断留垃圾）
GUARD_DIR=""     # (6n) 页脚守卫负例目录（同上）
cleanup() {
    bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1
    bash "${ENTRY}" recycle --env test --branch "${ITER_BRANCH:-}" >/dev/null 2>&1
    # 自身证据沙箱（branch=contract-<ts> 一次性唯一值）：契约证据不落真实分支证据面；case 守卫防误删 DEPLOY_TEST_BRANCH 覆盖场景
    case "${BRANCH}" in contract-*) rm -rf "${REPO_ROOT}/dev-notes/test-reports/${BRANCH}" ;; esac
    [ -n "${ITER_DIR}" ] && rm -rf "${ITER_DIR}"
    [ -n "${GUARD_DIR}" ] && rm -rf "${GUARD_DIR}"
    rm -rf "${WORK}" 2>/dev/null
}
trap cleanup EXIT

[ -x "${ENTRY}" ] || { echo "入口不存在或不可执行：${ENTRY}"; exit 1; }

# ================================================================
# (5) recycle 契约五场景矩阵（离线；假 kubectl + 假 curl 桩，逐命令 PATH 前置注入）
# ================================================================
# 桩数据形态样例出处（防桩与真实形态漂移）：
#   - kubectl -o jsonpath 输出：记录行 = "<ns>/<名> <镜像>..."（range 以 {"\n"} 分记录、
#     {" "} 分镜像；Deployment/Job 经 .spec.template.spec、CronJob 经 .spec.jobTemplate.spec.template.spec、
#     Pod 直接 .spec——与 verb_recycle 采集命令逐段同构）；候选面（Pods -n）为纯镜像引用行；
#   - registry digest 解析响应头：Docker-Content-Digest（OCI Distribution Spec v2），
#     桩按 manifest 路径 sha256 确定性派生，候选与快照同串必得同 digest；
#   - 删除证据：DELETE rc + 事后复核 GET（对象已消失 = 404 → rc22）。
STUB="${WORK}/bin"; OUT="${WORK}/out"
RC_KUB_LOG="${WORK}/kub.log"; RC_CURL_LOG="${WORK}/curl.log"; RC_NS_DELETED="${WORK}/ns.deleted"
mkdir -p "${STUB}"

cat >"${STUB}/kubectl" <<'STUB_EOF'
#!/usr/bin/env bash
# 假 kubectl —— 只实现 verb_recycle 触达的调用面：
#   get ns <n>                  → 按 RC_NS_PRESENT 在位；已删（RC_NS_DELETED 状态文件）即不存在
#   get pods -n <n> -o jsonpath → 运行态候选面：每行一个镜像引用（删 ns 前读取）
#   get deploy,sts,ds,rs,job -A / get cronjob -A / get pod -A → 快照面：<ns>/<名> <镜像>...
#   delete ns <n> ...           → 成功并落 RC_NS_DELETED（复核读删除后状态）
printf '%s\n' "$*" >>"${RC_KUB_LOG}"
case "$1:$2" in
    get:ns)
        [ "${RC_NS_PRESENT}" = "1" ] || exit 1
        [ -e "${RC_NS_DELETED}" ] && exit 1
        printf '%s\n' "${3}"
        exit 0 ;;
    get:pods)
        [ -n "${RC_CAND_IMAGE}" ] && printf '%s\n' "${RC_CAND_IMAGE}"
        exit 0 ;;
    get:deploy,sts,ds,rs,job|get:cronjob|get:pod)
        [ "${RC_SNAP_FAIL}" = "1" ] && exit 1
        case "$1:$2" in
            get:deploy,sts,ds,rs,job) [ -n "${RC_SNAP_DEPLOY}" ] && printf '%s\n' "${RC_SNAP_DEPLOY}" ;;
            get:pod)                  [ -n "${RC_SNAP_POD}" ] && printf '%s\n' "${RC_SNAP_POD}" ;;
        esac
        exit 0 ;;
    delete:ns)
        : >"${RC_NS_DELETED}"
        printf 'DELETE-NS %s\n' "$*" >>"${RC_KUB_LOG}"
        exit 0 ;;
esac
exit 0
STUB_EOF

cat >"${STUB}/curl" <<'STUB_EOF'
#!/usr/bin/env bash
# 假 curl —— registry API 桩：
#   digest 解析（-D -）  → 按 OCI Distribution Spec v2 响应头形态出 Docker-Content-Digest，
#                          digest 按 manifest 路径 sha256 确定性派生；
#   DELETE（-X DELETE）  → 按 RC_DEL_FAIL 成功 / 恒败，DELETE 留痕（零删除断言的证据面）；
#   事后复核 GET         → 对象已消失（404 → rc22）。
mode="get"; url=""; prev=""
for a in "$@"; do
    case "${prev}" in
        -o|-m|-X|-H|-D)
            if [ "${prev}${a}" = "-XDELETE" ]; then mode="del"; fi
            prev="${a}"; continue ;;
    esac
    case "${a}" in
        -D) mode="hdr"; prev="${a}" ;;
        -X|-o|-m|-H) prev="${a}" ;;
        -*) prev="" ;;
        *) url="${a}"; prev="" ;;
    esac
done
if [ "${mode}" = "hdr" ]; then
    # 404 档（死引用）：URL 含 RC_DEAD_MARK → 模拟 registry MANIFEST_UNKNOWN（curl -f 生效 → rc22）
    if [ -n "${RC_DEAD_MARK}" ] && case "${url}" in *"${RC_DEAD_MARK}"*) true ;; *) false ;; esac; then
        exit 22
    fi
    # digest 按 <repo>:<tag> 派生（同 tag 异 repo 不碰撞；真实 digest 域的确定性替身）
    _rest="${url#*/v2/}"; _key="${_rest%/manifests/*}"; _tag="${_rest##*/manifests/}"
    printf 'Docker-Content-Digest: sha256:%s\r\n' "$(printf '%s' "${_key}:${_tag}" | sha256sum | cut -d' ' -f1)"
    exit 0
fi
if [ "${mode}" = "del" ]; then
    printf 'DELETE %s\n' "${url}" >>"${RC_CURL_LOG}"
    [ "${RC_DEL_FAIL}" = "1" ] && exit 5
    exit 0
fi
exit 22
STUB_EOF
chmod +x "${STUB}/kubectl" "${STUB}/curl"

export RC_KUB_LOG RC_CURL_LOG RC_NS_DELETED
export REGISTRY="127.0.0.1:5000"   # 桩 registry：假 curl 全量接管；入口 honors 预设 REGISTRY（deploy.sh REGISTRY="${REGISTRY:-...}"）
CAND="127.0.0.1:5000/andops/demo:v1"

reset_scenario() {
    : >"${RC_KUB_LOG}"; : >"${RC_CURL_LOG}"; rm -f "${RC_NS_DELETED}"
    RC_NS_PRESENT=1 RC_CAND_IMAGE="" RC_SNAP_DEPLOY="" RC_SNAP_POD="" RC_SNAP_FAIL=0 RC_DEL_FAIL=0 RC_DEAD_MARK=""
    export RC_NS_PRESENT RC_CAND_IMAGE RC_SNAP_DEPLOY RC_SNAP_POD RC_SNAP_FAIL RC_DEL_FAIL RC_DEAD_MARK
}
run_recycle() {  # $@ = 附加入口参数（如 --json）；stdout → $OUT；退出码直通
    PATH="${STUB}:${PATH}" bash "${ENTRY}" recycle --env test --branch "${BRANCH}" "$@" >"${OUT}" 2>/dev/null
}

# ---- (5-a) 幂等重入：ns 不存在 → rc=0，「已不存在」 ----
reset_scenario; RC_NS_PRESENT=0
rc=0; run_recycle || rc=$?
t "(5-a) 幂等重入 rc=0" "0" "${rc}"
t "(5-a) 报告含「已不存在」" "1" "$(grep -q '已不存在' "${OUT}" && echo 1 || echo 0)"

# ---- (5-b) 正常回收：ns 存在、候选空（本仓零工作负载常态）→ rc=0，「已回收」 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE=""
rc=0; run_recycle || rc=$?
t "(5-b) 正常回收 rc=0" "0" "${rc}"
t "(5-b) 报告含「已回收」" "1" "$(grep -q '已回收' "${OUT}" && echo 1 || echo 0)"
t "(5-b) ns 删除已发起并复核" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 1 || echo 0)"

# ---- (5-c) 仍被引用：候选 digest 被快照（排除目标 ns）共享 → rc=0 + 引用方，对象零删除 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_POD="holdns/holder ${CAND}"
rc=0; run_recycle || rc=$?
t "(5-c) 仍被引用 rc=0（合法成功态，不判失败）" "0" "${rc}"
t "(5-c) 报告含「仍被引用」+「引用方」" "1" "$(grep -q '仍被引用' "${OUT}" && grep -q '引用方' "${OUT}" && echo 1 || echo 0)"
t "(5-c) 被引用对象零删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"

# ---- (5-d) 删除失败：删除请求被拒 → rc=1（旧实现此处恒 rc=0，断言反向卡住修复） ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_DEL_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-d) 删除失败 rc=1（聚合非零）" "1" "${rc}"
t "(5-d) 报告含「删除失败」" "1" "$(grep -q '删除失败' "${OUT}" && echo 1 || echo 0)"

# ---- (5-e) 快照全停：采集失败 → rc=2，零删除（一个对象都不删，含 ns 不删） ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-e) 快照采集失败全停 rc=2" "2" "${rc}"
t "(5-e) 报告含「全停」" "1" "$(grep -q '全停' "${OUT}" && echo 1 || echo 0)"
t "(5-e) 零镜像删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"
t "(5-e) ns 未删（全停，禁「只删 ns」降级）" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (5-f) --json 机器读面：仍被引用场景可解析 + 逐项状态 + 聚合退出码 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_POD="holdns/holder ${CAND}"
rc=0; run_recycle --json || rc=$?
t "(5-f) --json 仍被引用 rc=0" "0" "${rc}"
j="$("${PY}" - "${OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["rc"] == 0, d
assert d["summary"]["referenced"] == 1, d
assert d["items"][0]["state"] == "referenced", d
assert "引用方" in d["items"][0]["reason"], d
print("ok")
PY_EOF
)"
t "(5-f) --json 可解析且逐项状态完备" "ok" "${j}"

# ---- (5-g) --json 聚合退出码与 items 一致（删除失败 → rc=1） ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_DEL_FAIL=1
rc=0; run_recycle --json || rc=$?
t "(5-g) --json 删除失败 rc=1" "1" "${rc}"
j="$("${PY}" - "${OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["rc"] == 1, d
assert d["summary"]["failed"] == 1, d
assert d["items"][0]["state"] == "failed", d
print("ok")
PY_EOF
)"
t "(5-g) --json 聚合退出码与 items 一致" "ok" "${j}"

# ---- (5-h) 快照死引用不阻断判据：快照含 registry 已无 manifest 的引用（404）→ 判据仍建立，候选正常放行 ----
# 真集群实证（20261105 101）：共享 registry 上他项目删镜像未删 Pod 的陈旧引用曾致全停；死引用不可能再拉起，不贡献保留集。
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"
RC_SNAP_DEPLOY="other/app1 127.0.0.1:5000/other/alive:v1 127.0.0.1:5000/other/dead:v1"; RC_DEAD_MARK="other/dead"
export RC_SNAP_DEPLOY RC_DEAD_MARK
rc=0; run_recycle || rc=$?
t "(5-h) 快照含死引用 rc=0（不全停）" "0" "${rc}"
t "(5-h) 候选未被死引用阻断（DELETE 已发起）" "1" "$(grep -q 'DELETE ' "${RC_CURL_LOG}" && echo 1 || echo 0)"
t "(5-h) 候选被报已回收（活引用未误伤判据放行）" "1" "$(grep -q '已回收' "${OUT}" && echo 1 || echo 0)"

# ---- (5-i) 候选为死引用：registry 已无此 manifest → 「已不存在」态、零删除、rc=0 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="127.0.0.1:5000/andops/dead:v9"; RC_DEAD_MARK="andops/dead"
export RC_CAND_IMAGE RC_DEAD_MARK
rc=0; run_recycle || rc=$?
t "(5-i) 候选死引用 rc=0（已不存在态）" "0" "${rc}"
t "(5-i) 报告含「已不存在」（absent 逐项行）" "1" "$(grep -q 'registry 无此 manifest' "${OUT}" && echo 1 || echo 0)"
t "(5-i) 零删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"

# 桩环境收敛：unset 后集群链用真实 kubectl/registry（cleanup 同理）
unset REGISTRY RC_NS_PRESENT RC_CAND_IMAGE RC_SNAP_DEPLOY RC_SNAP_POD RC_SNAP_FAIL RC_DEL_FAIL RC_DEAD_MARK

# ================================================================
# (6n) 迭代目录页脚守卫（离线，无需集群）：同名迭代目录页脚与当前分支不符
#      -> 入口非零退出且输出两侧分支名（AGENTS-docs.md §1.8：fail-closed，不静默复用）
# ================================================================
GUARD_BRANCH="contract-guard-$(date +%s)"
GUARD_DIR="${REPO_ROOT}/dev-notes/$(date +%Y.%m)-${GUARD_BRANCH}"
mkdir -p "${GUARD_DIR}"
printf '# 迭代：页脚守卫负例\n\n**分支**：contract-other-branch\n**批次**：%s\n' "$(date +%Y.%m)" >"${GUARD_DIR}/README.md"
rc=0; bash "${ENTRY}" test --layer unit --env test --branch "${GUARD_BRANCH}" >"${OUT}" 2>&1 || rc=$?
t "(6n) 页脚不符 rc≠0（fail-closed）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(6n) 输出含两侧分支名" "1" "$(grep -q "${GUARD_BRANCH}" "${OUT}" && grep -q 'contract-other-branch' "${OUT}" && echo 1 || echo 0)"
rm -rf "${GUARD_DIR}"; GUARD_DIR=""

# ================================================================
# (1)(2)(3)(5r)(6) 目标机全动词链（kubectl 缺失 → 显式 SKIP，不计 fail）
# ================================================================
if command -v kubectl >/dev/null 2>&1; then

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
    bash "${ENTRY}" check --json >"${OUT}" 2>/dev/null
    overall="$(jqf "${OUT}" overall)"
    t "(3) check overall ∈ {pass,fail}" "1" "$([ "${overall}" = "pass" ] || [ "${overall}" = "fail" ] && echo 1 || echo 0)"
    if [ "${overall}" = "fail" ]; then
        r="$(jqf "${OUT}" reason)"
        t "(3) fail 时 reason 非空" "1" "$([ -n "${r}" ] && echo 1 || echo 0)"
    else
        t "(3) fail 时 reason 非空" "1" "1"
    fi

    # ---- (5r) recycle 真集群：首次「已回收」、重入「已不存在」，均 rc=0（幂等） ----
    rc=0; bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >"${OUT}" 2>/dev/null || rc=$?
    t "(5r) recycle 真集群首次 rc=0" "0" "${rc}"
    t "(5r) 报告含四态聚合（已回收/已不存在）" "1" "$(grep -q -e '已回收' -e '已不存在' "${OUT}" && echo 1 || echo 0)"
    rc=0; bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >"${OUT}" 2>/dev/null || rc=$?
    t "(5r) recycle 重入 rc=0（「已不存在」路径）" "0" "${rc}"

    # ---- (6) e2e 全动词演练（GUARD=1：入口 e2e 末步会反向调用本测试，置位截断防递归）----
    FEATDIR="$(printf '%s' "${BRANCH}" | sed 's#^feature/##; s#/#-#g')"
    rc=0; AM_CONTRACT_GUARD=1 bash "${ENTRY}" test --layer e2e --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
    t "(6) e2e rc=0" "0" "${rc}"
    # 无迭代目录（contract-* 分支无批次）：证据回落根 dev-notes/test-reports/<执行单元>/（AGENTS-test.md §3.2）
    t "(6) e2e 无迭代目录时证据落根路径（latest/e2e/ 无 app 段）" "1" "$([ -f "${REPO_ROOT}/dev-notes/test-reports/${FEATDIR}/latest/e2e/summary.json" ] && echo 1 || echo 0)"

    # ---- (6i) 已建迭代目录：证据落迭代内 test-reports/（AGENTS-docs.md §1.8 迭代键）----
    ITER_BRANCH="contract-iter-$(date +%s)"
    ITER_DIR="${REPO_ROOT}/dev-notes/$(date +%Y.%m)-${ITER_BRANCH}"
    mkdir -p "${ITER_DIR}"
    printf '# 迭代：契约演练\n\n**分支**：%s\n**批次**：%s\n' "${ITER_BRANCH}" "$(date +%Y.%m)" >"${ITER_DIR}/README.md"
    rc=0; AM_CONTRACT_GUARD=1 bash "${ENTRY}" test --layer e2e --env test --branch "${ITER_BRANCH}" >/dev/null 2>&1 || rc=$?
    t "(6i) 已建迭代目录 e2e rc=0" "0" "${rc}"
    t "(6i) 证据落迭代内 test-reports/latest/e2e/" "1" "$([ -f "${ITER_DIR}/test-reports/latest/e2e/summary.json" ] && echo 1 || echo 0)"
    t "(6i) 根路径不落证据（不双写）" "1" "$([ -e "${REPO_ROOT}/dev-notes/test-reports/${ITER_BRANCH}" ] && echo 0 || echo 1)"
    bash "${ENTRY}" recycle --env test --branch "${ITER_BRANCH}" >/dev/null 2>&1
    rm -rf "${ITER_DIR}"; ITER_DIR=""

else
    echo "无集群环境（缺 kubectl）：(1)(2)(3)(5r)(6) 目标机全动词链 SKIP（五场景矩阵已离线覆盖）"
    sk "(1) build 空清单幂等（需集群）"
    sk "(2) up 幂等建 ns（需集群）"
    sk "(3) check 就绪读面 JSON（需集群）"
    sk "(5r) recycle 真集群幂等重入（需集群）"
    sk "(6) e2e 全动词演练（需集群）"
    sk "(6i) 已建迭代目录证据落迭代内（需集群）"
fi

echo
printf 'entry-contract.test: pass=%d fail=%d skip=%d\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
