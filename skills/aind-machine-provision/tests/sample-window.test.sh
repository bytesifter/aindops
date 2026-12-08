#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/sample-window
# @desc:      专用样本机样本窗口（过程型意图 stale-sample-window）离线守卫：
#             (a) 声明 / 显式机 / TTL / OWNER_GATE / 租户证据 / 前置 / 定时回退不可用
#                 → rc=4 且零写流量、不出确认单；
#             (b) 合法 preflight 首次 open → rc=3，确认单含机器 / 范围 / 后果 / 租户证据 / 回执码；
#             (c) 凭回执二次 open → 停 kubelet + 窗口状态文件 + systemd-run 定时回退 + G6 留痕；
#             (d) close 幂等启回 + 清态 + 只读 check；close 重入 rc=0 且无副作用；status 只读。
#             离线（假 ssh / 假 systemctl / 假 systemd-run；不连目标机、不碰 /var/lib）。
#             用例根路径自推导（不写死 skill 名，判据 machine-standards.md §4.9）。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
ENTRY="${SKILL}/scripts/machine.sh"
SAMPLE="${SKILL}/scripts/sample/sample.sh"

# ---- 机器域注入面（离线：声明值 + defaults 值由本用例模拟调用方注入）----
export DNS_SERVERS="223.5.5.5 114.114.114.114"
export REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    CACHE_DIR="/var/cache/andops-prep" STORAGE_CLASS="local-path" \
    CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0" \
    CLOCK_OFFSET_THRESHOLD="1" ARCH="amd64" \
    NETPREP_DNS_FALLBACK="223.5.5.5 114.114.114.114" \
    NETPREP_PROBE_DOMAIN="mirrors.aliyun.com" \
    NETPREP_NETPLAN_FILE="/etc/netplan/99-andops-dns.yaml"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass + 1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail + 1))
    fi
}
tg() { if grep -q -- "$2" <<<"$3"; then printf '  PASS  %s\n' "$1"; pass=$((pass + 1)); else printf '  FAIL  %s（未命中：%s）\n' "$1" "$2"; fail=$((fail + 1)); fi; }
tng() { if grep -q -- "$2" <<<"$3"; then printf '  FAIL  %s（不应命中：%s）\n' "$1" "$2"; fail=$((fail + 1)); else printf '  PASS  %s\n' "$1"; pass=$((pass + 1)); fi; }

TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT
REPO="${TMP}/repo"
mkdir -p "${REPO}/.dsh/machines" "${TMP}/bin" "${TMP}/state"
printf 'env: auto\n' > "${REPO}/.dsh/aindops.yaml"

export AM_SAMPLE_STATE_FILE="${TMP}/state/stale-sample-window.state"
export FAKE_CMD_LOG="${TMP}/writes.log"
export FAKE_CHECK_LOG="${TMP}/check.log"
export FAKE_UNCOVERED_LOG="${TMP}/uncovered.log"
export FAKE_KUBELET_MARKER="${TMP}/kubelet.state"
: > "${FAKE_CMD_LOG}"; : > "${FAKE_CHECK_LOG}"; : > "${FAKE_UNCOVERED_LOG}"
printf 'active\n' > "${FAKE_KUBELET_MARKER}"

