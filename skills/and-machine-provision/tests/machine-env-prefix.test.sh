#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/machine-env-prefix
# @desc:      机器域值 env 前缀单元测试：断言 `am_machine_env_prefix` 覆盖全部机器域
#             落点 / 版本 / 镜像键（取自 norms/defaults/agents-defaults.yaml 的 machine 段，经注入），
#             不含机制与护栏键，且【两个转发点的四处调用】均已复用它。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 注入面先行：common.sh 现要求机器域键【由调用方注入】（见 agents-defaults.yaml 的 machine 段）；
# 本测试模拟"注入已发生"的状态。
export DNS_SERVERS="223.5.5.5 114.114.114.114"
# shellcheck source=../scripts/lib/common.sh
. "${HERE}/../scripts/lib/common.sh"
# shellcheck source=../scripts/lib/ssh.sh
. "${HERE}/../scripts/lib/ssh.sh"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
has_key() { case "$2" in *"$1='"*) echo 1 ;; *) echo 0 ;; esac; }

# ---- 注入样本（模拟"AI 读 agents-defaults.yaml.machine 后经 env 注入"）----
export LOCAL_PATH_DIR="/data/local-path" CACHE_DIR="/data/cache" \
    REGISTRY_DATA_DIR="/data/registry" ANDOPS_HOME="/data/andops" STORAGE_CLASS="longhorn" \
    K8S_VERSION="v1.99.0" LPP_VERSION="v9.9.9" REGISTRY_UI_IMAGE="registry-ui:v9" \
    GRAFANA_DASHBOARD_REVISIONS="1860:46,13332:12,16367:1" \
    OWNER_GATE="on" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0"

pfx="$(am_machine_env_prefix)"

echo "落点键（守卫消费）"
for k in LOCAL_PATH_DIR CACHE_DIR REGISTRY_DATA_DIR ANDOPS_HOME STORAGE_CLASS; do
    t "${k} 在前缀中" "1" "$(has_key "${k}" "${pfx}")"
done

echo "版本 / 镜像键（供给消费）"
for k in K8S_VERSION CALICO_VERSION HELM_VERSION BUILDKIT_VERSION LPP_VERSION \
    INGRESS_CONTROLLER_TAG INGRESS_WEBHOOK_TAG INGRESS_VERSION KSM_VERSION \
    REGISTRY_IMAGE REGISTRY_UI_IMAGE REGISTRY_TITLE; do
    t "${k} 在前缀中" "1" "$(has_key "${k}" "${pfx}")"
done

echo "看板目录键（供给消费；revision 固定值来源唯一在 machine.grafana_dashboard_revisions）"
for k in GRAFANA_DATASOURCE_URL GRAFANA_DASHBOARDS_DIR GRAFANA_DASHBOARD_REVISIONS; do
    t "${k} 在前缀中" "1" "$(has_key "${k}" "${pfx}")"
done
t "GRAFANA_DASHBOARD_REVISIONS 值原样透传" "GRAFANA_DASHBOARD_REVISIONS='1860:46,13332:12,16367:1'" \
    "$(printf '%s' "${pfx}" | tr ' ' '\n' | grep '^GRAFANA_DASHBOARD_REVISIONS=')"

echo "阈值 / 网络 / 加速源键"
for k in CLOCK_OFFSET_THRESHOLD JOURNAL_MAX_USE OBSERVE_SECTION_TIMEOUT DNS_SERVERS NETPREP_DNS_FALLBACK \
    POD_SUBNET SERVICE_CIDR GH_MIRROR DOCKER_MIRROR K8S_IMAGE_MIRROR ARCH PROXY_ENABLE MONITOR; do
    t "${k} 在前缀中" "1" "$(has_key "${k}" "${pfx}")"
done

echo "宿主基线键（门禁 / 判定 / 监测三处消费；下限值来源唯一在 machine.host_baseline）"
for k in HOST_BASELINE_OS_FAMILY HOST_BASELINE_OS_MIN HOST_BASELINE_KERNEL_MIN HOST_BASELINE_APPARMOR_MIN; do
    t "${k} 在前缀中" "1" "$(has_key "${k}" "${pfx}")"
done

echo "机主闸门开关键（G7：机器声明面 -> 目标侧 floor；未声明 ≡ on，显式 off 才关）"
t "OWNER_GATE 在前缀中" "1" "$(has_key "OWNER_GATE" "${pfx}")"
t "OWNER_GATE 值原样透传" "OWNER_GATE='on'" "$(printf '%s' "${pfx}" | tr ' ' '\n' | grep '^OWNER_GATE=')"

echo "lib 原语默认值（ssh 原语面）"
t "AM_SSH_OPTS 默认值存在" "1" "$([ -n "${AM_SSH_OPTS:-}" ] && echo 1 || echo 0)"
t "含连接超时（ConnectTimeout）" "1" "$(case "${AM_SSH_OPTS}" in *ConnectTimeout=*) echo 1 ;; *) echo 0 ;; esac)"
# 死连检测：连接建立后对端僵死可秒级判死（见 change make-machine-observe-bounded design D3）
t "含死连探测间隔（ServerAliveInterval）" "1" "$(case "${AM_SSH_OPTS}" in *ServerAliveInterval=*) echo 1 ;; *) echo 0 ;; esac)"
t "含死连判定次数（ServerAliveCountMax）" "1" "$(case "${AM_SSH_OPTS}" in *ServerAliveCountMax=*) echo 1 ;; *) echo 0 ;; esac)"

echo "取值：注入值原样透传（不被兜底覆盖）"
t "LOCAL_PATH_DIR" "LOCAL_PATH_DIR='/data/local-path'" "$(printf '%s' "${pfx}" | tr ' ' '\n' | grep '^LOCAL_PATH_DIR=')"
t "STORAGE_CLASS" "STORAGE_CLASS='longhorn'" "$(printf '%s' "${pfx}" | tr ' ' '\n' | grep '^STORAGE_CLASS=')"
t "K8S_VERSION" "K8S_VERSION='v1.99.0'" "$(printf '%s' "${pfx}" | tr ' ' '\n' | grep '^K8S_VERSION=')"

echo "不含机制 / 护栏键（D1 排除类）"
for k in FL_IRREVERSIBLE_OPS FL_DESTRUCTIVE_OPS AM_YES AM_JSON AM_MACHINE HAS_SECRETS HOST; do
    t "${k} 不在前缀中" "0" "$(has_key "${k}" "${pfx}")"
done

echo "两个转发点（四处调用）均已复用"
for f in act/act.sh checks/check.sh observe/observe.sh provision/provision.sh; do
    n="$(grep -c 'am_machine_env_prefix' "${HERE}/../scripts/${f}" || true)"
    t "${f}" "1" "$([ "${n}" -gt 0 ] && echo 1 || echo 0)"
done

echo "payload 串接清单（目标侧脚本可直接用同一比较实现）"
am_ssh_pipe() { cat; }   # 桩：把 stdin 原样吐出（替代真实 ssh）
payload="$({ printf 'echo body\n'; } | am_pipe_payload "")"
t "串接含 version-compare.lib.sh（am_version_ge）" "1" \
    "$(case "${payload}" in *am_version_ge*) echo 1 ;; *) echo 0 ;; esac)"
t "串接仍含 baseline.env（清单未被打断）" "1" \
    "$(case "${payload}" in *echo\ body*) echo 1 ;; *) echo 0 ;; esac)"

echo
printf 'machine-env-prefix.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
