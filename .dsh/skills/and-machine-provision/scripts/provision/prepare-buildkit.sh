#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/prepare-buildkit
# @desc:      制品准备·buildkit：下载 buildkit tarball 到缓存目录（只增不清）。
#             安装与 systemd 配置归 configure-buildkit。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入。
# @type:      prepare（纯下载）
# ================================================================
set -euo pipefail

ARCH="${ARCH:?缺 ARCH：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
command -v curl >/dev/null || die "缺少 curl"
command -v tar  >/dev/null || die "缺少 tar"
mkdir -p "${CACHE_DIR}"

for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver url cachefile _instdir _instname <<< "${line}"
    [ "${name}" = "buildkit" ] || continue
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if bl_cache_has "${cf}"; then log "[prepare-buildkit] 已缓存，跳过下载"; exit 0; fi
    log "[prepare-buildkit] 下载 buildkit ${ver} ..."
    am_dl "${u}" "${dest}" || die "prepare-buildkit：buildkit 下载失败（configure 段硬依赖缓存；[禁止] 静默降级）"
    log "[prepare-buildkit] 完成（${dest}）"
    exit 0
done
die "BIN_ARTIFACTS 无 buildkit 条目（清单是版本单一来源）"