# ---- 机器声明面夹具（值来源 = 调用方注入；机器文件只装机器事实）----
mk_machine() { # $1=名  $2..=额外声明行
    local name="$1"; shift
    {
        printf 'HOST=198.51.100.10\nSSH_USER=root\nREGISTRY=198.51.100.10:5000\n'
        [ $# -gt 0 ] && printf '%s\n' "$@"
    } > "${REPO}/.dsh/machines/${name}.env"
}
mk_machine ok 'SAMPLE_MACHINE=on' 'SAMPLE_WINDOW_TTL_SECONDS=600' 'OWNER_GATE=on'
mk_machine off 'SAMPLE_MACHINE=off' 'SAMPLE_WINDOW_TTL_SECONDS=600' 'OWNER_GATE=on'
mk_machine missing 'SAMPLE_WINDOW_TTL_SECONDS=600' 'OWNER_GATE=on'      # 缺 SAMPLE_MACHINE
mk_machine nogate 'SAMPLE_MACHINE=on' 'SAMPLE_WINDOW_TTL_SECONDS=600' 'OWNER_GATE=off'
mk_machine nottl 'SAMPLE_MACHINE=on' 'OWNER_GATE=on'
mk_machine badttl 'SAMPLE_MACHINE=on' 'SAMPLE_WINDOW_TTL_SECONDS=30' 'OWNER_GATE=on'

# ---- 假 ssh：管道调用执行目标侧 payload（离线模拟）；单命令按场景回放 ----
cat > "${TMP}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cmd="${!#}"
if [[ "${cmd}" == *"bash -s"* ]]; then
    # 管道调用：prefix（export …）+ bash -s；原样执行 stdin 的 payload
    exec bash -c "${cmd}"
fi
cat >/dev/null   # 排空 stdin，避免写端 SIGPIPE(141)
case "${cmd}" in
    true) exit 0 ;;
    *"id -u"*) exit 0 ;;
    *"kubectl get ns -o name"*)
        if [ "${FAKE_KUBECTL_FAIL:-0}" = "1" ]; then printf 'kubectl 不可得（桩）' >&2; exit 1; fi
        printf 'namespace/default\nnamespace/kube-system\n'
        [ -n "${FAKE_SAMPLE_NS:-}" ] && printf 'namespace/%s\n' "${FAKE_SAMPLE_NS}"
        [ -n "${FAKE_TENANT_NS:-}" ] && printf 'namespace/%s\n' "${FAKE_TENANT_NS}"
        exit 0 ;;
    *"test -f /etc/kubernetes/admin.conf"*)
        [ "${FAKE_NO_K8S:-0}" = "1" ] && exit 1 || exit 0 ;;
    *"test -f"*"stale-sample-window.state"*)
        [ -f "${AM_SAMPLE_STATE_FILE}" ] && exit 0 || exit 1 ;;
    *"cat"*"stale-sample-window.state"*)
        [ -f "${AM_SAMPLE_STATE_FILE}" ] && { cat "${AM_SAMPLE_STATE_FILE}"; exit 0; } || exit 1 ;;
    *"systemctl is-enabled kubelet"*)
        if [ "${FAKE_NO_AUTOSTART:-0}" = "1" ]; then printf 'disabled\n'; else printf 'enabled\n'; fi
        exit 0 ;;
    *"systemctl is-active kubelet"*)
        cat "${FAKE_KUBELET_MARKER}" 2>/dev/null || printf 'inactive\n'; exit 0 ;;
    *"command -v systemd-run"*)
        [ "${FAKE_NO_SYSTEMD_RUN:-0}" = "1" ] && exit 1 || exit 0 ;;
    *"systemctl is-active"*".timer"*)
        printf 'inactive\n'; exit 0 ;;
    *"test -d"*"local-path-provisioner"*)
        [ "${FAKE_LP_ABSENT:-0}" = "1" ] && exit 1 || exit 0 ;;
    *"ls -A1"*)
        [ "${FAKE_LP_OCCUPIED:-0}" = "1" ] && printf 'pvc-x\n'
        exit 0 ;;
    *"ls -lt"*)
        [ "${FAKE_LP_OCCUPIED:-0}" = "1" ] && printf 'total 4\ndrwxr-xr-x 2 root root 4096 pvc-x\n'
        exit 0 ;;
    *) printf '%s\n' "${cmd}" >> "${FAKE_UNCOVERED_LOG:-/dev/null}"; exit 0 ;;
esac
EOF

# ---- 假 systemctl：只模拟 kubelet 停 / 启 / 查询；写动作记入 FAKE_CMD_LOG ----
cat > "${TMP}/bin/systemctl" <<'EOF'
#!/usr/bin/env bash
printf 'systemctl %s\n' "$*" >> "${FAKE_CMD_LOG:?}"
case "$1" in
    is-active) cat "${FAKE_KUBELET_MARKER}" 2>/dev/null || printf 'inactive\n' ;;
    is-enabled) printf 'enabled\n' ;;
    start) [ "${2:-}" = "kubelet" ] && printf 'active\n' > "${FAKE_KUBELET_MARKER}" ;;
    stop)  [ "${2:-}" = "kubelet" ] && printf 'inactive\n' > "${FAKE_KUBELET_MARKER}" ;;
    *) : ;;
