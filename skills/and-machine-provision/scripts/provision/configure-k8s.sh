#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-k8s
# @desc:      配置·k8s：从制品缓存安装 kubeadm/kubelet/kubectl，用本地 registry 作为唯一
#             镜像源初始化 kubeadm 单节点集群（calico CNI + ingress-nginx hostNetwork +
#             local-path 动态卷，并将 local-path 设为默认 StorageClass）——init 型幂等，零下载。
#             目标侧 payload：由 provision/repair 经 am_pipe_payload 注入。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
IMAGE_REPOSITORY="${REGISTRY}"
K8S_VERSION="${K8S_VERSION:?缺 K8S_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.k8s（由调用方注入）}"
CALICO_VERSION="${CALICO_VERSION:?缺 CALICO_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.calico（由调用方注入）}"
INGRESS_CONTROLLER_TAG="${INGRESS_CONTROLLER_TAG:?缺 INGRESS_CONTROLLER_TAG：见 norms/defaults/agents-defaults.yaml 的 machine.versions.ingress_controller（由调用方注入）}"
INGRESS_WEBHOOK_TAG="${INGRESS_WEBHOOK_TAG:?缺 INGRESS_WEBHOOK_TAG：见 norms/defaults/agents-defaults.yaml 的 machine.versions.ingress_webhook（由调用方注入）}"
LPP_VERSION="${LPP_VERSION:?缺 LPP_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.local_path_provisioner（由调用方注入）}"
K8S_IMAGE_MIRROR="${K8S_IMAGE_MIRROR:?缺 K8S_IMAGE_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
POD_SUBNET="${POD_SUBNET:?缺 POD_SUBNET：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
SERVICE_CIDR="${SERVICE_CIDR:?缺 SERVICE_CIDR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
CONTAINERD_ENDPOINT="${CONTAINERD_ENDPOINT:?缺 CONTAINERD_ENDPOINT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
STORAGE_CLASS="${STORAGE_CLASS:?缺 STORAGE_CLASS：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
INGRESS_ROLLOUT_TIMEOUT="${INGRESS_ROLLOUT_TIMEOUT:?缺 INGRESS_ROLLOUT_TIMEOUT：见 norms/defaults/agents-defaults.yaml 的 machine.ingress_rollout_timeout（由调用方注入）}"
STAGE_DIR="/root/andops-k8s"
[ "${PROXY_ENABLE:?缺 PROXY_ENABLE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ] || PROXY=""

case "$(uname -m)" in x86_64) ARCH="amd64" ;; aarch64) ARCH="arm64" ;; *) die "不支持的架构 $(uname -m)" ;; esac
[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
command -v nerdctl >/dev/null || die "缺少 nerdctl（先跑 configure-runtime）"
systemctl is-active --quiet containerd || die "containerd 未运行（先跑 configure-runtime）"
curl -fsS -o /dev/null "http://${REGISTRY}/v2/" || die "本地 registry 不可达（先跑 configure-runtime）"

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

# ---- init 型幂等：已有集群则 reset 后重建（registry 数据不动） ----
mt_reset_k8s
mkdir -p "${STAGE_DIR}"

# ---- 安装 k8s 二进制（版本一致则跳过） ----
if command -v kubeadm >/dev/null 2>&1 && [ "$(kubeadm version -o short 2>/dev/null)" = "${K8S_VERSION}" ] \
    && command -v kubectl >/dev/null 2>&1; then
    log "[configure-k8s] kubeadm/kubelet/kubectl 已存在（${K8S_VERSION}），跳过安装"
else
    log "[configure-k8s] 从缓存安装 kubeadm/kubelet/kubectl（${K8S_VERSION}）..."
    from_cache "$(cache_of kubeadm)" "${STAGE_DIR}/kubeadm"
    from_cache "$(cache_of kubelet)" "${STAGE_DIR}/kubelet"
    from_cache "$(cache_of kubectl)" "${STAGE_DIR}/kubectl"
    install -m 755 "${STAGE_DIR}/kubeadm" /usr/local/bin/kubeadm
    install -m 755 "${STAGE_DIR}/kubelet" /usr/local/bin/kubelet
    install -m 755 "${STAGE_DIR}/kubectl" /usr/local/bin/kubectl
fi

# ---- 校验本地库已 seed 核心/组件镜像（prepare-k8s 完成；configure 零下载） ----
missing=0
for img in $(kubeadm config images list --kubernetes-version "${K8S_VERSION}"); do
    base="${img##*/}"; tag="${base##*:}"; repo="${base%%:*}"
    curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}" \
        || { log "[configure-k8s]  本地库缺 ${base}"; missing=1; }
done
for spec in "calico/cni:${CALICO_VERSION}" "calico/node:${CALICO_VERSION}" "calico/kube-controllers:${CALICO_VERSION}" \
            "ingress-nginx/controller:${INGRESS_CONTROLLER_TAG}" "ingress-nginx/kube-webhook-certgen:${INGRESS_WEBHOOK_TAG}" \
            "rancher/local-path-provisioner:${LPP_VERSION}"; do
    repo="${spec%:*}"; tag="${spec##*:}"
    curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}" \
        || { log "[configure-k8s]  本地库缺组件镜像 ${spec}"; missing=1; }
done
[ "${missing}" = "0" ] || die "本地库缺镜像（prepare 未完成）"

