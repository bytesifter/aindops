#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-buildkit
# @desc:      配置·buildkit：从制品缓存安装 buildkitd/buildctl + systemd 服务（OCI worker，
#             复用 containerd；network.host / security.insecure entitlement）+ DNS 自愈（init 型幂等）。
#             零下载。目标侧 payload：由 provision.sh / repair.sh 经 am_pipe_payload 注入。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

BUILDKIT_VERSION="${BUILDKIT_VERSION:?缺 BUILDKIT_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.buildkit（由调用方注入）}"
BUILDKITD_ADDR="${BUILDKITD_ADDR:?缺 BUILDKITD_ADDR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
# 构建级指标端点（--debugaddr；见 machine-standards.md §4.13）：[必须] 仅回环。
BUILDKIT_DEBUG_ADDR="${BUILDKIT_DEBUG_ADDR:?缺 BUILDKIT_DEBUG_ADDR：见 norms/defaults/agents-defaults.yaml 的 machine.buildkit_debug_addr（由调用方注入）}"
# 算力容量策略（见 machine-standards.md §4.11）：值以机器声明面为准。
# 缺省权威在 norms/defaults/agents-defaults.yaml 的 machine.buildkit_cpu_quota（[禁止] 在此写死字面兜底）。
BUILDKIT_CPU_QUOTA="${BUILDKIT_CPU_QUOTA:?缺 BUILDKIT_CPU_QUOTA：见 norms/defaults/agents-defaults.yaml 的 machine.buildkit_cpu_quota（由调用方注入）}"
DNS_FALLBACK="${DNS_FALLBACK:?缺 DNS_FALLBACK：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DNS_PROBE_DOMAIN="${DNS_PROBE_DOMAIN:?缺 DNS_PROBE_DOMAIN：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY="${REGISTRY:-}"
[ "${PROXY_ENABLE:?缺 PROXY_ENABLE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ] || PROXY=""
case "$(uname -m)" in x86_64) ARCH="amd64" ;; aarch64) ARCH="arm64" ;; *) die "不支持的架构 $(uname -m)" ;; esac
[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
[ -n "${REGISTRY}" ] || die "未设置 REGISTRY（构建期镜像本地化需要机器镜像源）"
command -v tar >/dev/null || die "缺少 tar"
command -v systemctl >/dev/null || die "缺少 systemd"
command -v docker >/dev/null 2>&1 && die "检测到 docker（要求单一 containerd 运行时；先做脏机器收敛）"
true

from_cache() { # $1=缓存文件名  $2=落盘目标（容错：同名制品可能以变体命名，如 buildkit 的点/杠）
    local src="${CACHE_DIR}/${1}" alt
    if [ ! -s "${src}" ] && [ -n "${ARCH:-}" ]; then
        # 变体容错 [必须] 只在【同版本】的点/杠变体间换算（[禁止] 版本盲 glob：
        # 实测曾把 v0.33.1 回退成 v0.20.0，见 change upgrade-buildkit-and-realign-gc-policy 判据报告）。
        alt="${1/linux-${ARCH}/linux.${ARCH}}"
        [ "${alt}" = "${1}" ] && alt="${1/linux.${ARCH}/linux-${ARCH}}"
        [ -s "${CACHE_DIR}/${alt}" ] && src="${CACHE_DIR}/${alt}"
    fi
    [ -s "${src}" ] || die "制品缓存缺少 ${1}（先执行 provision 的 prepare 段）"
    cp -f "${src}" "${2}"
}

# DNS 自愈（systemd-resolved；与 prepare 段共用 lib/netprep.lib.sh，幂等）
netprep_heal_dns

tarball="buildkit-${BUILDKIT_VERSION}.linux-${ARCH}.tar.gz"
if bl_cache_has "${tarball}"; then
    log "[configure-buildkit] 从缓存安装 buildkit ${BUILDKIT_VERSION} ..."
    extract="/root/buildkit-extract"
    rm -rf "${extract}"; mkdir -p "${extract}"
    from_cache "${tarball}" "/root/${tarball}"
    tar -xzf "/root/${tarball}" -C "${extract}"
    install -m 0755 "${extract}/bin/buildkitd" /usr/local/bin/buildkitd
    install -m 0755 "${extract}/bin/buildctl"  /usr/local/bin/buildctl
    rm -rf "${extract}" "/root/${tarball}"
elif bl_satisfied buildkit; then
    log "[configure-buildkit] 缓存缺包但 buildkitd 机器已具备，保留现版本：$(buildkitd --version 2>/dev/null | tr -d '\n' | head -c 40)"
else
    die "[configure-buildkit] 制品缓存缺 ${tarball} 且机器未具备——先执行 provision/repair 的 prepare 段"
fi

mkdir -p /var/lib/buildkit
cat > /etc/systemd/system/buildkitd.service <<EOF
[Unit]
Description=BuildKit (OCI worker)
Documentation=https://github.com/moby/buildkit
After=network-online.target containerd.service
Wants=network-online.target

[Service]
ExecStart=/usr/local/bin/buildkitd --config=/etc/buildkit/buildkitd.toml --oci-worker=true --addr=${BUILDKITD_ADDR} --debugaddr=${BUILDKIT_DEBUG_ADDR} --allow-insecure-entitlement network.host --allow-insecure-entitlement security.insecure
Restart=always
RestartSec=5
# 算力容量策略（自管理，见 machine-standards.md §4.11）：CPUQuota 只覆盖**本 unit 子树**
# （守护进程自身）；真正执行构建的 executor 落在根级 /buildkit/<id>，不在本 unit 内，
# 故同一上限另由下方 oneshot 单元写到 /buildkit（[禁止] 再把本行当作构建上限）。值以机器声明面为准。
CPUQuota=${BUILDKIT_CPU_QUOTA}
Environment="HTTP_PROXY=${PROXY}" "HTTPS_PROXY=${PROXY}" "NO_PROXY=127.0.0.1,localhost,192.168.0.0/16,172.16.0.0/12,10.0.0.0/8"

[Install]
WantedBy=multi-user.target
EOF

# GC 策略（自管理）：写默认配置。rootful buildkitd 默认读 /etc/buildkit/buildkitd.toml。
# 容量语义（上限 + 预留）：**保留龄期（keepDuration）已随策略重校移除**——旧版本上保护期地板
# 曾架空用量上限（GC 无物可收，实测见 change upgrade-buildkit-and-realign-gc-policy 判据报告）；
# 策略正确性随组件版本重校（machine-standards.md §4.6）。缺省值见 norms/defaults/agents-defaults.yaml 的 machine 段。
# [禁止] 直删 /var/lib/buildkit（daemon 独占 + 引用一致）；回收经组件 GC（buildctl prune）。
mkdir -p /etc/buildkit
cat > /etc/buildkit/buildkitd.toml <<EOF
# 由 and-machine-provision 写入：构建缓存自管理 GC 策略
[[worker.oci.gcpolicy]]
  maxUsedSpace = "${BUILDKIT_MAX_USED_SPACE:?缺 BUILDKIT_MAX_USED_SPACE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
  reservedSpace = "${BUILDKIT_RESERVED_SPACE:?缺 BUILDKIT_RESERVED_SPACE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

# 构建期镜像本地化：自建 registry 为 plain HTTP；buildkit 不读 containerd 的 certs.d
# （无 configPath），必须在此自行重申，否则构建期 FROM <REGISTRY>/… 会按 HTTPS 解析失败
[registry."${REGISTRY}"]
  http = true
EOF

# 执行器算力上限：buildkit 的 OCI executor 自建**根级** cgroup /buildkit/<id>
# （v0.20 无 cgroup-parent 开关），既不在 buildkitd.service 子树内，也不在 containerd 命名空间内。
# 实测：8 路压测期间 unit 的 cpu.stat 仅增 ~1.6s，/buildkit 增 ~317s ⇒ unit 的 CPUQuota
# 对构建负载**无效**。故同一上限必须另落到 /buildkit，由供给写入的 oneshot 单元应用
# （幂等、可 systemctl 查；[禁止] 人工或一次性脚本直写，避免留下未声明的漂移）。
_quota_pct="${BUILDKIT_CPU_QUOTA%\%}"
case "${_quota_pct}" in ''|*[!0-9]*) die "BUILDKIT_CPU_QUOTA 非法：${BUILDKIT_CPU_QUOTA}（期望形如 400%）" ;; esac
_quota_us=$(( _quota_pct * 1000 ))
[ "${_quota_us}" -gt 0 ] || die "BUILDKIT_CPU_QUOTA 必须为正：${BUILDKIT_CPU_QUOTA}"

