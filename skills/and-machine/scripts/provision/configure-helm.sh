#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/configure-helm
# @desc:      配置·helm：从制品缓存安装 helm client（版本锁定，init 型幂等）。零下载。
#             目标侧 payload：由 provision.sh / repair.sh 经 am_pipe_payload 注入。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

HELM_VERSION="${HELM_VERSION:-v4.3.0}"
case "$(uname -m)" in x86_64) ARCH="amd64" ;; aarch64) ARCH="arm64" ;; *) die "不支持的架构 $(uname -m)" ;; esac
[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
command -v tar >/dev/null || die "缺少 tar"

from_cache() { # $1=缓存文件名  $2=落盘目标（容错：同名制品可能以变体命名）
    local src="${CACHE_DIR}/${1}" alt
    if [ ! -s "${src}" ]; then
        alt="$(ls "${CACHE_DIR}/${1%%[-_.]*}"*"${1##*.}" 2>/dev/null | head -1)"
        [ -n "${alt}" ] && src="${alt}"
    fi
    [ -s "${src}" ] || die "制品缓存缺少 ${1}（先执行 provision 的 prepare 段）"
    cp -f "${src}" "${2}"
}

if command -v helm >/dev/null 2>&1; then
    log "[configure-helm] 已装 helm $(helm version --short 2>/dev/null)，收敛到 ${HELM_VERSION}"
fi
tmp="$(mktemp -d /root/andops-helm.XXXXXX)"
tarball="helm-${HELM_VERSION}-linux-${ARCH}.tar.gz"
log "[configure-helm] 从缓存安装 helm ${HELM_VERSION} ..."
from_cache "${tarball}" "${tmp}/${tarball}"
tar -C "${tmp}" -xzf "${tmp}/${tarball}"
install -m 755 "${tmp}/linux-${ARCH}/helm" /usr/local/bin/helm
rm -rf "${tmp}"

helm version --short >/dev/null 2>&1 || die "helm 不可用"
log "[configure-helm] 完成：$(helm version --short)"
