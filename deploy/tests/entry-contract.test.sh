#!/usr/bin/env bash
# ================================================================
# @component: aindops-deploy-domain/tests/entry-contract
# @desc:      部署域入口动词契约校验（宿主侧执行；AM_CONTRACT_GUARD=1 防递归）：
#             (5)  recycle 契约场景矩阵 —— 假 kubectl / 假 curl 桩（临时目录 PATH
#                  注入，离线确定性，不依赖集群；判据 norms/flow/AGENTS-deploy.md §3.2）：
#                  a 幂等重入 rc=0（已不存在）/ b 正常回收 rc=0（已回收）/
#                  c 仍被引用 rc=0（附引用方，记「不应删」）/ d 删除失败 rc=1 /
#                  e 判据不可得（快照失败 + 候选非空）rc=0、候选记「不应删」、ns 照删 /
#                  f 空候选免采快照（快照桩失败也不触发采集，ns 照删）/
#                  g 逐类记因（采集失败报因点名失败类型）/ h 目标事实不可得 rc=2 全停（零删除、ns 不删），
#                  + --json 机器读面可解析与四态 / 聚合退出码断言；
#             (7)  job_run 等待谓词契约三场景 —— 同假 kubectl 桩，离线确定性（判据
#                  norms/flow/AGENTS-deploy.md §3.3 等待语义早失败义务）：a 失败早返回（首查即
#                  Failed 含 reason：输出 Job 名 + reason=、调用序列轮询 GET 而非长 timeout
#                  wait、logs 转储被调用）/ b 首查空 conditions 次查 Complete（空 conditions
#                  继续等待；新旧实现皆绿的回归守卫）/ c 恒进行态 + ANDOPS_JOB_WAIT_BUDGET
#                  短预算注入（预算到点走超时兜底出口，超时仍为最后出口）；
#             (8)  底座拆分契约 —— job_submit 提交即返（无等待段、无同名替换）/
#                  job_poll conditions 四态判定（AM_LIB_ONLY 直测，判据 design.md D8）；
#             (9)  test --async 异步提交 —— 句柄格式（fp8 与 fingerprint 一致）/
#                  hostPath 嵌套 ns / 提交即返 + 认领行写入 / ns 内重名显式报错（判据 design.md D1/D6）；
#             (10) wait burst 等待 —— rc 词汇四态 / 空闲合成心跳 / 观测中断不早失败 /
#                  事件回放去重 / --json 面分离（判据 design.md D2/D3/D4）；
#             (11) test --collect 收证 + recycle 一次性域 GC —— 认领锚 / 句柄校验 /
#                  ns 删除连带 GC / 认领清扫面（判据 design.md D6/D8）；
#             (5r) recycle 真集群幂等重入（仅目标机，桩外部效度补足）；
#             (1)  build   空清单幂等成功、零镜像产出；
#             (2)  up      仅幂等建 ns、无工作负载；
#             (3)  check   就绪读面 JSON 契约（overall / fail 必带 reason）；
#             (6)  e2e     全动词演练产出整项目一份证据（latest/e2e/，无 app 段）；
#                          无迭代目录时证据回落根 dev-notes/test-reports/<收容批次>/，
#                          已建迭代目录（dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/）时证据落迭代内 test-reports/；
#             (6n) 迭代目录页脚守卫（离线）：同名目录页脚与当前分支不符 -> 非零退出（fail-closed）；
#             (6d) 迭代目录解析·日粒度批次（目标机）：日格式命中落迭代内 / 月格式退役回落根路径。
#             （原 (4) unit 自举场景已删除：自举语义由真实 unit 层每轮覆盖——验证管线偏序 unit 先于 build/up。）
#             [必须] 五场景矩阵与 (7)-(11) 契约组任意环境可跑且绿（桩离线）；(1)(2)(3)(5r)(6)(6d) 依赖目标机
#             （kubectl + 本地 registry 可达）——无 kubectl 环境显式 SKIP（执行条件缺失，
#             非契约失败，不计 fail）。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENTRY="${DEPLOY_ENTRY:-${HERE}/../deploy.sh}"
REAL_ENTRY="${ENTRY}"   # 库模式派生（ns_derive 等）恒用真实入口；ENTRY 可在用例内临时改写（如自清覆盖面断言）
REPO_ROOT="$(cd "${HERE}/../.." && pwd)"
BRANCH="${DEPLOY_TEST_BRANCH:-contract-$(date +%s)}"
NS_PREFIX_NS="aindops-${BRANCH}"   # 与入口派生一致（namespace=aindops、ns_prefix 空）

pass=0; fail=0; skip=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1));
      else printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
sk() { printf '  SKIP  %s\n' "$1"; skip=$((skip+1)); }
PY="$(command -v python3 || command -v python)"
jqf() { "${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));print(d.get('$2',''))" "$1" 2>/dev/null; }

WORK="$(mktemp -d)"
# 证据沙箱基座（retire-fallback-evidence-face 2.1）：显式 EV_ROOT/EV_LATEST 双段 → 入口完全采用环境值
# （F-27 引入），契约用例的证据面整体钉入一次性沙箱，不落真实分支证据面；cleanup 随 WORK 一并清。
SANDBOX="${WORK}/ev-root"
export EV_ROOT="${SANDBOX}" EV_LATEST=latest
export ANDOPS_ALLOW_DIRTY=1   # D4 测试缝：契约测试本就在脏工作树上运行；默认档（脏树拒提交）由组 (18) 单独断言，[禁止] 进生产路径
ITER_DIR=""      # (6i) 临时迭代目录（cleanup 兜底，防中断留垃圾）
GUARD_DIR=""     # (6n) 页脚守卫负例目录（同上）
D6D_DIR=""       # (6d) 日粒度解析用例目录（同上；kubectl 守卫内赋值）
D6M_DIR=""       # (6d) 月粒度退役负例目录（同上）
P14A=""          # (14)(22) --iteration 探针迭代目录（cleanup 兜底，防中断留垃圾）
P14B=""          # (14)(22) 页脚冲突探针迭代目录（同上）
D18_DIRTY=""     # (18) 受控脏树夹具（非排除段，测试自造自删）
D18_EXCLUDED=""  # (18) 排除段内夹具（验证排除面过滤）
_ns_of() { # $1=分支 → ns（库模式经入口 ns_derive 派生——派生规则单源）；空分支返回 1
    [ -n "${1:-}" ] || return 1
    AINDOPS_HOME="${WORK:-/tmp}" BRANCH="$1" \
        bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || exit 1; ns_derive "$BRANCH"' \
        bash "${REAL_ENTRY}" 2>/dev/null
}

recycle_branch() { # $1=分支（空即跳过）——逐分支**显式**回收（F-33：契约轮每个派生 ns 都要收回）
    local b="${1:-}" ns
    [ -n "${b}" ] || return 0
    ns="$(_ns_of "${b}")"
    if [ -n "${ns}" ]; then
        bash "${ENTRY}" recycle --env test --ns "${ns}" --branch "${b}" >/dev/null 2>&1 || true
    else
        bash "${ENTRY}" recycle --env test --branch "${b}" >/dev/null 2>&1 || true
    fi
}

cleanup() {
    # 本轮每条派生分支各回收一次（F-33）：只回收 BRANCH / ITER_BRANCH 会漏掉 GUARD / D6D / D6M 派生的 ns
    recycle_branch "${BRANCH}"
    recycle_branch "${GUARD_BRANCH:-}"
    recycle_branch "${D6D_BRANCH:-}"
    recycle_branch "${D6M_BRANCH:-}"
    recycle_branch "${ITER_BRANCH:-}"
    # 自身证据沙箱（branch=contract-<ts> 一次性唯一值）：契约证据不落真实分支证据面；case 守卫防误删 DEPLOY_TEST_BRANCH 覆盖场景
    case "${BRANCH}" in contract-*) rm -rf "${SANDBOX}" ;; esac
    [ -n "${ITER_DIR}" ] && rm -rf "${ITER_DIR}"
    [ -n "${GUARD_DIR}" ] && rm -rf "${GUARD_DIR}"
    [ -n "${D6D_DIR}" ] && rm -rf "${D6D_DIR}"
    [ -n "${D6M_DIR}" ] && rm -rf "${D6M_DIR}"
    [ -n "${P14A}" ] && rm -rf "${P14A}"
    [ -n "${P14B}" ] && rm -rf "${P14B}"
    [ -n "${D18_DIRTY}" ] && rm -f "${D18_DIRTY}"
    [ -n "${D18_EXCLUDED}" ] && rm -f "${D18_EXCLUDED}"
    rm -rf "${WORK}" 2>/dev/null
}
trap cleanup EXIT

[ -x "${ENTRY}" ] || { echo "入口不存在或不可执行：${ENTRY}"; exit 1; }

# ================================================================
# (0) home 根解析（D-47）：默认 / AINDOPS_HOME / 旧名 ANDOPS_HOME 兼容
# ================================================================
rc=0; out="$(env -u AINDOPS_HOME -u ANDOPS_HOME HOME=/root bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || exit 1; resolve_aindops_home' bash "${REAL_ENTRY}")" || rc=$?
t "(0-a) 默认根 = ~/.aindops" "0|/root/.aindops" "${rc}|${out}"

rc=0; out="$(env -u ANDOPS_HOME AINDOPS_HOME=/tmp/ah bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || exit 1; resolve_aindops_home; printf "\n%s" "$(andops_tmp_root)"' bash "${REAL_ENTRY}")" || rc=$?
t "(0-b) 新名覆盖 + 一次性域 tmp/aindops" "0|/tmp/ah|/tmp/ah/tmp/aindops" "${rc}|$(printf '%s' "${out}" | sed -n '1p')|$(printf '%s' "${out}" | sed -n '2p')"

_err0c="${WORK}/home-warn.err"
rc=0; out="$(env -u AINDOPS_HOME ANDOPS_HOME=/tmp/legacy bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || exit 1; resolve_aindops_home' bash "${REAL_ENTRY}" 2>"${_err0c}")" || rc=$?
warn=0; grep -q 'ANDOPS_HOME' "${_err0c}" 2>/dev/null && warn=1
t "(0-c) 旧名兼容读取 + 告警" "0|/tmp/legacy|1" "${rc}|${out}|${warn}"

# ================================================================
# (5) recycle 契约五场景矩阵（离线；假 kubectl + 假 curl 桩，逐命令 PATH 前置注入）
# ================================================================
# 桩数据形态样例出处（防桩与真实形态漂移）：
#   - kubectl -o jsonpath 输出：记录行 = "<ns>/<名> <镜像>..."（range 以 {"\n"} 分记录、
#     {" "} 分镜像；Deployment/Job 经 .spec.template.spec、CronJob 经 .spec.jobTemplate.spec.template.spec、
#     Pod 直接 .spec——与 verb_recycle 采集命令逐段同构）；候选面（Pods -n）为纯镜像引用行；
#   - registry digest 解析响应头：Docker-Content-Digest（OCI Distribution Spec v2），
#     桩按 manifest 路径 sha256 确定性派生，候选与快照同串必得同 digest；
#   - 删除证据：DELETE rc + 事后复核 GET（对象已消失 = 404 → rc22）；
#   - (8)-(11) 异步动词面：get job 的 conditions jsonpath 形态（range .status.conditions[*]
#     以 "=" 拼 type/reason，空数组输出空——batch/v1 status.conditions 真实边界，spike 实证
#     失败约 6-7s 可判：dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md）；
#     get events 的 custom-columns 五列行形态（TS COUNT KIND NAME REASON，与 spike 同构）；
#     apply 体经 stdin 捕获（hostPath / backoffLimit 断言面）。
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
# F-82 执行侧判据不可得档（RC_KSTUB_MODE=unreachable）：全部调用连接类失败——
# rc=1 + stderr connection refused（无 not found 字样），模拟「本机无 kubectl 上下文 /
# 集群不可达」的失败形态（verb_recycle 探针与三触达点的分类输入）。
if [ "${RC_KSTUB_MODE:-}" = "unreachable" ]; then
    printf 'The connection to the server 127.0.0.1:6443 was refused - did you specify the right host or port?\n' >&2
    exit 1
fi
# F-61 守卫读取面（pods / jobs 的 `-o json` 形态，调用可能带前置 `-n <ns>`）：
# 默认空集（等价「ns 内无 Running pod」）；需要 stale 场景时用 RC_PODS_JSON / RC_JOBS_JSON 覆写。
case "$*" in
    *"get pods -o json"*)
        v="${RC_PODS_JSON:-}"; [ -n "${v}" ] || v='{"items":[]}'
        printf '%s\n' "${v}"; exit 0 ;;
    *"get jobs -o json"*)
        v="${RC_JOBS_JSON:-}"; [ -n "${v}" ] || v='{"items":[]}'
        printf '%s\n' "${v}"; exit 0 ;;
esac
case "$1:$2" in
    get:ns)
        # F-82 ns-notfound 档：get ns 恒 NotFound（真幂等重入分类的回归锁 (5-l) 输入面）
        if [ "${RC_KSTUB_MODE:-}" = "ns-notfound" ]; then
            printf 'Error from server (NotFound): namespaces "%s" not found\n' "${3}" >&2
            exit 1
        fi
        # 桩保真度：真 kubectl 对不存在 ns 必带 NotFound stderr（ns_state 的 absent 分类依据）
        [ "${RC_NS_PRESENT}" = "1" ] || { printf 'Error from server (NotFound): namespaces "%s" not found\n' "${3}" >&2; exit 1; }
        [ -e "${RC_NS_DELETED}" ] && { printf 'Error from server (NotFound): namespaces "%s" not found\n' "${3}" >&2; exit 1; }
        printf '%s\n' "${3}"
        exit 0 ;;
    get:pods)
        [ "${RC_CAND_FAIL:-0}" = "1" ] && { printf 'Error from server (Forbidden): pods is forbidden\n' >&2; exit 1; }
        [ -n "${RC_CAND_IMAGE}" ] && printf '%s\n' "${RC_CAND_IMAGE}"
        exit 0 ;;
    get:job)
        # 对象侧对账档（(5-j)）：jsonpath 含 .items[*] 即「Job 列表」形态，输出 RC_SWEEP_JOBS 行
        if printf '%s' "$*" | grep -qF '.items['; then
            printf '%b\n' "${RC_SWEEP_JOBS:-}"
            exit 0
        fi
        # (17) 同名探测面：-o 'jsonpath={.status.active}{"|"}{.status.conditions[*].type}' --ignore-not-found
        # 档位 RC_JOB_STATE ∈ absent（空输出）/ active（"1|"）/ complete（"|Complete"）/
        # failed（"|Failed"）/ 其他值（连接类失败，rc=1）。形态出处：batch/v1 Job status 字段。
        if printf '%s' "$*" | grep -qF '.status.active'; then
            case "${RC_JOB_STATE:-absent}" in
                absent) : ;;
                active) printf '1|' ;;
                complete) printf '|Complete' ;;
                failed) printf '|Failed' ;;
                *) printf 'Error from server: dial tcp 127.0.0.1:6443: connect: connection refused\n' >&2
                   exit 1 ;;
            esac
            exit 0
        fi
        # (7) 等待谓词轮询面：kubectl get job -o jsonpath='{range .status.conditions[*]}{.type}{"="}{.reason}{"\n"}{end}'
        # 桩形态出处：batch/v1 Job status.conditions 元素字段 type（终态 Complete / Failed）+ reason
        # （可缺省，缺省输出空串即「Complete=」行）；range 空数组 → 空输出（Job 刚 apply 后
        # conditions 未填充的真实边界，场景 b 守卫点）。
        # (8)(10) 扩展档（异步 change 合入）：complete 直判 / interrupt 中断计数 / absent 档；
        # interrupt 档 = 前 RC_JOB_FAIL_TIMES 次 exit 1（观测中断，wait 场景 c 用，计数驱动）
        # 单单位判定回归档（RC_JOB_MAP）：按 job 名前缀给出各自终态，供「两单位先败后过」用例
        job_name="$3"
        if [ -n "${RC_JOB_MAP:-}" ] && [ -f "${RC_JOB_MAP}" ]; then
            map_mode="$(awk -v j="${job_name}" 'index(j,$1)==1 {print $2; exit}' "${RC_JOB_MAP}")"
            [ -n "${map_mode}" ] && RC_JOB_COND_MODE="${map_mode}"
        fi
        if [ "${RC_JOB_COND_MODE:-}" = "interrupt" ]; then
            n="$(cat "${RC_JOB_SEQ}" 2>/dev/null || printf '0')"; n=$((n+1)); printf '%s' "${n}" >"${RC_JOB_SEQ}"
            [ "${n}" -le "${RC_JOB_FAIL_TIMES:-0}" ] && exit 1
            exit 0
        fi
        # (13) NotFound 分型档（§三 wait/collect NotFound 分类语义）：RC_JOB_NOTFOUND=1 恒 NotFound；
        # RC_JOB_NOTFOUND_AFTER=K 前 K 轮按当前档位应答、之后起恒 NotFound（轮中对象消失场景）。
        # 与 RC_JOB_ABSENT（静默 exit 1，连接类观测中断既有语义）分型——NotFound 必须带 not found stderr。
        if [ "${RC_JOB_NOTFOUND:-0}" = "1" ]; then
            printf 'Error from server (NotFound): jobs.batch "%s" not found\n' "${job_name}" >&2
            exit 1
        fi
        if [ -n "${RC_JOB_NOTFOUND_AFTER:-}" ]; then
            n="$(cat "${RC_JOB_SEQ}" 2>/dev/null || printf '0')"; n=$((n+1)); printf '%s' "${n}" >"${RC_JOB_SEQ}"
            if [ "${n}" -gt "${RC_JOB_NOTFOUND_AFTER}" ]; then
                printf 'Error from server (NotFound): jobs.batch "%s" not found\n' "${job_name}" >&2
                exit 1
            fi
        fi
        [ "${RC_JOB_ABSENT:-0}" = "1" ] && exit 1
        case "${RC_JOB_COND_MODE:-}" in
            failed) printf 'Failed=%s\n' "${RC_JOB_REASON:-BackoffLimitExceeded}" ;;
            complete) printf 'Complete=\n' ;;
            complete-after-empty)   # 首查空 conditions，次查起 Complete（RC_JOB_SEQ 计数文件驱动）
                n="$(cat "${RC_JOB_SEQ}" 2>/dev/null || printf '0')"; n=$((n+1)); printf '%s' "${n}" >"${RC_JOB_SEQ}"
                [ "${n}" -ge 2 ] && printf 'Complete=\n' ;;
            inprogress) : ;;   # 恒进行态：conditions 恒空（无终态可判）
        esac
        exit 0 ;;
    get:events)
        # (10) wait 脉搏面：kubectl get events -n <ns> -o custom-columns（B2 形态，spike 实证）
        # 列序 = TS COUNT KIND NAME REASON（custom-columns=...:.lastTimestamp,...:.count,...）
        # 档位 replay：首查输出 RC_EVENTS_BASE 集，次查起追加 RC_EVENTS_EXTRA 行（回放去重断言面）
        case "${RC_EVENTS_MODE:-}" in
            empty) : ;;
            rich)   printf '%b\n' "${RC_EVENTS_BASE}" ;;
            replay)
                n="$(cat "${RC_JOB_SEQ}" 2>/dev/null || printf '0')"; n=$((n+1)); printf '%s' "${n}" >"${RC_JOB_SEQ}"
                printf '%b\n' "${RC_EVENTS_BASE}"
                [ "${n}" -ge 2 ] && printf '%b\n' "${RC_EVENTS_EXTRA}" ;;
        esac
        exit 0 ;;
    apply:-n)
        # (9) 异步提交面：apply 体 stdin 捕获（hostPath / backoffLimit 断言）+ 重名失败档
        if [ "${RC_APPLY_FAIL:-0}" = "1" ]; then
            cat >/dev/null
            printf 'Error from server (AlreadyExists): jobs "%s" already exists in namespace "%s"\n' "${RC_APPLY_DUP:-andops-x}" "${3}" >&2
            exit 1
        fi
        body="${RC_APPLY_BODY:-${AINDOPS_HOME:-/tmp}/apply.last}"
        mkdir -p "$(dirname "${body}")"
        cat >"${body}"
        # 单单位判定回归档（RC_JOB_FILE_MAP）：按 job 名前缀预置一次性域事实（rc.txt + junit.xml），
        # 使同步路径能覆盖「前一个单位失败、后一个单位通过」的真实终态组合
        if [ -n "${RC_JOB_FILE_MAP:-}" ] && [ -f "${RC_JOB_FILE_MAP}" ]; then
            job_name="$(sed -n 's/^  name: //p' "${body}" | head -1)"
            out_dir="$(sed -n 's#.*hostPath: {path: \(.*\), type: DirectoryOrCreate}.*#\1#p' "${body}" | head -1)"
            if [ -n "${out_dir}" ]; then
                while read -r pfx jrc jt js; do
                    [ -n "${pfx:-}" ] || continue
                    case "${job_name}" in
                        ${pfx}*) : ;;
                        *) continue ;;
                    esac
                    mkdir -p "${out_dir}"
                    printf 'runner rc=%s\n' "${jrc}" >"${out_dir}/rc.txt"
                    # F-83 static 同步档：Job 名 andops-static-<检查名>-<epoch> → 预置 checks/<检查名>.rc
                    # （evidence_emit_check 只读 checks/<name>.rc，同步 static 离线全链出证用）
                    case "${job_name}" in
                        andops-static-*)
                            static_name="${job_name#andops-static-}"; static_name="${static_name%-*}"
                            mkdir -p "${out_dir}/checks"
                            printf 'check rc=%s\n' "${jrc}" >"${out_dir}/checks/${static_name}.rc" ;;
                    esac
                    [ "${jt:-}" = "-" ] || printf '<testsuites><testsuite name="stub" tests="%s" failures="%s" errors="0" skipped="0"></testsuite></testsuites>\n' "${jt}" "${js:-0}" >"${out_dir}/junit.xml"
                    break
                done <"${RC_JOB_FILE_MAP}"
            fi
        fi
        exit 0 ;;
    get:deploy,sts,ds,rs,job|get:cronjob|get:pod)
        # 采集失败档：RC_SNAP_FAIL=1 令全部三类失败；(5-g) 逐类记因档按 RC_SNAP_FAIL_KIND 指定单一类别组
        if [ "${RC_SNAP_FAIL}" = "1" ] || { [ -n "${RC_SNAP_FAIL_KIND:-}" ] && [ "${RC_SNAP_FAIL_KIND}" = "$2" ]; }; then
            printf 'Error from server (Forbidden): %s is forbidden\n' "$2" >&2
            exit 1
        fi
        case "$1:$2" in
            get:deploy,sts,ds,rs,job) [ -n "${RC_SNAP_DEPLOY}" ] && printf '%s\n' "${RC_SNAP_DEPLOY}" ;;
            get:pod)                  [ -n "${RC_SNAP_POD}" ] && printf '%s\n' "${RC_SNAP_POD}" ;;
        esac
        exit 0 ;;
    delete:ns)
        if [ "${RC_NS_DELETE_FAIL:-0}" = "1" ]; then exit 1; fi
        : >"${RC_NS_DELETED}"
        printf 'DELETE-NS %s\n' "$*" >>"${RC_KUB_LOG}"
        exit 0 ;;
    delete:job)
        # F-83 同步收证即删 Job 的失败记账档：RC_DEL_JOB_FAIL=1 → 删除请求失败（rc=1），
        # 断言「动词 rc 不变 + log 记账」（删除失败不改证据判定，TTL 兜底）。
        [ "${RC_DEL_JOB_FAIL:-0}" = "1" ] && exit 1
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
if [ "${mode}" = "get" ]; then
    # tags/list 桩：check 就绪读面需要的 runner 镜像 tag 集合（与 agents-defaults machine 段一致）
    case "${url}" in
        */tags/list) printf '{"tags":["3.14","26","latest","py","node"]}\n'; exit 0 ;;
    esac