mkdir -p /usr/local/lib/andops
cat > /usr/local/lib/andops/buildkit-exec-cpu-quota.sh <<'EOF'
#!/bin/sh
# 把声明的算力上限写到 buildkit executor 的根 cgroup（/buildkit）。
# 由 buildkit-exec-cpu-quota.service 在 buildkitd.service 之后调用；重复执行结果一致（幂等覆盖）。
#
# 目录 [必须] 主动创建：executor 根 cgroup 是 buildkit **首次构建时按需 mkdir** 的，
# oneshot 在守护进程启动后立刻跑，此时它通常还不存在——只等待必然超时（实测 v0.33.1
# 等满 20 秒仍无，且 root 级目录不会因守护进程启动而出现）。实测预建后构建成功，构建期
# 子 cgroup 在该目录下创建并受 cpu.max 约束。
set -eu
quota_us="${1:?缺 cpu.max quota}"
mkdir -p /sys/fs/cgroup/buildkit 2>/dev/null || true
for _ in $(seq 1 50); do
    [ -d /sys/fs/cgroup/buildkit ] && break
    sleep 0.2
done
[ -d /sys/fs/cgroup/buildkit ] || { echo "无法创建 /sys/fs/cgroup/buildkit" >&2; exit 1; }
printf '%s 100000\n' "${quota_us}" > /sys/fs/cgroup/buildkit/cpu.max
EOF
chmod +x /usr/local/lib/andops/buildkit-exec-cpu-quota.sh

