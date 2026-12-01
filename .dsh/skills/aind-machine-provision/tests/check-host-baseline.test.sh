#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/check-host-baseline
# @desc:      就绪判定侧宿主基线 / 系统版本监测的判定语义（design D9 / D10）：
#             (a) 全达标 -> 四项 PASS（含「等值即达标」「更高即达标」）；
#             (b) 低于下限 -> 四项 FAIL（115 型：24.04 / 6.8.0 / 4.0.1）；
#             (c) 远端 probe [必须] 只回采 RAW，判定在控制侧（脚本内无版本字面量）；
#             (d) 监测「新鲜度」超 2 周期判停摆、状态值与实测不一致判分叉；
#             (e) 未知 RAW 项 fail-closed（不允许静默丢弃）。
#             桩化 ssh 回放固定 probe 输出，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="${HERE}/../scripts/checks/check.sh"
SKILL_ROOT="$(cd "${HERE}/.." && pwd)"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
tg() { # $1=desc  $2=子串  $3=文本
    case "$3" in
        *"$2"*) printf '  PASS  %s\n' "$1"; pass=$((pass+1)) ;;
        *) printf '  FAIL  %s（未命中：%s）\n' "$1" "$2"; fail=$((fail+1)) ;;
    esac
}

# ---- 桩化目标机：最小仓库根（机器声明面）+ 假 ssh ----
TMP="$(mktemp -d)"
MACHREPO="${TMP}/repo"
mkdir -p "${MACHREPO}/.opencode/machines" "${TMP}/bin"
printf 'env: auto\n' > "${MACHREPO}/.opencode/andops.yaml"
printf 'env: auto\n' > "${MACHREPO}/.opencode/andops.yaml"
printf '101\n' > "${MACHREPO}/.opencode/machines/active"
cat > "${MACHREPO}/.opencode/machines/101.env" <<'EOF'
HOST=192.0.2.10
SSH_USER=root
EOF
cat > "${TMP}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin：避免写端 SIGPIPE(141)
printf '%s\n' "${FAKE_LINES:-}"
exit 0
EOF
chmod +x "${TMP}/bin/ssh"
# 假 ssh 是独立进程：fixture 的值必须 export 才可见
FAKE_LINES=""; export FAKE_LINES

# ---- 注入面（模拟调用方读 agents-defaults.yaml 后注入）----
export DNS_SERVERS="223.5.5.5 114.114.114.114" \
    REGISTRY_PORT="5000" REGISTRY_UI_PORT="5001" CACHE_DIR="/data/cache" \
    REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    CLOCK_OFFSET_THRESHOLD="1" ARCH="amd64" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0"

run_check() {
    PATH="${TMP}/bin:${PATH}" bash "${CHECK}" --machine 101 --repo "${MACHREPO}" 2>&1
}

# fixture：$1=OS版本 $2=内核 $3=AppArmor $4=age $5=状态族（默认 ubuntu） $6=状态里的 OS 版本（默认同 $1）
fixture() {
    local ver="$1" ker="$2" aa="$3" age="$4" fam="${5:-ubuntu}" sver="${6:-$1}"
    FAKE_LINES="$(printf '%s\n' \
        "OS发行版|RAW|${fam}" \
        "OS版本|RAW|${ver}" \
        "内核基线|RAW|${ker}" \
        "AppArmor|RAW|${aa}" \
        "系统版本监测|RAW|$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' "${age}" "${fam}" "${sver}" "${ker}" "${aa}" 0 '')")"
}

echo "(a) 全达标（等值 / 更高都判 PASS）"
fixture 26.04 7.0.0-42-generic 5.0.2 120
OUT="$(run_check)"; RC=$?
t "退出 0" "0" "${RC}"
tg "OS发行版 PASS" "PASS OS发行版" "${OUT}"
tg "OS版本 等值即达标" "PASS OS版本（实测 26.04（下限 26.04））" "${OUT}"
tg "内核基线（7.0.0-42-generic >= 7.0.0）" "PASS 内核基线（实测 7.0.0-42-generic（下限 7.0.0））" "${OUT}"
tg "AppArmor（5.0.2 >= 5.0）" "PASS AppArmor（实测 5.0.2（下限 5.0））" "${OUT}"
tg "系统版本监测新鲜且自洽" "PASS 系统版本监测（距今 120s" "${OUT}"
t "无 FAIL 项" "0" "$(printf '%s\n' "${OUT}" | grep -c '^  FAIL' || true)"

fixture 26.10 7.1.0-9-generic 5.0.2 120
OUT="$(run_check)"; RC=$?
t "更高版本整体 PASS（非等值匹配）" "0" "${RC}"

echo "(b) 低于下限（115 型）"
fixture 24.04 6.8.0-142 4.0.1 120
OUT="$(run_check)"; RC=$?
t "退出 1（任一 FAIL 即不就绪）" "1" "${RC}"
tg "OS版本 低于下限" "FAIL OS版本（实测 24.04，下限 26.04（低于要求））" "${OUT}"
tg "内核基线 低于下限" "FAIL 内核基线（实测 6.8.0-142，下限 7.0.0（低于要求））" "${OUT}"
tg "AppArmor 低于下限" "FAIL AppArmor（实测 4.0.1，下限 5.0（低于要求））" "${OUT}"
tg "OS家族非 ubuntu 判 FAIL（等值语义）" "FAIL OS发行版" "$(fixture debian 7.0.0-42 5.0.2 120 debian debian; run_check)"

