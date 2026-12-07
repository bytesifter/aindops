#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/sample/sample
# @desc:      专用样本机的有界样本窗口（过程型意图 `stale-sample-window` 的执行体）：
#             open 先做只读 preflight（显式 --machine / SAMPLE_MACHINE=on / TTL 有界 /
#             OWNER_GATE=on / 租户证据扣 --sample-ns / systemd-run 可用 / ensure-k8s +
#             ensure-kubelet-autostart 已满足），G7 首触 HOLD（rc=3，确认单含租户证据与回执），
#             凭 --owner-confirm 二次停 kubelet + 写窗口状态文件 + systemd-run 定时回退；
#             close 幂等启回 kubelet + 清状态与定时器 + 末段只读 check；
#             status 只读窗口状态。
#             规则唯一权威：references/machine-standards.md §4.17 / §八.2；
#             消费方边界：./norms/flow/AGENTS-deploy.md §3.2。
#             零写流量拒绝（rc=4）覆盖全部预检失败；[禁止] 未出示确认单前计算/猜测回执码。
# @type:      entry（破坏性写动作；G7 两段式）
# @exit:      0 完成 / 未开窗｜1 执行失败｜3 机主闸门 HOLD（零写流量）｜4 预检拒绝（零写流量）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"

# 窗口状态文件（目标机侧；机器域临时状态，不是项目声明）。
# AM_SAMPLE_STATE_FILE 仅供离线测试重定向到临时路径（生产不设 = 用机器域固定落点）。
STATE_FILE="${AM_SAMPLE_STATE_FILE:-/var/lib/andops/stale-sample-window.state}"
# 定时回退的 transient 单元基名（systemd-run 生成 <unit>.timer / <unit>.service）。
TIMER_UNIT="aind-sample-window-rollback"
# TTL 界（与 machine-standards.md §4.17 同值）：声明值与 --ttl 都必须有界，[禁止] 无界窗口。
TTL_MIN=60
TTL_MAX=86400

usage() {
    cat <<'EOF'
aind-machine-provision sample（专用样本机 · 有界样本窗口）

用法:
  sample open   --machine <名> --repo <路径> --sample-ns <ns> --ttl <秒>
                [--owner-confirm <回执码>] [--json]
  sample close  --machine <名> --repo <路径> [--json]
  sample status --machine <名> --repo <路径> [--json]

说明:
  open   只读 preflight → G7 首触 HOLD（rc=3，确认单 + 租户证据 + 回执码）→
         凭 --owner-confirm 二次停 kubelet、写窗口状态、安排 systemd-run 定时回退
  close  幂等启回 kubelet + 清窗口状态与定时器 + 末段只读 check
  status 只读窗口状态（未开窗 / 开窗字段）

纪律:
  [必须] 显式 --machine（[禁止] 缺省取 machines/active）
  [必须] SAMPLE_MACHINE=on 且 SAMPLE_WINDOW_TTL_SECONDS 有界（缺键 / 越界即拒绝）
  [禁止] 共享测试机 / 生产机开窗；--yes 一段式不构成 G7 放行
EOF
}

sub="" machine="" repo="" sample_ns="" ttl=""
while [ $# -gt 0 ]; do
    case "$1" in
        open|close|status) sub="$1"; shift ;;
        --machine)        machine="${2:-}"; shift 2 ;;
        --repo)           repo="${2:-}"; shift 2 ;;
        --sample-ns)      sample_ns="${2:-}"; shift 2 ;;
        --ttl)            ttl="${2:-}"; shift 2 ;;
        --owner-confirm)  AM_OWNER_CONFIRM="${2:-}"; shift 2 ;;  # 机主回执（G7 放行凭据）
        --json)           AM_JSON=1; shift ;;
        --yes|-y)         shift ;;  # 一段式放行不构成 G7 回执：样本窗口忽略 --yes
        -h|--help)        usage; exit 0 ;;
        *) am_die "未知参数：$1（用 --help）" ;;
    esac
