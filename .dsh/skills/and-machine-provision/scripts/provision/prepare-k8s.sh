#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/prepare-k8s
# @desc:      制品准备·k8s：下载 kubeadm/kubelet/kubectl 到缓存（只增不清）；把 k8s 核心镜像
#             （kubeadm 动态导出）+ 组件镜像（calico/ingress-nginx/local-path）seed 进本地
#             registry；缓存组件 manifest（configure-k8s 零下载读取）。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入。
# @type:      prepare（纯下载 + seed）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
ARCH="${ARCH:?缺 ARCH：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
IMAGE_REPOSITORY="${REGISTRY}"
K8S_IMAGE_MIRROR="${K8S_IMAGE_MIRROR:?缺 K8S_IMAGE_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
K8S_VERSION="${K8S_VERSION:?缺 K8S_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.k8s（由调用方注入）}"
CALICO_VERSION="${CALICO_VERSION:?缺 CALICO_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.calico（由调用方注入）}"
INGRESS_VERSION="${INGRESS_VERSION:?缺 INGRESS_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.ingress（由调用方注入）}"
LPP_VERSION="${LPP_VERSION:?缺 LPP_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.local_path_provisioner（由调用方注入）}"
GH_MIRROR="${GH_MIRROR:?缺 GH_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

command -v curl >/dev/null || die "缺少 curl"
mkdir -p "${CACHE_DIR}"

# ---- 下载 k8s 二进制 ----
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver url cachefile _instdir _instname <<< "${line}"
    case "${name}" in kubeadm|kubelet|kubectl) ;; *) continue ;; esac
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if [ -s "${dest}" ]; then log "已缓存 ${name}，跳过下载"; continue; fi
    if bl_satisfied "${name}"; then log "${name} 机器已具备，免下载"; continue; fi
    log "下载 ${name} ${ver} ..."
    am_dl "${u}" "${dest}" || die "prepare-k8s：${name} 下载失败（configure 段硬依赖缓存；[禁止] 静默降级）"
    chmod +x "${dest}"
done

# 本地 kubeadm（缓存优先，其次系统）用于导出镜像清单
if [ -n "$(ls "${CACHE_DIR}"/kubeadm-v* 2>/dev/null | head -1)" ]; then
    KUBEADM="$(ls "${CACHE_DIR}"/kubeadm-v* | head -1)"
elif command -v kubeadm >/dev/null 2>&1; then
    KUBEADM="kubeadm"
else
    die "无 kubeadm（缓存与系统均缺失）"
fi

seed_one() { # $1=拉取源 $2=本地目标(repo/tag)；本地落点 = <REGISTRY>/<target>
    local src="$1" target="$2" repo="${2%:*}" tag="${2##*:}"
    case "${src}" in registry.k8s.io/*) src="${K8S_IMAGE_MIRROR}/${src#registry.k8s.io/}" ;; esac
    if curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}"; then
        log "seed 已存在 ${target}，跳过"; return 0
    fi
    log "seed ${target}（拉取 ${src}）..."
    nerdctl pull "${src}"
    nerdctl tag "${src}" "${IMAGE_REPOSITORY}/${target}"
    nerdctl push "${IMAGE_REPOSITORY}/${target}"
}

# ---- seed k8s 核心镜像（tag 随版本自洽） ----
log "导出 k8s 核心镜像清单（kubeadm ${K8S_VERSION}）..."
for img in $("${KUBEADM}" config images list --kubernetes-version "${K8S_VERSION}"); do
    base="${img##*/}"
    seed_one "${img}" "${base}"
done

# ---- seed 组件镜像（KSM 属监控段；registry UI 属运行时人面向面 —— 均由各自 prepare 段落库）----
for line in "${DEPLOY_IMAGES[@]}"; do
    IFS='|' read -r src target <<< "${line}"
    case "${src}" in *kube-state-metrics*) continue ;; *joxit/docker-registry-ui*) continue ;; esac
    seed_one "${src}" "${target}"
done

# ---- 缓存组件 manifest（configure-k8s 零下载读取；缺则本段即 die，[禁止] 留给 configure） ----
mkdir -p "${CACHE_DIR}/manifests"
[ -s "${CACHE_DIR}/manifests/calico.yaml" ] || \
    am_dl "${GH_MIRROR}/https://raw.githubusercontent.com/projectcalico/calico/${CALICO_VERSION}/manifests/calico.yaml" "${CACHE_DIR}/manifests/calico.yaml" || die "prepare-k8s：calico manifest 未缓存（configure 段零下载读取；[禁止] 静默降级）"
[ -s "${CACHE_DIR}/manifests/ingress-nginx.yaml" ] || \
    am_dl "${GH_MIRROR}/https://raw.githubusercontent.com/kubernetes/ingress-nginx/${INGRESS_VERSION}/deploy/static/provider/baremetal/deploy.yaml" "${CACHE_DIR}/manifests/ingress-nginx.yaml" || die "prepare-k8s：ingress-nginx manifest 未缓存（configure 段零下载读取；[禁止] 静默降级）"
[ -s "${CACHE_DIR}/manifests/local-path-storage.yaml" ] || \
    am_dl "${GH_MIRROR}/https://raw.githubusercontent.com/rancher/local-path-provisioner/${LPP_VERSION}/deploy/local-path-storage.yaml" "${CACHE_DIR}/manifests/local-path-storage.yaml" || die "prepare-k8s：local-path manifest 未缓存（configure 段零下载读取；[禁止] 静默降级）"
log "[prepare-k8s] 组件 manifest：$(ls "${CACHE_DIR}/manifests" 2>/dev/null | wc -l) 个在缓存"

# ---- 验证 ----
n=0; total=0
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver _url cachefile _instdir _instname <<< "${line}"
    case "${name}" in kubeadm|kubelet|kubectl) ;; *) continue ;; esac
    total=$((total+1))
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    [ -s "${CACHE_DIR}/${cf}" ] && n=$((n+1))
done
log "[prepare-k8s] 缓存 k8s 二进制 ${n}/${total}"
[ "${n}" = "${total}" ] || log "[prepare-k8s] 警告：k8s 二进制缓存未齐（机器已具备者不影响供给）"
curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null || log "[prepare-k8s] 警告：registry 载体不可达（configure-runtime 会拉起）"
log "[prepare-k8s] 完成"