fi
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
    RC_CAND_FAIL=0 RC_SNAP_FAIL_KIND="" RC_KSTUB_MODE="" RC_DEL_JOB_FAIL=0
    export RC_NS_PRESENT RC_CAND_IMAGE RC_SNAP_DEPLOY RC_SNAP_POD RC_SNAP_FAIL RC_DEL_FAIL RC_DEAD_MARK RC_CAND_FAIL RC_SNAP_FAIL_KIND RC_KSTUB_MODE RC_DEL_JOB_FAIL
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
t "(5-c) 报告含「不应删」+「引用方」" "1" "$(grep -q '不应删' "${OUT}" && grep -q '引用方' "${OUT}" && echo 1 || echo 0)"
t "(5-c) 被引用对象零删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"

# ---- (5-d) 删除失败：删除请求被拒 → rc=1（旧实现此处恒 rc=0，断言反向卡住修复） ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_DEL_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-d) 删除失败 rc=1（聚合非零）" "1" "${rc}"
t "(5-d) 报告含「删除失败」" "1" "$(grep -q '删除失败' "${OUT}" && echo 1 || echo 0)"

# ---- (5-e) 判据不可得：快照采集失败 + 候选非空 → 候选记「不应删」，ns 照删，rc=0 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-e) 判据不可得 rc=0（ns 仍回收）" "0" "${rc}"
t "(5-e) 报告含「不应删」+「判据不可得」" "1" "$(grep -q '不应删' "${OUT}" && grep -q '判据不可得' "${OUT}" && echo 1 || echo 0)"
t "(5-e) 零镜像删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"
t "(5-e) ns 已删（判据失败不阻断 ns 回收）" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 1 || echo 0)"
t "(5-e) 报因点名失败类型" "1" "$(grep -q 'deploy,sts,ds,rs,job' "${OUT}" && echo 1 || echo 0)"

# ---- (5-g) 空候选免采：候选空 + 快照桩失败 → 不触发采集，rc=0，ns 照删 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE=""; RC_SNAP_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-g) 空候选免采 rc=0" "0" "${rc}"
t "(5-g) 未发起快照采集（免采证明）" "1" "$(grep -q 'get deploy,sts,ds,rs,job' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(5-g) ns 已删" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 1 || echo 0)"

# ---- (5-h) 逐类记因：单类别失败 → 报因点名该类型（不再只报「七类未取全」） ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_FAIL_KIND="cronjob"
rc=0; run_recycle || rc=$?
t "(5-h) 逐类记因 rc=0" "0" "${rc}"
t "(5-h) 报因含失败类型 cronjob" "1" "$(grep -q 'cronjob' "${OUT}" && echo 1 || echo 0)"

# ---- (5-i) 目标事实不可得：候选面读取失败 → rc=2 全停，零删除、ns 不删 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_FAIL=1
rc=0; run_recycle || rc=$?
t "(5-i) 目标事实不可得全停 rc=2" "2" "${rc}"
t "(5-i) 零镜像删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"
t "(5-i) ns 未删（全停，ns 是该批镜像的唯一索引）" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (5-j) 对象侧对账：终态 / 进行态 Job 各记一行「不应删」，不删对象（主删除归 TTL 与 collect） ----
reset_scenario; RC_NS_PRESENT=1
RC_SWEEP_JOBS="$(printf 'job-done True \njob-run False ')"
export RC_SWEEP_JOBS
mkdir -p "${WORK}/ev/unit/app"
: >"${WORK}/sweep.log"
PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/ahome" bash -c "export AM_LIB_ONLY=1; cd '${REPO_ROOT}'; source '${ENTRY}'; _sweep_jobs_account 'ns-x'" 2>"${WORK}/sweep.log"
t "(5-j) 对账两行" "2" "$(grep -c 'Job 对账' "${WORK}/sweep.log")"
t "(5-j) 进行态记「不应删」" "1" "$(grep 'job-run' "${WORK}/sweep.log" | grep -q '不应删' && echo 1 || echo 0)"
t "(5-j) 终态记「不应删」" "1" "$(grep 'job-done' "${WORK}/sweep.log" | grep -q '不应删' && echo 1 || echo 0)"
t "(5-j) 未删除对象（无 delete job 调用）" "1" "$(grep -q 'delete job' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (5-f) --json 机器读面：仍被引用场景可解析 + 逐项状态 + 聚合退出码 ----
reset_scenario; RC_NS_PRESENT=1; RC_CAND_IMAGE="${CAND}"; RC_SNAP_POD="holdns/holder ${CAND}"
rc=0; run_recycle --json || rc=$?
t "(5-f) --json 仍被引用 rc=0" "0" "${rc}"
j="$("${PY}" - "${OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["rc"] == 0, d
assert d["summary"]["retained"] == 1, d
assert d["items"][0]["state"] == "retained", d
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

# ---- (5-k) 执行侧判据不可得（F-82）：kubectl 连接类失败 → rc=2 全停、零删除、retained 附因（不记 absent） ----
reset_scenario; RC_KSTUB_MODE="unreachable"
rc=0; run_recycle || rc=$?
t "(5-k) 判据不可得全停 rc=2" "2" "${rc}"
t "(5-k) 报告含「不应删」+「判据不可得」（不记 absent）" "1" "$(grep -q '不应删' "${OUT}" && grep -q '判据不可得' "${OUT}" && echo 1 || echo 0)"
t "(5-k) 零镜像删除（无 DELETE 请求）" "1" "$([ -s "${RC_CURL_LOG}" ] && echo 0 || echo 1)"
t "(5-k) ns 未删（无 DELETE-NS，回收须在目标机执行）" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(5-k) 报因指名执行侧" "1" "$(grep -q '执行侧' "${OUT}" && echo 1 || echo 0)"
reset_scenario; RC_KSTUB_MODE="unreachable"
rc=0; run_recycle --json || rc=$?
t "(5-k) --json 全停 rc=2" "2" "${rc}"
j="$("${PY}" - "${OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["rc"] == 2, d
assert d["summary"]["retained"] == 1, d
assert d["summary"]["absent"] == 0, d
assert d["items"][0]["state"] == "retained", d
assert "执行侧" in d["items"][0]["reason"], d
assert "执行侧" in d.get("reason", ""), d
print("ok")
PY_EOF
)"
t "(5-k) --json retained=1 / absent=0 + reason 含执行侧" "ok" "${j}"

# ---- (5-l) ns NotFound 幂等回归锁（F-82 修复不得破坏真幂等重入）：NotFound → rc=0、「已不存在」 ----
reset_scenario; RC_KSTUB_MODE="ns-notfound"
rc=0; run_recycle || rc=$?
t "(5-l) NotFound 幂等 rc=0" "0" "${rc}"
t "(5-l) 报告含「已不存在」" "1" "$(grep -q '已不存在' "${OUT}" && echo 1 || echo 0)"
t "(5-l) ns 未删（幂等命中即返）" "1" "$(grep -q 'DELETE-NS' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ================================================================
# (7) job_run 等待谓词契约三场景（离线；判据 norms/flow/AGENTS-deploy.md §3.3 等待语义早失败义务）
# ================================================================
# 驱动方式：test --layer unit --app cli 全链进 job_run（假 kubectl 桩接管 ns / apply / 终态读 /
# logs 面，AINDOPS_HOME 沙箱化 JOB_OUT）。断言经 stderr 标记与 kubectl 调用留痕代理判定——桩即时
# 应答、无真实时长可测，job_run 内部 rc 不可直接观测，代理面映射见该分支迭代 `test-plan.md`
# 的场景矩阵。BRANCH=contract-<ts> 一次性分支：证据落根
# SANDBOX/${BRANCH}/（无迭代目录；EV_ROOT 显式钉入一次性沙箱；EXIT trap 随 WORK 清理），不污真实分支证据面。
# 红/绿判别（TDD）：现行实现「只等 complete」在桩面 wait 即返 rc0 → 场景 a / c 红（无 reason=
# 输出、调用序列含 wait 而无轮询 get）；轮询谓词实现 → 三场景全绿；场景 b 新旧皆绿。
ERR="${WORK}/err"
RC_JOB_SEQ="${WORK}/job.poll.seq"; export RC_JOB_SEQ
reset_wait_scenario() { # (7) 组场景复位：ns 在位（走 ns_ensure 免建路径）+ 终态条件脚本档位复位
    reset_scenario
    : >"${RC_JOB_SEQ}"
    RC_JOB_COND_MODE="" RC_JOB_REASON=""
    export RC_JOB_COND_MODE RC_JOB_REASON
}
run_test_unit() { # $@ = 附加 env 赋值（预算缝经 ANDOPS_JOB_WAIT_BUDGET 注入短预算）；stdout→$OUT、stderr→$ERR
    # [注意] 附加赋值必须经 env 中转：bash 不把 "$@" 的展开结果识别为赋值前缀（展开词按命令名处理）
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "$@" \
        bash "${ENTRY}" test --layer unit --app cli --branch "${BRANCH}" >"${OUT}" 2>"${ERR}"
}

# ---- (7-a) 失败早返回：首查即 Failed（backoffLimit:0 失败数秒可判，§3.3 禁止超时作唯一失败出口）----
reset_wait_scenario; RC_JOB_COND_MODE="failed"; RC_JOB_REASON="BackoffLimitExceeded"
rc=0; run_test_unit || rc=$?
t "(7-a) 失败提前终止输出含 Job 名与首要原因" "1" "$(grep -qE 'Job andops-unit-cli-[0-9]+ Failed \(reason=BackoffLimitExceeded\)' "${ERR}" && echo 1 || echo 0)"
t "(7-a) 判定走轮询 GET（调用序列含 get job）" "1" "$(grep -q '^get job ' "${RC_KUB_LOG}" && echo 1 || echo 0)"
t "(7-a) 非长 timeout wait 出口（调用序列不含 wait）" "1" "$(grep -q '^wait ' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(7-a) 失败诊断 logs 转储被调用" "1" "$(grep -q '^logs ' "${RC_KUB_LOG}" && echo 1 || echo 0)"

# ---- (7-b) 首查空 conditions 次查 Complete：空 conditions 必须继续等待（新旧实现皆绿的回归守卫）----
reset_wait_scenario; RC_JOB_COND_MODE="complete-after-empty"
rc=0; run_test_unit || rc=$?
t "(7-b) 等待段已进入（等待日志在 stderr）" "1" "$(grep -q '等待 Job andops-unit-cli-' "${ERR}" && echo 1 || echo 0)"
t "(7-b) 空 conditions 未误判失败（无 reason= 输出）" "1" "$(grep -q 'reason=' "${ERR}" && echo 0 || echo 1)"
t "(7-b) 空 conditions 未误判超时（无超时出口输出）" "1" "$(grep -q '等待超时' "${ERR}" && echo 0 || echo 1)"
t "(7-b) 成功路径零诊断转储（logs 未被调用）" "1" "$(grep -q '^logs ' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (7-c) 恒进行态 + 短预算注入：预算到点走超时兜底出口（超时仅兜底，不再充当失败主出口）----
reset_wait_scenario; RC_JOB_COND_MODE="inprogress"
rc=0; run_test_unit ANDOPS_JOB_WAIT_BUDGET=2 || rc=$?
t "(7-c) 预算到点超时退出（stderr 含超时提示）" "1" "$(grep -q '等待超时' "${ERR}" && echo 1 || echo 0)"
t "(7-c) 超时前经轮询 GET 判定（调用序列含 get job）" "1" "$(grep -q '^get job ' "${RC_KUB_LOG}" && echo 1 || echo 0)"
t "(7-c) 非长 timeout wait 出口（调用序列不含 wait）" "1" "$(grep -q '^wait ' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(7-c) 超时出口保留诊断转储（logs 被调用）" "1" "$(grep -q '^logs ' "${RC_KUB_LOG}" && echo 1 || echo 0)"

# ---- (7-d) 单单位判定不被聚合污染：两单位「先败后过」，失败单位的聚合 rc 不得改写通过单位的证据 ----
# 红/绿判别（TDD）：现行实现把聚合 rc 带进单单位判定（deploy.sh:931），第二个单位会被连带判 fail。
# 判据 design.md D1「同函数修正（聚合污染）」；桩按 job 名前缀预置各自终态事实（RC_JOB_MAP / RC_JOB_FILE_MAP）。
sync_map="${WORK}/sync.job.map"; sync_files="${WORK}/sync.job.files"
printf '%s complete\n%s complete\n' "andops-unit-aindops-" "andops-unit-cli-" >"${sync_map}"
printf '%s 1 2 1\n%s 0 2 0\n' "andops-unit-aindops-" "andops-unit-cli-" >"${sync_files}"
reset_wait_scenario
rc=0; RC_JOB_MAP="${sync_map}" RC_JOB_FILE_MAP="${sync_files}" \
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer unit --branch "${BRANCH}" >"${OUT}" 2>"${ERR}" || rc=$?
t "(7-d) 两单位异质结果：聚合退出码非零" "1" "${rc}"
t "(7-d) 失败单位证据 status=fail" "fail" \
    "$(jqf "${SANDBOX}/latest/unit/aindops/summary.json" status)"
t "(7-d) 通过单位证据 status=pass（不受前一单位失败污染）" "pass" \
    "$(jqf "${SANDBOX}/latest/unit/cli/summary.json" status)"

# ---- (7-e) 同步收证即删 Job（F-83）：终态收证后 delete job（同名防御之外的第二笔 delete）----
# 红/绿判别（TDD）：现行同步路径收证后只清一次性域——delete job 仅提交前同名防御 1 笔 → 计数 2 红；
# 实现后 2 笔（提交前防御 + 收证后即清）。
# [注意] RC_JOB_FILE_MAP 走命令域前缀赋值（(7-d) 先例）——[禁止] export：泄漏进 (8)/(9) 组会使
# LIB job_submit 预置无认领行域，sweep_orphans 对其 job_poll → (9-c) 调用序列断言误红（实测教训）。
unit_sync_files="${WORK}/unit.sync.files"
printf '%s 0 2 0\n' "andops-unit-cli-" >"${unit_sync_files}"
reset_wait_scenario; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; run_test_unit RC_JOB_FILE_MAP="${unit_sync_files}" || rc=$?
t "(7-e) 同步 unit rc=0（域内 rc=0 + junit 出证）" "0" "${rc}"
t "(7-e) 收证后删 Job（防御 + 收证 = 2 笔 delete job）" "2" "$(grep -c '^delete job andops-unit-cli-' "${RC_KUB_LOG}")"

# (8) 底座拆分契约（离线；判据 design.md D8：job_run 拆 job_submit / job_poll，同步形态复用底座）
# ================================================================
# 驱动方式：AM_LIB_ONLY=1 source 入口后直测内部函数（LIB 早退模式——实现任务 1.2 落地：
# 入口参数解析前遇 AM_LIB_ONLY=1 即早退，不触发 VERB 分发；测试规格的一部分）。
# BRANCH 经环境传入（ns 派生输入）；AINDOPS_HOME 沙箱化一次性域。
# 红/绿判别（TDD）：现行实现无 AM_LIB_ONLY（source 即 usage exit 2 → LIB_SOURCE_FAIL）且无
# job_submit / job_poll 函数——场景全红（红因：现行 job_run 提交与等待一体，无可独立调用面）。
ERR8="${WORK}/err8"
reset_lib() {
    reset_scenario
    : >"${RC_KUB_LOG}"
    RC_JOB_SEQ="${WORK}/lib.poll.seq"; : >"${RC_JOB_SEQ}"; export RC_JOB_SEQ
    RC_JOB_COND_MODE="" RC_JOB_REASON="" RC_APPLY_FAIL=0 RC_APPLY_BODY="" RC_APPLY_DUP=""
    export RC_JOB_COND_MODE RC_JOB_REASON RC_APPLY_FAIL RC_APPLY_BODY RC_APPLY_DUP
}
run_lib() { # $1=bash 片段（LIB source 后执行）；stdout → $OUT、stderr → ERR8；rc = 片段末命令
    # bash -c 的首个尾随参数是 $0（占位）、其后才是 $1/$2——source 取 $1=入口、eval 取 $2=片段。
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" BRANCH="${BRANCH}" \
        bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || { echo LIB_SOURCE_FAIL >&2; exit 99; }; eval "$2"' \
        bash "${ENTRY}" "$1" >"${OUT}" 2>"${ERR8}"
}

# ---- (8-a) job_submit 提交即返：装配 + apply 投递即返句柄，无等待段、无同名替换 ----
reset_lib
run_lib '{ mkdir -p "${AINDOPS_HOME}" && job_submit andops-unit-cli-deadbeef unit "" "andops/runner:py" "echo hi" >"${AINDOPS_HOME}/submit.out"; } || { echo "SUBMIT_FAIL" >&2; exit 1; }; H="$(sed -n "1p" "${AINDOPS_HOME}/submit.out")"; echo "HANDLE=${H}"; echo "JOB_OUT=${JOB_OUT}"'
t "(8-a) job_submit rc=0（提交即返）" "0" "$?"
t "(8-a) stdout 输出句柄（=Job 名）" "andops-unit-cli-deadbeef" "$(sed -n 's/^HANDLE=//p' "${OUT}" | head -1)"
t "(8-a) JOB_OUT 嵌套 ns（tmp/aindops/<ns>/<job>，design D6）" "1" "$(grep -qE '^JOB_OUT=/.*tmp/aindops/aindops-.+/andops-unit-cli-deadbeef$' "${OUT}" && echo 1 || echo 0)"
t "(8-a) 提交走 apply（装配体已投递）" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 1 || echo 0)"
t "(8-a) 调用序列无等待段（无 wait / 无 job 轮询；提交前同名探测不计，(17) 组专测）" "1" \
  "$( { grep -qE '^wait ' "${RC_KUB_LOG}" \
       || grep -E '^get job ' "${RC_KUB_LOG}" | grep -qvF '.status.active'; } && echo 0 || echo 1)"