done
[ -n "${sub}" ] || { usage; exit 1; }
AM_ACTION="sample:${sub}"
export AM_JSON="${AM_JSON:-0}" AM_ACTION

# ---- 预检拒绝：零写流量（rc=4），不出确认单 ----
sample_reject() { # $1=项名  $2=detail
    am_record "$1" FAIL "$2"
    am_emit
    exit "${AM_EXIT_SAMPLE_REJECT}"
}

# 样本窗口 [必须] 显式 --machine：[禁止] 缺省取 machines/active（共享机常是 active）。
if [ -z "${machine}" ]; then
    sample_reject "样本窗口预检" "样本窗口须显式 --machine（[禁止] 缺省取 machines/active；判据 references/machine-standards.md §4.17）"
fi

[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（缺声明面 andops.yaml）；用 --repo 指定"
am_load_machine "${AM_ROOT}" "${machine}"
export AM_MACHINE="${machine}"
# 租户证据的基线集合来自 floor 纯函数（在机器配置加载之后取，才能看到声明面 MACHINE_BASELINE_NS）。
# shellcheck source=../lib/floor.lib.sh
. "${SCRIPT_DIR}/../lib/floor.lib.sh"

# ---- 只读 preflight（全部经 ssh 只读；任一失败 → rc=4，零写流量）----
sample_preflight_open() {
    # OWNER_GATE：显式 off [禁止] 开窗；缺键 ≡ on（fail-safe，同 G7）。
    # 注：close / status 不受此项约束——恢复动作不得被闸门开关阻塞。
    if [ "${OWNER_GATE:-on}" != "on" ]; then
        sample_reject "样本窗口预检" "OWNER_GATE=off：样本窗口不可关闭机主闸门（[禁止] 以 off 回退；判据 §4.17）"
    fi

    # 声明面：专用样本机断言（缺键 / off = 非样本机）。
    if [ "${SAMPLE_MACHINE:-off}" != "on" ]; then
        sample_reject "样本窗口预检" "SAMPLE_MACHINE 非 on（当前=${SAMPLE_MACHINE:-缺键}）：缺键 / off = 非样本机，[禁止] 开窗（判据 §4.17）"
    fi

    # 声明 TTL：必填、整数、有界；无脚本默认。
    local decl="${SAMPLE_WINDOW_TTL_SECONDS:-}"
    case "${decl}" in
        ''|*[!0-9]*) sample_reject "样本窗口预检" "SAMPLE_WINDOW_TTL_SECONDS 缺键或非整数（当前=${decl:-缺键}；on 时必填，判据 §4.17）" ;;
    esac
    if [ "${decl}" -lt "${TTL_MIN}" ] || [ "${decl}" -gt "${TTL_MAX}" ]; then
        sample_reject "样本窗口预检" "SAMPLE_WINDOW_TTL_SECONDS 越界（${decl}，允许 ${TTL_MIN}..${TTL_MAX} 秒；[禁止] 无界窗口）"
    fi

    # open 专有：--ttl 必填且 ≤ 声明值。
    case "${ttl}" in
        ''|*[!0-9]*) sample_reject "样本窗口预检" "--ttl 必填且为整数秒（≤ 声明值 ${decl}）" ;;
    esac
    if [ "${ttl}" -lt "${TTL_MIN}" ]; then
        sample_reject "样本窗口预检" "--ttl=${ttl} 小于下限 ${TTL_MIN}s（窗口必须有界且可回退）"
    fi
    if [ "${ttl}" -gt "${decl}" ]; then
        sample_reject "样本窗口预检" "--ttl=${ttl} 超过声明值 SAMPLE_WINDOW_TTL_SECONDS=${decl}（[禁止] 绕过声明窗口）"
    fi

    # --sample-ns 必填且是合法 k8s 命名空间名（只作为租户证据扣除项，不创建对象）。
    if [ -z "${sample_ns}" ]; then
        sample_reject "样本窗口预检" "--sample-ns 必填（被测分支派生的 ns；仅用于租户证据扣除，判据 §4.17）"
    fi
    if ! printf '%s' "${sample_ns}" | grep -Eq '^[a-z0-9]([-a-z0-9]*[a-z0-9])?$' || [ "${#sample_ns}" -gt 63 ]; then
        sample_reject "样本窗口预检" "非法 --sample-ns：${sample_ns}（须为小写 RFC1123 标签，≤63 字符）"
    fi

    am_ssh_reachable || sample_reject "样本窗口预检" "目标机不可达：$(am_ssh_target)（[禁止] 臆断机器状态）"
    am_ssh_is_root || sample_reject "样本窗口预检" "目标机需 root：$(am_ssh_target)（停 / 启 kubelet 属机器域写动作）"

    # 已有窗口状态栏 → 先 close，不得叠加第二个窗口。
    if am_ssh_run "test -f '${STATE_FILE}'" >/dev/null 2>&1; then
        sample_reject "样本窗口预检" "已存在窗口状态文件 ${STATE_FILE}：先 sample close（[禁止] 叠加窗口）"
    fi

    # 前置能力：ensure-k8s（集群已初始化）与 ensure-kubelet-autostart（开机自启已就绪）。
    if ! am_ssh_run "test -f /etc/kubernetes/admin.conf" >/dev/null 2>&1; then
        sample_reject "样本窗口预检" "前置未满足：ensure-k8s 未完成（缺 /etc/kubernetes/admin.conf）；先经 provision 收敛基线"
    fi
    local enabled active
    enabled="$(am_ssh_run "systemctl is-enabled kubelet 2>/dev/null" 2>/dev/null || true)"
    if [ "${enabled}" != "enabled" ]; then
        sample_reject "样本窗口预检" "前置未满足：ensure-kubelet-autostart 未完成（kubelet is-enabled=${enabled:-未测得}）；崩溃 / 重启无法保证启回"
    fi
    active="$(am_ssh_run "systemctl is-active kubelet 2>/dev/null" 2>/dev/null || true)"
    if [ "${active}" != "active" ]; then
        sample_reject "样本窗口预检" "kubelet 当前非 active（${active:-未测得}）：窗口前状态异常，[禁止] 在未知状态下停服"
    fi

    # 有界回退可用性：systemd-run 不可用即拒绝（[禁止] 无自动回退的停服窗口）。
    if ! am_ssh_run "command -v systemd-run >/dev/null 2>&1" >/dev/null 2>&1; then
        sample_reject "样本窗口预检" "systemd-run 不可用：无法安排定时回退，[禁止] 开窗"
    fi

    # 租户证据 1：非基线 ns = 全部 ns − 基线集合 − --sample-ns，[必须] 为空。
    local issue
    if ! issue="$(sample_tenant_ns_issue)"; then
        sample_reject "样本窗口预检" "租户证据非空（${issue}）：[禁止] 在共享测试机上开窗（[禁止] 用 --sample-ns 隐藏其他租户）"
    fi
    # 租户证据 2：LOCAL_PATH_DIR 最近占用 [必须] 为空。
    if ! issue="$(sample_local_path_issue)"; then
        sample_reject "样本窗口预检" "租户证据非空（${issue}）：LOCAL_PATH_DIR 有最近占用，[禁止] 开窗"
    fi
}