# ---- kubeadm init ----
log "[configure-k8s] kubeadm init（单节点，Pod ${POD_SUBNET} / Service ${SERVICE_CIDR}）..."
cat > "${STAGE_DIR}/kubeadm-config.yaml" <<EOF
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
localAPIEndpoint:
  advertiseAddress: ${NODE_IP}
nodeRegistration:
  criSocket: ${CONTAINERD_ENDPOINT}
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: ${K8S_VERSION}
imageRepository: ${IMAGE_REPOSITORY}
networking:
  podSubnet: ${POD_SUBNET}
  serviceSubnet: ${SERVICE_CIDR}
EOF
kubeadm init --config "${STAGE_DIR}/kubeadm-config.yaml"

mkdir -p /root/.kube
cp -f /etc/kubernetes/admin.conf /root/.kube/config
kubectl taint nodes --all node-role.kubernetes.io/control-plane- 2>/dev/null || true

# 自启保证：kubeadm init【不会】enable kubelet（会给出 warning）——显式 enable，
# 否则重启后 kubelet 不自起 → 集群不自恢复（见 5.1 的"重启后自动恢复"）
systemctl enable kubelet >/dev/null 2>&1 || log "[configure-k8s] 警告：kubelet enable 失败"

log "[configure-k8s] 等待 apiserver 就绪 ..."
ok=0
for _ in $(seq 1 60); do
    if kubectl get --raw='/readyz' >/dev/null 2>&1; then ok=1; break; fi
    sleep 2
done
[ "${ok}" = "1" ] || die "apiserver 未在 120s 内就绪"

# ---- 组件清单（镜像改写为本地库；经 kubectl apply） ----
log "[configure-k8s] 部署 calico / ingress-nginx / local-path-provisioner ..."
from_cache "manifests/calico.yaml" "${STAGE_DIR}/calico.yaml"
sed -i "s|docker.io/|${IMAGE_REPOSITORY}/|g; s|quay.io/|${IMAGE_REPOSITORY}/|g" "${STAGE_DIR}/calico.yaml"
kubectl apply -f "${STAGE_DIR}/calico.yaml"

from_cache "manifests/ingress-nginx.yaml" "${STAGE_DIR}/ingress-nginx.yaml"
sed -i "s|registry.k8s.io/|${IMAGE_REPOSITORY}/|g" "${STAGE_DIR}/ingress-nginx.yaml"
sed -i 's|@sha256:[a-f0-9]\{64\}||g' "${STAGE_DIR}/ingress-nginx.yaml"
kubectl apply -f "${STAGE_DIR}/ingress-nginx.yaml"
# ingress 五项显式面（规定见 machine-standards.md §4.15）：本仓只覆盖这五处，
# [禁止] 接管整份上游清单（上游版本推进时由 owner 决定差异，不由本段暗改）。
# 用 --patch-file 而非 inline JSON：inline 在部分环境随机报 `invalid JSON patch`（已实测）。
# 该文件随 STAGE_DIR 一并清理（见末段）。securityContext 取 **pod 级**，避免绑定容器名。
cat > "${STAGE_DIR}/ingress-controller-patch.yaml" <<'EOF'
spec:
  template:
    spec:
      hostNetwork: true
      dnsPolicy: ClusterFirstWithHostNet
      securityContext:
        appArmorProfile:
          type: Unconfined
EOF
kubectl patch deployment ingress-nginx-controller -n ingress-nginx \
    --patch-file "${STAGE_DIR}/ingress-controller-patch.yaml"
# rollout [必须] 失败即 die（[禁止] `|| log` 静默降级）：升级失败被吞掉，等于把「就绪」判给一个没起来的控制器。
# 更新语义：单副本 + hostNetwork ⇒ 同一节点只能一个实例 ⇒ maxSurge 用不上 ⇒ 更新必然是
# Recreate 语义，断服窗口 ≈ terminationGracePeriodSeconds(300s)；故超时 [必须] >= 优雅期 + 调度余量。
kubectl rollout status deployment/ingress-nginx-controller -n ingress-nginx \
    --timeout="${INGRESS_ROLLOUT_TIMEOUT}s" \
    || die "ingress-nginx rollout 未在 ${INGRESS_ROLLOUT_TIMEOUT}s 内完成（单副本 + hostNetwork ⇒ Recreate 语义，断服窗口≈优雅期 300s）"

from_cache "manifests/local-path-storage.yaml" "${STAGE_DIR}/local-path-storage.yaml"
sed -i "s|docker.io/rancher/local-path-provisioner:${LPP_VERSION}|${IMAGE_REPOSITORY}/rancher/local-path-provisioner:${LPP_VERSION}|g" "${STAGE_DIR}/local-path-storage.yaml"
kubectl apply -f "${STAGE_DIR}/local-path-storage.yaml"
kubectl annotate storageclass "${STORAGE_CLASS}" storageclass.kubernetes.io/is-default-class=true --overwrite >/dev/null

# ---- 验证 ----
kubectl get nodes 2>/dev/null | grep -q Ready || die "节点未 Ready"
kubectl get sc 2>/dev/null | grep -q "${STORAGE_CLASS}" || die "${STORAGE_CLASS} StorageClass 缺失"
# 供给卫生：清理本段暂存（用完即弃；对齐 configure-buildkit / configure-helm / configure-runtime）
rm -rf "${STAGE_DIR}"
log "[configure-k8s] 完成（节点 Ready / 默认 StorageClass ${STORAGE_CLASS}）"