t "(8-a) 无同名替换（无 delete job 前置，design D1 禁令）" "1" "$(grep -q '^delete job ' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (8-b) job_poll conditions 四态：Complete→0 / Failed→1 含 reason / 空输出→进行态 3 ----
reset_lib; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
run_lib 'job_poll andops-unit-cli-deadbeef "$(ns_derive "${BRANCH}")" >/dev/null; echo "POLL_RC=$?"'
t "(8-b) Complete → rc=0" "POLL_RC=0" "$(grep '^POLL_RC=' "${OUT}" | head -1)"
reset_lib; RC_JOB_COND_MODE="failed"; RC_JOB_REASON="BackoffLimitExceeded"; export RC_JOB_COND_MODE RC_JOB_REASON
run_lib 'job_poll andops-unit-cli-deadbeef "$(ns_derive "${BRANCH}")" >/dev/null; echo "POLL_RC=$?"'
t "(8-b) Failed → rc=1" "POLL_RC=1" "$(grep '^POLL_RC=' "${OUT}" | head -1)"
t "(8-b) Failed 输出含首要原因（reason=BackoffLimitExceeded）" "1" "$(grep -q 'reason=BackoffLimitExceeded' "${ERR8}" && echo 1 || echo 0)"
reset_lib; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
run_lib 'job_poll andops-unit-cli-deadbeef "$(ns_derive "${BRANCH}")" >/dev/null; echo "POLL_RC=$?"'
t "(8-b) 空 conditions → rc=3（进行态；range 空数组与无 conditions 键在 jsonpath 面同为空输出，一档覆盖两态）" "POLL_RC=3" "$(grep '^POLL_RC=' "${OUT}" | head -1)"
t "(8-b) 进行态不输出 reason（无失败语义）" "1" "$(grep -q 'reason=' "${ERR8}" && echo 0 || echo 1)"
t "(8-b) 判定走轮询 GET（调用序列含 get job）" "1" "$(grep -q '^get job ' "${RC_KUB_LOG}" && echo 1 || echo 0)"

# ================================================================
# (9) test --async 异步提交契约（离线；判据 design.md D1 句柄 / D6 一次性域嵌套）
# ================================================================
# 驱动方式：全链 test --layer unit --app cli --async（假 kubectl 桩接管 apply 体捕获与
# 条件档位；AINDOPS_HOME 沙箱化一次性域；run_test_unit 同 (7) 组形态）。
# 红/绿判别（TDD）：现行 verb_test 无 --async 形态（未知参数即 die）——场景全红；
# fp 一致性断言的期望值经 LIB 模式取 fingerprint 前 8 位（实现沿用同一函数即恒一致）。
ASYNC_ERR="${WORK}/err9"
run_test_async() { # $@ = 附加 env 赋值；stdout → OUT、stderr → ASYNC_ERR
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "$@" \
        bash "${ENTRY}" test --layer unit --app cli --branch "${BRANCH}" --async >"${OUT}" 2>"${ASYNC_ERR}"
}
fp8="$(PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" BRANCH="${BRANCH}" bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1; printf "%s" "$(fingerprint)" | cut -c1-8' bash "${ENTRY}")"

# ---- (9-a) 句柄格式：andops-<layer>-<unit>-<fp8>，fp 与 fingerprint 实现一致 ----
reset_lib
rc=0; run_test_async || rc=$?
t "(9-a) --async rc=0（提交成功即返）" "0" "${rc}"
t "(9-a) stdout 句柄格式 andops-unit-cli-<fp8>" "andops-unit-cli-${fp8}" "$(grep -E '^andops-unit-cli-[0-9a-f]{8}$' "${OUT}" | head -1)"
t "(9-a) 句柄仅一行（stdout 无其他内容）" "1" "$([ "$(grep -c . "${OUT}")" = "1" ] && echo 1 || echo 0)"
t "(9-a) 提交写认领行（latest/unit/cli/.handle 追加句柄行，清扫判定面）" "1" "$(grep -q "^andops-unit-cli-${fp8}$" "${SANDBOX}/latest/unit/cli/.handle" 2>/dev/null && echo 1 || echo 0)"

# ---- (9-b) /out 一次性域嵌套：apply 体 hostPath = tmp/aindops/<ns>/<job> ----
reset_lib; RC_APPLY_BODY="${WORK}/apply.body"; export RC_APPLY_BODY
ns_expect="$(PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" BRANCH="${BRANCH}" bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1; ns_derive "$BRANCH"' bash "${ENTRY}")"
run_test_async
t "(9-b) apply 体 hostPath 嵌套 ns（tmp/aindops/<ns>/<job>）" "1" "$(grep -qE 'path: .*tmp/aindops/'"${ns_expect}"'/andops-unit-cli-' "${RC_APPLY_BODY}" && echo 1 || echo 0)"
t "(9-b) apply 体保持 backoffLimit: 0（失败不重试语义不变）" "1" "$(grep -q 'backoffLimit: 0' "${RC_APPLY_BODY}" && echo 1 || echo 0)"
t "(9-b) apply 体含 Job 持有期 ttlSecondsAfterFinished（≥ 下限 3720）" "1" "$(grep -qE 'ttlSecondsAfterFinished: (3[7-9][2-9][0-9]|[4-9][0-9]{3,})' "${RC_APPLY_BODY}" && echo 1 || echo 0)"

# ---- (9-c) 提交即返：无等待段调用（wait / get job / logs 均不出现） ----
reset_lib
run_test_async
t "(9-c) 调用序列无等待段（无 wait / 无 job 轮询 / 无 logs；提交前同名探测不计）" "1" \
  "$( { grep -qE '^wait |^logs ' "${RC_KUB_LOG}" \
       || grep -E '^get job ' "${RC_KUB_LOG}" | grep -qvF '.status.active'; } && echo 0 || echo 1)"
t "(9-c) 无同名替换（无 delete job 前置）" "1" "$(grep -q '^delete job ' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (9-d) ns 内重名提交失败显式报错（桩 AlreadyExists → 非零退出 + 对象名） ----
reset_lib; RC_APPLY_FAIL=1 RC_APPLY_DUP="andops-unit-cli-${fp8}"; export RC_APPLY_FAIL RC_APPLY_DUP
rc=0; run_test_async || rc=$?
t "(9-d) 重名提交非零退出（显式失败，不静默替换）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(9-d) 报错含对象名与 AlreadyExists" "1" "$(grep -q 'AlreadyExists' "${ASYNC_ERR}" && grep -q 'andops-unit-cli-' "${ASYNC_ERR}" && echo 1 || echo 0)"

# ================================================================
# (10) wait burst 等待契约（离线；判据 design.md D2 rc 词汇 / D3 事件回放 / D4 心跳与中断）
# ================================================================
# 驱动方式：wait --job <句柄> --branch <contract-<ts>>（ns 归属定位与入口惯例一致——
# 句柄不含 ns 段，wait 经 --branch 派生 ns 后校验句柄归属，实现任务 3.2 落地）。
# 测试缝：ANDOPS_PULSE_INTERVAL=1 注入短轮询节拍（桩即时应答无真实时长；burst/timeout
# 预算一律经 --max-wait / --timeout 显式传入，防桩模式下轮询循环 sleep 拖长测试）。
# 红/绿判别（TDD）：wait 动词不存在（usage exit 2）——场景全红（负断言守卫除外）。
WAIT_ERR="${WORK}/err10"; WAIT_OUT="${WORK}/out10"
run_wait() { # $@ = wait CLI 附加参数 + env 赋值（ANDOPS_*=* 经 env 中转分拣，防 "$@" 双用直传）；stdout → WAIT_OUT、stderr → WAIT_ERR
    local envs=() args=() a
    for a in "$@"; do
        case "${a}" in ANDOPS_*=*) envs+=("${a}") ;; *) args+=("${a}") ;; esac
    done
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "${envs[@]}" \
        bash "${ENTRY}" wait --job "andops-unit-cli-${fp8}" --branch "${BRANCH}" "${args[@]}" >"${WAIT_OUT}" 2>"${WAIT_ERR}"
}
wreset() { # (10) 组场景复位：桩档位 + 序列文件
    reset_lib
    RC_EVENTS_MODE="" RC_EVENTS_BASE="" RC_EVENTS_EXTRA="" RC_JOB_FAIL_TIMES=0 RC_JOB_NOTFOUND=0 RC_JOB_NOTFOUND_AFTER=""
    export RC_EVENTS_MODE RC_EVENTS_BASE RC_EVENTS_EXTRA RC_JOB_FAIL_TIMES RC_JOB_NOTFOUND RC_JOB_NOTFOUND_AFTER
    : >"${WAIT_OUT}"; : >"${WAIT_ERR}"
}
# 事件对象名对齐 D5 前缀过滤形态（真实 Pod 名 = <job>-<suffix>，勘误五：初版桩名 andops-unit-cli-x
# 不匹配 <job>- 尾连字符过滤，会把全部事件滤掉——桩数据形态修正，断言语义不变）
EV_POD="andops-unit-cli-${fp8}-pod0"

# ---- (10-a) rc 词汇四态：complete→0 / failed→1 含 reason / timeout→2 / burst 尽→3 ----
wreset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; run_wait --max-wait 2 --timeout 10 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-a) complete → rc=0" "0" "${rc}"
wreset; RC_JOB_COND_MODE="failed"; RC_JOB_REASON="BackoffLimitExceeded"; export RC_JOB_COND_MODE RC_JOB_REASON
rc=0; run_wait --max-wait 2 --timeout 10 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-a) failed → rc=1（含 reason）" "1" "${rc}"
t "(10-a) failed stderr 含 reason=BackoffLimitExceeded" "1" "$(grep -q 'reason=BackoffLimitExceeded' "${WAIT_ERR}" && echo 1 || echo 0)"
wreset; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
rc=0; run_wait --max-wait 2 --timeout 3 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-a) --timeout 用尽 → rc=2" "2" "${rc}"
t "(10-a) 超时出口 stderr 含「超时」提示（区分未知动词 usage 恰好 exit 2 的假绿）" "1" "$(grep -q '超时' "${WAIT_ERR}" && echo 1 || echo 0)"
wreset; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
rc=0; run_wait --max-wait 1 --timeout 30 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-a) burst 到期仍在跑 → rc=3（节拍非错误）" "3" "${rc}"

# ---- (10-b) 空闲合成心跳：零事件档 + 短 pulse_interval 缝 → stderr 心跳行、stdout 零进度 ----
wreset; RC_JOB_COND_MODE="inprogress"; RC_EVENTS_MODE="empty"; export RC_JOB_COND_MODE RC_EVENTS_MODE
rc=0; run_wait --max-wait 2 --timeout 30 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-b) burst 尽 rc=3（心跳场景前置态）" "3" "${rc}"
t "(10-b) stderr 空闲心跳行（phase/elapsed 合成，≥1 次）" "1" "$(grep -qE 'phase=.+ elapsed=[0-9]+' "${WAIT_ERR}" && echo 1 || echo 0)"
t "(10-b) stdout 零进度（进度只在 stderr，§3.1）" "1" "$([ -s "${WAIT_OUT}" ] && echo 0 || echo 1)"

# ---- (10-c) 观测中断不早失败：前 N 次查询报错 → 中断续报心跳，直到 --timeout 才 rc=2 ----
wreset; RC_JOB_COND_MODE="interrupt" RC_JOB_FAIL_TIMES=2; export RC_JOB_COND_MODE RC_JOB_FAIL_TIMES
rc=0; run_wait --max-wait 5 --timeout 4 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-c) 观测中断不早失败（超时前未因查询失败退出，rc=2 仅出自 timeout）" "2" "${rc}"
t "(10-c) 终局 stderr 含「超时」出口提示（排除未知动词 usage 假绿）" "1" "$(grep -q '超时' "${WAIT_ERR}" && echo 1 || echo 0)"
t "(10-c) stderr 中断续报（查询失败心跳，≥1 次）" "1" "$(grep -qE '查询失败' "${WAIT_ERR}" && echo 1 || echo 0)"

# ---- (10-d) 事件回放去重：两轮事件集重叠 → 重叠事件只转述一次 ----
wreset; RC_JOB_COND_MODE="inprogress"; RC_EVENTS_MODE="replay"
RC_EVENTS_BASE="2026-11-07T15:59:13Z   1       Pod    ${EV_POD}   Scheduled\n2026-11-07T15:59:13Z   1       Pod    ${EV_POD}   Pulling"
RC_EVENTS_EXTRA="2026-11-07T15:59:14Z   1       Pod    ${EV_POD}   Pulled"
export RC_JOB_COND_MODE RC_EVENTS_MODE RC_EVENTS_BASE RC_EVENTS_EXTRA
rc=0; run_wait --max-wait 2 --timeout 30 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-d) burst 尽 rc=3（回放场景前置态）" "3" "${rc}"
t "(10-d) 首轮事件转述（Scheduled/Pulling 各一次）" "1" "$(grep -q 'Scheduled' "${WAIT_ERR}" && grep -q 'Pulling' "${WAIT_ERR}" && echo 1 || echo 0)"
t "(10-d) 重叠事件去重（Scheduled 恰一次）" "1" "$([ "$(grep -c 'Scheduled' "${WAIT_ERR}")" = "1" ] && echo 1 || echo 0)"
t "(10-d) 增量事件补转述（次轮 Pulled）" "1" "$(grep -q 'Pulled' "${WAIT_ERR}" && echo 1 || echo 0)"

# ---- (10-e) --json 面分离：stdout 单对象 JSON、脉搏只在 stderr ----
wreset; RC_JOB_COND_MODE="failed"; RC_JOB_REASON="BackoffLimitExceeded"; RC_EVENTS_MODE="rich"
RC_EVENTS_BASE="2026-11-07T15:59:13Z   1       Pod    ${EV_POD}   Scheduled"
export RC_JOB_COND_MODE RC_JOB_REASON RC_EVENTS_MODE RC_EVENTS_BASE
rc=0; run_wait --max-wait 2 --timeout 10 --json ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-e) failed --json rc=1" "1" "${rc}"
j="$("${PY}" - "${WAIT_OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d.get("phase") == "failed", d
assert d.get("rc") == 1, d
assert "BackoffLimitExceeded" in d.get("reason", ""), d
print("ok")
PY_EOF
)"
t "(10-e) stdout 单对象 JSON（phase/rc/reason 完备）" "ok" "${j}"
t "(10-e) 脉搏只在 stderr（stdout 无事件行）" "1" "$(grep -q 'Scheduled' "${WAIT_OUT}" && echo 0 || echo 1)"

# ---- (10-f) Complete + runner rc≠0：退出码不掩盖失败事实；域内无 rc.txt 时 runner_rc=null 且不判失败 ----
# 红/绿判别（TDD）：现行 wait 只读 conditions（Complete → rc=0），不读一次性域 rc.txt（F-20 假绿）。
wreset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
dom10="${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}"
mkdir -p "${dom10}"; printf 'runner rc=1\n' >"${dom10}/rc.txt"
rc=0; run_wait --max-wait 2 --timeout 10 --json ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-f) Complete + runner rc=1 → 退出 1（不掩盖失败）" "1" "${rc}"
j="$("${PY}" - "${WAIT_OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["phase"] == "complete", d
assert d["rc"] == 1, d
assert d["runner_rc"] == 1, d
assert "runner rc=1" in d.get("reason", ""), d
print("ok")
PY_EOF
)"
t "(10-f) --json 含 complete/rc=1/runner_rc=1/reason" "ok" "${j}"
rm -rf "${dom10}"
rc=0; run_wait --max-wait 2 --timeout 10 --json ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(10-f) 无 rc.txt → 退出 0（线索缺失不判失败）" "0" "${rc}"
j="$("${PY}" - "${WAIT_OUT}" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["phase"] == "complete", d
assert d["rc"] == 0, d
assert d["runner_rc"] is None, d
print("ok")
PY_EOF
)"
t "(10-f) --json runner_rc=null" "ok" "${j}"

# ---- (10-g) detached 树提示：NotFound 现场按分支形态给出显式 --branch 处置（F-99）----
# 判据 design.md D3/D4：命中 `detached-<hex>` 形态时按 detached 措辞改写括号处置，否则保持原文案。
wreset; RC_JOB_NOTFOUND=1; export RC_JOB_NOTFOUND
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" wait --job "andops-unit-cli-${fp8}" --branch "detached-abc1234" --timeout 3 \
    >"${WAIT_OUT}" 2>"${WAIT_ERR}" || rc=$?
t "(10-g) detached 树 NotFound -> 非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(10-g) 报错点名 detached 与「显式传 --branch」" "1" \
  "$(grep -q 'detached' "${WAIT_ERR}" && grep -q '显式传 --branch' "${WAIT_ERR}" && echo 1 || echo 0)"
t "(10-g) 保留原关键串「不在预期 ns」" "1" "$(grep -q '不在预期 ns' "${WAIT_ERR}" && echo 1 || echo 0)"

wreset; RC_JOB_NOTFOUND=1; export RC_JOB_NOTFOUND
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" wait --job "andops-unit-cli-${fp8}" --branch "${BRANCH}" --timeout 3 \
    >"${WAIT_OUT}" 2>"${WAIT_ERR}" || rc=$?