# 非基线 ns 检查：成功 rc=0；失败 rc=1 且 stdout 为原因。
# 只读；kubectl 不可得 = 取证失败（拒绝，不猜）。
sample_tenant_ns_issue() {
    local raw rc ns x skip found=0 list=""
    raw="$(am_ssh_run "kubectl get ns -o name" 2>&1)"; rc=$?
    if [ "${rc}" -ne 0 ]; then
        printf '未观测（kubectl 不可得：%s）' "$(printf '%s\n' "${raw}" | head -n1)"
        return 1
    fi
    for ns in ${raw}; do
        ns="${ns#namespace/}"; [ "${ns}" = "namespace/" ] && continue
        skip=0
        for x in ${FL_BASELINE_NS} ${sample_ns}; do [ "${x}" = "${ns}" ] && { skip=1; break; }; done
        [ "${skip}" -eq 0 ] && { list="${list} ${ns}"; found=$((found + 1)); }
    done
    if [ "${found}" -gt 0 ]; then
        printf '非基线命名空间 %d 个:%s' "${found}" "${list}"
        return 1
    fi
    return 0
}

# LOCAL_PATH_DIR 最近占用检查：目录不存在 = 无占用；存在则条目数 [必须] 为空。
# 只读；读不到 = 取证失败（拒绝，不猜）。
sample_local_path_issue() {
    local raw rc
    if ! am_ssh_run "test -d '${LOCAL_PATH_DIR}'" >/dev/null 2>&1; then
        return 0   # 目录不存在 → 无占用（不是「未观测」：不存在本身是确定事实）
    fi
    raw="$(am_ssh_run "ls -A1 '${LOCAL_PATH_DIR}' 2>/dev/null")"; rc=$?
    if [ "${rc}" -ne 0 ]; then
        printf '未观测（%s 不可读）' "${LOCAL_PATH_DIR}"
        return 1
    fi
    if [ -n "${raw}" ]; then
        printf 'PVC 宿主占用:%s' "$(printf '%s' "${raw}" | head -n 3 | tr '\n' ' ')"
        return 1
    fi
    return 0
}

