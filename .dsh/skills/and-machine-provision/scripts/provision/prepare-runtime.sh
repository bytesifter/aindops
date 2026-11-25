#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/prepare-runtime
# @desc:      制品准备·运行时：下载 containerd/runc/cni/nerdctl/crictl/age 二进制到
#             缓存目录（只增不清），并**最小引导**本地 registry（镜像 seed 的载体）。
#             本段只做"下载 + 最小引导"；系统运行时完整配置归 configure-runtime。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入（已前置 lib/baseline.env）。
# @type:      prepare（纯下载 + 最小引导）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
ARCH="${ARCH:?缺 ARCH：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
REGISTRY_IMAGE="${REGISTRY_IMAGE:?缺 REGISTRY_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine.registry_image（由调用方注入）}"
REGISTRY_UI="${REGISTRY_UI:-on}"
REGISTRY_DATA_DIR="${REGISTRY_DATA_DIR:?缺 REGISTRY_DATA_DIR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DOCKER_MIRROR="${DOCKER_MIRROR:?缺 DOCKER_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
CONTAINERD_ENDPOINT="${CONTAINERD_ENDPOINT:?缺 CONTAINERD_ENDPOINT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNTIME_ITEMS="containerd runc cni-plugins nerdctl crictl age"

command -v curl >/dev/null || die "缺少 curl（基础依赖未就绪）"
command -v tar  >/dev/null || die "缺少 tar"
mkdir -p "${CACHE_DIR}"
log "[prepare-runtime] 制品缓存目录：${CACHE_DIR}"

# 网络预处理：本段是第一个要出网的段，DNS 自愈[必须]在此先行（不能等到 configure 段）
netprep_heal_dns

# ---- 下载运行时二进制到缓存（只增不清） ----
found=0
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver url cachefile _instdir _instname <<< "${line}"
    case " ${RUNTIME_ITEMS} " in *" ${name} "*) ;; *) continue ;; esac
    found=1
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if [ -s "${dest}" ]; then
        rm -f "${dest}.part"
        log "已缓存 ${name}（${cf}），跳过下载"
        continue
    fi
    if bl_satisfied "${name}"; then
        log "${name} 机器已具备（$(command -v "${name}" 2>/dev/null || echo 就绪)），免下载"
        continue
    fi
    log "下载 ${name} ${ver} ..."
    am_dl "${u}" "${dest}" || die "prepare-runtime：${name} 下载失败（configure 段硬依赖缓存；[禁止] 静默降级）"
done
[ "${found}" = "1" ] || die "BIN_ARTIFACTS 无运行时条目"

# ---- 最小引导：containerd + nerdctl（registry 载体所需） ----
if ! { command -v containerd >/dev/null 2>&1 && command -v nerdctl >/dev/null 2>&1; }; then
    log "containerd/nerdctl 缺失，从缓存最小引导安装 ..."
    command -v nerdctl >/dev/null 2>&1 || {
        f="$(ls "${CACHE_DIR}"/nerdctl-*.tar.gz 2>/dev/null | head -1)"
        [ -n "${f}" ] || die "缓存无 nerdctl"
        tar -C /usr/local/bin -xzf "${f}" nerdctl
    }
    command -v containerd >/dev/null 2>&1 || {
        f="$(ls "${CACHE_DIR}"/containerd-*.tar.gz 2>/dev/null | head -1)"
        [ -n "${f}" ] || die "缓存无 containerd"
        tar -C /usr/local -xzf "${f}"
    }
    mkdir -p /etc/containerd
    containerd config default > /etc/containerd/config.toml
    sed -i 's|SystemdCgroup = false|SystemdCgroup = true|' /etc/containerd/config.toml
    sed -i 's|config_path = ""|config_path = "/etc/containerd/certs.d"|' /etc/containerd/config.toml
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
    systemctl daemon-reload
    systemctl enable --now containerd
    sock="${CONTAINERD_ENDPOINT#unix://}"
    for _ in $(seq 1 30); do [ -S "${sock}" ] && break; sleep 1; done
    [ -S "${sock}" ] || die "containerd socket 未就绪"
    log "containerd 最小引导完成"
else
    log "containerd/nerdctl 已就绪，复用"
fi

# ---- 拉起 registry 载体（已就绪则跳过；带等待循环，避免撞启动窗口） ----
_reg_up() { curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1; }
if ! _reg_up; then
    log "registry 未就绪，拉起 ${REGISTRY_IMAGE}（seed 载体）..."
    nerdctl image inspect "${REGISTRY_IMAGE}" >/dev/null 2>&1 \
        || nerdctl pull "${REGISTRY_IMAGE}" \
        || log "[prepare-runtime] 警告：${REGISTRY_IMAGE} 拉取失败（本地已有副本则忽略）"
    nerdctl rm -f registry-prep 2>/dev/null || true
    nerdctl run -d --name registry-prep --restart=no -p 5000:5000 \
        -e REGISTRY_STORAGE_DELETE_ENABLED=true \
        -v "${REGISTRY_DATA_DIR}:/var/lib/registry" "${REGISTRY_IMAGE}" \
        || die "registry 容器启动失败（见上）"
    for _ in $(seq 1 30); do _reg_up && break; sleep 2; done
    _reg_up || die "registry 载体拉起失败（http://127.0.0.1:5000/v2/）"
    log "registry 载体就绪"
else
    log "registry 载体就绪（已存在）"
fi

# ---- UI 镜像本地化（声明 REGISTRY_UI=on）----
# 与运行期镜像同源：本地名 = <REGISTRY>/<规范路径>，运行期 [禁止] 现拉公网（machine-standards §4.5）。
if [ "${REGISTRY_UI}" != "on" ]; then
    log "[prepare-runtime] REGISTRY_UI=off，跳过 UI 镜像本地化"
elif ui_entry="$(am_registry_ui_entry)"; then
    ui_src="${ui_entry%%|*}"; ui_tgt="${ui_entry#*|}"; ui_repo="${ui_tgt%:*}"; ui_tag="${ui_tgt##*:}"
    if curl -fsS -m 3 "http://127.0.0.1:5000/v2/${ui_repo}/tags/list" 2>/dev/null | grep -q "${ui_tag}"; then
        log "[prepare-runtime] UI 镜像已本地化（${ui_tgt}），跳过"
    else
        log "[prepare-runtime] 本地化 UI 镜像：${ui_src} -> ${REGISTRY}/${ui_tgt}"
        nerdctl pull "${ui_src}" \
            || die "UI 镜像拉取失败：${ui_src}（[禁止] 静默跳过；该机不可得请声明 REGISTRY_UI=off）"
        nerdctl tag "${ui_src}" "${REGISTRY}/${ui_tgt}"
        nerdctl push "${REGISTRY}/${ui_tgt}" \
            || die "UI 镜像推送本地 registry 失败：${REGISTRY}/${ui_tgt}"
    fi
else
    die "REGISTRY_UI=${REGISTRY_UI} 但基线清单未声明 registry UI 镜像（am_registry_ui_entry 无条目）"
fi

# ---- 验证 ----
n=0; total=0
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver _url cachefile _instdir _instname <<< "${line}"
    case " ${RUNTIME_ITEMS} " in *" ${name} "*) ;; *) continue ;; esac
    total=$((total+1))
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    [ -s "${CACHE_DIR}/${cf}" ] && n=$((n+1))
done
log "[prepare-runtime] 缓存二进制 ${n}/${total} 已就绪"
[ "${n}" = "${total}" ] || log "[prepare-runtime] 警告：缓存未齐（部分制品未入缓存；机器已具备者不影响供给）"
log "[prepare-runtime] 完成"