t "(10-g) 非 detached 形态保留原文案（不产生噪声）" "1" \
  "$(grep -q '核对 --branch 与提交分支一致' "${WAIT_ERR}" && echo 1 || echo 0)"

# ---- (10-h) usage 可发现性：--help 列出 wait 与 test --collect（F-99）----
rc=0; bash "${ENTRY}" --help >"${WAIT_OUT}" 2>"${WAIT_ERR}" || rc=$?
t "(10-h) --help rc=0" "0" "${rc}"
t "(10-h) help 同时含 wait 与 --collect" "1" \
  "$(grep -q 'wait --job' "${WAIT_OUT}" && grep -q -- '--collect' "${WAIT_OUT}" && echo 1 || echo 0)"
t "(10-h) help 动词行数 = 8" "8" \
  "$(grep -cE '^  (build|up|check|test|wait|smoke|recycle|prune)' "${WAIT_OUT}")"

# ================================================================
# (11) test --collect 收证 + recycle 一次性域 GC 契约（离线；判据 design.md D6/D8）
# ================================================================
# 驱动方式：collect = test --collect --job <句柄> --branch（layer/unit 从句柄解析）；
# GC = recycle 正常路径 + AINDOPS_HOME 沙箱预置一次性域目录。收讫锚落
# latest/<layer>/<unit>/.handle（防重收 + async 孤儿清扫的判定面，测试规格钉死）。
# 红/绿判别（TDD）：--collect 形态与 recycle GC 段不存在——场景全红（负断言守卫除外）。
COLL_ERR="${WORK}/err11"
run_collect() { # $@ = 附加 env 赋值（经 env 中转）；CLI 参数固定；stdout → OUT、stderr → COLL_ERR
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "$@" \
        bash "${ENTRY}" test --collect --job "andops-unit-cli-${fp8}" --branch "${BRANCH}" >"${OUT}" 2>"${COLL_ERR}"
}
creset() { # (11) 组场景复位 + 一次性域沙箱预置（rc.txt + junit.xml 事实，供 collect 派生）
    reset_lib
    RC_EVENTS_MODE="" RC_EVENTS_BASE="" RC_EVENTS_EXTRA="" RC_JOB_FAIL_TIMES=0 RC_NS_DELETE_FAIL=0 RC_JOB_ABSENT=0 RC_JOB_NOTFOUND=0 RC_JOB_NOTFOUND_AFTER=""
    export RC_EVENTS_MODE RC_EVENTS_BASE RC_EVENTS_EXTRA RC_JOB_FAIL_TIMES RC_NS_DELETE_FAIL RC_JOB_ABSENT RC_JOB_NOTFOUND RC_JOB_NOTFOUND_AFTER
    domroot="${WORK}/home/tmp/aindops/${ns_expect}"; mkdir -p "${domroot}/andops-unit-cli-${fp8}"
    printf 'runner rc=0\n' >"${domroot}/andops-unit-cli-${fp8}/rc.txt"
    printf '<testsuites><testsuite name="stub" tests="2" failures="0" errors="0" skipped="0"></testsuite></testsuites>\n' >"${domroot}/andops-unit-cli-${fp8}/junit.xml"
    printf 'suite: stub\n' >"${domroot}/andops-unit-cli-${fp8}/suites.log"   # (11-g) 红态预置：真实跑的域内会有白名单日志件
    latestdir="${SANDBOX}/latest/unit/cli"
    rm -rf "${latestdir}"; mkdir -p "${latestdir}"
}
set_domain_fact() { # $1=job $2=runner rc $3=tests $4=failures —— 覆盖一次性域事实（收证派生输入）
    mkdir -p "${domroot}/$1"
    printf 'runner rc=%s\n' "$2" >"${domroot}/$1/rc.txt"
    printf '<testsuites><testsuite name="stub" tests="%s" failures="%s" errors="0" skipped="0"></testsuite></testsuites>\n' "$3" "$4" >"${domroot}/$1/junit.xml"
}

# ---- (11-a) collect 收证即派生：双文件 + 字段 + runs 归档 + 认领行移除 + 域用后即清 ----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
# F-59 夹具：手工造的一次性域需补共享快照身份（与真实提交形态一致；collect 三合一的前提）
tree_fixture_f59() {
    local t="${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}"
    # 真实物化（含完整条目）：collect 判据二按 sha 复算条目数，纯 meta 桩会被判「快照不完整」。
    rm -rf "${t}"
    AM_LIB_ONLY=1 AINDOPS_HOME="${WORK}/home" BRANCH="${BRANCH}" \
        bash -c '. "$1"; tree_snapshot_to "$2" "$3" >/dev/null' bash "${ENTRY}" "${ns_expect}" "${fp8}" >/dev/null 2>&1
}

printf 'andops-unit-cli-%s\n' "${fp8}" >"${SANDBOX}/latest/unit/cli/.handle"   # 预置认领行（模拟提交时写入）
tree_fixture_f59   # F-59：垫入快照身份（否则 collect 三合一拒收）
rc=0; run_collect || rc=$?
t "(11-a) collect rc=0" "0" "${rc}"
t "(11-a) summary.json 落到 latest（机器读面）" "1" "$([ -f "${latestdir}/summary.json" ] && echo 1 || echo 0)"
t "(11-a) report.md 落到 latest（人读面）" "1" "$([ -f "${latestdir}/report.md" ] && echo 1 || echo 0)"
t "(11-a) latest 不再落裸 junit（只留双文件）" "1" "$([ -f "${latestdir}/junit.xml" ] && echo 0 || echo 1)"
t "(11-a) runs 归档 junit/rc.txt" "1" "$(ls "${SANDBOX}"/runs/*/unit/cli/junit.xml >/dev/null 2>&1 && ls "${SANDBOX}"/runs/*/unit/cli/rc.txt >/dev/null 2>&1 && echo 1 || echo 0)"
t "(11-g) runs 留档闭集：无 .log（日志类留痕退出证据面，F-32）" "1" "$(find "${SANDBOX}"/runs -name '*.log' 2>/dev/null | grep -q . && echo 0 || echo 1)"
j="$("${PY}" - "${latestdir}/summary.json" <<'PY_EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d["layer"] == "unit", d
assert d["unit"] == "cli", d
assert d["status"] == "pass", d
assert d["code_fingerprint"], d
assert d.get("carrier") == "shared-runner", d
assert d["counts"]["cases"] == 2 and d["counts"]["passed"] == 2, d
print("ok")
PY_EOF
)"
t "(11-a) summary 六字段齐（layer/unit/status/fingerprint/carrier/counts）" "ok" "${j}"
t "(11-a) 认领行移除（collect 后本句柄行不在认领锚）" "1" "$(grep -q "^andops-unit-cli-${fp8}$" "${latestdir}/.handle" 2>/dev/null && echo 0 || echo 1)"
t "(11-a) 一次性域用后即清（job 目录已删）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 0 || echo 1)"
t "(11-a) 快照无引用即清（D6）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" ] && echo 0 || echo 1)"

# ---- (11-b) 句柄校验：非法格式 / 非 ns 归属拒绝 ----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" bash "${ENTRY}" test --collect --job "foo" --branch "${BRANCH}" >/dev/null 2>"${COLL_ERR}" || rc=$?
t "(11-b) 非法句柄非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-b) 非法句柄报错含「句柄」" "1" "$(grep -q '句柄' "${COLL_ERR}" && echo 1 || echo 0)"
creset; RC_JOB_ABSENT=1; export RC_JOB_ABSENT
rc=0; run_collect || rc=$?
t "(11-b) 句柄不在预期 ns（桩查无此 Job）非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"

# ---- (11-c) recycle 顺带 GC：ns 确认删除后连带清 tmp/aindops/<ns>/；删除失败不动 ----
creset; RC_NS_PRESENT=1
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(11-c) recycle rc=0（正常回收）" "0" "${rc}"
t "(11-c) ns 一次性域连带 GC（tmp/aindops/<ns>/ 消失）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}" ] && echo 0 || echo 1)"
creset; RC_NS_PRESENT=1; RC_NS_DELETE_FAIL=1; export RC_NS_DELETE_FAIL
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" bash "${ENTRY}" recycle --env test --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(11-c) ns 删除失败 rc≠0" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-c) ns 未删时一次性域不动（GC 只随 ns 确认删除）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}" ] && echo 1 || echo 0)"

# ---- (11-d) 孤儿清扫与认领保护：async 提交前清扫「终态且无认领行」域，认领在则留 ----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
printf 'andops-unit-cli-%s\n' "${fp8}" >"${SANDBOX}/latest/unit/cli/.handle"   # 预置认领行（模拟在途 waiter 的提交认领）
tree_fixture_f59
run_test_async
t "(11-d) 认领行保护的域不被清扫（认领在，域仍在）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 1 || echo 0)"
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
run_test_async
# 清扫语义（句柄确定性：同 fp 重提交会重建同名域——合法在途态，认领行随提交写入）：
# 断言收敛为「不留无认领域」——域不在（被清且未重建）或域在（必有本句柄认领行，受清扫保护）。
t "(11-d) 终态孤儿域被清扫（不留无认领域：域在则认领必在）" "1" "$([ ! -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] || grep -q "^andops-unit-cli-${fp8}$" "${SANDBOX}/latest/unit/cli/.handle" 2>/dev/null && echo 1 || echo 0)"
creset; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
run_test_async
t "(11-d) 进行态域不被清扫（只在终态候选中清）" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 1 || echo 0)"

# ---- (11-e) 失败收证：证据状态由域内事实派生（rc=1 → fail；rc=2 → not_executed）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
tree_fixture_f59
set_domain_fact "andops-unit-cli-${fp8}" 1 2 1
rc=0; run_collect || rc=$?
t "(11-e) 失败现场 collect rc=0（收证成功，判定交证据）" "0" "${rc}"
t "(11-e) runner rc=1 → summary.status=fail" "fail" "$(jqf "${latestdir}/summary.json" status)"
t "(11-e) fail 证据含 reason" "1" "$(jqf "${latestdir}/summary.json" reason | grep -q . && echo 1 || echo 0)"
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
tree_fixture_f59
set_domain_fact "andops-unit-cli-${fp8}" 2 2 0
rc=0; run_collect || rc=$?
t "(11-e) runner rc=2 → summary.status=not_executed" "not_executed" "$(jqf "${latestdir}/summary.json" status)"

# ---- (11-f) 指纹漂移：句柄 fp8 与当前树不符 → 不收证（证据与执行树必须对应）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
set_domain_fact "andops-unit-cli-deadbeef" 0 2 0
printf 'andops-unit-cli-deadbeef\n' >"${latestdir}/.handle"   # F-59：三档失败后认领行保留的判定面
# 先物化完整快照（否则会先撞完整性判据），再把身份件 fp8 改为与句柄一致、sha 保留 HEAD → 走到漂移档。
tree_fixture_f59
mv "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" "${WORK}/home/tmp/aindops/${ns_expect}/_tree/deadbeef"
printf 'source=HEAD\nsha=%s\nfp8=deadbeef\ncreated_at=fixture\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)" >"${WORK}/home/tmp/aindops/${ns_expect}/_tree/deadbeef/tree.meta"
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --collect --job "andops-unit-cli-deadbeef" --branch "${BRANCH}" >/dev/null 2>"${COLL_ERR}" || rc=$?
t "(11-f) 指纹不符非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-f) 报错含两侧指纹与快照 sha" "1" \
  "$(grep -q '指纹' "${COLL_ERR}" && grep -qF 'deadbeef' "${COLL_ERR}" && grep -qF "${fp8}" "${COLL_ERR}" && grep -qF "$(git -C "${REPO_ROOT}" rev-parse HEAD)" "${COLL_ERR}" && echo 1 || echo 0)"
t "(11-f) 失败后快照目录保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/_tree/deadbeef" ] && echo 1 || echo 0)"
t "(11-f) 失败后一次性域保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-deadbeef" ] && echo 1 || echo 0)"
t "(11-f) 失败后认领行保留" "1" "$(grep -qxF 'andops-unit-cli-deadbeef' "${latestdir}/.handle" && echo 1 || echo 0)"

# ---- (11-h) 快照身份缺失：无 tree.meta 一律拒收（旧入口版本无兼容窗口，D5 判据一）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
printf 'andops-unit-cli-%s\n' "${fp8}" >"${latestdir}/.handle"
rm -rf "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}"
rc=0; run_collect || rc=$?
t "(11-h) 无 tree.meta 拒收（非零退出）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-h) 文案点名快照身份缺失与旧入口处置" "1" \
  "$(grep -q '快照身份缺失' "${COLL_ERR}" && grep -q '旧入口版本' "${COLL_ERR}" && grep -q 'recycle --ns' "${COLL_ERR}" && echo 1 || echo 0)"
t "(11-h) 失败后一次性域保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 1 || echo 0)"
t "(11-h) 失败后认领行保留" "1" "$(grep -qxF "andops-unit-cli-${fp8}" "${latestdir}/.handle" && echo 1 || echo 0)"

# ---- (11-i) 快照指纹与句柄不符：meta fp8 ≠ 句柄 fp8 即拒收（D5 判据一）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
printf 'andops-unit-cli-%s\n' "${fp8}" >"${latestdir}/.handle"
mkdir -p "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}"
printf 'source=HEAD\nsha=%s\nfp8=deadbeef\ncreated_at=fixture\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)" >"${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}/tree.meta"
rc=0; run_collect || rc=$?
t "(11-i) 快照指纹与句柄不符拒收" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-i) 文案含 meta 与句柄两侧 fp8" "1" \
  "$(grep -q '快照指纹与句柄不符' "${COLL_ERR}" && grep -qF 'deadbeef' "${COLL_ERR}" && grep -qF "${fp8}" "${COLL_ERR}" && echo 1 || echo 0)"
t "(11-i) 失败后快照目录保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" ] && echo 1 || echo 0)"
t "(11-i) 失败后一次性域保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 1 || echo 0)"
t "(11-i) 失败后认领行保留" "1" "$(grep -qxF "andops-unit-cli-${fp8}" "${latestdir}/.handle" && echo 1 || echo 0)"

# ---- (11-j) 快照不完整：已物化快照被截断后 collect 复算条目数拒收（D5 判据二）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
printf 'andops-unit-cli-%s\n' "${fp8}" >"${latestdir}/.handle"
tree_fixture_f59
rm -rf "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}/deploy"   # 人为截断（条目数少于 sha 树）
rc=0; run_collect || rc=$?
t "(11-j) 快照不完整拒收（非零退出）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(11-j) 文案含「快照不完整」与两侧条目数" "1" \
  "$(grep -q '快照不完整' "${COLL_ERR}" && grep -q '条目' "${COLL_ERR}" && echo 1 || echo 0)"
t "(11-j) 失败后快照目录保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" ] && echo 1 || echo 0)"
t "(11-j) 失败后一次性域保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/andops-unit-cli-${fp8}" ] && echo 1 || echo 0)"
t "(11-j) 失败后认领行保留" "1" "$(grep -qxF "andops-unit-cli-${fp8}" "${latestdir}/.handle" && echo 1 || echo 0)"

# ---- (11-k) 有在途引用不清理：另一认领锚仍引用同 fp8 -> collect 后快照保留（D6）----
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
printf 'andops-unit-cli-%s\n' "${fp8}" >"${latestdir}/.handle"
mkdir -p "${SANDBOX}/latest/systest/aindops"
printf 'andops-systest-aindops-%s\n' "${fp8}" >"${SANDBOX}/latest/systest/aindops/.handle"   # 在途引用
tree_fixture_f59
rc=0; run_collect || rc=$?
t "(11-k) 有在途引用时 collect 仍成功" "0" "${rc}"
t "(11-k) 快照因仍有引用而保留" "1" "$([ -d "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" ] && echo 1 || echo 0)"
rm -rf "${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}" "${SANDBOX}/latest/systest/aindops/.handle"

# 桩环境收敛：unset 后集群链用真实 kubectl/registry（cleanup 同理）
unset REGISTRY RC_NS_PRESENT RC_CAND_IMAGE RC_SNAP_DEPLOY RC_SNAP_POD RC_SNAP_FAIL RC_DEL_FAIL RC_DEAD_MARK \
    RC_JOB_COND_MODE RC_JOB_REASON RC_JOB_SEQ RC_JOB_FAIL_TIMES RC_JOB_ABSENT RC_JOB_NOTFOUND RC_JOB_NOTFOUND_AFTER \
    RC_EVENTS_MODE RC_EVENTS_BASE RC_EVENTS_EXTRA RC_APPLY_FAIL RC_APPLY_BODY RC_APPLY_DUP

# ================================================================
# (6n) 迭代目录页脚守卫（离线，无需集群）：同名迭代目录页脚与当前分支不符
#      -> 入口非零退出且输出两侧分支名（AGENTS-docs.md §1.8：fail-closed，不静默复用）
# ================================================================
GUARD_BRANCH="contract-guard-$(date +%s)"
GUARD_DIR="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-${GUARD_BRANCH}"
mkdir -p "${GUARD_DIR}"
printf '# 迭代：页脚守卫负例\n\n**分支**：contract-other-branch\n**批次**：%s\n' "$(date +%Y.%m.%d)" >"${GUARD_DIR}/README.md"
# (6n) 测「入口默认解析语义」：env -u 仅对该子进程摘除沙箱钉目录（顶部 SANDBOX export 会短路迭代解析；
#      [禁止] 主 shell unset——会拆掉其后离线用例的沙箱基座）
rc=0; env -u EV_ROOT -u EV_LATEST bash "${ENTRY}" test --layer unit --env test --branch "${GUARD_BRANCH}" >"${OUT}" 2>&1 || rc=$?
t "(6n) 页脚不符 rc≠0（fail-closed）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(6n) 输出含两侧分支名" "1" "$(grep -q "${GUARD_BRANCH}" "${OUT}" && grep -q 'contract-other-branch' "${OUT}" && echo 1 || echo 0)"
rm -rf "${GUARD_DIR}"; GUARD_DIR=""