# ---- 远端窗口动作（写；G7 放行后才执行）----
sample_open_remote() { # $1=回执码  → 输出 WINDOW|… 或 ERR|…
    local payload out prc
    payload="$(cat <<'PROBE'
set -uo pipefail
state="${SAMPLE_STATE_FILE:?缺 SAMPLE_STATE_FILE}"
timer="${SAMPLE_TIMER_UNIT:?缺 SAMPLE_TIMER_UNIT}"
ttl="${SAMPLE_TTL:?缺 SAMPLE_TTL}"
machine="${SAMPLE_MACHINE_NAME:-}"
ns="${SAMPLE_NS:-}"
receipt="${SAMPLE_RECEIPT:-}"
before="$(systemctl is-active kubelet 2>/dev/null || true)"
if [ "${before}" != "active" ]; then
    printf 'ERR|kubelet 当前非 active（%s），拒绝停服开窗\n' "${before}"
    exit 0
fi
# 清理上次可能残留的同名定时器单元（幂等；不改变当前 kubelet 状态）
systemctl stop "${timer}.timer" >/dev/null 2>&1 || true
systemctl stop "${timer}.service" >/dev/null 2>&1 || true
systemctl reset-failed "${timer}.timer" >/dev/null 2>&1 || true
# 回滚助手：停服后任一步失败 → 取消定时器并立即启回 kubelet（[禁止] 留下停服残态）
rollback_open() {
    systemctl stop "${timer}.timer" >/dev/null 2>&1 || true
    systemctl stop "${timer}.service" >/dev/null 2>&1 || true
    systemctl reset-failed "${timer}.timer" >/dev/null 2>&1 || true
    systemctl start kubelet >/dev/null 2>&1 || true
}
# 窗口写动作 1/3：先安排有界自动回退（到点启回 kubelet 并清态）。
# 失败即拒绝开窗——[禁止] 在无可自动回退的情况下进入停服。
if ! systemd-run --unit="${timer}" --on-active="${ttl}s" \
        --description='AINDops stale sample window rollback' \
        /bin/sh -c "systemctl start kubelet; rm -f '${state}'"; then
    printf 'ERR|systemd-run 定时回退安排失败，拒绝开窗（未停 kubelet）\n'
    exit 0
fi
# 窗口写动作 2/3：停 kubelet（机器作用域单元；G7 已放行）
systemctl stop kubelet || { rollback_open; printf 'ERR|systemctl stop kubelet 失败，已取消定时器并启回 kubelet\n'; exit 0; }
after="$(systemctl is-active kubelet 2>/dev/null || true)"
if [ "${after}" = "active" ]; then
    rollback_open
    printf 'ERR|停后 kubelet 仍 active，已取消定时器并启回\n'
    exit 0
fi
# 窗口写动作 3/3：窗口状态文件（原子写；字段供 status / close 与 G6 留痕复核）
mkdir -p "$(dirname "${state}")" 2>/dev/null || true
umask 077
tmp="${state}.tmp.$$"
if ! {
    printf 'STATUS=open\n'
    printf 'MACHINE=%s\n' "${machine}"
    printf 'SAMPLE_NS=%s\n' "${ns}"
    printf 'TTL_SECONDS=%s\n' "${ttl}"
    printf 'OPENED_AT=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf 'KUBELET_BEFORE=%s\n' "${before}"
    printf 'KUBELET_AFTER=%s\n' "${after}"
    printf 'RECEIPT=%s\n' "${receipt}"
    printf 'TIMER_UNIT=%s\n' "${timer}"
} > "${tmp}" 2>/dev/null; then
    rm -f "${tmp}" 2>/dev/null || true
    rollback_open
    printf 'ERR|窗口状态文件写入失败（%s），已取消定时器并启回 kubelet\n' "${state}"
    exit 0
fi
if ! mv -f "${tmp}" "${state}" 2>/dev/null; then
    rm -f "${tmp}" 2>/dev/null || true
    rollback_open
    printf 'ERR|窗口状态文件落位失败（%s），已取消定时器并启回 kubelet\n' "${state}"
    exit 0
fi
printf 'WINDOW|open|before=%s|after=%s|timer=%s|state=%s\n' "${before}" "${after}" "${timer}" "${state}"
PROBE
)"
    out="$(am_pipe_payload "export AM_MACHINE='${machine}' SAMPLE_MACHINE_NAME='${machine}' SAMPLE_NS='${sample_ns}' SAMPLE_TTL='${ttl}' SAMPLE_STATE_FILE='${STATE_FILE}' SAMPLE_TIMER_UNIT='${TIMER_UNIT}' SAMPLE_RECEIPT='$1' $(am_machine_env_prefix)" <<<"${payload}")"
    prc=$?
    [ "${prc}" -eq 0 ] || { printf 'ERR|目标机执行失败（rc=%s）\n' "${prc}"; return 1; }
    printf '%s\n' "${out}"
}

