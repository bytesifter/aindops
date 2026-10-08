#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/prepare-base-images
# @desc:      制品准备·构建基础镜像：把构建依赖的基础镜像（python/golang/alpine/bun/nginx）
#             seed 进本地 registry，使项目 build 阶段 FROM 命中本地库、不依赖外网镜像源。
#             ★ 基线清单归机器面（见 design D14 的 gamma 结论）：本 skill 仅 andops 安装，
#               非-andops 项目无法把自己的基础镜像清单传进来，故由机器主人维护。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入。
# @type:      prepare（纯 seed）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"

command -v nerdctl >/dev/null 2>&1 || die "缺少 nerdctl（先 prepare-runtime / configure-runtime）"
curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1 || die "registry 载体不可达（先 prepare-runtime）"
[ "${#BASE_IMAGES[@]}" -gt 0 ] || die "BASE_IMAGES 为空"

for line in "${BASE_IMAGES[@]}"; do
    IFS='|' read -r src localname <<< "${line}"
    target="${REGISTRY}/${localname}"
    repo="${localname%:*}"; tag="${localname##*:}"
    if curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}"; then
        log "基础镜像已存在 ${target}，跳过"
        continue
    fi
    log "seed 基础镜像 ${localname}（拉取 ${src}）..."
    if timeout 120 nerdctl pull "${src}"; then
        nerdctl tag "${src}" "${target}"
        nerdctl push "${target}"
    else
        log "[prepare-base-images] 警告：${localname} 拉取失败（网络受限；构建期可再补）"
    fi
done

# ---- 验证 ----
n=0; total="${#BASE_IMAGES[@]}"
for line in "${BASE_IMAGES[@]}"; do
    IFS='|' read -r _src localname <<< "${line}"
    repo="${localname%:*}"; tag="${localname##*:}"
    curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}" && n=$((n+1))
done
log "[prepare-base-images] 构建基础镜像 ${n}/${total} 已 seed"
[ "${n}" = "${total}" ] || log "[prepare-base-images] 警告：基础镜像未全部 seed（网络受限时属预期；构建期可再补）"
log "[prepare-base-images] 完成"
