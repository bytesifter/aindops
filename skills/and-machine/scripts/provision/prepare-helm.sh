#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/prepare-helm
# @desc:      制品准备·helm：下载 helm tarball 到缓存目录（只增不清）。
#             安装归 configure-helm（从缓存解包，零下载）。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入。
# @type:      prepare（纯下载）
# ================================================================
set -euo pipefail

ARCH="${ARCH:-amd64}"
command -v curl >/dev/null || die "缺少 curl"
command -v tar  >/dev/null || die "缺少 tar"
mkdir -p "${CACHE_DIR}"

for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver url cachefile _instdir _instname <<< "${line}"
    [ "${name}" = "helm" ] || continue
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if [ -s "${dest}" ]; then log "[prepare-helm] 已缓存，跳过下载"; exit 0; fi
    if bl_satisfied helm; then log "[prepare-helm] helm 机器已具备，免下载"; exit 0; fi
    log "[prepare-helm] 下载 helm ${ver} ..."
    am_dl "${u}" "${dest}" || { log "[prepare-helm] 警告：下载失败（机器已具备则可忽略）"; exit 0; }
    log "[prepare-helm] 完成（${dest}）"
    exit 0
done
log "[prepare-helm] 警告：BIN_ARTIFACTS 无 helm 条目"
exit 0