esac
exit 0
EOF

# ---- 假 systemd-run：成功返回并记下定时回退参数 ----
cat > "${TMP}/bin/systemd-run" <<'EOF'
#!/usr/bin/env bash
printf 'systemd-run %s\n' "$*" >> "${FAKE_CMD_LOG:?}"
exit 0
EOF

# ---- 末段 check 桩（close 义务；不连目标机）----
cat > "${TMP}/bin/check-stub.sh" <<'EOF'
#!/usr/bin/env bash
printf 'check %s\n' "$*" >> "${FAKE_CHECK_LOG:?}"
if [ "${FAKE_CHECK_FAIL:-0}" = "1" ]; then printf 'CHECK-FAIL\n'; exit 1; fi
printf 'CHECK-OK\n'
exit 0
EOF
chmod +x "${TMP}/bin/ssh" "${TMP}/bin/systemctl" "${TMP}/bin/systemd-run" "${TMP}/bin/check-stub.sh"
export AM_TEST_SAMPLE_CHECK_BIN="${TMP}/bin/check-stub.sh"

# 每个场景前复位：写日志 / 状态文件 / kubelet 标记 / 回执环境
reset_all() {
    : > "${FAKE_CMD_LOG}"; : > "${FAKE_CHECK_LOG}"; : > "${FAKE_UNCOVERED_LOG}"
    rm -f "${AM_SAMPLE_STATE_FILE}"
    printf 'active\n' > "${FAKE_KUBELET_MARKER}"
    unset AM_OWNER_CONFIRM FAKE_TENANT_NS FAKE_KUBECTL_FAIL FAKE_LP_OCCUPIED \
        FAKE_NO_SYSTEMD_RUN FAKE_NO_K8S FAKE_NO_AUTOSTART FAKE_LP_ABSENT FAKE_CHECK_FAIL 2>/dev/null || true
    export FAKE_SAMPLE_NS="f180-sample"
}
run() { # $@ = machine.sh sample <sub> 参数
    PATH="${TMP}/bin:${PATH}" bash "${ENTRY}" sample "$@" 2>&1
}
writes() { wc -l < "${FAKE_CMD_LOG}" | tr -d ' '; }
uncovered() { grep -c . "${FAKE_UNCOVERED_LOG}" 2>/dev/null || true; }

echo "（a）入口与 usage 分派"
OUT="$(bash "${ENTRY}" -h 2>&1)"
tg "machine.sh usage 含 sample 入口" "sample" "${OUT}"
OUT="$(PATH="${TMP}/bin:${PATH}" bash "${ENTRY}" sample --help 2>&1)"
tg "sample usage 含 open" "open" "${OUT}"
tg "sample usage 含 close" "close" "${OUT}"
tg "sample usage 含 status" "status" "${OUT}"
tg "sample usage 点名显式 --machine 纪律" "显式 --machine" "${OUT}"

echo "（b）预检拒绝：rc=4 · 零写流量 · 不出确认单"
reject_case() { # $1=desc  $2=期望输出关键字  $3..=场景
    local desc="$1" keyword="$2"; shift 2
    reset_all
    local out rc
    out="$(run "$@")"; rc=$?
    t "${desc}：rc=4" "4" "${rc}"
    tg "${desc}：拒绝原因" "${keyword}" "${out}"
    tng "${desc}：不出确认单" "环境级破坏动作确认单" "${out}"
    t "${desc}：零写流量" "0" "$(writes)"
}

reject_case "未显式 --machine" "显式 --machine" open --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "SAMPLE_MACHINE=off" "SAMPLE_MACHINE 非 on" open --machine off --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "缺 SAMPLE_MACHINE 键" "SAMPLE_MACHINE 非 on" open --machine missing --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "OWNER_GATE=off" "OWNER_GATE=off" open --machine nogate --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "声明缺 SAMPLE_WINDOW_TTL_SECONDS" "缺键或非整数" open --machine nottl --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "声明 TTL 越界（30<60）" "越界" open --machine badttl --repo "${REPO}" --sample-ns f180-sample --ttl 120
reject_case "open 缺 --ttl" "--ttl 必填" open --machine ok --repo "${REPO}" --sample-ns f180-sample
reject_case "open --ttl 超声明值" "超过声明值" open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 900
reject_case "open --ttl 非整数" "--ttl 必填" open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl abc
reject_case "open 缺 --sample-ns" "--sample-ns 必填" open --machine ok --repo "${REPO}" --ttl 120
reject_case "open --sample-ns 非法" "非法 --sample-ns" open --machine ok --repo "${REPO}" --sample-ns F180_Sample --ttl 120

