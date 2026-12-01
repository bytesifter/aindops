#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/host-baseline-gate
# @desc:      宿主基线门禁（入口，只读）单元测试（design D1–D4）：
#             (a) 全达标 -> 返回 0，逐项输出期望 vs 实测；
#             (b) 偏离 -> 返回 1，偏离项入 AM_BASELINE_DEVIATIONS；
#             (c) 下限边界：实测 == 下限 判达标（[禁止] 等值匹配）；
#             (d) 探针未测得（空值）判偏离（fail-closed）；
#             (e) 缺注入键 fail-fast（[禁止] 静默按达标处理）。
#             离线：stub `am_ssh_run` 回放固定探针输出，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export DNS_SERVERS="223.5.5.5 114.114.114.114"
# shellcheck source=../scripts/lib/common.sh
. "${HERE}/../scripts/lib/common.sh"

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
tng() { # $1=desc  $2=不应出现的子串  $3=文本
    case "$3" in
        *"$2"*) printf '  FAIL  %s（不应命中：%s）\n' "$1" "$2"; fail=$((fail+1)) ;;
        *) printf '  PASS  %s\n' "$1"; pass=$((pass+1)) ;;
    esac
}

# ---- 注入面（模拟调用方读 agents-defaults.yaml 后注入）----
export HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0" ARCH="amd64"
export SSH_USER="root" HOST="192.0.2.10"

# stub：忽略传入脚本，回放固定探针输出
FAKE=""
am_ssh_run() { printf '%s\n' "${FAKE}"; }
am_ssh_target() { printf '%s@%s' "${SSH_USER}" "${HOST}"; }

fixture() { # $1=OS版本  $2=内核  $3=AppArmor  [$4=架构]
    FAKE="$(printf '%s\t%s\n' \
        架构 "${4:-amd64}" \
        OS发行版 ubuntu \
        OS版本 "$1" \
        内核基线 "$2" \
        AppArmor "$3")"
}

# 不走命令替换：偏离项数组 [必须] 留在当前 shell
run_gate() {
    local f; f="$(mktemp)"
    am_host_baseline_gate > "${f}" 2>&1; GATE_RC=$?
    out="$(cat "${f}")"; rm -f "${f}"
}

echo "(a) 全达标"
fixture 26.04 7.0.0-42-generic 5.0.2
run_gate
t "返回 0" "0" "${GATE_RC}"
tg "输出含逐项期望值" "期望ge 26.04" "${out}"
tg "输出含实测值" "7.0.0-42-generic" "${out}"
t "无偏离项" "0" "${#AM_BASELINE_DEVIATIONS[@]}"

echo "(b) 偏离"
fixture 24.04 6.8.0-142 4.0.1
run_gate
t "返回 1" "1" "${GATE_RC}"
t "偏离项 3 条" "3" "${#AM_BASELINE_DEVIATIONS[@]}"
tg "偏离项带期望与实测" "OS版本|26.04|24.04" "${AM_BASELINE_DEVIATIONS[*]}"
tg "输出含偏离标记" "偏离" "${out}"

echo "(c) 下限边界：等值即达标 / 更高即达标"
fixture 26.04 7.0.0 5.0
run_gate
t "实测 == 下限判达标（26.04 / 7.0.0 / 5.0）" "0" "${GATE_RC}"
fixture 26.10 7.1.0-9-generic 5.0.2
run_gate
t "更高版本判达标（26.10 / 7.1.0-9-generic / 5.0.2）" "0" "${GATE_RC}"

echo "(d) 未测得（空值）判偏离"
fixture 26.04 "" 5.0.2
run_gate
t "返回 1" "1" "${GATE_RC}"
tg "输出含未测得" "未测得" "${out}"

echo "(e) 缺注入键 fail-fast"
out="$( unset HOST_BASELINE_KERNEL_MIN; fixture 26.04 7.0.0-42-generic 5.0.2; am_host_baseline_gate 2>&1 )"; rc=$?
t "非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
tg "提示含键名" "HOST_BASELINE_KERNEL_MIN" "${out}"
tg "提示指向规范默认值落点" "agents-defaults.yaml" "${out}"