sample_close_remote() { # 输出 WINDOW|closed|… 或 ERR|…
    local payload out prc
    payload="$(cat <<'PROBE'
set -uo pipefail
state="${SAMPLE_STATE_FILE:?缺 SAMPLE_STATE_FILE}"
timer="${SAMPLE_TIMER_UNIT:?缺 SAMPLE_TIMER_UNIT}"
before="$(systemctl is-active kubelet 2>/dev/null || true)"
# 清定时器（幂等；已触发 / 未触发都按无副作用处理）
systemctl stop "${timer}.timer" >/dev/null 2>&1 || true
systemctl stop "${timer}.service" >/dev/null 2>&1 || true
systemctl reset-failed "${timer}.timer" >/dev/null 2>&1 || true
# 幂等启回 kubelet
systemctl start kubelet || { printf 'ERR|systemctl start kubelet 失败\n'; exit 0; }
after="$(systemctl is-active kubelet 2>/dev/null || true)"
if [ "${after}" != "active" ]; then
    printf 'ERR|启回后 kubelet 非 active（%s）\n' "${after}"
    exit 0
fi
rm -f "${state}" 2>/dev/null || { printf 'ERR|窗口状态文件清理失败（%s）\n' "${state}"; exit 0; }
printf 'WINDOW|closed|before=%s|after=%s|timer=%s|state=%s\n' "${before}" "${after}" "${timer}" "${state}"
PROBE
)"
    out="$(am_pipe_payload "export AM_MACHINE='${machine}' SAMPLE_STATE_FILE='${STATE_FILE}' SAMPLE_TIMER_UNIT='${TIMER_UNIT}' $(am_machine_env_prefix)" <<<"${payload}")"
    prc=$?
    [ "${prc}" -eq 0 ] || { printf 'ERR|目标机执行失败（rc=%s）\n' "${prc}"; return 1; }
    printf '%s\n' "${out}"
}

