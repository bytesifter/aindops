#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-runtime
# @desc:      配置·运行时：从制品缓存安装 containerd/nerdctl/crictl/runc/cni + age；
#             建本地 registry:2（端口发布，容器自启）；containerd certs.d
#             （本地 registry insecure + docker.io 加速）；宿主基线
#             自愈（/etc/hosts 回环 + 清理旧版遗留 registry 单元）——init 型幂等。
#             目标侧 payload：由 provision/repair 经 am_pipe_payload 注入（前置 baseline.env + teardown.lib.sh）。
# @type:      configure（纯配置，零下载；registry 引导镜像除外）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
REGISTRY_DATA_DIR="${REGISTRY_DATA_DIR:?缺 REGISTRY_DATA_DIR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY_PORT="${REGISTRY_PORT:?缺 REGISTRY_PORT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY_UI_PORT="${REGISTRY_UI_PORT:?缺 REGISTRY_UI_PORT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY_IMAGE="${REGISTRY_IMAGE:?缺 REGISTRY_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine.registry_image（由调用方注入）}"
REGISTRY_UI_IMAGE="${REGISTRY_UI_IMAGE:?缺 REGISTRY_UI_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine.registry_ui_image（由调用方注入）}"
REGISTRY_TITLE="${REGISTRY_TITLE:?缺 REGISTRY_TITLE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DOCKER_MIRROR="${DOCKER_MIRROR:?缺 DOCKER_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
K8S_VERSION="${K8S_VERSION:?缺 K8S_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.k8s（由调用方注入）}"
POD_SUBNET="${POD_SUBNET:?缺 POD_SUBNET：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
SERVICE_CIDR="${SERVICE_CIDR:?缺 SERVICE_CIDR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
CONTAINERD_ENDPOINT="${CONTAINERD_ENDPOINT:?缺 CONTAINERD_ENDPOINT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DEPLOY_KEY_PATH="${DEPLOY_KEY_PATH:?缺 DEPLOY_KEY_PATH：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
# 组件自证指标（消费者级归因来源，见 machine-standards.md §4.12）：仅回环。
# containerd 的指标监听**无鉴权**，[禁止] 暴露到网络；registry 的 debug 监听同理。
CONTAINERD_METRICS_ADDR="${CONTAINERD_METRICS_ADDR:?缺 CONTAINERD_METRICS_ADDR：见 norms/defaults/agents-defaults.yaml 的 machine.containerd_metrics_addr（由调用方注入）}"
REGISTRY_METRICS_PORT="${REGISTRY_METRICS_PORT:?缺 REGISTRY_METRICS_PORT：见 norms/defaults/agents-defaults.yaml 的 machine.registry_metrics_port（由调用方注入）}"
HAS_SECRETS="${HAS_SECRETS:-0}"
[ "${PROXY_ENABLE:?缺 PROXY_ENABLE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ] || PROXY=""
NO_PROXY_LIST="127.0.0.1,localhost,${NODE_IP},${SERVICE_CIDR},${POD_SUBNET}"

case "$(uname -m)" in x86_64) ARCH="amd64" ;; aarch64) ARCH="arm64" ;; *) die "不支持的架构 $(uname -m)" ;; esac
[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
for c in curl tar ss systemctl; do command -v "${c}" >/dev/null || die "缺少 ${c}"; done
command -v docker >/dev/null 2>&1 && die "检测到 docker（要求单一 containerd 运行时；先做脏机器收敛）"
true

# 缓存文件名（版本来自基线清单，单源）
cache_of() { # $1=组件名
    local line name ver cf
    for line in "${BIN_ARTIFACTS[@]}"; do
        IFS='|' read -r name ver _u cf _d _n <<< "${line}"
        [ "${name}" = "$1" ] || continue
        cf="${cf//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
        printf '%s' "${cf}"; return 0
    done
    return 1
}
from_cache() { # $1=缓存文件名  $2=落盘目标（容错：同名制品可能以变体命名）
    local src="${CACHE_DIR}/${1}" alt
    if [ ! -s "${src}" ]; then
        alt="$(ls "${CACHE_DIR}/${1%%[-_.]*}"*"${1##*.}" 2>/dev/null | head -1)"
        [ -n "${alt}" ] && src="${alt}"
    fi
    [ -s "${src}" ] || die "制品缓存缺少 ${1}（先执行 provision 的 prepare 段）"
    cp -f "${src}" "${2}"
}

# ---- 部署密钥校验（仅当本机存在该机器密钥文件时） ----
if [ "${HAS_SECRETS}" = "1" ]; then
    [ -e "${DEPLOY_KEY_PATH}" ] || die "部署私钥不存在：${DEPLOY_KEY_PATH}（机器密钥解密前置）"
    perm="$(stat -c '%a' "${DEPLOY_KEY_PATH}" 2>/dev/null || echo '?')"
    [ "${perm}" = "600" ] || die "${DEPLOY_KEY_PATH} 权限 = ${perm}（要求 600）"
    ssh-keygen -y -f "${DEPLOY_KEY_PATH}" >/dev/null 2>&1 || die "${DEPLOY_KEY_PATH} 无法解析为有效私钥"
    log "[configure-runtime] 部署密钥校验通过"
else
    log "[configure-runtime] 本机无该机器密钥文件，跳过部署密钥校验"
fi

# ---- 宿主基线：/etc/hosts 回环解析（幂等） ----
hosts=/etc/hosts
hn="$(hostname 2>/dev/null || echo localhost)"
[ -f "${hosts}" ] || : > "${hosts}"
need=0
grep -qE '^[[:space:]]*127\.0\.0\.1[[:space:]]+[^#]*\blocalhost\b' "${hosts}" || need=1
grep -qE '^[[:space:]]*::1[[:space:]]+[^#]*\blocalhost\b' "${hosts}" || need=1
grep -qE '^[[:space:]]*127\.0\.1\.1[[:space:]]' "${hosts}" || need=1
if [ "${need}" = "0" ]; then
    log "[configure-runtime] /etc/hosts 回环基线已就绪"
else
    [ -f "${hosts}.andops.bak" ] || cp -f "${hosts}" "${hosts}.andops.bak"
    grep -qE '^[[:space:]]*127\.0\.0\.1[[:space:]]+[^#]*\blocalhost\b' "${hosts}" || printf '127.0.0.1\tlocalhost\n' >> "${hosts}"
    grep -qE '^[[:space:]]*::1[[:space:]]+[^#]*\blocalhost\b' "${hosts}" || printf '::1\tlocalhost ip6-localhost ip6-loopback\n' >> "${hosts}"
    grep -qE '^[[:space:]]*127\.0\.1\.1[[:space:]]' "${hosts}" || printf '127.0.1.1\t%s\n' "${hn}" >> "${hosts}"
    log "[configure-runtime] 已补全 /etc/hosts 回环基线（备份 ${hosts}.andops.bak）"
fi

# ---- 清理旧版遗留 registry systemd 单元（幂等） ----
found=0
for u in registry.service registry-ui.service; do
    if [ -e "/etc/systemd/system/${u}" ]; then
        systemctl disable --now "${u}" >/dev/null 2>&1 || true
        rm -f "/etc/systemd/system/${u}"; found=1
    fi
done
if [ "${found}" = "1" ]; then systemctl daemon-reload; log "[configure-runtime] 已清理旧版 registry 单元"; fi

# ---- init 型幂等：停旧运行时（保留 registry 数据 = 镜像缓存） ----
# 失败安全网：`mt_stop_runtime` 之后、`systemctl enable --now containerd` 成功之前，
# 任何 `die` 都会让目标机**停在 containerd 已停**的状态（实测：CRI 段断言失败即如此，
# 机器随后连 registry 都起不来，需要人上去手动 start）。故停之前备份旧配置，
# 挂一个 EXIT 哨兵：未走到重启就把旧配置还原并拉起 containerd（[禁止] 让失败留下停机态）。
CONTAINERD_CFG="/etc/containerd/config.toml"
CONTAINERD_CFG_BAK="${CONTAINERD_CFG}.andops-bak"
RUNTIME_PENDING=0
if [ -f "${CONTAINERD_CFG}" ]; then cp -a "${CONTAINERD_CFG}" "${CONTAINERD_CFG_BAK}"; fi
runtime_failure_sentinel() {
    local rc=$?
    [ "${RUNTIME_PENDING:-0}" = "1" ] || return 0
    warn "[configure-runtime] 未走到运行时重启即退出（rc=${rc}）——还原旧配置并拉起 containerd，避免留下停机态"
    if [ -f "${CONTAINERD_CFG_BAK}" ]; then
        cp -a "${CONTAINERD_CFG_BAK}" "${CONTAINERD_CFG}"
    fi
    systemctl enable --now containerd >/dev/null 2>&1 || warn "[configure-runtime] 兜底拉起 containerd 失败，需人工介入"
    return 0
}
trap runtime_failure_sentinel EXIT
RUNTIME_PENDING=1
mt_stop_runtime

# ---- 从缓存安装运行时二进制 ----
if command -v containerd >/dev/null 2>&1 && command -v nerdctl >/dev/null 2>&1 \
    && command -v crictl >/dev/null 2>&1 && [ -x /usr/local/sbin/runc ]; then
    log "[configure-runtime] 运行时二进制已存在，跳过安装"
else
    log "[configure-runtime] 从缓存安装运行时二进制 ..."
    tmp="$(mktemp -d /root/andops-runtime.XXXXXX)"
    from_cache "$(cache_of containerd)" "${tmp}/containerd.tgz"; tar -C /usr/local -xzf "${tmp}/containerd.tgz"
    from_cache "$(cache_of runc)" "${tmp}/runc"; install -m 755 "${tmp}/runc" /usr/local/sbin/runc
    from_cache "$(cache_of cni-plugins)" "${tmp}/cni.tgz"; mkdir -p /opt/cni/bin; tar -C /opt/cni/bin -xzf "${tmp}/cni.tgz"
    from_cache "$(cache_of nerdctl)" "${tmp}/nerdctl.tgz"; tar -C /usr/local/bin -xzf "${tmp}/nerdctl.tgz" nerdctl
    from_cache "$(cache_of crictl)" "${tmp}/crictl.tgz"; tar -C /usr/local/bin -xzf "${tmp}/crictl.tgz"
    rm -rf "${tmp}"
fi

# ---- age（secrets 加密/解密） ----
if command -v age >/dev/null 2>&1 && command -v age-keygen >/dev/null 2>&1; then
    log "[configure-runtime] age 已存在，跳过安装"
else
    tmp="$(mktemp -d /root/andops-age.XXXXXX)"
    from_cache "$(cache_of age)" "${tmp}/age.tgz"
    tar -xzf "${tmp}/age.tgz" -C "${tmp}"
    install -m 0755 "${tmp}/age/age" /usr/local/bin/age
    install -m 0755 "${tmp}/age/age-keygen" /usr/local/bin/age-keygen
    rm -rf "${tmp}"
fi

# ---- containerd 配置 + certs.d ----
mkdir -p /etc/containerd
containerd config default > /etc/containerd/config.toml
sed -i 's|SystemdCgroup = false|SystemdCgroup = true|' /etc/containerd/config.toml
sed -i 's|config_path = ""|config_path = "/etc/containerd/certs.d"|' /etc/containerd/config.toml
# 宿主基线 §4.15：CRI 段关闭 AppArmor 约束——覆盖**全部 k8s 工作负载**（含共享机租户）。
# 用 awk **只在 CRI 段内**替换，[禁止] 全局 sed（其它段可能有同名键，且会把值改到错误位置；
# 与下方 [metrics] 段的限段处理同形）。与 nerdctl 的 --security-opt 是两条覆盖面，均不可省。
# 段头匹配 [必须] 容忍前导空白：`containerd config default` 输出里**只有顶层表在行首**，
# 嵌套子表（含 CRI 段）带 2 空格缩进（TOML 合法）。按 `^\[` 匹配会一条都改不到，
# 随后取值断言必失败（实测 115 / containerd v1.7.35：`  [plugins."io.containerd.grpc.v1.cri"]`）。
awk '
    /^[[:space:]]*\[/ {
        incri = ($0 ~ /^[[:space:]]*\[plugins\."io\.containerd\.grpc\.v1\.cri"\][[:space:]]*$/)
        print; next
    }
    incri && /^[[:space:]]*disable_apparmor[[:space:]]*=/ { sub(/=.*/, "= true"); print; next }
    { print }
' /etc/containerd/config.toml > /etc/containerd/config.toml.new \
    && mv -f /etc/containerd/config.toml.new /etc/containerd/config.toml
sed -n '/^[[:space:]]*\[plugins\."io\.containerd\.grpc\.v1\.cri"\][[:space:]]*$/,/^[[:space:]]*\[/p' \
    /etc/containerd/config.toml \
    | grep -q '^[[:space:]]*disable_apparmor[[:space:]]*=[[:space:]]*true' \
    || die "containerd CRI 段 disable_apparmor 未置 true（见 machine-standards.md §4.15）"
# CRI 沙箱镜像本地化：containerd 默认 sandbox_image 指向公网 registry.k8s.io/pause，
# 改指向本地 registry（本地名 <REGISTRY>/<规范路径>），tag 与 kubeadm 清单对齐
# （否则「镜像已在本地」仍会运行期去公网现拉）。
SANDBOX_VERSION="${SANDBOX_VERSION:-}"
if [ -z "${SANDBOX_VERSION}" ]; then
    # 优先用 kubeadm 清单（缓存优先，回退系统 kubeadm）确定 pause tag
    kubeadm_cached="$(ls "${CACHE_DIR}"/kubeadm-v* 2>/dev/null | head -1 || true)"
    kubeadm_bin=""
    if [ -n "${kubeadm_cached}" ] && [ -x "${kubeadm_cached}" ]; then
        kubeadm_bin="${kubeadm_cached}"
    elif command -v kubeadm >/dev/null 2>&1; then
        kubeadm_bin="$(command -v kubeadm)"
    fi
    if [ -n "${kubeadm_bin}" ]; then
        SANDBOX_VERSION="$("${kubeadm_bin}" config images list --kubernetes-version "${K8S_VERSION}" 2>/dev/null | sed -n 's|.*/pause:||p' | head -1 || true)"
    fi
fi
if [ -z "${SANDBOX_VERSION}" ]; then
    # 回退取本地 registry 已 seed 的 pause tag（registry 可能刚起，重试）
    for _ in 1 2 3 4 5; do
        SANDBOX_VERSION="$(curl -fsS -m 3 "http://127.0.0.1:5000/v2/pause/tags/list" 2>/dev/null | sed -n 's/.*"tags":\["\([^"]*\)".*/\1/p' | head -1 || true)"
        [ -n "${SANDBOX_VERSION}" ] && break
        sleep 2
    done
fi
[ -n "${SANDBOX_VERSION}" ] || die "无法确定 pause tag（kubeadm 清单与本地 registry 均不可用）；[禁止] 猜测以默认值"
sed -i "s|^\([[:space:]]*sandbox_image[[:space:]]*=[[:space:]]*\).*|\1\"${REGISTRY}/pause:${SANDBOX_VERSION}\"|" /etc/containerd/config.toml
grep -q "sandbox_image = \"${REGISTRY}/pause:${SANDBOX_VERSION}\"" /etc/containerd/config.toml \
    || die "containerd sandbox_image 未指向本地 registry（${REGISTRY}/pause:${SANDBOX_VERSION}）"
# 组件自证指标（消费者级归因来源，见 machine-standards.md §4.12）：default 配置的
# [metrics] address 为空 => 不监听。置为回环；该监听**无鉴权**，[禁止] 暴露到网络。
# 用 awk **只在 [metrics] 段内**替换，避免误伤其它段的同名 address 键（sed 的地址范围在同段时会失配）。
awk -v a="${CONTAINERD_METRICS_ADDR}" '
    /^\[metrics\]/ { inm = 1; print; next }
    /^\[/          { inm = 0 }
    inm && /^[[:space:]]*address[[:space:]]*=/ { sub(/=.*/, "= \"" a "\""); print; next }
    { print }
' /etc/containerd/config.toml > /etc/containerd/config.toml.new \
    && mv -f /etc/containerd/config.toml.new /etc/containerd/config.toml
grep -q '^\[metrics\]' /etc/containerd/config.toml \
    || die "containerd 配置无 [metrics] 段（版本不符？无法开启消费者级指标）"
awk '/^\[metrics\]/{f=1} f && /^[[:space:]]*address/{print; exit}' /etc/containerd/config.toml \
    | grep -q "${CONTAINERD_METRICS_ADDR}" \
    || die "containerd [metrics] address 未指向 ${CONTAINERD_METRICS_ADDR}"
mkdir -p "/etc/containerd/certs.d/${REGISTRY}"
cat > "/etc/containerd/certs.d/${REGISTRY}/hosts.toml" <<EOF
server = "http://${REGISTRY}"

[host."http://${REGISTRY}"]
  capabilities = ["pull", "resolve", "push"]
  skip_verify = true
EOF
mkdir -p "/etc/containerd/certs.d/docker.io"
cat > "/etc/containerd/certs.d/docker.io/hosts.toml" <<EOF
server = "https://registry-1.docker.io"

[host."${DOCKER_MIRROR}"]
  capabilities = ["pull", "resolve"]
EOF
if [ -n "${PROXY}" ]; then
    mkdir -p /etc/systemd/system/containerd.service.d
    cat > /etc/systemd/system/containerd.service.d/proxy.conf <<EOF
[Service]
Environment="HTTP_PROXY=${PROXY}" "HTTPS_PROXY=${PROXY}" "NO_PROXY=${NO_PROXY_LIST}"
EOF
else
    rm -f /etc/systemd/system/containerd.service.d/proxy.conf
fi

# ---- containerd systemd 服务 ----
cat > /etc/systemd/system/containerd.service <<'EOF'
[Unit]
Description=containerd container runtime
Documentation=https://containerd.io
After=network.target local-fs.target

[Service]
ExecStartPre=-/sbin/modprobe overlay
ExecStart=/usr/local/bin/containerd
Restart=always
RestartSec=5
Delegate=yes
KillMode=process
LimitNOFILE=1048576

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now containerd
sock="${CONTAINERD_ENDPOINT#unix://}"
for _ in $(seq 1 30); do [ -S "${sock}" ] && break; sleep 1; done
[ -S "${sock}" ] || die "containerd socket 未就绪（${sock}）"
# 运行时已重新起来 → 关掉失败哨兵（此后失败不再需要还原配置），并清掉备份
RUNTIME_PENDING=0
rm -f "${CONTAINERD_CFG_BAK}"

# ---- registry:2（端口发布）；带等待循环 + 显式报错 ----
# 注：registry UI（人面向浏览器面）不在此段——归独立能力单元 ensure-registry-ui
# （同源代理构造 + 判定 + 条件播报）。
log "[configure-runtime] 启动本地 registry ${REGISTRY} ..."
_reg_up() { curl -fsS -m 3 "http://127.0.0.1:${REGISTRY_PORT}/v2/" >/dev/null 2>&1; }
nerdctl rm -f registry registry-ui registry-prep 2>/dev/null || true
nerdctl image inspect "${REGISTRY_IMAGE}" >/dev/null 2>&1 \
    || nerdctl pull "${REGISTRY_IMAGE}" \
    || log "[configure-runtime] 警告：${REGISTRY_IMAGE} 拉取失败（本地已有副本则忽略）"
# registry 制品自证指标（debug: prometheus）。镜像内 default 配置**无 debug 段**，
# 故以挂载配置文件补齐（保留原 log/storage/http/health 四段与既有 env 覆盖语义）；
# debug 监听仅回环暴露（宿主 127.0.0.1:${REGISTRY_METRICS_PORT}）。
REGISTRY_CONF_DIR="/etc/andops/registry"
mkdir -p "${REGISTRY_CONF_DIR}"
cat > "${REGISTRY_CONF_DIR}/config.yml" <<'EOF'
version: 0.1
log:
  fields:
    service: registry
storage:
  cache:
    blobdescriptor: inmemory
  filesystem:
    rootdirectory: /var/lib/registry
http:
  addr: :5000
  headers:
    X-Content-Type-Options: [nosniff]
  # debug/prometheus 是 http 的子段（官方 schema）；[禁止] 写成顶层 debug：
  # registry 对未知顶层键静默忽略，表现为"容器正常起、但 debug 端口无监听"。
  debug:
    addr: 0.0.0.0:5001
    prometheus:
      enabled: true
      path: /metrics
health:
  storagedriver:
    enabled: true
    interval: 10s
    threshold: 3
EOF
nerdctl run -d --name registry --hostname registry --restart=always \
    --security-opt apparmor=unconfined \
    -p "${REGISTRY_PORT}:5000" -p "127.0.0.1:${REGISTRY_METRICS_PORT}:5001" \
    -e REGISTRY_STORAGE_DELETE_ENABLED=true \
    -v "${REGISTRY_DATA_DIR}:/var/lib/registry" \
    -v "${REGISTRY_CONF_DIR}/config.yml:/etc/docker/registry/config.yml:ro" \
    "${REGISTRY_IMAGE}" \
    || die "registry 容器启动失败（见上）"
for _ in $(seq 1 30); do _reg_up && break; sleep 2; done
_reg_up || die "registry API 未就绪（http://${REGISTRY}/v2/）"
_reg_metrics() { curl -fsS -m 3 "http://127.0.0.1:${REGISTRY_METRICS_PORT}/metrics" >/dev/null 2>&1; }
for _ in $(seq 1 15); do _reg_metrics && break; sleep 2; done
_reg_metrics || die "registry 指标端点不可达（127.0.0.1:${REGISTRY_METRICS_PORT}/metrics；检查 debug.prometheus 配置）"

# ---- 验证 ----
systemctl is-active --quiet containerd || die "containerd 未运行"
nerdctl ps 2>/dev/null | grep -q registry || die "registry 容器不在运行"
curl -fsS -o /dev/null "http://${REGISTRY}/v2/" || die "registry API 不可达"
command -v age >/dev/null 2>&1 || die "age 未就绪"
log "[configure-runtime] 完成：http://${REGISTRY}/v2/"
