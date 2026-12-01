#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/capability-selection
# @desc:      选择型供给（--only）单元测试（design D1–D3 / D5）：
#             (a) 选择集 = 指名单元 + pre 传递闭包（完整、且不含无关单元）；
#             (b) 未知名 / 空值 -> fail-closed（[禁止] 静默回落整集）；
#             (c) 闸门按选择集判：闭包无 risk=env -> 直行；闭包含 risk=env -> HOLD rc=3；
#             (d) 唯一入口 machine.sh 转发 --plan / --only（现状报「未知参数」）。
#             离线（假 ssh 桩），不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
PROV="${SKILL}/scripts/provision/provision.sh"
MACHINE="${SKILL}/scripts/machine.sh"
MAN="${SKILL}/scripts/provision/capabilities.tsv"
cd "${ROOT}" || exit 2

# 注入面先行（同 provision-dag.test.sh L17-21）：机器域键由机器面 + defaults 段注入
export DNS_SERVERS="223.5.5.5 114.114.114.114"
export REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    CLOCK_OFFSET_THRESHOLD="1" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0" ARCH="amd64"

pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
tg() { if grep -q -- "$2" <<<"$3"; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s（未命中：%s）\n' "$1" "$2"; fail=$((fail+1)); fi; }
tng() { if grep -q -- "$2" <<<"$3"; then printf '  FAIL  %s（不应命中：%s）\n' "$1" "$2"; fail=$((fail+1)); else printf '  PASS  %s\n' "$1"; pass=$((pass+1)); fi; }

TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT
mkdir -p "${TMP}/bin"
# 假 ssh：只读回放（钉住 payload 侧输出，证明「单元被执行」而非真连机器）
cat > "${TMP}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin：避免写端 SIGPIPE(141)（同 owner-gate.test.sh 桩）
# 宿主基线门禁探针（供门禁取数；不连机器）
case "$*" in
    *"/etc/os-release"*)
        printf '架构\tamd64\nOS发行版\tubuntu\nOS版本\t26.04\n内核基线\t7.0.0-42-generic\nAppArmor\t5.0.2\n'
        exit 0 ;;
esac
printf 'PAYLOAD-OK\n'
exit 0
EOF
chmod +x "${TMP}/bin/ssh"

plan_of() { # $@=透传给 provision.sh 的参数
    AM_CAPABILITIES="${MAN}" bash "${PROV}" --machine 101 --repo "${ROOT}" "$@" 2>&1
}
run_prov() {
    PATH="${TMP}/bin:${PATH}" AM_CAPABILITIES="${MAN}" \
        bash "${PROV}" --machine 101 --repo "${ROOT}" --yes "$@" 2>&1
}

echo "（a）选择集 = 指名单元 + pre 传递闭包"
OUT="$(plan_of --only ensure-runner-images --plan)"; RC=$?
t "(--only --plan) 退出 0" "0" "${RC}"
tg "闭包含指名单元 ensure-runner-images" "ensure-runner-images" "${OUT}"
tg "闭包含直接 pre ensure-artifacts" "ensure-artifacts" "${OUT}"
tg "闭包含直接 pre ensure-buildkit" "ensure-buildkit" "${OUT}"
tg "闭包沿 pre 继续到 ensure-network" "ensure-network" "${OUT}"
tg "闭包沿 pre 继续到 ensure-runtime（ensure-buildkit 的 pre）" "ensure-runtime" "${OUT}"
tng "闭包不含无关单元 ensure-k8s" "ensure-k8s" "${OUT}"
tng "闭包不含无关单元 ensure-monitor" "ensure-monitor" "${OUT}"
tng "闭包不含无关单元 ensure-helm" "ensure-helm" "${OUT}"

# 闭包序 [必须] 仍是全集序的子序（D1：过滤而非重排）
full="$(plan_of --plan)"
sel="$(plan_of --only ensure-runner-images --plan)"
sub=1
prev=-1
for c in $(printf '%s\n' "${sel}" | sed -n 's/^  \([^ ]*\) .*/\1/p'); do
    idx="$(printf '%s\n' "${full}" | sed -n 's/^  \([^ ]*\) .*/\1/p' | grep -n -x -- "${c}" | cut -d: -f1)"
    [ -n "${idx}" ] || { sub=0; break; }
    [ "${idx}" -gt "${prev}" ] || { sub=0; break; }
    prev="${idx}"
done
t "选择集是全集序的子序（不乱序、不新增）" "1" "${sub}"

echo "（b）fail-closed：未知名 / 空值"
OUT="$(plan_of --only no-such-unit --plan)"; RC=$?
t "未知名 -> 非零退出" "1" "$([ "${RC}" -ne 0 ] && echo 1 || echo 0)"
tg "未知名 -> 报出单元名" "no-such-unit" "${OUT}"
OUT="$(plan_of --only '' --plan)"; RC=$?
t "空值 -> 非零退出（[禁止] 静默回落整集）" "1" "$([ "${RC}" -ne 0 ] && echo 1 || echo 0)"

echo "（c）闸门按选择集判"
OUT="$(run_prov --only ensure-runner-images)"; RC=$?
tng "闭包无 risk=env -> 不出确认单" "环境级破坏动作确认单" "${OUT}"
tg "闭包无 risk=env -> 单元被执行" "PASS 能力:ensure-runner-images:prepare-runner-images" "${OUT}"
tng "闭包无 risk=env -> 未执行 ensure-k8s" "能力:ensure-k8s" "${OUT}"
t "闭包无 risk=env -> 非 HOLD 退出" "1" "$([ "${RC}" -ne 3 ] && echo 1 || echo 0)"

OUT="$(run_prov --only ensure-kubelet-autostart)"; RC=$?
t "闭包含 ensure-k8s -> HOLD rc=3" "3" "${RC}"
tg "闭包含 ensure-k8s -> 确认单已出" "环境级破坏动作确认单" "${OUT}"
tng "HOLD -> 零写流量（未执行任何单元）" "PASS 能力:ensure-kubelet-autostart" "${OUT}"

OUT="$(run_prov)"; RC=$?
t "缺省（不带 --only）-> 整集仍 HOLD rc=3（回归红线 D6）" "3" "${RC}"

echo "（d）唯一入口 machine.sh 转发 --plan / --only"
OUT="$(PATH="${TMP}/bin:${PATH}" AM_CAPABILITIES="${MAN}" bash "${MACHINE}" repair --plan --machine 101 --repo "${ROOT}" 2>&1)"; RC=$?
t "machine.sh repair --plan -> 退出 0" "0" "${RC}"
tg "machine.sh repair --plan -> 打印拓扑序" "拓扑序" "${OUT}"
OUT="$(PATH="${TMP}/bin:${PATH}" AM_CAPABILITIES="${MAN}" bash "${MACHINE}" repair --only ensure-runner-images --plan --machine 101 --repo "${ROOT}" 2>&1)"
tg "machine.sh repair --only --plan -> 选择集生效" "ensure-runner-images" "${OUT}"
tng "machine.sh repair --only --plan -> 未展开 ensure-k8s" "ensure-k8s" "${OUT}"

echo
printf 'capability-selection.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
