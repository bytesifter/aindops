#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/owner-gate
# @desc:      机主闸门（G7）控制侧桩测试（spec「环境级破坏动作机主闸门」）：
#             证据桩（租户 ns / PVC 占用进确认单）/ 回执一致放行 / 回执错拒 /
#             换单元失效 / 跨日失效 / 证据未观测仍 HOLD / 闸门 off 直行 / 确认单渲染。
#             离线（不连目标机：ssh 原语打桩；跨日用 date 桩）。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export DNS_SERVERS="223.5.5.5 114.114.114.114"
# shellcheck source=../scripts/lib/common.sh
. "${HERE}/../scripts/lib/common.sh"
# shellcheck source=../scripts/lib/ssh.sh
. "${HERE}/../scripts/lib/ssh.sh"

pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
tg() { if grep -q "$2" <<<"$3"; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s（未命中：%s）\n' "$1" "$2"; fail=$((fail+1)); fi; }
tng() { if grep -q "$2" <<<"$3"; then printf '  FAIL  %s（不应命中：%s）\n' "$1" "$2"; fail=$((fail+1)); else printf '  PASS  %s\n' "$1"; pass=$((pass+1)); fi; }

export AM_MACHINE="101"
export HOST="192.168.56.101"
export LOCAL_PATH_DIR="/opt/local-path-provisioner"

# ---- ssh 桩：kubectl 可得（基线 + 两个租户 ns）、LOCAL_PATH_DIR 存在、ls 有占用 ----
am_ssh_run() {
    case "$1" in
        "kubectl get ns"*) printf 'namespace/default\nnamespace/kube-system\nnamespace/mynewapi\nnamespace/myagent\n' ;;
        test\ -d*) return 0 ;;
        ls\ -lt*) printf 'total 20\ndrwxr-xr-x 5 root root 4096 2026-10-25 14:55 pvc-0c12\ndrwxr-xr-x 4 root root 4096 2026-10-25 09:10 pvc-7f3a\n' ;;
        *) return 0 ;;
    esac
}

echo "证据桩（现场租户证据只读、进确认单）"
EV="$(am_owner_evidence)"
tg "证据含租户 ns mynewapi" "mynewapi" "${EV}"
tg "证据含租户 ns myagent" "myagent" "${EV}"
tg "证据含 PVC 占用行" "pvc-0c12" "${EV}"
tng "证据不含基线 ns kube-system" "kube-system" "${EV}"

echo "确认单渲染（stderr）"
SHEET="$( AM_OWNER_CONFIRM=og-wrongcode am_owner_gate "将 kubeadm reset 并重建集群" ensure-k8s 2>&1 || true )"
tg "确认单含标题（机主闸门）" "机主闸门" "${SHEET}"
tg "确认单含后果声明" "将 kubeadm reset 并重建集群" "${SHEET}"
tg "确认单含计划范围" "ensure-k8s" "${SHEET}"
tg "确认单印出回执码" "回执码: og-" "${SHEET}"
tg "确认单含放行方式（--owner-confirm）" "\-\-owner-confirm" "${SHEET}"
tg "确认单声明 --yes 不构成放行" "不构成放行" "${SHEET}"

echo "闸门六态（off 直行 / 回执一致 / 回执错 / 换单元 / 跨日 / 证据未观测）"
U="ensure-k8s"
RC="$(am_owner_receipt "${U}")"
t "闸门 off + 回执错 -> 直行（rc=0）" "0" \
    "$( OWNER_GATE=off AM_OWNER_CONFIRM=og-00000000 am_owner_gate "后果" "${U}" 2>/dev/null; echo $? )"
t "回执一致 -> 放行（rc=0）" "0" \
    "$( AM_OWNER_CONFIRM="${RC}" am_owner_gate "后果" "${U}" 2>/dev/null; echo $? )"
t "回执错 -> HOLD（rc=1）" "1" \
    "$( AM_OWNER_CONFIRM=og-deadbeef am_owner_gate "后果" "${U}" 2>/dev/null; echo $? )"