echo "(c) 探针缺失 / 未测得"
FAKE_LINES="$(printf '%s\n' \
    "OS发行版|RAW|ubuntu" "OS版本|RAW|" "内核基线|RAW|7.0.0-42-generic" \
    "AppArmor|RAW|5.0.2" \
    "系统版本监测|RAW|$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' 120 ubuntu 26.04 7.0.0-42-generic 5.0.2 0 '')")"
OUT="$(run_check)"; RC=$?
t "退出 1" "1" "${RC}"
tg "空实测判「未测得」" "FAIL OS版本（未测得（下限 26.04））" "${OUT}"
tg "监测与实测不一致（空值也算不一致）" "FAIL 系统版本监测（监测与实测不一致" "${OUT}"

echo "(d) 监测判据：停摆 / 分叉"
fixture 26.04 7.0.0-42-generic 5.0.2 7300
OUT="$(run_check)"; RC=$?
t "超 2 周期（7200s）退出 1" "1" "${RC}"
tg "判「监测停摆」" "FAIL 系统版本监测（监测停摆" "${OUT}"
tg "指明 2 个周期上限" "7200s = 2 个周期" "${OUT}"
fixture 26.04 7.0.0-42-generic 5.0.2 120 ubuntu 24.04
OUT="$(run_check)"; RC=$?
t "状态与实测不一致退出 1" "1" "${RC}"
tg "判「已分叉」" "监测脚本与 check 已分叉" "${OUT}"
fixture 26.04 7.0.0-42-generic 5.0.2 60
OUT="$(run_check)"
tg "漂移只带出 detail，不判红" "PASS 系统版本监测（距今 60s" "${OUT}"

echo "(d2) 监测：CHECKED_AT 不可解析 / 漂移带出字段 / 缺文件分支"
FAKE_LINES="$(printf '%s\n' "OS发行版|RAW|ubuntu" "OS版本|RAW|26.04" \
    "内核基线|RAW|7.0.0-42-generic" "AppArmor|RAW|5.0.2" \
    "系统版本监测|RAW|$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' '?' ubuntu 26.04 7.0.0-42-generic 5.0.2 0 '')")"
OUT="$(run_check)"; RC=$?
t "CHECKED_AT 不可解析退出 1" "1" "${RC}"
tg "判「不可解析」并给出恢复动作" "CHECKED_AT 不可解析（状态文件被改坏？重跑 provision --only ensure-host-watch）" "${OUT}"
FAKE_LINES="$(printf '%s\n' "OS发行版|RAW|ubuntu" "OS版本|RAW|26.04" \
    "内核基线|RAW|7.0.0-42-generic" "AppArmor|RAW|5.0.2" \
    "系统版本监测|RAW|$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' 120 ubuntu 26.04 7.0.0-42-generic 5.0.2 1 'KERNEL,APPARMOR')")"
OUT="$(run_check)"; RC=$?
t "DRIFT=1 不判红" "0" "${RC}"
tg "漂移字段进 detail" "PASS 系统版本监测（距今 120s（≤ 7200s）；漂移: KERNEL,APPARMOR）" "${OUT}"
t "缺状态文件分支（探针侧）给出安装出路" "1" \
    "$(grep -c '未安装监测单元（provision --only ensure-host-watch）' "${CHECK}" || true)"

echo "(e) 未知 RAW 项 fail-closed"
FAKE_LINES="$(printf '%s\n' \
    "OS发行版|RAW|ubuntu" "OS版本|RAW|26.04" "内核基线|RAW|7.0.0-42-generic" \
    "AppArmor|RAW|5.0.2" "新判定项|RAW|什么" \
    "系统版本监测|RAW|$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' 120 ubuntu 26.04 7.0.0-42-generic 5.0.2 0 '')")"
OUT="$(run_check)"; RC=$?
t "退出 1" "1" "${RC}"
tg "未知 RAW 记 FAIL（不静默丢弃）" "FAIL 新判定项（未知 RAW 项" "${OUT}"

echo "(f) 静态：判定在控制侧、脚本内无版本字面量"
t "probe 只回采 OS版本 RAW" "1" "$(grep -c '\"OS版本\" RAW' "${CHECK}" || true)"
t "probe 只回采 AppArmor RAW" "1" "$(grep -c '\"AppArmor\" RAW' "${CHECK}" || true)"
t "check.sh 无 24.04 / 26.04 字面量" "0" "$(grep -cE '24\.04|26\.04' "${CHECK}" || true)"
echo "四项判定各自取注入键（值来源单一）"
for k in HOST_BASELINE_OS_FAMILY HOST_BASELINE_OS_MIN HOST_BASELINE_KERNEL_MIN HOST_BASELINE_APPARMOR_MIN; do
    t "${k} 被判据消费" "1" "$([ "$(grep -c "${k}" "${CHECK}" || true)" -ge 1 ] && echo 1 || echo 0)"
done
t "监测读自有状态文件（逐字段 sed 解析，[禁止] source）" "1" \
    "$(grep -c '_sv CHECKED_AT' "${CHECK}" || true)"
t "不 source 状态文件" "0" \
    "$(grep -cE '^[[:space:]]*\. .*host-baseline\.state' "${CHECK}" || true)"
t "监测新鲜度上限 = 2 × 周期" "1" \
    "$(grep -c 'HOST_WATCH_MAX_AGE=\$(( HOST_WATCH_PERIOD_SEC \* 2 ))' "${CHECK}" || true)"
t "状态文件路径与 payload 同值" "1" \
    "$(grep -q '/var/lib/andops/host-baseline.state' "${CHECK}" \
        && grep -q '/var/lib/andops/host-baseline.state' "${SKILL_ROOT}/scripts/provision/configure-host-watch.sh" \
        && echo 1 || echo 0)"

rm -rf "${TMP}"
echo
printf 'check-host-baseline.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
