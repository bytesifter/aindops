#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/cleanup-legacy
# @desc:      脏机器收敛（回收档）——卸 docker（含 GPU 监控容器）/ 旧监控栈 /
#             GPU 容器桥接工具链（**保留**驱动）/ 防御性清 ollama / 卸随 docker 装的
#             containerd 系统包；把"脏机器"收敛为**单一 containerd 运行时基线**。
#             刻意**不删** /var/lib/containerd 与 /etc/containerd（那是本套件/k8s 运行时数据，
#             误删会摧毁已部署集群）。DRY_RUN=1 只打印将执行的动作。
# @type:      reclaim（破坏性，须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"

repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) printf '用法: cleanup-legacy.sh [--machine <名>] [--repo <路径>] [--dry-run] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器层 .opencode/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:cleanup-legacy"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

if [ "${DRY_RUN:-0}" != "1" ]; then
    am_confirm "脏机器收敛 ${AM_MACHINE}（卸 docker/旧监控/GPU 桥接/ollama → 单一 containerd 基线）" || {
        am_record "cleanup-legacy" SKIP "未确认"
        am_emit
        exit 0
    }
fi
am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

probe="$(cat <<'PROBE'
set -uo pipefail
DRY_RUN="${DRY_RUN:-0}"; PROXY="${PROXY:-}"; PROXY_ENABLE="${PROXY_ENABLE:-off}"
log()  { printf '[cleanup] %s\n' "$*"; }
run()  { if [ "${DRY_RUN}" = "1" ]; then printf '[dry-run] %s\n' "$*"; return 0; fi; "$@"; }
apt_purge() { # $@=包名（仅当已安装时）
    local installed=""
    for p in "$@"; do dpkg -l 2>/dev/null | awk '/^(ii|rc)/{print $2}' | grep -qx "$p" && installed="${installed} ${p}"; done
    [ -z "${installed}" ] && { log "apt：无待卸包（$*）"; return 0; }
    local args=(); [ "${PROXY_ENABLE}" = "on" ] && [ -n "${PROXY}" ] && args=(-o "Acquire::http::Proxy=${PROXY}" -o "Acquire::https::Proxy=${PROXY}")
    run apt-get "${args[@]}" purge -y ${installed} || true
}

LEGACY_SERVICES="prometheus node_exporter grafana-server"
MONITOR_UNITS="/etc/systemd/system/prometheus.service /etc/systemd/system/node_exporter.service /etc/systemd/system/grafana-server.service /lib/systemd/system/grafana-server.service"
MONITOR_INITD="/etc/init.d/grafana-server /etc/default/grafana-server"
MONITOR_BINS="/usr/local/bin/prometheus /usr/local/bin/promtool /usr/local/bin/node_exporter /usr/local/bin/grafana /usr/sbin/grafana-server /usr/bin/grafana-server"
MONITOR_DIRS="/etc/prometheus /var/lib/prometheus /etc/grafana /var/lib/grafana /usr/share/grafana /var/log/grafana"
DOCKER_DIRS="/var/lib/docker /etc/docker /var/run/docker.sock"
OLLAMA_BINS="/usr/local/bin/ollama /usr/bin/ollama"
OLLAMA_UNITS="/etc/systemd/system/ollama.service"
OLLAMA_DATA_DIRS="/.ollama /.local/share/ollama"

# 1) GPU 容器桥接工具链（保留驱动栈）
gpu_pkgs="$(dpkg -l 2>/dev/null | awk '/^(ii|rc)/{print $2}' | grep -E '^(nvidia-container|libnvidia-container)' || true)"
[ -n "${gpu_pkgs}" ] && { log "卸 GPU 容器桥接：${gpu_pkgs}"; apt_purge ${gpu_pkgs}; } || log "GPU 容器桥接：无"
dpkg -l 2>/dev/null | grep -qE '^ii[[:space:]]+nvidia-driver-' && log "保留 NVIDIA 驱动栈（不动）"

# 2) ollama（防御性；不存在则跳过）
for b in ${OLLAMA_BINS}; do [ -e "${b}" ] && run rm -f "${b}"; done
for u in ${OLLAMA_UNITS}; do [ -e "${u}" ] && run rm -f "${u}"; done
for d in ${OLLAMA_DATA_DIRS}; do [ -d "${d}" ] && run rm -rf "${d}"; done

# 3) docker（含 GPU 监控容器）：先清容器，再卸包，最后清落点
if command -v docker >/dev/null 2>&1; then
    log "检测到 docker：清容器 → 卸包 → 清落点"
    run docker rm -f $(docker ps -aq) 2>/dev/null || true
    systemctl disable --now docker docker.socket containerd 2>/dev/null || true
    apt_purge docker.io docker-ce docker-ce-cli containerd.io
    for d in ${DOCKER_DIRS}; do [ -e "${d}" ] && run rm -rf "${d}"; done
else
    log "docker：未安装，跳过"
fi
# 卸随 docker 安装的 containerd 系统包（不删数据目录）
apt_purge containerd

# 4) 旧监控栈（服务/单元/initd/二进制/目录/apt 包）
for s in ${LEGACY_SERVICES}; do run systemctl disable --now "${s}" 2>/dev/null || true; done
for f in ${MONITOR_UNITS} ${MONITOR_INITD} ${MONITOR_BINS}; do [ -e "${f}" ] && run rm -f "${f}"; done
for d in ${MONITOR_DIRS}; do [ -d "${d}" ] && run rm -rf "${d}"; done
apt_purge grafana grafana-enterprise

run systemctl daemon-reload 2>/dev/null || true
log "收敛完成：单一 containerd 基线（/var/lib/containerd 与 /etc/containerd 未动）"
PROBE
)"

out="$(am_ssh_pipe "export DRY_RUN='${DRY_RUN:-0}' PROXY='${PROXY:-}' PROXY_ENABLE='${PROXY_ENABLE:-off}'" <<<"${probe}")"
rc=$?
printf '%s\n' "${out}" >&2
if [ "${DRY_RUN:-0}" = "1" ]; then
    am_record "cleanup-legacy" SKIP "dry-run：动作已打印未执行"
elif [ "${rc}" -eq 0 ]; then
    am_record "cleanup-legacy" PASS "已收敛为单一 containerd 基线（保留驱动栈与 /var/lib/containerd）"
else
    am_record "cleanup-legacy" FAIL "目标机执行失败（rc=${rc}，见上方输出）"
fi
am_emit
am_overall || exit 1