cat > /etc/systemd/system/buildkit-exec-cpu-quota.service <<EOF
[Unit]
Description=BuildKit executor 算力上限（/buildkit 子树，见 machine-standards.md §4.11）
After=buildkitd.service
Wants=buildkitd.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/lib/andops/buildkit-exec-cpu-quota.sh ${_quota_us}

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now buildkitd
systemctl restart buildkitd
sleep 3

systemctl is-active --quiet buildkitd || die "buildkitd 服务未运行"
# 算力上限自证（只读判定见 checks/check.sh，见 machine-standards.md §4.11）：unit + 执行器两层都要成立。
systemctl enable --now buildkit-exec-cpu-quota.service >/dev/null 2>&1 || true
q="$(systemctl show buildkitd -p CPUQuotaPerSecUSec 2>/dev/null | awk -F= '{print $2}')"
if [ -z "${q}" ] || [ "${q}" = "infinity" ]; then
    die "buildkitd CPUQuota 未生效（期望 ${BUILDKIT_CPU_QUOTA}）"
fi
q_exec="$(cat /sys/fs/cgroup/buildkit/cpu.max 2>/dev/null || true)"
[ "${q_exec}" = "${_quota_us} 100000" ] \
    || die "执行器 cgroup 上限未生效（/buildkit/cpu.max=${q_exec:-不可读}，期望 ${_quota_us} 100000）"
command -v buildctl >/dev/null || die "buildctl 未就绪"
log "[configure-buildkit] 完成：$(buildkitd --version 2>/dev/null | tr -d '\n' | head -c 40)"