echo "(f) provision 入口接线（桩 ssh 干跑；env-only 清单）"
ROOT="$(cd "${HERE}/../../.." && pwd)"
PROV="${HERE}/../scripts/provision/provision.sh"
export REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock"
TMP="$(mktemp -d)"; mkdir -p "${TMP}/bin"
printf 'ensure-k8s||configure-k8s|env\n' > "${TMP}/env-only.tsv"
cat > "${TMP}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin，避免写端 SIGPIPE
case "$*" in
    *"/etc/os-release"*)
        printf '架构\t%s\nOS发行版\tubuntu\nOS版本\t%s\n内核基线\t%s\nAppArmor\t%s\n' \
            "${FAKE_ARCH:-amd64}" "${FAKE_OS_VERSION:-26.04}" \
            "${FAKE_KERNEL:-7.0.0-42-generic}" "${FAKE_APPARMOR:-5.0.2}" ;;
    *"kubectl get ns"*) printf 'namespace/default\n' ;;
    *) exit 0 ;;
esac
EOF
chmod +x "${TMP}/bin/ssh"
run_prov() {
    PATH="${TMP}/bin:${PATH}" AM_CAPABILITIES="${TMP}/env-only.tsv" \
        bash "${PROV}" --machine 101 --repo "${ROOT}" --yes "$@" 2>&1
}

gate_line="$(grep -n 'am_host_baseline_gate' "${PROV}" | head -n1 | cut -d: -f1)"
plan_line="$(grep -n 'AM_PLAN:-0' "${PROV}" | head -n1 | cut -d: -f1)"
owner_line="$(grep -n 'am_owner_gate' "${PROV}" | head -n1 | cut -d: -f1)"
t "门禁在 --plan 分支之后（不合规机器仍可看拓扑序）" "1" \
    "$([ -n "${gate_line}" ] && [ -n "${plan_line}" ] && [ "${gate_line}" -gt "${plan_line}" ] && echo 1 || echo 0)"
t "门禁在机主闸门之前（不出注定被拒的确认单）" "1" \
    "$([ -n "${gate_line}" ] && [ -n "${owner_line}" ] && [ "${gate_line}" -lt "${owner_line}" ] && echo 1 || echo 0)"

OUT="$(FAKE_OS_VERSION=24.04 run_prov)"; RC=$?
t "全量不合规 -> exit 4" "4" "${RC}"
tg "输出含偏离明细（OS版本）" "OS版本" "${OUT}"
tg "出路 1：升级基线" "升级基线" "${OUT}"
tg "出路 2：重建机器" "重建机器" "${OUT}"
tg "出路 3：定向修复 --only" "--only" "${OUT}"
tng "零写流量：未执行任何单元" "PASS 能力:" "${OUT}"
tng "零写流量：未出示机主确认单" "环境级破坏动作确认单" "${OUT}"

OUT="$(FAKE_OS_VERSION=24.04 run_prov --only ensure-k8s)"; RC=$?
t "--only 不合规 -> 不走 4（继续到机主闸门 rc=3）" "3" "${RC}"
tg "--only 不合规 -> 记 WARN 并继续" "WARN 宿主基线" "${OUT}"

OUT="$(FAKE_KERNEL=6.8.0-142 run_prov)"; RC=$?
t "内核偏离同样硬拦（exit 4）" "4" "${RC}"
tg "输出点名内核项" "内核基线" "${OUT}"

OUT="$(FAKE_OS_VERSION=26.10 run_prov)"; RC=$?
t "更高版本放行（非等值匹配）-> 不走 4" "0" "$([ "${RC}" -ne 4 ] && echo 0 || echo 1)"

rm -rf "${TMP}"

echo
printf 'host-baseline-gate.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