# ================================================================
# (12) e2e env 解析（离线；判据 design.md D3：--env > 唯一 envs/*.env > 快速失败）
# ================================================================
# 红/绿判别（TDD）：现行 e2e 用字符串拼 "--env ${envname}"，未传 --env 时空值吞掉 --branch
# （F-03：11.1s 必败）；多环境/不存在环境也不快速失败。
E2E_ERR="${WORK}/err-e2e"
run_e2e() { # $@ = env 赋值（ANDOPS_ENVS_DIR 等）；CLI 不带 --env；stdout→OUT、stderr→E2E_ERR
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" AM_CONTRACT_GUARD=1 env "$@" \
        bash "${ENTRY}" test --layer e2e --branch "${BRANCH}" >"${OUT}" 2>"${E2E_ERR}"
}
# ---- (12-a) 无 --env + 唯一 envs/*.env（本仓仅 test.env）→ 六步全跑、env 自动解析为 test ----
reset_scenario
rc=0; run_e2e || rc=$?
t "(12-a) 无 --env 但环境唯一 → rc=0（不再空值吞参数）" "0" "${rc}"
t "(12-a) env 解析为 test（步骤串完整）" "1" "$(grep -q 'e2e step: up --env test --branch' "${E2E_ERR}" && echo 1 || echo 0)"
t "(12-a) 无「未知参数」失败" "1" "$(grep -q '未知参数' "${E2E_ERR}" && echo 0 || echo 1)"
t "(12-a) e2e 证据 status=pass" "pass" "$(jqf "${SANDBOX}/latest/e2e/summary.json" status)"
# e2e 证据可复算（F-168）：timing 阶段计量 + steps 逐动词 rc（判据 summary.json 字段契约）
E2E_SUM="${SANDBOX}/latest/e2e/summary.json"
t "(12-a) e2e 证据含 timing.terminal_elapsed" "1" "$("${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));print(1 if 'terminal_elapsed' in (d.get('timing') or {}) else 0)" "${E2E_SUM}" 2>/dev/null || echo 0)"
t "(12-a) e2e steps 覆盖六个核心演练动词（契约守卫模式下 entry-contract 步截断）" "6" "$("${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));s=d.get('steps') or {};print(len([k for k in ('build','up','check','smoke','recycle','recycle_reentry') if k in s]))" "${E2E_SUM}" 2>/dev/null || echo 0)"
t "(12-a) e2e steps 逐动词 rc 全为 0" "1" "$("${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));s=d.get('steps') or {};print(1 if s and all(v==0 for v in s.values()) else 0)" "${E2E_SUM}" 2>/dev/null || echo 0)"
t "(12-a) 契约守卫模式下 entry-contract 步不重复执行" "0" "$("${PY}" -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));print(1 if 'entry-contract' in (d.get('steps') or {}) else 0)" "${E2E_SUM}" 2>/dev/null || echo 0)"
# ---- (12-b) 多环境且无 --env → 快速失败并列出可选环境 ----
ENVS_MULTI="${WORK}/envs-multi"; mkdir -p "${ENVS_MULTI}"
printf '# 多环境桩 a\n' >"${ENVS_MULTI}/alpha.env"
printf '# 多环境桩 b\n' >"${ENVS_MULTI}/beta.env"
reset_scenario
rc=0; run_e2e ANDOPS_ENVS_DIR="${ENVS_MULTI}" || rc=$?
t "(12-b) 多环境无 --env 非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(12-b) 报错含「缺 --env」并列出可选环境" "1" "$(grep -q '缺 --env' "${E2E_ERR}" && grep -q 'alpha' "${E2E_ERR}" && echo 1 || echo 0)"
# ---- (12-c) --env 指向不存在的环境声明 → 快速失败 ----
reset_scenario
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" AM_CONTRACT_GUARD=1 \
    bash "${ENTRY}" test --layer e2e --env nope --branch "${BRANCH}" >"${OUT}" 2>"${E2E_ERR}" || rc=$?
t "(12-c) 不存在的 env 非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(12-c) 报错含 env 文件不存在" "1" "$(grep -q 'deploy/envs/nope.env' "${E2E_ERR}" && echo 1 || echo 0)"

# ================================================================
# (13) 层内并行执行与计量契约（离线；判据 design.md D2-D8 与 norms/flow/AGENTS-deploy.md
#      §三「层内并行执行语义」）：static --async 全形态 / wait NotFound 分型 / systest
#      worker 池装配与 suites.rc 计量 / 控制律 / 指纹调用级缓存 / 并行提交义务。
# ================================================================
STATIC_ERR="${WORK}/err13"
run_test_async_static() { # $@ = 附加 env 赋值；stdout → OUT、stderr → STATIC_ERR
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "$@" \
        bash "${ENTRY}" test --layer static --branch "${BRANCH}" --async >"${OUT}" 2>"${STATIC_ERR}"
}
run_wait_s() { # static 句柄版 run_wait：$@ = wait CLI 附加参数 + env 赋值
    local envs=() args=() a
    for a in "$@"; do
        case "${a}" in ANDOPS_*=*) envs+=("${a}") ;; *) args+=("${a}") ;; esac
    done
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "${envs[@]}" \
        bash "${ENTRY}" wait --job "andops-static-shell-syntax-${fp8}" --branch "${BRANCH}" "${args[@]}" >"${WAIT_OUT}" 2>"${WAIT_ERR}"
}
run_test_async_systest() { # $@ = 附加 env 赋值；systest 层（义务单位 andops）
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env "$@" \
        bash "${ENTRY}" test --layer systest --branch "${BRANCH}" --async >"${OUT}" 2>"${ASYNC_ERR}"
}

# ---- (13-a) static --async 提交形态：句柄 = andops-static-<检查名>-<fp8> + 认领锚 checks/.handle + 提交即返 ----
reset_lib
rc=0; run_test_async_static || rc=$?
t "(13-a) static --async rc=0（提交成功即返）" "0" "${rc}"
t "(13-a) stdout 句柄格式 andops-static-shell-syntax-<fp8>" "andops-static-shell-syntax-${fp8}" "$(grep -E '^andops-static-[a-z-]+-[0-9a-f]{8}$' "${OUT}" | head -1)"
t "(13-a) 认领锚落 latest/checks/.handle（design D4）" "1" "$(grep -q "^andops-static-shell-syntax-${fp8}$" "${SANDBOX}/latest/checks/.handle" 2>/dev/null && echo 1 || echo 0)"
t "(13-a) 提交即返（无 wait / job 轮询 / logs；提交前同名探测不计，(17) 组专测）" "1" \
  "$( { grep -qE '^wait |^logs ' "${RC_KUB_LOG}" \
       || grep -E '^get job ' "${RC_KUB_LOG}" | grep -qvF '.status.active'; } && echo 0 || echo 1)"
# ---- (13-a2) 并行提交义务：apply 次数 == 声明检查数（层内全部义务对象逐一提交，§三）----
reset_lib; RC_APPLY_BODY="${WORK}/apply13.body"; export RC_APPLY_BODY
run_test_async_static
n_apply="$(grep -c '^apply ' "${RC_KUB_LOG}")"
n_declared="$(PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" BRANCH="${BRANCH}" bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1; static_checks_for | grep -c .' bash "${ENTRY}")"
t "(13-a2) apply 次数 == static_checks 声明数（${n_declared}）" "1" "$([ "${n_apply}" = "${n_declared}" ] && echo 1 || echo 0)"

# ---- (13-b) collect static 全流程：声明校验 → 终态 → 指纹 → checks/<name>.json → 认领移除 → 清域 → 删 Job；防重收 ----
reset_lib; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
dom13="${WORK}/home/tmp/aindops/${ns_expect}/andops-static-shell-syntax-${fp8}"
mkdir -p "${dom13}/checks"
printf 'check rc=0\n' >"${dom13}/checks/shell-syntax.rc"
latestdir13="${SANDBOX}/latest/checks"
rm -rf "${latestdir13}"; mkdir -p "${latestdir13}"
printf 'andops-static-shell-syntax-%s\n' "${fp8}" >"${latestdir13}/.handle"
tree_fixture_f59
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --collect --job "andops-static-shell-syntax-${fp8}" --branch "${BRANCH}" >"${OUT}" 2>"${STATIC_ERR}" || rc=$?
t "(13-b) collect static rc=0" "0" "${rc}"
t "(13-b) checks/shell-syntax.json 落 latest（§4.4 寻址）" "1" "$([ -f "${latestdir13}/shell-syntax.json" ] && echo 1 || echo 0)"
t "(13-b) 证据 rc=0 入档" "0" "$("${PY}" - "${latestdir13}/shell-syntax.json" <<'PY_EOF'
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["rc"])
PY_EOF
)"
t "(13-b) 认领行移除" "1" "$(grep -q "^andops-static-shell-syntax-${fp8}$" "${latestdir13}/.handle" 2>/dev/null && echo 0 || echo 1)"
t "(13-b) 一次性域用后即清" "1" "$([ -d "${dom13}" ] && echo 0 || echo 1)"
t "(13-b) 收证后删 Job（delete job 留痕）" "1" "$(grep -q '^delete job andops-static-shell-syntax-' "${RC_KUB_LOG}" && echo 1 || echo 0)"
creset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --collect --job "andops-static-shell-syntax-${fp8}" --branch "${BRANCH}" >/dev/null 2>&1 || rc=$?
t "(13-b) 防重收：域已清后二次 collect 非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"

# ---- (13-i) 同步 static 收证即删 Job（F-83）：job_run 全链出证 + delete job（防御 + 收证 = 2 笔）；删除失败只记账 ----
# [注意] 桩档位一律命令域前缀赋值（不 export，防泄漏后续 wait/collect 场景——同 (7-e) 教训）。
static_sync_files="${WORK}/static.sync.files"
# F-167：声明面含七项检查（shell-syntax + 六检查器），桩映射按声明逐项生成 rc=0 行
AINDOPS_HOME="${WORK}/home" bash -c "export AM_LIB_ONLY=1; cd '${REPO_ROOT}'; source '${ENTRY}'; static_checks_for" 2>/dev/null \
    | awk -F'\t' 'NF>=1 {printf "andops-static-%s- 0 -\n", $1}' >"${static_sync_files}"
reset_lib
rc=0; RC_JOB_COND_MODE="complete" RC_JOB_FILE_MAP="${static_sync_files}" \
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer static --branch "${BRANCH}" >"${OUT}" 2>"${STATIC_ERR}" || rc=$?
t "(13-i) 同步 static rc=0（checks rc 出证）" "0" "${rc}"
t "(13-i) 证据落 latest/checks/shell-syntax.json" "1" "$([ -f "${SANDBOX}/latest/checks/shell-syntax.json" ] && echo 1 || echo 0)"
t "(13-i) 收证后删 Job（防御 + 收证 = 2 笔 delete job）" "2" "$(grep -c '^delete job andops-static-shell-syntax-' "${RC_KUB_LOG}")"
reset_lib
rc=0; RC_JOB_COND_MODE="complete" RC_JOB_FILE_MAP="${static_sync_files}" RC_DEL_JOB_FAIL=1 \
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer static --branch "${BRANCH}" >"${OUT}" 2>"${STATIC_ERR}" || rc=$?
t "(13-i) 删除请求失败：动词 rc 不变（证据判定不受影响）" "0" "${rc}"
t "(13-i) 删除失败 log 记账（TTL 兜底）" "1" "$(grep -q '删除请求失败（记账' "${STATIC_ERR}" && echo 1 || echo 0)"

# ---- (13-c) wait NotFound 分型：首轮拒绝 / 轮中提前失败（连接类续报由 (10-c) 既有场景守护）----
wreset; RC_JOB_NOTFOUND=1; export RC_JOB_NOTFOUND
rc=0; run_wait_s --max-wait 2 --timeout 10 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-c) 首轮 NotFound 显式拒绝（rc=1）" "1" "${rc}"
t "(13-c) 报错含「不在预期 ns」（核对 --branch 提示）" "1" "$(grep -q '不在预期 ns' "${WAIT_ERR}" && echo 1 || echo 0)"
wreset; RC_JOB_NOTFOUND_AFTER=2 RC_JOB_COND_MODE="inprogress"; export RC_JOB_NOTFOUND_AFTER RC_JOB_COND_MODE
rc=0; run_wait_s --max-wait 30 --timeout 60 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-c) 轮中 NotFound 提前失败（不烧满 --timeout，rc=1 非 2）" "1" "$([ "${rc}" = "1" ] && echo 1 || echo 0)"
t "(13-c) 报错含「对象已消失」" "1" "$(grep -q '对象已消失' "${WAIT_ERR}" && echo 1 || echo 0)"

# ---- (13-d) wait rc 四态对 static 句柄（复用既有 rc 词汇语义）----
wreset; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; run_wait_s --max-wait 2 --timeout 10 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-d) static 句柄 complete → rc=0" "0" "${rc}"
wreset; RC_JOB_COND_MODE="failed"; RC_JOB_REASON="BackoffLimitExceeded"; export RC_JOB_COND_MODE RC_JOB_REASON
rc=0; run_wait_s --max-wait 2 --timeout 10 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-d) static 句柄 failed → rc=1" "1" "${rc}"
wreset; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
rc=0; run_wait_s --max-wait 30 --timeout 3 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-d) static 句柄 timeout → rc=2" "2" "${rc}"
wreset; RC_JOB_COND_MODE="inprogress"; export RC_JOB_COND_MODE
rc=0; run_wait_s --max-wait 1 --timeout 30 ANDOPS_PULSE_INTERVAL=1 || rc=$?
t "(13-d) static 句柄 burst 尽 → rc=3" "3" "${rc}"

# ---- (13-e) systest 装配体：worker 池 env 注入 + 内容去 pytest；unit/aindops 装配体保留 pytest ----
reset_lib; RC_APPLY_BODY="${WORK}/apply13s.body"; export RC_APPLY_BODY
run_test_async_systest
t "(13-e) systest 装配体注入 ANDOPS_SUITE_WORKERS（worker 池，design D2）" "1" "$(grep -q 'ANDOPS_SUITE_WORKERS' "${RC_APPLY_BODY}" && echo 1 || echo 0)"
t "(13-e) suite env 行独立成行（YAML 序列项不与前一行粘连）" "1" "$(grep -qE '^[[:space:]]*- \{name: ANDOPS_SUITE_WORKERS, value: "[0-9]+"\}$' "${RC_APPLY_BODY}" && echo 1 || echo 0)"
t "(13-e) systest 装配体不含 pytest 调用（替身边界修正，design D3）" "1" "$(grep -q 'python3 -m pytest' "${RC_APPLY_BODY}" && echo 0 || echo 1)"
t "(13-e) systest 装配体含 worker 池脚本（轮转分片 + manifest）" "1" "$(grep -q 'suites-manifest' "${RC_APPLY_BODY}" && echo 1 || echo 0)"
t "(13-e) 一次性域留痕 parallelism.txt（design D7）" "1" "$(grep -q '^workers=[0-9]*$' "${WORK}/home/tmp/aindops/${ns_expect}/andops-systest-aindops-${fp8}/parallelism.txt" 2>/dev/null && echo 1 || echo 0)"
reset_lib; RC_APPLY_BODY="${WORK}/apply13u.body"; export RC_APPLY_BODY
PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer unit --app aindops --branch "${BRANCH}" --async >/dev/null 2>&1
t "(13-e) unit/aindops 装配体保留 pytest 调用（unit 内容不动）" "1" "$(grep -q 'python3 -m pytest' "${WORK}/apply13u.body" && echo 1 || echo 0)"

# ---- (13-f) suites.rc 计量格式：新格式（elapsed 列）与旧格式兼容解析；derive_verdict 层感知（design D3）----
run_lib 'd="${AINDOPS_HOME}/dv13"; mkdir -p "$d"
printf "runner rc=0\n" > "$d/rc.txt"
printf "suite a.test.sh rc=0 elapsed=10\nsuite b.test.sh rc=2 elapsed=20\nsuite c.test.sh rc=0\n" > "$d/suites.rc"
derive_verdict "$d" 0 systest
echo "STATUS=${DV_STATUS}"; echo "COUNTS=${DV_COUNTS}"; echo "MAX=${DV_SUITES_MAX}"'
t "(13-f) 混合格式解析：一失败套件 → fail" "STATUS=fail" "$(grep '^STATUS=' "${OUT}" | head -1)"
t "(13-f) systest 计数 = 套件口径（3 套件 1 失败）" "COUNTS={\"cases\":3,\"passed\":2,\"failed\":1,\"errors\":0,\"skipped\":0,\"not_executed\":0}" "$(grep '^COUNTS=' "${OUT}" | head -1)"
t "(13-f) 套件最大耗时入档（DV_SUITES_MAX=20）" "MAX=20" "$(grep '^MAX=' "${OUT}" | head -1)"
run_lib 'd="${AINDOPS_HOME}/dv13b"; mkdir -p "$d"
printf "runner rc=0\n" > "$d/rc.txt"
printf "suite a.test.sh rc=0\nsuite b.test.sh rc=0\n" > "$d/suites.rc"
derive_verdict "$d" 0 systest
echo "STATUS=${DV_STATUS}"; echo "JUNIT_GATE=skipped"
test -f "$d/junit.xml" || echo "NO_JUNIT"'
t "(13-f) 全过旧格式 + 无 junit → pass（junit 门不适用 systest，§1.2 修正）" "STATUS=pass" "$(grep '^STATUS=' "${OUT}" | head -1)"
t "(13-f) 样本确无 junit（证明确实未走 junit 门）" "NO_JUNIT" "$(grep 'NO_JUNIT' "${OUT}" | head -1)"
run_lib 'd="${AINDOPS_HOME}/dv13c"; mkdir -p "$d"
printf "runner rc=0\n" > "$d/rc.txt"
derive_verdict "$d" 0 unit
echo "STATUS=${DV_STATUS}"; echo "REASON=${DV_REASON}"'
t "(13-f) unit 保持 junit 门（无 junit → fail）" "STATUS=fail" "$(grep '^STATUS=' "${OUT}" | head -1)"

# ---- (13-g) 控制律 v1：冷启动 / 缩放加 N / 递减钳位（design D7；REPO_ROOT 沙箱化历史证据）----
CLROOT="${WORK}/cl-root"; export CLROOT   # run_lib 片段跑在子 bash，须导出穿透
mk_cl_sample() { # $1=实例目录 $2=elapsed $3=workers $4=suite_max
    mkdir -p "${CLROOT}/dev-notes/governance/20260101-000000/evidence/runs/${1}/systest/andops"
    printf '{"layer":"systest","unit":"andops","status":"pass","code_fingerprint":"x","timestamp":"2026-01-01T00:00:00+00:00","counts":{},"timing":{"submit_at":1,"terminal_at":%s,"collected_at":%s,"terminal_elapsed":%s},"parallelism":{"workers":%s,"suite_max_elapsed":%s,"law":"v1"}}' \
        "$2" "$2" "$2" "$3" "$4" > "${CLROOT}/dev-notes/governance/20260101-000000/evidence/runs/${1}/systest/andops/summary.json"
}
run_lib 'REPO_ROOT="${CLROOT}/empty"; control_law_workers systest andops; echo "N=${CL_WORKERS}"'
t "(13-g) 冷启动（无历史）→ 缺省 worker 数" "N=4" "$(grep '^N=' "${OUT}" | head -1)"
mk_cl_sample 20260101-000001 720 4 0; mk_cl_sample 20260101-000002 700 4 0; mk_cl_sample 20260101-000003 740 4 0
run_lib 'REPO_ROOT="${CLROOT}"; control_law_workers systest andops; echo "N=${CL_WORKERS}"'
t "(13-g) 慢于目标（中位 720 ≫ 240）→ 加 worker（钳位 N_MAX=8）" "N=8" "$(grep '^N=' "${OUT}" | head -1)"
rm -rf "${CLROOT}/dev-notes"
mk_cl_sample 20260101-000001 300 4 280; mk_cl_sample 20260101-000002 300 4 280; mk_cl_sample 20260101-000003 300 4 280
run_lib 'REPO_ROOT="${CLROOT}"; control_law_workers systest andops; echo "N=${CL_WORKERS}"'
t "(13-g) 收益递减（最长套件 280 ≈ 总耗 300）→ 不越过上轮 N" "N=4" "$(grep '^N=' "${OUT}" | head -1)"
CLROOT=""; unset CLROOT 2>/dev/null || :

# ---- (13-h) 指纹调用级缓存：同一次执行内多次调用只计算一次（design D8）----
run_lib 'CNT="${AINDOPS_HOME}/fp.count"; : >"$CNT"
_fingerprint_compute(){ echo 1 >>"$CNT"; printf "cached123"; }
a="$(fingerprint)"; b="$(fingerprint)"; c="$(fingerprint)"
echo "COMPUTES=$(cat "$CNT")"; echo "SAME=$([ "$a" = "$b" ] && [ "$b" = "$c" ] && echo yes || echo no)"'
t "(13-h) 三次调用仅一次计算" "COMPUTES=1" "$(grep '^COMPUTES=' "${OUT}" | head -1)"
t "(13-h) 缓存返回一致" "SAME=yes" "$(grep '^SAME=' "${OUT}" | head -1)"

unset RC_JOB_NOTFOUND RC_JOB_NOTFOUND_AFTER 2>/dev/null || :