reset_all; export FAKE_TENANT_NS="tenant-a"
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "租户 ns 非空：rc=4" "4" "${RC}"
tg "租户 ns 非空：点名 tenant-a" "tenant-a" "${OUT}"
t "租户 ns 非空：零写流量" "0" "$(writes)"

reset_all; export FAKE_KUBECTL_FAIL=1
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "kubectl 不可得（证据未观测）：rc=4" "4" "${RC}"
tg "kubectl 不可得：拒绝不猜" "未观测" "${OUT}"
t "kubectl 不可得：零写流量" "0" "$(writes)"

reset_all; export FAKE_LP_OCCUPIED=1
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "LOCAL_PATH_DIR 非空：rc=4" "4" "${RC}"
tg "LOCAL_PATH_DIR 非空：点名占用" "PVC 宿主占用" "${OUT}"
t "LOCAL_PATH_DIR 非空：零写流量" "0" "$(writes)"

reset_all; export FAKE_NO_SYSTEMD_RUN=1
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "systemd-run 不可用：rc=4" "4" "${RC}"
tg "systemd-run 不可用：拒绝开窗" "定时回退" "${OUT}"
t "systemd-run 不可用：零写流量" "0" "$(writes)"

reset_all; export FAKE_NO_K8S=1
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "ensure-k8s 前置不满足：rc=4" "4" "${RC}"
tg "ensure-k8s 前置不满足：点名前置" "ensure-k8s" "${OUT}"

reset_all; export FAKE_NO_AUTOSTART=1
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "ensure-kubelet-autostart 前置不满足：rc=4" "4" "${RC}"
tg "ensure-kubelet-autostart 前置不满足：点名前置" "ensure-kubelet-autostart" "${OUT}"

reset_all; printf 'inactive\n' > "${FAKE_KUBELET_MARKER}"
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "kubelet 非 active：rc=4" "4" "${RC}"
tg "kubelet 非 active：拒绝未知状态停服" "非 active" "${OUT}"

reset_all; printf 'STATUS=open\nMACHINE=ok\n' > "${AM_SAMPLE_STATE_FILE}"
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "已有窗口状态：rc=4" "4" "${RC}"
tg "已有窗口状态：要求先 close" "先 sample close" "${OUT}"
t "已有窗口状态：零写流量" "0" "$(writes)"

echo "（c）G7 首触：合法 preflight → rc=3 · 零写流量 · 确认单齐备"
reset_all
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120)"; RC=$?
t "首次 open：rc=3（HOLD）" "3" "${RC}"
tg "首次 open：出确认单" "环境级破坏动作确认单" "${OUT}"
tg "首次 open：确认单含机器" "机器: ok" "${OUT}"
tg "首次 open：确认单含计划范围（含 --sample-ns 逐字）" "sample-ns:f180-sample" "${OUT}"
tg "首次 open：确认单含 TTL 范围" "ttl:120" "${OUT}"
tg "首次 open：后果点名停 kubelet" "将停止 kubelet" "${OUT}"
tg "首次 open：证据栏扣除 sample-ns 后为空" "非基线命名空间|无" "${OUT}"
tg "首次 open：确认单印出回执码" "回执码: og-" "${OUT}"
tg "首次 open：放行方式为 --owner-confirm" "\-\-owner-confirm" "${OUT}"
tg "首次 open：声明 --yes 不构成放行" "不构成放行" "${OUT}"
t "首次 open：零写流量" "0" "$(writes)"
t "首次 open：kubelet 仍 active" "active" "$(cat "${FAKE_KUBELET_MARKER}")"

RECEIPT="$(printf '%s\n' "${OUT}" | sed -n 's/.*回执码: \(og-[0-9a-f]*\).*/\1/p' | head -n1)"
if [ -n "${RECEIPT}" ]; then
    printf '  PASS  回执码可从确认单提取\n'; pass=$((pass + 1))