t "无回执（仅 --yes 场景，未设 AM_OWNER_CONFIRM）-> HOLD（rc=1）" "1" \
    "$( unset AM_OWNER_CONFIRM; am_owner_gate "后果" "${U}" 2>/dev/null; echo $? )"
t "换单元（多一单元）-> 回执失效 HOLD（rc=1）" "1" \
    "$( AM_OWNER_CONFIRM="${RC}" am_owner_gate "后果" "${U}" ensure-monitor 2>/dev/null; echo $? )"
t "跨日（date 桩到 2099-12-31）-> 回执失效 HOLD（rc=1）" "1" \
    "$( date() { if [ "${1:-}" = "+%Y%m%d" ]; then printf '20991231'; else command date "$@"; fi; }; AM_OWNER_CONFIRM="${RC}" am_owner_gate "后果" "${U}" 2>/dev/null; echo $? )"

am_ssh_run() { printf 'ssh 不可达（桩）' >&2; return 1; }
OUT="$( AM_OWNER_CONFIRM=og-deadbeef am_owner_gate "后果" "${U}" 2>&1 )"
HRC=$?
t "证据未观测 -> 仍 HOLD（rc=1）" "1" "${HRC}"
tg "确认单证据栏记 未观测（kubectl）" "未观测（kubectl 不可得" "${OUT}"
tg "确认单证据栏记 未观测（PVC）" "不存在或不可达" "${OUT}"

echo "确认文案后果化（[禁止] 以「幂等」替代后果表述）"
PROV="${HERE}/../scripts/provision/provision.sh"
tg "后果映射登记 ensure-k8s（点名 kubeadm reset 与抹除范围）" "kubeadm reset" "$(am_env_consequence ensure-k8s)"
tng "未登记单元不编造后果" "抹除" "$(am_env_consequence ensure-unknown-unit)"
tg "provision 确认流引用后果映射" "am_env_consequence" "$(cat "${PROV}")"
CONFS="$(grep 'am_confirm' "${PROV}" || true)"
tng "确认文案不以「幂等」与「环境级」同现掩盖" "环境级.*幂等|幂等.*环境级" "${CONFS}"

echo "provision 计划预检五态（桩 ssh 干跑；env-only 清单）"
# 注入面（同 provision-dag.test.sh L19）：101.env 提供HOST/SSH_USER/REGISTRY/CACHE_DIR，其余由本测试注入
export REGISTRY_DATA_DIR="/srv/registry" STORAGE_CLASS="local-path" \
    CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0" ARCH="amd64"
REPO="$(cd "${HERE}/../../.." && pwd)"   # 仓库根（provision.sh 用 --repo 定位机器面）
HOST_DIR="$(am_host_dir "${REPO}")" || { echo "FAIL  声明面不可解析（${REPO} 下缺 andops.yaml）"; HOST_DIR=""; fail=$((fail+1)); }
TMPM="$(mktemp -d)"
printf 'ensure-k8s||configure-k8s|env\n' > "${TMPM}/env-only.tsv"
mkdir -p "${TMPM}/bin"
cat > "${TMPM}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin：否则写端 tr 收 SIGPIPE(141)，pipefail 下误判执行失败
case "$*" in
    *"/etc/os-release"*)
        # 宿主基线门禁探针（供门禁取数；不连机器）
        printf '架构\tamd64\nOS发行版\tubuntu\nOS版本\t26.04\n内核基线\t7.0.0-42-generic\nAppArmor\t5.0.2\n' ;;
    *"kubectl get ns"*)
        [ "${FAKE_SSH_NS_FAIL:-0}" = "1" ] && { printf 'kubectl 不可得（桩）' >&2; exit 1; }
        printf 'namespace/default\nnamespace/mynewapi\n' ;;
    *"test -d"*) exit 0 ;;
    *"ls -lt"*) printf 'total 4\ndrwxr-xr-x 2 root root 4096 2026-10-25 14:55 pvc-x\n' ;;
    *) exit 0 ;;