sample_start_remote() { # 异常恢复：仅启回 kubelet（无状态文件时）
    local payload out prc
    payload="$(cat <<'PROBE'
set -uo pipefail
systemctl start kubelet || { printf 'ERR|systemctl start kubelet 失败\n'; exit 0; }
after="$(systemctl is-active kubelet 2>/dev/null || true)"
if [ "${after}" != "active" ]; then printf 'ERR|启回后 kubelet 非 active（%s）\n' "${after}"; exit 0; fi
printf 'WINDOW|started|after=%s\n' "${after}"
PROBE
)"
    out="$(am_pipe_payload "export AM_MACHINE='${machine}' $(am_machine_env_prefix)" <<<"${payload}")"
    prc=$?
    [ "${prc}" -eq 0 ] || { printf 'ERR|目标机执行失败（rc=%s）\n' "${prc}"; return 1; }
    printf '%s\n' "${out}"
}

sample_err_line() { printf '%s\n' "$1" | sed -n 's/^ERR|//p' | head -n1; }
sample_window_line() { printf '%s\n' "$1" | sed -n 's/^WINDOW|//p' | head -n1; }

# ---- 末段只读 check（close 义务；离线测试经 AM_TEST_SAMPLE_CHECK_BIN 打桩）----
sample_run_check() {
    local bin="${AM_TEST_SAMPLE_CHECK_BIN:-${SCRIPT_DIR}/../checks/check.sh}"
    if [ ! -f "${bin}" ]; then
        am_record "末段只读就绪判定" FAIL "check 入口不存在：${bin}"
        return 1
    fi
    local out rc
    out="$(bash "${bin}" --machine "${machine}" --repo "${AM_ROOT}" 2>&1)"; rc=$?
    if [ "${rc}" -eq 0 ]; then
        am_record "末段只读就绪判定" PASS "check 通过（rc=0）"
        return 0
    fi
    am_record "末段只读就绪判定" FAIL "check 非零（rc=${rc}；末行：$(printf '%s\n' "${out}" | tail -n1)）"
    return 1
}

sample_status_remote() {
    local content rc active timer
    content="$(am_ssh_run "cat '${STATE_FILE}' 2>/dev/null")"; rc=$?
    active="$(am_ssh_run "systemctl is-active kubelet 2>/dev/null" 2>/dev/null || true)"
    if [ "${rc}" -eq 0 ] && [ -n "${content}" ]; then
        timer="$(am_ssh_run "systemctl is-active '${TIMER_UNIT}.timer' 2>/dev/null" 2>/dev/null || true)"
        am_record "样本窗口" PASS "已开窗（$(printf '%s' "${content}" | tr '\n' ';') kubelet=${active} timer=${timer}）"
    else
        am_record "样本窗口" PASS "未开窗（kubelet=${active}）"
    fi
}