else
    printf '  FAIL  未从确认单提取到回执码\n'; fail=$((fail + 1))
fi

RESET_RECEIPT="$(AM_MACHINE=ok bash -c 'export DNS_SERVERS="223.5.5.5"; . "$1"; am_owner_receipt "sample-ns:f180-sample" "stale-sample-window:open" "ttl:120"' _ "${SKILL}/scripts/lib/common.sh")"
t "回执绑定 machine + 范围（sample-ns / open / ttl）" "${RESET_RECEIPT}" "${RECEIPT}"

echo "（d）回执错误 / 范围变化 → 仍 HOLD，零写流量"
reset_all
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120 --owner-confirm og-deadbeef)"; RC=$?
t "回执错：rc=3" "3" "${RC}"
tg "回执错：重新出确认单" "环境级破坏动作确认单" "${OUT}"
t "回执错：零写流量" "0" "$(writes)"

reset_all
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 180 --owner-confirm "${RECEIPT}")"; RC=$?
t "TTL 变化使回执失效：rc=3" "3" "${RC}"
t "TTL 变化：零写流量" "0" "$(writes)"

echo "（e）凭回执二次 open：停 kubelet + 状态文件 + 定时回退 + G6 留痕"
reset_all
OUT="$(run open --machine ok --repo "${REPO}" --sample-ns f180-sample --ttl 120 --owner-confirm "${RECEIPT}")"; RC=$?
t "二次 open：rc=0" "0" "${RC}"
tng "二次 open：不再出确认单" "环境级破坏动作确认单" "${OUT}"
tg "二次 open：kubelet 已停（fake 记录）" "systemctl stop kubelet" "$(cat "${FAKE_CMD_LOG}")"
tg "二次 open：安排 systemd-run 定时回退" "systemd-run" "$(cat "${FAKE_CMD_LOG}")"
tg "二次 open：TTL 进 --on-active" "--on-active=120s" "$(cat "${FAKE_CMD_LOG}")"
tg "二次 open：定时器单元名固定" "--unit=aind-sample-window-rollback" "$(cat "${FAKE_CMD_LOG}")"
t "二次 open：kubelet 标记为 inactive" "inactive" "$(cat "${FAKE_KUBELET_MARKER}")"
if [ -f "${AM_SAMPLE_STATE_FILE}" ]; then printf '  PASS  窗口状态文件已写\n'; pass=$((pass + 1)); else printf '  FAIL  窗口状态文件未写\n'; fail=$((fail + 1)); fi
STATE="$(cat "${AM_SAMPLE_STATE_FILE}" 2>/dev/null || true)"
tg "状态文件 STATUS=open" "STATUS=open" "${STATE}"
tg "状态文件 MACHINE=ok" "MACHINE=ok" "${STATE}"
tg "状态文件 SAMPLE_NS" "SAMPLE_NS=f180-sample" "${STATE}"
tg "状态文件 TTL_SECONDS" "TTL_SECONDS=120" "${STATE}"
tg "状态文件 KUBELET_BEFORE=active" "KUBELET_BEFORE=active" "${STATE}"
tg "状态文件 KUBELET_AFTER=inactive" "KUBELET_AFTER=inactive" "${STATE}"
tg "状态文件 RECEIPT" "RECEIPT=${RECEIPT}" "${STATE}"
tg "状态文件 TIMER_UNIT" "TIMER_UNIT=aind-sample-window-rollback" "${STATE}"
tg "G6 留痕含 owner / 机制 / 依据" "owner=机器; 可逆性=可逆" "${OUT}"
tg "G6 留痕含机器 / 范围 / receipt" "machine=ok 范围=sample-ns:f180-sample,ttl:120s receipt=${RECEIPT}" "${OUT}"
tg "G6 留痕含 kubelet 前后态" "kubelet before=active after=inactive" "${OUT}"
t "open 全链：假 ssh 无未覆盖命令" "0" "$(uncovered)"

echo "（f）status：只读窗口状态"
LOG_BEFORE="$(writes)"
OUT="$(run status --machine ok --repo "${REPO}")"; RC=$?
t "status：rc=0" "0" "${RC}"
tg "status：报已开窗" "已开窗" "${OUT}"
tg "status：含状态字段" "STATUS=open" "${OUT}"
tg "status：含 kubelet 态" "kubelet=inactive" "${OUT}"
t "status：只读（写日志不增）" "${LOG_BEFORE}" "$(writes)"