esac
EOF
chmod +x "${TMPM}/bin/ssh"
run_prov() {
    PATH="${TMPM}/bin:${PATH}" AM_CAPABILITIES="${TMPM}/env-only.tsv" \
        bash "${PROV}" --machine 101 --repo "${REPO}" --yes "$@" 2>&1
}

OUT="$(run_prov)"; RC=$?
t "on 拒：无回执 -> HOLD rc=3" "3" "${RC}"
tg "on 拒：确认单已出示" "环境级破坏动作确认单" "${OUT}"
tng "on 拒：零写流量（无单元执行记录）" "PASS 能力:ensure-k8s" "${OUT}"

RC_OK="$(printf '%s\n' "${OUT}" | sed -n 's/.*回执码: \(og-[0-9a-f]*\).*/\1/p' | head -n1)"
if [ -n "${RC_OK}" ]; then
    printf '  PASS  回执码可从确认单提取\n'; pass=$((pass+1))
else
    printf '  FAIL  未从确认单提取到回执码\n'; fail=$((fail+1))
fi

OUT="$(run_prov --owner-confirm "${RC_OK}")"; RC=$?
tng "回执放行：不出确认单" "环境级破坏动作确认单" "${OUT}"
tg "回执放行：单元已执行" "PASS 能力:ensure-k8s:configure-k8s" "${OUT}"
t "回执放行：非 HOLD 退出（rc!=3）" "0" "$([ "${RC}" -ne 3 ] && echo 0 || echo 1)"

OUT="$(run_prov --owner-confirm og-00000000)"; RC=$?
t "回执错拒：rc=3" "3" "${RC}"

OUT="$(FAKE_SSH_NS_FAIL=1 run_prov)"; RC=$?
t "证据未观测：仍 HOLD rc=3" "3" "${RC}"
tg "证据未观测：确认单记 未观测" "未观测" "${OUT}"

# off 直行：闸门关闭的正式路径是【机器声明面显式 off】（design D1；机器面压过环境临时值，
# am_load_machine 无条件 source 声明文件）——构造摘除 OWNER_GATE 的临时仓库根模拟 off 声明。
OFFROOT="$(mktemp -d)"
mkdir -p "${OFFROOT}/${HOST_DIR}/machines"
printf 'env: auto\n' > "${OFFROOT}/${HOST_DIR}/andops.yaml"
grep -v '^OWNER_GATE=' "${REPO}/${HOST_DIR}/machines/101.env" > "${OFFROOT}/${HOST_DIR}/machines/101.env"
run_prov_off() { PATH="${TMPM}/bin:${PATH}" AM_CAPABILITIES="${TMPM}/env-only.tsv" \
    OWNER_GATE=off bash "${PROV}" --machine 101 --repo "${OFFROOT}" --yes "$@" 2>&1; }
OUT="$(run_prov_off)"; RC=$?
tng "off 直行：不出确认单" "机主闸门" "${OUT}"
tg "off 直行：单元已执行（闸门不拦、走现状门禁）" "PASS 能力:ensure-k8s:configure-k8s" "${OUT}"
t "off 直行：非 HOLD 退出（rc!=3）" "0" "$([ "${RC}" -ne 3 ] && echo 0 || echo 1)"
rm -rf "${TMPM}" "${OFFROOT}"

echo "act 路径 G7（桩 ssh：GUARD 判定 canned；HOLD 出单 / 回执一致性 / 留痕 / 转发接线）"
ACT="${HERE}/../scripts/act/act.sh"
TMPA="$(mktemp -d)"
mkdir -p "${TMPA}/bin"
make_fake_ssh() { # $1=canned GUARD 判定行
    cat > "${TMPA}/bin/ssh" <<EOF
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin，避免写端 SIGPIPE（同 provision 桩）
printf 'GUARD|%s\n' "${1}"
[ "\${FAKE_DONE:-0}" = "1" ] && printf 'DONE|0\n'
exit 0
EOF
    chmod +x "${TMPA}/bin/ssh"
}
run_act() { PATH="${TMPA}/bin:${PATH}" bash "${ACT}" --machine 101 --repo "${REPO}" "$@" 2>&1; }