# ================================================================
# (1)(2)(3)(5r)(6)(6d) 目标机全动词链（kubectl 缺失 → 显式 SKIP，不计 fail）
# ================================================================
if command -v kubectl >/dev/null 2>&1; then

    # 集群段测「入口默认解析 / 回落语义」（(6)(6d)(6i) 反转前）——逐调用摘除沙箱钉目录，
    # 恢复入口默认行为语义（顶部 SANDBOX export 会短路迭代解析与回落，见 2.2 反转时再按用例调整）。
    # [禁止] 主 shell unset——会拆掉其后离线用例的沙箱基座（(6n) :882-883 同纪律）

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
    #      retire-fallback：无迭代目录 = 拒跑（回落收容退役，AGENTS-test-flow.md §1.2 修订）——
    #      两种合法路径：建迭代目录三件套 / 显式 EV_ROOT 沙箱模式（默认模式即拒）。
    FEATDIR="$(printf '%s' "${BRANCH}" | sed 's#^feature/##; s#/#-#g')"
    rc=0; env -u EV_ROOT -u EV_LATEST AM_CONTRACT_GUARD=1 bash "${ENTRY}" test --layer e2e --env test --branch "${BRANCH}" >/dev/null 2>"${ERR}" || rc=$?
    t "(6) e2e 无迭代目录时拒跑（rc≠0）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
    t "(6) stderr/stdout 报缺迭代目录（含两种合法路径指引）" "1" "$(grep -q '缺迭代目录' "${ERR}" "${OUT}" 2>/dev/null && echo 1 || echo 0)"
    t "(6) 根路径不落证据（回落收容退役）" "1" "$([ -e "${REPO_ROOT}/dev-notes/test-reports/${FEATDIR}" ] && echo 0 || echo 1)"

    # ================================================================
    # (6d) 迭代目录解析·日粒度批次（目标机）：入口 iter_dir 扫描 dev-notes/feature/ 基路径
    #      （AGENTS-docs.md §1.8 顶层动作分类学 + adjust-iteration-batch-granularity）：
    #      a 日格式目录（feature/ 下）命中且页脚确认 -> 证据落迭代内 test-reports/；
    #      b 月粒度目录退役 -> 回落根路径并报缺（stderr，证据不丢）；页脚不符 fail-closed 归 (6n)。
    #      static 层经 job_run 真实出证（桩只接管 kubectl 调用面、不执行容器脚本），与 (1)(2)(3)
    #      同口径依赖 kubectl + 集群；无 kubectl 环境 SKIP（执行条件缺失，非契约失败）。
    # ================================================================
    D6D_BRANCH="contract-iterd-$(date +%s)"
    D6D_DIR="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-${D6D_BRANCH}"
    mkdir -p "${D6D_DIR}"
    printf '# 迭代：日粒度解析\n\n**分支**：%s\n**批次**：%s\n' "${D6D_BRANCH}" "$(date +%Y.%m.%d)" >"${D6D_DIR}/README.md"
    rc=0; env -u EV_ROOT -u EV_LATEST bash "${ENTRY}" test --layer static --env test --branch "${D6D_BRANCH}" >"${OUT}" 2>"${ERR}" || rc=$?
    t "(6d-a) 日格式迭代目录（feature/ 下）static rc=0" "0" "${rc}"
    t "(6d-a) 迭代目录在 feature/ 下时证据落迭代内 test-reports/latest/checks/" "1" "$([ -f "${D6D_DIR}/test-reports/latest/checks/shell-syntax.json" ] && echo 1 || echo 0)"
    t "(6d-a) 根路径不落证据（不双写）" "1" "$([ -e "${REPO_ROOT}/dev-notes/test-reports/${D6D_BRANCH}" ] && echo 0 || echo 1)"
    bash "${ENTRY}" recycle --env test --branch "${D6D_BRANCH}" >/dev/null 2>&1 || true
    rm -rf "${D6D_DIR}"; D6D_DIR=""
    D6M_BRANCH="contract-iterm-$(date +%s)"
    D6M_DIR="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m)-${D6M_BRANCH}"
    mkdir -p "${D6M_DIR}"
    printf '# 迭代：月粒度退役负例\n\n**分支**：%s\n**批次**：%s\n' "${D6M_BRANCH}" "$(date +%Y.%m)" >"${D6M_DIR}/README.md"
    rc=0; env -u EV_ROOT -u EV_LATEST bash "${ENTRY}" test --layer static --env test --branch "${D6M_BRANCH}" >"${OUT}" 2>"${ERR}" || rc=$?
    t "(6d-b) 月粒度目录退役拒跑（rc≠0）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
    t "(6d-b) stderr 报缺迭代目录" "1" "$(grep -q '缺迭代目录' "${ERR}" && echo 1 || echo 0)"
    t "(6d-b) 根路径不落证据（回落收容退役）" "1" "$([ -e "${REPO_ROOT}/dev-notes/test-reports/${D6M_BRANCH}" ] && echo 0 || echo 1)"
    t "(6d-b) 月粒度迭代目录不被写入（不误认身份）" "1" "$([ -e "${D6M_DIR}/test-reports" ] && echo 0 || echo 1)"
    bash "${ENTRY}" recycle --env test --branch "${D6M_BRANCH}" >/dev/null 2>&1 || true
    rm -rf "${D6M_DIR}" "${REPO_ROOT}/dev-notes/test-reports/${D6M_BRANCH}"; D6M_DIR=""

    # ---- (6i) 已建迭代目录（feature/ 下）：证据落迭代内 test-reports/（AGENTS-docs.md §1.8 迭代键；日粒度批次）----
    ITER_BRANCH="contract-iter-$(date +%s)"
    ITER_DIR="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-${ITER_BRANCH}"
    mkdir -p "${ITER_DIR}"
    printf '# 迭代：契约演练\n\n**分支**：%s\n**批次**：%s\n' "${ITER_BRANCH}" "$(date +%Y.%m.%d)" >"${ITER_DIR}/README.md"
    rc=0; env -u EV_ROOT -u EV_LATEST AM_CONTRACT_GUARD=1 bash "${ENTRY}" test --layer e2e --env test --branch "${ITER_BRANCH}" >/dev/null 2>&1 || rc=$?
    t "(6i) 已建迭代目录 e2e rc=0" "0" "${rc}"
    t "(6i) 证据落迭代内 test-reports/latest/e2e/" "1" "$([ -f "${ITER_DIR}/test-reports/latest/e2e/summary.json" ] && echo 1 || echo 0)"
    t "(6i) 根路径不落证据（不双写）" "1" "$([ -e "${REPO_ROOT}/dev-notes/test-reports/${ITER_BRANCH}" ] && echo 0 || echo 1)"
    bash "${ENTRY}" recycle --env test --branch "${ITER_BRANCH}" >/dev/null 2>&1
    rm -rf "${ITER_DIR}"; ITER_DIR=""

else
    echo "无集群环境（缺 kubectl）：(1)(2)(3)(5r)(6)(6d) 目标机链 SKIP（五场景矩阵与桩面契约已离线覆盖）"
    sk "(1) build 空清单幂等（需集群）"
    sk "(2) up 幂等建 ns（需集群）"
    sk "(3) check 就绪读面 JSON（需集群）"
    sk "(5r) recycle 真集群幂等重入（需集群）"
    sk "(6) e2e 全动词演练（需集群）"
    sk "(6d) 迭代目录解析证据落点（需集群）"
    sk "(6i) 已建迭代目录证据落迭代内（需集群）"
fi

# 集群段为反转「入口默认解析」语义临时摘掉沙箱（见上 `unset EV_ROOT EV_LATEST`）；
# 其后离线段（(14)(16)(17) …）恢复契约沙箱，否则 test --async 因迭代目录解析失败被入口
# 拒跑，同名探测契约（17-a/b/d/e）全部连锁红（F-131）。
export EV_ROOT="${SANDBOX}" EV_LATEST=latest

# ================================================================
# (14) 证据根钉目录（F-27，离线；AM_LIB_ONLY 直测 evidence_root）：环境显式 EV_ROOT / EV_LATEST
#      优先——admit T2 逐层调用经同一显式证据面钉住本轮档案袋目录（一次 admit 一个目录），
#      契约沙箱同理；缺省段按分支形态推导补齐；全缺省 = 独立取证轮（现造 governance/<调用时刻>
#      语义不变）。红/绿判别（TDD）：现行 evidence_root 无环境值优先（双段显式仍现造）→ a-d 红。
# ================================================================
reset_lib
run_lib 'EV_ROOT=/tmp/ev-pin EV_LATEST=. evidence_root master'
t "(14-a) 双段显式 + master：完全采用环境值（不现造 governance/<时刻>）" "/tmp/ev-pin
." "$(cat "${OUT}")"
reset_lib
run_lib 'EV_ROOT=/tmp/ev-pin EV_LATEST=. evidence_root contract-pin'
t "(14-b) 双段显式 + 无迭代分支：同样钉住（不回落根路径）" "/tmp/ev-pin
." "$(cat "${OUT}")"
reset_lib
run_lib 'unset EV_LATEST; EV_ROOT=/tmp/ev-pin evidence_root master'
t "(14-c) 仅 EV_ROOT 显式：缺省段按形态推导（master=档案袋平铺 EV_LATEST=.）" "/tmp/ev-pin
." "$(cat "${OUT}")"
reset_lib
run_lib 'unset EV_LATEST; EV_ROOT=/tmp/ev-pin evidence_root contract-pin; echo "RC=$?"'
t "(14-d) 仅 EV_ROOT 显式 + 无迭代分支：回落收容退役——返回失败并报缺（半显式不构成沙箱声明）" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
reset_lib
run_lib 'unset EV_ROOT EV_LATEST; evidence_root master'
t "(14-e) 全缺省 + master：现造 governance/<调用时刻>/evidence（独立取证轮 fallback 不变）" "1" "$(grep -qE 'dev-notes/governance/[0-9]{8}-[0-9]{6}/evidence' "${OUT}" && echo 1 || echo 0)"
reset_lib
run_lib 'unset EV_ROOT EV_LATEST; evidence_root contract-pin; echo "RC=$?"'
t "(14-f) 全缺省 + 无迭代分支：回落收容退役——返回失败并报缺（拒跑语义）" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
t "(14-f) stderr 报缺迭代目录（含指引）" "1" "$(grep -q '缺迭代目录' "${ERR8}" && echo 1 || echo 0)"
reset_lib
run_lib 'vt() { local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"; evidence_root master 2>/dev/null; }; export EV_ROOT=/tmp/pin-test EV_LATEST=.; vt'
t "(14-g) 链路级钉目录（显式继承形态下 verb_test 同款调用环境值生效）" "/tmp/pin-test
." "$(cat "${OUT}")"
t "(14-h) verb_test 源码形态守卫（裸 local 声明清空继承——local-shadow 回潮即红）" "1" "$(grep -qF 'local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"' "${ENTRY}" && echo 1 || echo 0)"

# ---- (14-i..m) --iteration 显式钉证据根（F-02：声明制落到落盘面；探针目录 group (22) 复用）----
P14A="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-p14probe-$$"
mkdir -p "${P14A}"
printf '# 迭代：--iteration 探针\n\n**批次**：%s\n**change 清单**：p14probe\n' "$(date +%Y.%m.%d)" >"${P14A}/README.md"
P14B="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-p14conflict-$$"
mkdir -p "${P14B}"
printf '# 迭代：页脚冲突探针\n\n**分支**：someone-elses-branch\n**批次**：%s\n' "$(date +%Y.%m.%d)" >"${P14B}/README.md"
reset_lib
run_lib "ITERATION='$(basename "${P14A}")' evidence_root '${BRANCH}'"
t "(14-i) 仅 --iteration：证据根 = 该迭代 test-reports / latest" "${P14A}/test-reports
latest" "$(cat "${OUT}")"
reset_lib
run_lib "ITERATION='$(basename "${P14A}")' EV_ROOT=/tmp/ev-x EV_LATEST=. evidence_root '${BRANCH}'; echo RC=\$?"
t "(14-j) --iteration 与双段显式同时给：以 --iteration 为准" "1" "$(grep -qF "${P14A}/test-reports" "${OUT}" && echo 1 || echo 0)"
t "(14-j) stderr 明示已忽略 EV_ROOT / EV_LATEST" "1" "$(grep -q '已忽略' "${ERR8}" && echo 1 || echo 0)"
t "(14-j) rc=0" "RC=0" "$(grep '^RC=' "${OUT}" | head -1)"
reset_lib
run_lib "ITERATION='not-a-dated-name' evidence_root '${BRANCH}'; echo RC=\$?"
t "(14-k) --iteration 形态非法：非零退出" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
t "(14-k) 非法时不输出证据根（stdout 只有 RC 行）" "0" "$(grep -vc '^RC=' "${OUT}" || true)"
t "(14-k) stderr 点名期望形态" "1" "$(grep -q '迭代目录名非法' "${ERR8}" && echo 1 || echo 0)"
reset_lib
run_lib "ITERATION='$(basename "${P14B}")' evidence_root '${BRANCH}'; echo RC=\$?"
t "(14-l) --iteration 命中但页脚声明别的分支：fail-closed" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
t "(14-l) stderr 点名页脚不符" "1" "$(grep -q '页脚声明分支' "${ERR8}" && echo 1 || echo 0)"
t "(14-m) verb_test 解析 --iteration（源码形态守卫）" "1" "$(grep -qF -- '--iteration) ITERATION="$2"; shift 2 ;;' "${ENTRY}" && echo 1 || echo 0)"
t "(14-m) usage 声明 --iteration" "1" "$(grep -qF -- '--iteration <迭代目录名>' "${ENTRY}" && echo 1 || echo 0)"
# 探针目录立即移除：组 (15)~(21) 的脏树 / 快照判定以「排除面外无未跟踪件」为前提（F-02 用例 [禁止] 污染该前提）；
# 组 (22) 重建同名探针后再跑按名解析用例。
rm -rf "${P14A}" "${P14B}"; P14A=""; P14B=""

# (15) F-46：e2e 契约步不继承调用方证据面（离线断言二条）
#   (15-a) 机制自证：`env -u` 确实清空 EV_ROOT / EV_LATEST（桩子进程输出）
t "(15-a) env -u 清空证据面（机制自证）" "" \
  "$(EV_ROOT=/x EV_LATEST=latest env -u EV_ROOT -u EV_LATEST bash -c 'printf %s%s "${EV_ROOT:-}" "${EV_LATEST:-}"' 2>/dev/null)"
#   (15-b) 源码形态守卫：deploy.sh 的 e2e 契约步带环境清除（回潮即红）
t "(15-b) e2e 契约步 env -u 形态守卫" "1" \
  "$(grep -qF 'env -u EV_ROOT -u EV_LATEST bash "${REPO_ROOT}/deploy/tests/entry-contract.test.sh"' \
      "$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/deploy/deploy.sh" && echo 1 || echo 0)"

# ================================================================
# (16) check --json 位序无关契约（F-91，离线；判据 norms/flow/AGENTS-deploy.md §三 就绪读面）
# ================================================================
# 桩形态出处（防与真实形态漂移）：verb_check 的唯一 kubectl 调用面 = 裸 `get ns` 探针；
# curl registry tags 恒连接失败（走 fail 档 → overall=fail 且 reason 非空；键集契约不变）。
# 红/绿判别（TDD）：修复前 (16-a) 标准形态零输出（verb_check 只认 $1），(16-c) grep 0 命中。
CHK_STUB="${WORK}/bin-check"; mkdir -p "${CHK_STUB}"
cat >"${CHK_STUB}/kubectl" <<'STUB_CHECK'
#!/usr/bin/env bash
case "$*" in
  get\ ns) exit 0 ;;
  *) exit 0 ;;
esac
STUB_CHECK
cat >"${CHK_STUB}/curl" <<'STUB_CHECK'
#!/usr/bin/env bash
exit 22
STUB_CHECK
chmod +x "${CHK_STUB}/kubectl" "${CHK_STUB}/curl"

chk_json() { PATH="${CHK_STUB}:${PATH}" bash "${ENTRY}" check "$@" 2>/dev/null; }
chk_shape() { "${PY}" -c 'import json,sys
try:
    d = json.load(sys.stdin)
except Exception:
    print(0)
else:
    print(1 if isinstance(d, dict) and d.get("overall") in ("pass", "fail") else 0)'; }
chk_reason() { "${PY}" -c 'import json,sys
try:
    d = json.load(sys.stdin)
except Exception:
    print(0)
else:
    print(1 if d.get("overall") == "pass" or (d.get("reason") or "").strip() else 0)'; }

t "(16-a) 标准文档形态 check --env test --json 产出单对象 JSON（位序无关）" "1" \
  "$(chk_json --env test --json | chk_shape)"
t "(16-a) fail 档带非空 reason（契约键集不变）" "1" \
  "$(chk_json --env test --json | chk_reason)"
t "(16-b) 首位形态 check --json --env test 等价（回归守卫）" "1" \
  "$(chk_json --json --env test | chk_shape)"
t "(16-c) verb_check 参数扫描形态守卫（回潮即红）" "1" \
  "$(sed -n '/^verb_check() {/,/^}/p' "${ENTRY}" | grep -qF -- '--json) AM_JSON=1' && echo 1 || echo 0)"

# ================================================================
# (17) 同名句柄探测契约（F-60，离线；判据 design.md D2 三分支 / D4 文案三段）
# ================================================================
# 桩形态出处：kubectl get job -o 'jsonpath={.status.active}{"|"}{.status.conditions[*].type}'
#   --ignore-not-found（只读探测面；absent = 空输出 / active = "1|" / terminal = "|Complete"）。
# 红/绿判别（TDD）：修复前无探测——同名存在时 apply 仍返回成功（unchanged），静默复用旧句柄：
#   (17-a)(17-b)(17-d)(17-e) 全红；(17-c) 为查无同名路径回归（改造前后均应绿）。
# 钉入前缺陷事实（F-131）：主 shell `unset EV_ROOT EV_LATEST` 拆掉沙箱基座 → 该组全部场景在入口解析
#   阶段拒跑，(17-a)/(17-b)/(17-d)/(17-e) 的「非零退出」断言以拒跑侥幸通过（假绿）；修复后由 (17-g-*)
#   拒跑文案互斥守卫拦住该类假绿，(17-f) 自证基座、(17-h) 守卫源码形态。
# 同步形态不进入确定性同名面：§三 :87 的同名义务作用域 = `test --async`；同步句柄带 epoch 后缀
#   （`date +%s`），同名在不同秒不可发生——(17-e) 断言「正常提交 + epoch 句柄形态 + 底座守卫」，不主张拒复用。
# 断言纪律：拒复用证据 = 非零退出 + 具体文案三段配对（[禁止] 单独非零退出）；文案权威 = `deploy/README.md:26`
#   （§三 只承载行为义务，措辞不在规范层——已裁决不升格）。
N17_ERR="${WORK}/err17"

t "(17-f) 组 (17) 沙箱基座自证（EV_ROOT / EV_LATEST 均非空）" "1" "$([ -n "${EV_ROOT:-}" ] && [ -n "${EV_LATEST:-}" ] && echo 1 || echo 0)"
run_test_async17() { # $@ = env 赋值（RC_JOB_STATE 经 env 中转给桩）
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env EV_ROOT="${SANDBOX}" EV_LATEST=latest "$@" \
        bash "${ENTRY}" test --layer unit --app cli --branch "${BRANCH}" --async >"${OUT}" 2>"${N17_ERR}"
}

reset_lib; rc=0; run_test_async17 RC_JOB_STATE=active || rc=$?
t "(17-a) 同名非终态 -> 拒复用且非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(17-a) 文案含精确句柄" "1" \
  "$(grep -qF 'andops-unit-cli-' "${N17_ERR}" && grep -qF "${fp8}" "${N17_ERR}" && echo 1 || echo 0)"
t "(17-a) 文案含「非终态」现状依据" "1" \
  "$(grep -q '非终态' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-a) 处置含 wait --job 与 test --collect --job" "1" \
  "$(grep -q 'wait --job' "${N17_ERR}" && grep -q 'test --collect --job' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-a) 未再提交（apply 未被调用）" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(17-g-a) 拒跑文案互斥（a 非因缺迭代目录而拒跑）" "1" "$(grep -q -e '缺迭代目录' -e '迭代目录解析失败' "${N17_ERR}" && echo 0 || echo 1)"

reset_lib; rc=0; run_test_async17 RC_JOB_STATE=complete || rc=$?
t "(17-b) 同名终态未收证 -> 拒复用" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(17-b) 处置含 test --collect --job 与精确句柄" "1" \
  "$(grep -q 'test --collect --job' "${N17_ERR}" && grep -qF "${fp8}" "${N17_ERR}" && echo 1 || echo 0)"
t "(17-b) 文案含现状「终态」与 Complete" "1" \
  "$(grep -q '终态' "${N17_ERR}" && grep -q 'Complete' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-b) 未再提交（apply 未被调用）" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(17-g-b) 拒跑文案互斥（b 非因缺迭代目录而拒跑）" "1" "$(grep -q -e '缺迭代目录' -e '迭代目录解析失败' "${N17_ERR}" && echo 0 || echo 1)"

reset_lib; rc=0; run_test_async17 RC_JOB_STATE=absent || rc=$?
t "(17-c) 查无同名 -> 正常提交（rc=0 + 新句柄）" "0" "${rc}"
t "(17-c) 句柄格式不变" "andops-unit-cli-${fp8}" "$(grep -E '^andops-unit-cli-[0-9a-f]{8}$' "${OUT}" | head -1)"
t "(17-c) 提交路径 apply 被调用" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 1 || echo 0)"
t "(17-g-c) 拒跑文案互斥（c 非因缺迭代目录而拒跑）" "1" "$(grep -q -e '缺迭代目录' -e '迭代目录解析失败' "${N17_ERR}" && echo 0 || echo 1)"

reset_lib; rc=0; run_test_async17 RC_JOB_STATE=unknown || rc=$?
t "(17-d) 探测失败 -> fail-closed 非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(17-d) 文案含「探测失败」与「不可判定」" "1" \
  "$(grep -q '探测失败' "${N17_ERR}" && grep -q '不可判定' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-d) 处置含核对连通性与 fail-closed 禁提交" "1" \
  "$(grep -q '核对' "${N17_ERR}" && grep -q 'fail-closed' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-d) 未再提交（apply 未被调用）" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 0 || echo 1)"
