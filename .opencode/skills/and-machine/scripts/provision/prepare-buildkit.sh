#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/prepare-buildkit
# @desc:      制品准备·buildkit：下载 buildkit tarball 到缓存目录（只增不清）。
#             安装与 systemd 配置归 configure-buildkit。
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
    [ "${name}" = "buildkit" ] || continue
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if [ -s "${dest}" ]; then log "[prepare-buildkit] 已缓存，跳过下载"; exit 0; fi
    if bl_satisfied buildkit; then log "[prepare-buildkit] buildkitd 机器已具备，免下载"; exit 0; fi
    log "[prepare-buildkit] 下载 buildkit ${ver} ..."
    am_dl "${u}" "${dest}" || { log "[prepare-buildkit] 警告：下载失败（机器已具备则可忽略）"; exit 0; }
    log "[prepare-buildkit] 完成（${dest}）"
    exit 0
done
log "[prepare-buildkit] 警告：BIN_ARTIFACTS 无 buildkit 条目"
exit 0