make_fake_ssh "ALLOW"
OUT="$(FAKE_DONE=1 run_act --mech fs --op rm --target /root/andops-x --yes --owner-confirm og-12345678)"; RC=$?
t "act ALLOW：正常退出（rc=0）" "0" "${RC}"
tg "act PASS 留痕含 owner-confirm（G6 可审计）" "owner-confirm=og-12345678" "${OUT}"

make_fake_ssh "HOLD|G7|环境级破坏动作待机主确认（--owner-confirm <回执码> 放行）"
OUT="$(run_act --mech fs --op rm --target /root/andops-x --yes)"; RC=$?
t "act HOLD：以 HOLD 码退出（rc=3）" "3" "${RC}"
tg "act HOLD：确认单已出" "环境级破坏动作确认单" "${OUT}"
tg "act HOLD：留痕含补回执重试提示" "补 --owner-confirm" "${OUT}"
EXP="$(am_owner_receipt "fs:rm")"
tg "act HOLD：确认单回执与远端 G7 期望一致（绑定 machine+mech:op）" "${EXP}" \
    "$(printf '%s\n' "${OUT}" | sed -n 's/.*回执码: \(og-[0-9a-f]*\).*/\1/p' | head -n1)"
rm -rf "${TMPA}"

echo "G7 转发接线（静态）"
tg "act.sh 向 payload 注入 AM_OWNER_RECEIPT" "AM_OWNER_RECEIPT=" "$(grep 'am_pipe_payload' "${ACT}")"
tg "machine.sh 转发 --owner-confirm" "\-\-owner-confirm" "$(cat "${HERE}/../scripts/machine.sh")"

echo "回收档（退役/软拆）闸门（桩 ssh 干跑；machine-retire 直标）"
RETIRE="${HERE}/../scripts/reclaim/retire.sh"
TMPR="$(mktemp -d)"
mkdir -p "${TMPR}/bin"
cat > "${TMPR}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin，避免写端 SIGPIPE（同 provision 桩）
case "$*" in
    *"kubectl get ns"*) printf 'namespace/default\nnamespace/mynewapi\n' ;;
    *"test -d"*) exit 0 ;;
    *"ls -lt"*) printf 'total 4\ndrwxr-xr-x 2 root root 4096 2026-10-25 14:55 pvc-x\n' ;;
    *) exit 0 ;;
esac
EOF
chmod +x "${TMPR}/bin/ssh"
run_retire() { PATH="${TMPR}/bin:${PATH}" bash "${RETIRE}" --machine 101 --repo "${REPO}" "$@" 2>&1; }

OUT="$(run_retire --yes)"; RC=$?
t "retire：无回执 -> HOLD rc=3" "3" "${RC}"
tg "retire：确认单已出" "环境级破坏动作确认单" "${OUT}"
tg "retire：后果点名 kubeadm reset" "kubeadm reset" "${OUT}"
tng "retire HOLD：零写流量（无软拆执行记录）" "PASS 机器软拆" "${OUT}"

RCEXP="$(printf '%s\n' "${OUT}" | sed -n 's/.*回执码: \(og-[0-9a-f]*\).*/\1/p' | head -n1)"
t "retire：回执绑定 machine-retire 范围" "$(am_owner_receipt "machine-retire")" "${RCEXP}"

OUT="$(run_retire --yes --owner-confirm "${RCEXP}")"; RC=$?
tng "retire 回执放行：不出确认单" "环境级破坏动作确认单" "${OUT}"
tg "retire 回执放行：软拆已执行" "PASS 机器软拆" "${OUT}"
rm -rf "${TMPR}"

echo
printf 'owner-gate.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