t "(17-g-d) 拒跑文案互斥（d 非因缺迭代目录而拒跑）" "1" "$(grep -q -e '缺迭代目录' -e '迭代目录解析失败' "${N17_ERR}" && echo 0 || echo 1)"

# (17-e) 同步形态：查无同名 → 正常提交并收证（不主张同名拒复用，判据 design.md D2）
unit_sync17_files="${WORK}/unit.sync17.files"
printf '%s 0 2 0\n' "andops-unit-cli-" >"${unit_sync17_files}"
apply17_body="${WORK}/apply17.body"
reset_lib; reset_wait_scenario; RC_JOB_COND_MODE="complete"; export RC_JOB_COND_MODE
rc=0; run_test_unit EV_ROOT="${SANDBOX}" EV_LATEST=latest RC_JOB_STATE=absent \
    RC_JOB_FILE_MAP="${unit_sync17_files}" RC_APPLY_BODY="${apply17_body}" || rc=$?
t "(17-e) 查无同名 -> 同步路径正常提交并收证（rc=0）" "0" "${rc}"
t "(17-e) 提交体 Job 名带 epoch 后缀（区别于 fp8）" "1" \
  "$(grep -qE '^  name: andops-unit-cli-[0-9]{9,}$' "${apply17_body}" && echo 1 || echo 0)"
t "(17-e) 底座共用守卫：job_run 体内经 job_submit" "1" \
  "$(sed -n '/^job_run() {/,/^}/p' "${ENTRY}" | grep -q 'job_submit' && echo 1 || echo 0)"
# 迁移记因：原 (17-g-e) 随旧 (17-e) 场景一并删除——新场景是「查无同名」正例路径，
#   同类「拒跑冒充拒复用」假绿已由 (17-g-c) 覆盖（判据 design.md D5 迁移条款）。

# ---- (17-s) static 形态补测（§三 :87 static 身份段 = 检查名，底座同源） ----
run_test_async17s() { # $@ = env 赋值
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" env EV_ROOT="${SANDBOX}" EV_LATEST=latest "$@" \
        bash "${ENTRY}" test --layer static --branch "${BRANCH}" --async >"${OUT}" 2>"${N17_ERR}"
}

reset_lib; rc=0; run_test_async17s RC_JOB_STATE=active || rc=$?
t "(17-s) static 同名非终态 -> 拒复用且非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(17-s) 文案含精确 static 句柄（检查名 + fp8）" "1" \
  "$(grep -qF 'andops-static-' "${N17_ERR}" && grep -qF 'shell-syntax' "${N17_ERR}" && grep -qF "${fp8}" "${N17_ERR}" && echo 1 || echo 0)"
t "(17-s) 文案含「非终态」" "1" "$(grep -q '非终态' "${N17_ERR}" && echo 1 || echo 0)"
t "(17-s) 未再提交（apply 未被调用）" "1" "$(grep -q '^apply ' "${RC_KUB_LOG}" && echo 0 || echo 1)"

# ---- (17-h) 主 shell 不拆沙箱基座：源码形态守卫（回潮即红） ----
t "(17-h) 主 shell 不 unset 沙箱基座（源码形态守卫）" "0" \
  "$(grep -cE '^[[:space:]]+unset EV_ROOT EV_LATEST' "${BASH_SOURCE[0]}")"

# ================================================================
# (18) 执行树快照契约（F-59，离线；判据 design.md D2 / D3 / D4）
# ================================================================
# 驱动：异步 unit 提交（stub PATH + 共享快照）；(18-e) 以 env -u 关闭脏树旁路复验默认档。
N18_ERR="${WORK}/err18"
path18="${WORK}/home/tmp/aindops/${ns_expect}/_tree/${fp8}"   # 与 run_test_async17 的 AINDOPS_HOME 同一基座

reset_lib
rm -rf "${path18}"   # 从零物化一次，供幂等复用断言
rc=0
RC_JOB_STATE=absent RC_APPLY_BODY="${WORK}/apply18.body" \
    run_test_async17 || rc=$?
t "(18-a) 提交成功（快照存在时的常规路径）" "0" "${rc}"
t "(18-a) apply 体含只读 /src 卷" "1" \
  "$(grep -q 'name: src' "${WORK}/apply18.body" && grep -q 'mountPath: /src' "${WORK}/apply18.body" && grep -q 'readOnly: true' "${WORK}/apply18.body" && echo 1 || echo 0)"
t "(18-b) apply 体 /work 改 emptyDir（不再挂实时工作树）" "1" \
  "$(grep -q 'name: work' "${WORK}/apply18.body" && grep -q 'emptyDir:' "${WORK}/apply18.body" && echo 1 || echo 0)"
t "(18-c) 容器 args 以 cp -a /src/. /work/ 起首" "1" \
  "$(grep -q 'cp -a /src/. /work/' "${WORK}/apply18.body" && echo 1 || echo 0)"
t "(18-d) 共享快照身份 tree.meta 四键齐" "4" \
  "$([ -f "${path18}/tree.meta" ] && grep -cE '^(source|sha|fp8|created_at)=' "${path18}/tree.meta" || echo 0)"

# ---- (18-i) 幂等复用：同 (ns, 指纹) 第二次提交不重物化（created_at 不变）----
_ct18a="$(sed -n 's/^created_at=//p' "${path18}/tree.meta" 2>/dev/null | head -1)"
reset_lib; rc=0
RC_JOB_STATE=absent run_test_async17 >/dev/null 2>&1 || rc=$?
_ct18b="$(sed -n 's/^created_at=//p' "${path18}/tree.meta" 2>/dev/null | head -1)"
t "(18-i) 首次物化留痕非空" "1" "$([ -n "${_ct18a}" ] && echo 1 || echo 0)"
t "(18-i) 复用路径 created_at 不变（幂等）" "${_ct18a}" "${_ct18b}"

# ---- (18-e) 受控脏树：默认档（无 ANDOPS_ALLOW_DIRTY）拒提交 ----
D18_DIRTY="${REPO_ROOT}/deploy/.contract-dirty-$RANDOM-$RANDOM"
printf 'dirty fixture\n' >"${D18_DIRTY}"
reset_lib; rc=0
RC_JOB_STATE=absent env -u ANDOPS_ALLOW_DIRTY \
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer unit --app cli --branch "${BRANCH}" --async >/dev/null 2>"${N18_ERR}" || rc=$?
t "(18-e) 默认档脏树拒提交（fail-closed）" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(18-e) 报错点名「提交前置」与首个路径" "1" \
  "$(grep -q '提交前置' "${N18_ERR}" && grep -q '首个' "${N18_ERR}" && echo 1 || echo 0)"
rm -f "${D18_DIRTY}"; D18_DIRTY=""

# ---- (18-f) 排除段内改动不触发拒提交（指纹排除面单一权威）----
mkdir -p "$(dirname "${REPO_ROOT}/dev-notes/test-reports/.contract-excluded-x")" 2>/dev/null || :
D18_EXCLUDED="${REPO_ROOT}/dev-notes/test-reports/.contract-excluded-$RANDOM-$RANDOM"
printf 'excluded fixture\n' >"${D18_EXCLUDED}"
reset_lib; rc=0
RC_JOB_STATE=absent env -u ANDOPS_ALLOW_DIRTY \
    PATH="${STUB}:${PATH}" AINDOPS_HOME="${WORK}/home" \
    bash "${ENTRY}" test --layer unit --app cli --branch "${BRANCH}" --async >/dev/null 2>"${N18_ERR}" || rc=$?
t "(18-f) 排除段脏改动不触发拒提交" "0" "${rc}"
rm -f "${D18_EXCLUDED}"; D18_EXCLUDED=""

# ---- (18-g) 同一受控脏树 + ANDOPS_ALLOW_DIRTY=1 -> 可提交（测试缝生效）----
D18_DIRTY="${REPO_ROOT}/deploy/.contract-dirty-$RANDOM-$RANDOM"
printf 'dirty fixture\n' >"${D18_DIRTY}"
reset_lib; rc=0
RC_JOB_STATE=absent run_test_async17 >/dev/null 2>&1 || rc=$?
t "(18-g) 测试缝生效：ANDOPS_ALLOW_DIRTY=1 下同一脏树可提交" "0" "${rc}"
rm -f "${D18_DIRTY}"; D18_DIRTY=""

reset_lib
# (18-h) 函数级：直接构造「meta 齐但条目数不足」的树，调 tree_snapshot_to 应拒（不依赖提交路径）
_u18="${WORK}/snapunit"; _t="${_u18}/tmp/aindops/u18/_tree/${fp8}"
rm -rf "${_u18}"; mkdir -p "${_t}/deploy"
printf 'x' >"${_t}/deploy/README.md"
printf 'source=HEAD\nsha=%s\nfp8=%s\ncreated_at=u\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)" "${fp8}" >"${_t}/tree.meta"
rc=0
AM_LIB_ONLY=1 AINDOPS_HOME="${_u18}" bash -c '. "${1}"; tree_snapshot_to u18 "${2}"' _ "${ENTRY}" "${fp8}" >/dev/null 2>"${N18_ERR}" || rc=$?
t "(18-h) 快照不完整 -> tree_snapshot_to 拒收并点名条目数" "1" \
  "$([ "${rc}" -ne 0 ] && grep -q '快照不完整' "${N18_ERR}" && echo 1 || echo 0)"

# ================================================================
# (19) EV_ROOT 合法性（F-71；离线）
# ================================================================
# 判据：norms/core/evidence-contract.md §四——绝对路径 / 禁全角冒号与反斜杠 / 落点范围；
# EV_LATEST 只允许 "." 或单段目录名。入口在写盘前断言（[禁止] 以非法落点建目录）。
N19="${WORK}/n19"; mkdir -p "${N19}"
_rc19() { # $1=断言代码片段（在 AM_LIB_ONLY 源入的函数环境里 eval）
    rc=0
    ENTRY="${ENTRY}" CODE="$1" AM_LIB_ONLY=1 bash -c '. "$ENTRY"; eval "$CODE"' >/dev/null 2>"${N19}/err" || rc=$?
}
_rc19 '_assert_ev_root "D：codeandopsdev-notesgovernance20261114-092523 2"'
t "(19-a) 全角冒号拒判" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(19-a) 报因含全角冒号" "1" "$(grep -q '全角冒号' "${N19}/err" && echo 1 || echo 0)"
_rc19 '_assert_ev_root "relative/x"'
t "(19-b) 相对路径拒判" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
_rc19 '_assert_ev_root "C:\\code\\andops\\x"'
t "(19-c) 反斜杠拒判" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
_rc19 '_assert_ev_root "./tmp/ev"'
t "(19-d) 点相对路径拒判" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
_rc19 '_assert_ev_root "$PWD/temp/ev"'
t "(19-e) 仓库内绝对路径放行" "0" "$rc"
_rc19 '_assert_ev_latest "a/b"'
t "(19-f) EV_LATEST 含分隔符拒判" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
_rc19 '_assert_ev_latest "."'
t "(19-g) EV_LATEST 为 . 放行" "0" "$rc"
_rc19 '_assert_ev_root "/tmp/aindops-ev"'
t "(19-h) 执行机临时根放行" "0" "$rc"
_rc19 '_assert_ev_root "/tmp/aindops-ev 2"'
t "(19-h2) 含空格合法路径放行" "0" "$rc"
rc=0
EV_ROOT="relative/ev" EV_LATEST="." bash "${ENTRY}" test --layer unit --branch "${BRANCH}" >/dev/null 2>"${N19}/entry" || rc=$?
t "(19-i) 入口对非法 EV_ROOT 拒跑" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
t "(19-i) 入口未建非法落点目录" "0" "$([ -d "${REPO_ROOT}/relative/ev" ] && echo 1 || echo 0)"

# ================================================================
# (20) prune --scope tmp（F-100；离线，假 AINDOPS_HOME）
# ================================================================
N20="${WORK}/n20"; PHOME="${N20}/home"; POUT="${N20}/prune.out"
mkdir -p "${PHOME}/tmp/aindops/domain-old/d" "${PHOME}/tmp/aindops/domain-new"
printf x >"${PHOME}/tmp/aindops/domain-old/d/f.txt"
printf y >"${PHOME}/tmp/debug-old.log"
printf z >"${PHOME}/tmp/fresh.log"
touch -d "10 days ago" "${PHOME}/tmp/aindops/domain-old/d/f.txt" "${PHOME}/tmp/aindops/domain-old" "${PHOME}/tmp/debug-old.log" 2>/dev/null || sk "(20) touch -d 不可用，跳过年龄门用例"
rc=0; AINDOPS_HOME="${PHOME}" bash "${ENTRY}" prune --scope tmp --dry-run >"${POUT}" 2>&1 || rc=$?
t "(20-a) tmp 面 dry-run rc=0" "0" "$rc"
t "(20-a) dry-run 列出 2 个旧候选" "2" "$(grep -c '^  - ' "${POUT}")"
t "(20-a) dry-run 未删（旧域仍在）" "1" "$([ -d "${PHOME}/tmp/aindops/domain-old" ] && echo 1 || echo 0)"
rc=0; AINDOPS_HOME="${PHOME}" bash "${ENTRY}" prune --scope tmp --yes >"${POUT}" 2>&1 || rc=$?
t "(20-b) tmp 面 --yes rc=0" "0" "$rc"
t "(20-b) 旧域已回收" "0" "$([ -e "${PHOME}/tmp/aindops/domain-old" ] && echo 1 || echo 0)"
t "(20-b) 旧件已回收" "0" "$([ -e "${PHOME}/tmp/debug-old.log" ] && echo 1 || echo 0)"
t "(20-b) 新鲜件保留" "1" "$([ -e "${PHOME}/tmp/fresh.log" ] && echo 1 || echo 0)"
t "(20-b) 新域保留（未过年龄门）" "1" "$([ -d "${PHOME}/tmp/aindops/domain-new" ] && echo 1 || echo 0)"
rc=0; bash "${ENTRY}" prune --scope bogus >/dev/null 2>"${POUT}" || rc=$?
t "(20-c) 非法 scope 拒跑" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
PHOME2="${N20}/home2"; mkdir -p "${PHOME2}/tmp"
rc=0; AINDOPS_HOME="${PHOME2}" bash "${ENTRY}" prune --scope tmp --dry-run >"${POUT}" 2>&1 || rc=$?
t "(20-d) 空集 not_applicable rc=0" "0" "$rc"
t "(20-d) 文案含 not_applicable" "1" "$(grep -q 'not_applicable' "${POUT}" && echo 1 || echo 0)"

# ================================================================
# (21) recycle --reclaim-stale 守卫分类（F-61；离线，最小假 kubectl）
# ================================================================
N21="${WORK}/n21"; mkdir -p "${N21}/bin"
cat >"${N21}/bin/kubectl" <<'K21'
#!/usr/bin/env bash
args="$*"
pods="${K21_PODS:-}"; [ -n "${pods}" ] || pods='{"items":[]}'
jobs="${K21_JOBS:-}"; [ -n "${jobs}" ] || jobs='{"items":[]}'
case "${args}" in
    "get ns "*) exit 0 ;;
    *"get pods -o json"*) printf '%s\n' "${pods}" ;;
    *"get jobs -o json"*) printf '%s\n' "${jobs}" ;;
    *) exit 0 ;;
