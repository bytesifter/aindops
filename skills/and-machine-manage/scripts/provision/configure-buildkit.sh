#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/provision/configure-buildkit
# @desc:      配置·buildkit：从制品缓存安装 buildkitd/buildctl + systemd 服务（OCI worker，
#             复用 containerd；network.host / security.insecure entitlement）+ DNS 自愈（init 型幂等）。
#             零下载。目标侧 payload：由 provision.sh / repair.sh 经 am_pipe_payload 注入。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

BUILDKIT_VERSION="${BUILDKIT_VERSION:?缺 BUILDKIT_VERSION：见 norms/agents-defaults.yaml 的 machine.versions.buildkit（由调用方注入）}"
BUILDKITD_ADDR="${BUILDKITD_ADDR:?缺 BUILDKITD_ADDR：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"
# 算力容量策略（见 machine-standards.md §4.11）：值以机器声明面为准。
# 缺省权威在 norms/agents-defaults.yaml 的 machine.buildkit_cpu_quota（[禁止] 在此写死字面兜底）。
BUILDKIT_CPU_QUOTA="${BUILDKIT_CPU_QUOTA:?缺 BUILDKIT_CPU_QUOTA：见 norms/agents-defaults.yaml 的 machine.buildkit_cpu_quota（由调用方注入）}"
DNS_FALLBACK="${DNS_FALLBACK:?缺 DNS_FALLBACK：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DNS_PROBE_DOMAIN="${DNS_PROBE_DOMAIN:?缺 DNS_PROBE_DOMAIN：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY="${REGISTRY:-}"
[ "${PROXY_ENABLE:?缺 PROXY_ENABLE：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ] || PROXY=""
case "$(uname -m)" in x86_64) ARCH="amd64" ;; aarch64) ARCH="arm64" ;; *) die "不支持的架构 $(uname -m)" ;; esac
[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
[ -n "${REGISTRY}" ] || die "未设置 REGISTRY（构建期镜像本地化需要机器镜像源）"
command -v tar >/dev/null || die "缺少 tar"
command -v systemctl >/dev/null || die "缺少 systemd"
command -v docker >/dev/null 2>&1 && die "检测到 docker（要求单一 containerd 运行时；先做脏机器收敛）"
true

from_cache() { # $1=缓存文件名  $2=落盘目标（容错：同名制品可能以变体命名，如 buildkit 的点/杠）
    local src="${CACHE_DIR}/${1}" alt
    if [ ! -s "${src}" ]; then
        alt="$(ls "${CACHE_DIR}/${1%%[-_.]*}"*"${1##*.}" 2>/dev/null | head -1)"
        [ -n "${alt}" ] && src="${alt}"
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
ExecStart=/usr/local/bin/buildkitd --oci-worker=true --addr=${BUILDKITD_ADDR} --allow-insecure-entitlement network.host --allow-insecure-entitlement security.insecure
Restart=always
RestartSec=5
# 算力容量策略（自管理，见 machine-standards.md §4.7）：CPUQuota 作用于**整个 unit 子树**
# （含 buildkit 的 executor 子 cgroup），故不只是守护进程本身；值以机器声明面为准。
CPUQuota=${BUILDKIT_CPU_QUOTA}
Environment="HTTP_PROXY=${PROXY}" "HTTPS_PROXY=${PROXY}" "NO_PROXY=127.0.0.1,localhost,192.168.0.0/16,172.16.0.0/12,10.0.0.0/8"

[Install]
WantedBy=multi-user.target
EOF

# GC 策略（自管理）：写默认配置。rootful buildkitd 默认读 /etc/buildkit/buildkitd.toml。
# 上限 + 保留龄期（机器声明面可覆盖；缺省值见 norms/agents-defaults.yaml 的 machine 段）。
# [禁止] 直删 /var/lib/buildkit（daemon 独占 + 引用一致）；回收经组件 GC（buildctl prune）。
mkdir -p /etc/buildkit
cat > /etc/buildkit/buildkitd.toml <<EOF
# 由 and-machine-manage 写入：构建缓存自管理 GC 策略
[[worker.oci.gcpolicy]]
  maxUsedSpace = "${BUILDKIT_MAX_USED_SPACE:?缺 BUILDKIT_MAX_USED_SPACE：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"
  keepDuration = "${BUILDKIT_KEEP_DURATION:?缺 BUILDKIT_KEEP_DURATION：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"
  reservedSpace = "${BUILDKIT_RESERVED_SPACE:?缺 BUILDKIT_RESERVED_SPACE：见 norms/agents-defaults.yaml 的 machine 段（由调用方注入）}"

# 构建期镜像本地化：自建 registry 为 plain HTTP；buildkit 不读 containerd 的 certs.d
# （无 configPath），必须在此自行重申，否则构建期 FROM <REGISTRY>/… 会按 HTTPS 解析失败
[registry."${REGISTRY}"]
  http = true
EOF

systemctl daemon-reload
systemctl enable --now buildkitd
systemctl restart buildkitd
sleep 3

systemctl is-active --quiet buildkitd || die "buildkitd 服务未运行"
# 算力限额已生效（供给自证；只读判定见 checks/check.sh，见 machine-standards.md §4.7）
q="$(systemctl show buildkitd -p CPUQuotaPerSecUSec 2>/dev/null | awk -F= '{print $2}')"
if [ -z "${q}" ] || [ "${q}" = "infinity" ]; then
    die "buildkitd CPUQuota 未生效（期望 ${BUILDKIT_CPU_QUOTA}）"
fi
command -v buildctl >/dev/null || die "buildctl 未就绪"
log "[configure-buildkit] 完成：$(buildkitd --version 2>/dev/null | tr -d '\n' | head -c 40)"