# ---- 分派 ----
case "${sub}" in
    status)
        am_ssh_reachable || sample_reject "样本窗口预检" "目标机不可达：$(am_ssh_target)"
        sample_status_remote
        am_emit
        ;;
    close)
        am_ssh_reachable || sample_reject "样本窗口预检" "目标机不可达：$(am_ssh_target)"
        if am_ssh_run "test -f '${STATE_FILE}'" >/dev/null 2>&1; then
            out="$(sample_close_remote)"; rc=$?
            line="$(sample_err_line "${out}")"
            if [ "${rc}" -ne 0 ] || [ -n "${line}" ]; then
                am_record "样本窗口" FAIL "关闭失败（${line:-目标机无窗口输出}）"
                am_emit
                exit 1
            fi
            detail="$(sample_window_line "${out}")"
            before="$(printf '%s' "${detail}" | sed -n 's/.*before=\([^|]*\).*/\1/p')"
            after="$(printf '%s' "${detail}" | sed -n 's/.*after=\([^|]*\).*/\1/p')"
            am_record "样本窗口" PASS "已关闭（对象=kubelet; owner=机器; 可逆性=可逆; 机制=service; 操作=start; 目标=kubelet; 依据=stale-sample-window:close; 结果=已执行；machine=${machine} kubelet before=${before} after=${after} timer=${TIMER_UNIT} state=${STATE_FILE}）"
        else
            # 已关闭：无状态文件 → 无副作用（不重发停/启写动作）；仅只读核对与 check 复验。
            active="$(am_ssh_run "systemctl is-active kubelet 2>/dev/null" 2>/dev/null || true)"
            if [ "${active}" = "active" ]; then
                am_record "样本窗口" PASS "未开窗（无需关闭；kubelet=active）"
            else
                out="$(sample_start_remote)"; rc=$?
                line="$(sample_err_line "${out}")"
                if [ "${rc}" -ne 0 ] || [ -n "${line}" ]; then
                    am_record "样本窗口" FAIL "窗口状态缺失且 kubelet 非 active，启回失败（${line:-目标机无输出}）"
                    am_emit
                    exit 1
                fi
                am_record "样本窗口" PASS "未开窗（状态文件缺失）；已按 close 语义启回 kubelet（对象=kubelet; owner=机器; 可逆性=可逆; 机制=service; 操作=start; 目标=kubelet; 依据=stale-sample-window:close; 结果=已执行；kubelet ${active:-未测得}→active）"
            fi
        fi
        sample_run_check || { am_emit; exit 1; }
        am_emit
        ;;
    open)
        sample_preflight_open
        CONSEQUENCE="$(am_env_consequence stale-sample-window)"
        [ -n "${CONSEQUENCE}" ] || am_die "未登记样本窗口后果声明：am_env_consequence stale-sample-window"
        # 回执绑定：machine（隐含）+ 计划范围要素（按字典序固定）+ 当日日期；样本 ns 与 TTL 变化即失效。
        SCOPE=("sample-ns:${sample_ns}" "stale-sample-window:open" "ttl:${ttl}")
        if ! am_owner_gate_ex "${sample_ns}" "${CONSEQUENCE}" "${SCOPE[@]}"; then
            am_record "样本窗口" HOLD "环境级破坏：开窗停 kubelet（机器 ${machine}；范围=sample-ns:${sample_ns},ttl:${ttl}s；确认单已出示，携 --owner-confirm <回执码> 重跑）"
            am_emit
            exit "${AM_EXIT_HOLD}"
        fi
        out="$(sample_open_remote "${AM_OWNER_CONFIRM}")"; rc=$?
        line="$(sample_err_line "${out}")"
        if [ "${rc}" -ne 0 ] || [ -n "${line}" ]; then
            am_record "样本窗口" FAIL "开窗失败（${line:-目标机无窗口输出}）"
            am_emit
            exit 1
        fi
        detail="$(sample_window_line "${out}")"
        before="$(printf '%s' "${detail}" | sed -n 's/.*before=\([^|]*\).*/\1/p')"
        after="$(printf '%s' "${detail}" | sed -n 's/.*after=\([^|]*\).*/\1/p')"
        am_record "样本窗口" PASS "已开窗（对象=kubelet; owner=机器; 可逆性=可逆（TTL 定时回退）; 机制=service; 操作=stop; 目标=kubelet; 依据=stale-sample-window:open; 结果=已执行；machine=${machine} 范围=sample-ns:${sample_ns},ttl:${ttl}s receipt=${AM_OWNER_CONFIRM} kubelet before=${before} after=${after} timer=${TIMER_UNIT} state=${STATE_FILE}）"
        am_emit
        ;;
    *) am_die "未知子命令：${sub}（限 open / close / status）" ;;
esac