esac
K21
chmod +x "${N21}/bin/kubectl"
_start21() { "${PY}" -c 'import datetime,sys;d=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=int(sys.argv[1]));print(d.strftime("%Y-%m-%dT%H:%M:%SZ"))' "$1"; }
_pods21() { "${PY}" -c '
import json,sys
start, mode = sys.argv[1], sys.argv[2]
items = [] if mode == "none" else [{"metadata":{"name":"pod1","ownerReferences":[{"kind":"Job","name":"job1"}]},"status":{"phase":"Running","startTime":start}}]
print(json.dumps({"items": items}))
' "$1" "$2"; }
K21_JOBS='{"items":[{"metadata":{"name":"job1"},"spec":{"activeDeadlineSeconds":60}}]}'
HPODS_NOW="$(_pods21 "$(_start21 0)" jobpod)"
HPODS_OLD="$(_pods21 "$(_start21 1)" jobpod)"
HPODS_NONE="$(_pods21 "$(_start21 0)" none)"
_run21() { # $1=pods $2=额外参数
    rc=0
    PATH="${N21}/bin:${PATH}" K21_PODS="$1" K21_JOBS="${K21_JOBS}" bash "${ENTRY}" recycle --env test --branch "${BRANCH}-21" $2 >"${N21}/out" 2>&1 || rc=$?
}
_run21 "${HPODS_NOW}" ""
t "(21-a) 健康 Running 拒收（rc=0 合法成功态）" "0" "$rc"
t "(21-a) 文案含「不应删」" "1" "$(grep -q '不应删' "${N21}/out" && echo 1 || echo 0)"
_run21 "${HPODS_NOW}" "--reclaim-stale"
t "(21-b) 健康 Running + 开关仍拒收" "1" "$(grep -q '不应删' "${N21}/out" && echo 1 || echo 0)"
_run21 "${HPODS_OLD}" ""
t "(21-c) 全 stale 无开关拒收" "1" "$(grep -q 'flag-missing' "${N21}/out" && echo 1 || echo 0)"
_run21 "${HPODS_OLD}" "--reclaim-stale"
t "(21-d) 全 stale + 开关放行" "1" "$(grep -q 'stale 判定通过' "${N21}/out" && echo 1 || echo 0)"
_run21 "${HPODS_NONE}" ""
t "(21-e) 无 Running 通过" "1" "$(grep -q '防护通过' "${N21}/out" && echo 1 || echo 0)"

# ================================================================
# (22) 迭代目录按名解析（F-02；离线，AM_LIB_ONLY 直测 iter_dir_named）
#      判据：--iteration 语义是「声明」——形态校验（单段 / 批次前缀 / 存在性）+ 页脚分支冲突
#      fail-closed；[禁止] 模糊匹配与发明目录。探针目录此处重建、用例后即删（cleanup 兜底）。
# ================================================================
P14A="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-p14probe-$$"
mkdir -p "${P14A}"
printf '# 迭代：--iteration 探针\n\n**批次**：%s\n**change 清单**：p14probe\n' "$(date +%Y.%m.%d)" >"${P14A}/README.md"
P14B="${REPO_ROOT}/dev-notes/feature/$(date +%Y.%m.%d)-p14conflict-$$"
mkdir -p "${P14B}"
printf '# 迭代：页脚冲突探针\n\n**分支**：someone-elses-branch\n**批次**：%s\n' "$(date +%Y.%m.%d)" >"${P14B}/README.md"
reset_lib
run_lib "iter_dir_named '$(basename "${P14A}")' '${BRANCH}'"
t "(22-a) 声明制页脚（无 **分支** 行）+ 目录存在 → 输出该目录" "1" "$(grep -qF "${P14A}" "${OUT}" && echo 1 || echo 0)"
reset_lib
run_lib "iter_dir_named '' '${BRANCH}'; echo RC=\$?"
t "(22-b) 空目录名：非零退出" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
t "(22-b) stdout 无目录输出" "0" "$(grep -vc '^RC=' "${OUT}" || true)"
t "(22-b) stderr 点名期望形态" "1" "$(grep -q '不接受空值' "${ERR8}" && echo 1 || echo 0)"
reset_lib
run_lib "iter_dir_named 'a/b' '${BRANCH}'; echo RC=\$?"
t "(22-c) 多段路径：非零退出（只接受单段目录名）" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
reset_lib
run_lib "iter_dir_named '2099.01.01-ghost' '${BRANCH}'; echo RC=\$?"
t "(22-d) 形态合法但目录不存在：非零退出（不发明目录）" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
t "(22-d) stderr 报目录不存在" "1" "$(grep -q '迭代目录不存在' "${ERR8}" && echo 1 || echo 0)"
reset_lib
run_lib "iter_dir_named '$(basename "${P14B}")' '${BRANCH}'; echo RC=\$?"
t "(22-e) 页脚声明别的分支：非零退出（fail-closed）" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
reset_lib
run_lib "iter_dir_named '$(basename "${P14B}")' 'someone-elses-branch'"
t "(22-f) 页脚分支与传入分支一致：放行" "1" "$(grep -qF "${P14B}" "${OUT}" && echo 1 || echo 0)"

# ================================================================
# (23) 契约 ns 自清覆盖面（F-33；离线，假入口记录调用）
#      判据：一轮契约测试派生的每条分支各回收一次，走显式 --ns 形态；空分支不发回收。
# ================================================================
N23="${WORK}/n23"; mkdir -p "${N23}"
cat > "${N23}/fake-entry" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "${N23_CALLS}"
EOF
chmod +x "${N23}/fake-entry"
N23_CALLS="${N23}/calls.log"; export N23_CALLS
: > "${N23_CALLS}"
ENTRY_BAK="${ENTRY}"; BRANCH_BAK="${BRANCH}"
GUARD_BAK="${GUARD_BRANCH:-}"; D6D_BAK="${D6D_BRANCH:-}"; D6M_BAK="${D6M_BRANCH:-}"; ITER_BAK="${ITER_BRANCH:-}"
ENTRY="${N23}/fake-entry"
BRANCH="contract-a"; GUARD_BRANCH="contract-b"; D6D_BRANCH="contract-c"; D6M_BRANCH="contract-d"; ITER_BRANCH="contract-e"
recycle_branch "${BRANCH}"; recycle_branch "${GUARD_BRANCH}"; recycle_branch "${D6D_BRANCH}"
recycle_branch "${D6M_BRANCH}"; recycle_branch "${ITER_BRANCH}"
recycle_branch ""
t "(23-a) 五条派生分支各发起一次回收" "5" "$(grep -c 'recycle' "${N23_CALLS}" || true)"
t "(23-b) 每次回收走显式 --ns 形态" "5" "$(grep -c -- '--ns' "${N23_CALLS}" || true)"
t "(23-c) 空分支不发回收" "0" "$(grep -c -- '--ns  --branch' "${N23_CALLS}" || true)"
t "(23-d) cleanup 源码覆盖五条分支（形态守卫）" "1" "$(grep -cE 'recycle_branch "\$\{(BRANCH|GUARD_BRANCH|D6D_BRANCH|D6M_BRANCH|ITER_BRANCH)' "${0}" | awk '$1>=5{print 1}' | head -1)"
ENTRY="${ENTRY_BAK}"; BRANCH="${BRANCH_BAK}"
GUARD_BRANCH="${GUARD_BAK}"; D6D_BRANCH="${D6D_BAK}"; D6M_BRANCH="${D6M_BAK}"; ITER_BRANCH="${ITER_BAK}"

# ================================================================
# (24) prune --scope ns 存量收敛（F-33；离线，假 kubectl + json 夹具）
#      判据：候选 = 契约派生形态 + 年龄门；活跃性守卫（活动 pod / active Job 跳过）；dry-run 不动手。
# ================================================================
N24="${WORK}/n24"; mkdir -p "${N24}/bin"
cat > "${N24}/bin/kubectl" <<'EOF'
#!/usr/bin/env bash
case "$1" in
  get)
    case "$2" in
      ns)
        if [ "${3:-}" = "-o" ]; then cat "${N24_NS}"; exit 0; fi
        grep -qx "${3:-}" "${N24_LIVE}" 2>/dev/null && exit 0 || exit 1 ;;
      pods) printf '%s\n' "${N24_POD_PHASE:-}"; exit 0 ;;
      jobs) printf '%s\n' "${N24_JOB_ACTIVE:-}"; exit 0 ;;
    esac ;;
  delete) printf '%s\n' "${3:-}" >>"${N24_DELETED}"; exit 0 ;;
esac
exit 0
EOF
chmod +x "${N24}/bin/kubectl"
export N24_NS="${N24}/ns.json" N24_LIVE="${N24}/live" N24_DELETED="${N24}/deleted"
: >"${N24_LIVE}"; : >"${N24_DELETED}"
OLD_TS="$(date -u -d '10 days ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -v-10d +%Y-%m-%dT%H:%M:%SZ)"
NEW_TS="$(date -u -d '1 day ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -v-1d +%Y-%m-%dT%H:%M:%SZ)"
printf '{"items":[{"metadata":{"name":"andops-contract-100","creationTimestamp":"%s"}},{"metadata":{"name":"andops-contract-200","creationTimestamp":"%s"}},{"metadata":{"name":"andops-prod","creationTimestamp":"%s"}}]}\n' \
    "${OLD_TS}" "${NEW_TS}" "${OLD_TS}" >"${N24_NS}"
printf 'andops-contract-100\n' >"${N24_LIVE}"
run_n24() { # $1=bash 片段 → OUT / ERR8
    PATH="${N24}/bin:${PATH}" bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || { echo LIB_FAIL; exit 99; }; eval "$2"' \
        bash "${REAL_ENTRY}" "$1" >"${OUT}" 2>"${ERR8}"
}
run_n24 '_prune_ns_candidates'
t "(24-a) 候选=契约形态且过年龄门（新件与非契约 ns 不入选）" "andops-contract-100" "$(cat "${OUT}")"
run_n24 'export N24_POD_PHASE=Running; _prune_ns_active andops-contract-100; echo RC=$?'
t "(24-b) 活动 pod → 判为仍在使用" "RC=0" "$(grep '^RC=' "${OUT}" | head -1)"
run_n24 'export N24_POD_PHASE=""; export N24_JOB_ACTIVE=""; _prune_ns_active andops-contract-100; echo RC=$?'
t "(24-c) 无活动对象 → 判可删" "RC=1" "$(grep '^RC=' "${OUT}" | head -1)"
run_n24 '_prune_ns 1 0'
t "(24-d) dry-run 输出待删" "1" "$(grep -q '待删' "${OUT}" && echo 1 || echo 0)"
t "(24-d) dry-run 不发删除请求" "0" "$(wc -l <"${N24_DELETED}")"
run_n24 'export N24_POD_PHASE=Running; _prune_ns 0 1; echo RC=$?'
t "(24-e) --yes 但仍有活动 pod：跳过并记仍在使用" "1" "$(grep -q '仍在使用' "${OUT}" && echo 1 || echo 0)"
t "(24-e) 跳过者不发删除请求" "0" "$(wc -l <"${N24_DELETED}")"
run_n24 'export N24_POD_PHASE=""; _prune_ns 0 1; echo RC=$?'
t "(24-f) 无活动对象 + --yes：已回收" "1" "$(grep -q '已回收' "${OUT}" && echo 1 || echo 0)"
t "(24-f) 发起 delete ns" "1" "$(grep -qx 'andops-contract-100' "${N24_DELETED}" && echo 1 || echo 0)"
t "(24-f) rc=0" "RC=0" "$(grep '^RC=' "${OUT}" | head -1)"

# ================================================================
# (25) prune --scope images 判据（F-53；离线，假 kubectl + 假 curl）
#      判据：候选显式指认；保留集 ⊇ 引用快照 ∪ 显式 --keep；digest 为单位删除并事后复验；
#      四态报告；快照采集失败一律「不应删」。
# ================================================================
N25="${WORK}/n25"; mkdir -p "${N25}/bin"
cat > "${N25}/bin/kubectl" <<'EOF'
#!/usr/bin/env bash
if [ "$1" = "get" ] && [ "$2" = "deploy" ]; then printf '%s\n' "${N25_SNAP:-}"; fi
exit 0
EOF
cat > "${N25}/bin/curl" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$*" >>"${N25_CURL}"
case "$*" in
  *"-X DELETE"*) exit 0 ;;
  *"-D -"*) printf 'Docker-Content-Digest: sha256:%s\n' "$(printf '%s' "$*" | md5sum | cut -c1-32)"; exit 0 ;;
  *manifests/*) exit 22 ;;
esac
exit 0
EOF
chmod +x "${N25}/bin/kubectl" "${N25}/bin/curl"
export N25_CURL="${N25}/curl.log"; : >"${N25_CURL}"
run_n25() { # $1=bash 片段 → OUT / ERR8
    PATH="${N25}/bin:${PATH}" REGISTRY="reg.local:5000" N25_CURL="${N25_CURL}" \
        N25_SNAP="${N25_SNAP:-}" bash -c 'AM_LIB_ONLY=1 source "$1" >/dev/null 2>&1 || { echo LIB_FAIL; exit 99; }; eval "$2"' \
        bash "${REAL_ENTRY}" "$1" >"${OUT}" 2>"${ERR8}"
}
run_n25 '_prune_images 1 0 "" ""'
t "(25-a) 空候选：not_applicable（事实态）" "1" "$(grep -q 'not_applicable' "${OUT}" && echo 1 || echo 0)"
N25_SNAP="reg.local:5000/andops/other:1" run_n25 '_prune_images 1 0 "reg.local:5000/andops/app:1" ""'
t "(25-b) 候选未被保留集命中：dry-run 报待删" "1" "$(grep -q '待删' "${OUT}" && echo 1 || echo 0)"
t "(25-b) dry-run 不发删除请求" "0" "$(grep -c -- '-X DELETE' "${N25_CURL}" || true)"
N25_SNAP="reg.local:5000/andops/app:1" run_n25 '_prune_images 1 0 "reg.local:5000/andops/app:1" ""'
t "(25-c) 引用快照命中同 digest：仍被引用（veto）" "1" "$(grep -q '仍被引用' "${OUT}" && echo 1 || echo 0)"
t "(25-c) veto 命中不发删除请求" "0" "$(grep -c -- '-X DELETE' "${N25_CURL}" || true)"
N25_SNAP="reg.local:5000/andops/other:1" run_n25 '_prune_images 1 0 "reg.local:5000/andops/app:1" "reg.local:5000/andops/app:1"'
t "(25-d) --keep 命中：仍被引用" "1" "$(grep -q '仍被引用' "${OUT}" && echo 1 || echo 0)"
N25_SNAP="reg.local:5000/andops/other:1" run_n25 '_prune_images 0 1 "reg.local:5000/andops/app:1" ""; echo RC=$?'
t "(25-e) --yes 未被 veto：已回收" "1" "$(grep -q '已回收' "${OUT}" && echo 1 || echo 0)"
t "(25-e) 发起一次 DELETE 并事后复验" "1" "$(grep -c -- '-X DELETE' "${N25_CURL}" || true)"
t "(25-e) rc=0" "RC=0" "$(grep '^RC=' "${OUT}" | head -1)"
cat > "${N25}/bin/kubectl" <<'EOF'
#!/usr/bin/env bash
exit 1
EOF
chmod +x "${N25}/bin/kubectl"
: >"${N25_CURL}"
N25_SNAP="" run_n25 '_prune_images 0 1 "reg.local:5000/andops/app:1" ""'
t "(25-f) 快照采集失败：判据不可得、不发删除" "0" "$(grep -c -- '-X DELETE' "${N25_CURL}" || true)"
t "(25-f) 报文记「不应删（判据不可得）」" "1" "$(grep -q '判据不可得' "${OUT}" && echo 1 || echo 0)"

# ================================================================
# (26) unit/cli 并发度接线（F-170；形态守卫——控制律必须真正作用于 node --test）
#      判据：容器脚本显式给 --test-concurrency 且取值引用 ANDOPS_SUITE_WORKERS；
#      Job env 对 unit/cli 不被清空（与 systest 同路注入）。
# ================================================================
t "(26-a) unit/cli 容器脚本含 --test-concurrency 且引用 ANDOPS_SUITE_WORKERS" "1" "$(grep -qF -- '--test-concurrency="${ANDOPS_SUITE_WORKERS:-4}"' "${ENTRY}" && echo 1 || echo 0)"
t "(26-b) 并发度缺省 = suite_workers 兜底 4（不随 CPU 数裸奔）" "1" "$(grep -qF -- '${ANDOPS_SUITE_WORKERS:-4}' "${ENTRY}" && echo 1 || echo 0)"
t "(26-c) Job env 注入面对 unit/cli 与 systest 同路（case 分支守卫）" "1" "$(grep -qF -- 'systest/*|unit/cli)' "${ENTRY}" && echo 1 || echo 0)"

# ================================================================
# (27) Job 资源契约与层内折减留痕（F-170；形态守卫）
#      判据：Job 模板 [必须] 有 requests.cpu/memory，[禁止] 有 limits；
#      控制律带同层单位数、evidence 记 units/unit_share；提交时刻留痕供 elapsed 计算。
# ================================================================
t "(27-a) Job 模板声明 requests.cpu（取值来自 deploy 段）" "1" "$(grep -qF -- 'cpu: "${JOB_CPU_REQUEST}"' "${ENTRY}" && echo 1 || echo 0)"
t "(27-b) Job 模板声明 requests.memory（取值来自 deploy 段）" "1" "$(grep -qF -- 'memory: "${JOB_MEM_REQUEST}"' "${ENTRY}" && echo 1 || echo 0)"
t "(27-c) Job 模板不含 limits（禁 limits 的硬约束）" "0" "$(grep -c -- 'limits:' "${ENTRY}" || true)"
t "(27-d) 控制律接收同层单位数（折减接线）" "1" "$(grep -qF -- 'control_law_workers "${layer}" "${spec_app}" "${units_n}"' "${ENTRY}" && echo 1 || echo 0)"
t "(27-e) evidence 记 units / unit_share（可复算折减）" "1" "$(grep -qF -- '"units":%s,"unit_share":%s' "${ENTRY}" && echo 1 || echo 0)"
t "(27-f) 提交时刻留痕（submit_at.txt，供 elapsed）" "1" "$(grep -qF -- 'submit_at=' "${ENTRY}" && echo 1 || echo 0)"
t "(27-g) collect 后置证据落盘断言（空证据 fail-closed）" "1" "$(grep -qF -- '证据未落盘' "${ENTRY}" && echo 1 || echo 0)"
t "(27-h) 删 Job 前采集容器终态原因（OOM 可采）" "1" "$(grep -qF -- 'last_terminated_reason' "${ENTRY}" && echo 1 || echo 0)"
t "(27-i) assertCode 导出（断言失败默认带 stderr）" "1" "$(grep -qF -- 'export function assertCode' "${REPO_ROOT}/cli/test/helpers.mjs" && echo 1 || echo 0)"
t "(27-j) 22 处裸断言已改造（无消息形态残留为 0）" "0" "$(grep -cE 'assert\.equal\(\s*[A-Za-z_]+\.code,\s*[^,()]+\)' "${REPO_ROOT}"/cli/test/*.mjs 2>/dev/null | awk -F: '{s+=$2} END {print s+0}')"

# ================================================================
# (28) 静态检查声明契约（F-167；离线，AM_LIB_ONLY 直测 static_checks_for）
#      判据 norms/flow/AGENTS-test-flow.md §2.4 与 §10.1：声明项形状可解析（name/unit/cmd
#      三字段齐备）、unit 均为已声明被测单位、命令非空，且 check-norms 带规范根位置参数
#      （check_norms.py 无参 rc=2，缺位置参数会被门禁判 fail 而非「未配置」）。
# ================================================================
D28_OUT="${WORK}/d28-checks.txt"; D28_ERR="${WORK}/d28-err.txt"
rc=0; AINDOPS_HOME="${WORK}/home" bash -c "export AM_LIB_ONLY=1; cd '${REPO_ROOT}'; source '${ENTRY}'; static_checks_for" >"${D28_OUT}" 2>"${D28_ERR}" || rc=$?
t "(28-a) 声明可解析（static_checks_for rc=0）" "0" "${rc}"
t "(28-b) 声明项数 = 7（shell-syntax + 六检查器）" "7" "$(grep -c . "${D28_OUT}" 2>/dev/null || echo 0)"
t "(28-c) 每项三字段（name/unit/cmd）齐备" "0" "$(awk -F'\t' 'NF!=3' "${D28_OUT}" 2>/dev/null | grep -c . || true)"
t "(28-d) 六个检查名在册" "6" "$(awk -F'\t' '$1 ~ /^check-(norms|norm-map|core-snapshot|skill-contracts|docs|skill-copy-sync)$/' "${D28_OUT}" 2>/dev/null | grep -c . || true)"
t "(28-e) unit 均为 aindops（已声明被测单位）" "0" "$(awk -F'\t' '$2!="aindops"' "${D28_OUT}" 2>/dev/null | grep -c . || true)"
t "(28-f) 命令非空" "0" "$(awk -F'\t' '$3==""' "${D28_OUT}" 2>/dev/null | grep -c . || true)"
t "(28-g) check-norms 带规范根位置参数" "1" "$(awk -F'\t' '$1=="check-norms" && $3 ~ /check_norms\.py \.$/ {found=1} END {print found+0}' "${D28_OUT}" 2>/dev/null)"

echo
printf 'entry-contract.test: pass=%d fail=%d skip=%d\n' "$pass" "$fail" "$skip"
[ "$fail" -eq 0 ]