echo "（g）close：幂等启回 + 清态 + 末段只读 check"
reset_all
printf 'STATUS=open\nMACHINE=ok\nSAMPLE_NS=f180-sample\nTTL_SECONDS=120\n' > "${AM_SAMPLE_STATE_FILE}"
printf 'inactive\n' > "${FAKE_KUBELET_MARKER}"
OUT="$(run close --machine ok --repo "${REPO}")"; RC=$?
t "close：rc=0" "0" "${RC}"
tg "close：kubelet 已启回（fake 记录）" "systemctl start kubelet" "$(cat "${FAKE_CMD_LOG}")"
tg "close：清理定时器" "systemctl stop aind-sample-window-rollback.timer" "$(cat "${FAKE_CMD_LOG}")"
tg "close：报已关闭" "已关闭" "${OUT}"
tg "close：G6 留痕含机制 / 操作" "机制=service; 操作=start" "${OUT}"
tg "close：末段 check 通过" "末段只读就绪判定" "${OUT}"
tg "close：check 桩已调用" "check --machine ok" "$(cat "${FAKE_CHECK_LOG}")"
t "close：kubelet 标记 active" "active" "$(cat "${FAKE_KUBELET_MARKER}")"
if [ -f "${AM_SAMPLE_STATE_FILE}" ]; then printf '  FAIL  close 后窗口状态文件仍存在\n'; fail=$((fail + 1)); else printf '  PASS  close 后窗口状态文件已清\n'; pass=$((pass + 1)); fi
t "close 全链：假 ssh 无未覆盖命令" "0" "$(uncovered)"

echo "（h）close 重入：rc=0 且无副作用（不重发停 / 启写动作），仍跑 check"
reset_all
OUT="$(run close --machine ok --repo "${REPO}")"; RC=$?
t "close 重入：rc=0" "0" "${RC}"
tg "close 重入：报未开窗" "未开窗" "${OUT}"
t "close 重入：零写流量" "0" "$(writes)"
tg "close 重入：check 仍执行" "check --machine ok" "$(cat "${FAKE_CHECK_LOG}")"
t "close 重入后 kubelet 仍 active" "active" "$(cat "${FAKE_KUBELET_MARKER}")"

echo "（i）status：未开窗 + 只读"
reset_all
OUT="$(run status --machine ok --repo "${REPO}")"; RC=$?
t "status 未开窗：rc=0" "0" "${RC}"
tg "status 未开窗：显式报未开窗" "未开窗" "${OUT}"
t "status 未开窗：零写流量" "0" "$(writes)"

echo "（j）后果声明与声明键转发（单点维护）"
CONSEQ="$(bash -c 'export DNS_SERVERS="223.5.5.5"; . "$1"; am_env_consequence stale-sample-window' _ "${SKILL}/scripts/lib/common.sh")"
tg "样本窗口后果点名停 kubelet" "停止 kubelet" "${CONSEQ}"
tg "样本窗口后果点名租户影响" "全部租户不可用" "${CONSEQ}"
tng "后果声明不以「幂等」掩盖" "幂等" "${CONSEQ}"
PFX="$(bash -c 'export DNS_SERVERS="223.5.5.5"; . "$1"; SAMPLE_MACHINE=on SAMPLE_WINDOW_TTL_SECONDS=600; am_machine_env_prefix' _ "${SKILL}/scripts/lib/common.sh")"
tg "SAMPLE_MACHINE 进 env 前缀" "SAMPLE_MACHINE=" "${PFX}"
tg "SAMPLE_WINDOW_TTL_SECONDS 进 env 前缀" "SAMPLE_WINDOW_TTL_SECONDS=" "${PFX}"
tg "sample 执行体引用后果声明" "am_env_consequence stale-sample-window" "$(cat "${SAMPLE}")"
tg "machine.sh 转发 --sample-ns" "sample-ns" "$(cat "${ENTRY}")"
tg "machine.sh 转发 --ttl" "\-\-ttl" "$(cat "${ENTRY}")"
t "全程假 ssh 无未覆盖命令" "0" "$(uncovered)"

echo
printf 'sample-window.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
