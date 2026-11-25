#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/prepare-runner-images
# @desc:      共享测试 runner 镜像供给（测试基础设施平台件；非应用制品）：
#             以 buildkit 构建基座（python / node / go）+ 测试工具链（pytest / vitest /
#             go test / bash / ssh / git）的 runner 镜像，推送本地 registry，供各项目测试 Job
#             作执行载体。应用 [禁止] FROM 本镜像 / 进任何项目镜像清单
#             （machine-standards.md §4.14）。供给期构建一次，非测试路径。
#             幂等：本地 registry 已含同 tag 即跳过。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入（已前置
#             lib/baseline.env）；Dockerfile 内嵌 heredoc（payload 自包含，目标机
#             无仓库文件），构建上下文为空目录（无 COPY）。
# @type:      prepare（构建 + 推送）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
RUNNER_PYTHON_BASE="${RUNNER_PYTHON_BASE:?缺 RUNNER_PYTHON_BASE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNNER_NODE_BASE="${RUNNER_NODE_BASE:?缺 RUNNER_NODE_BASE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNNER_GO_BASE="${RUNNER_GO_BASE:?缺 RUNNER_GO_BASE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNNER_PYTHON_IMAGE="${RUNNER_PYTHON_IMAGE:?缺 RUNNER_PYTHON_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNNER_NODE_IMAGE="${RUNNER_NODE_IMAGE:?缺 RUNNER_NODE_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
RUNNER_GO_IMAGE="${RUNNER_GO_IMAGE:?缺 RUNNER_GO_IMAGE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

command -v nerdctl >/dev/null 2>&1 || die "缺少 nerdctl（ensure-runtime 未就绪？）"
systemctl is-active --quiet buildkitd 2>/dev/null || die "buildkitd 未运行（ensure-buildkit 未就绪？）"
curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1 || die "registry 不可达（ensure-artifacts 未就绪？）"

in_catalog() { # $1=repo  $2=tag
    curl -fsS -m 5 "http://127.0.0.1:5000/v2/$1/tags/list" 2>/dev/null | grep -q "\"$2\""
}

build_runner() { # $1=base 引用  $2=本地引用(repo:tag)  $3=Dockerfile 文本
    local base="$1" ref="$2" df="$3"
    local repo="${ref%%:*}" tag="${ref##*:}" local_ref="${REGISTRY}/${ref}"
    if in_catalog "${repo}" "${tag}"; then
        log "[prepare-runner-images] 已就绪（${local_ref}），跳过"
        return 0
    fi
    # 基座先行转存本地 registry，构建只认本地源：buildkitd 解析 FROM 既不走 containerd
    # 镜像源也不读 certs.d（configure-buildkit.sh 仅对 <REGISTRY> 开 http=true），
    # 裸 docker.io 引用会直连公网解析失败（spec 场景「预热 SHALL NOT 访问公网镜像源」）。
    local base_local
    case "${base}" in
        */*) base_local="${REGISTRY}/${base}" ;;
        *)   base_local="${REGISTRY}/library/${base}" ;;
    esac
    if ! nerdctl image inspect "${base_local}" >/dev/null 2>&1; then
        if ! nerdctl image inspect "${base}" >/dev/null 2>&1; then
            log "[prepare-runner-images] 基座拉取：${base}"
            nerdctl pull "${base}" || die "基座拉取失败：${base}"
        fi
        nerdctl tag "${base}" "${base_local}" || die "基座转存失败：${base_local}"
        nerdctl push "${base_local}" || die "基座推送失败：${base_local}"
    fi
    tmpd="$(mktemp -d)"
    printf '%s\n' "${df}" > "${tmpd}/Dockerfile"
    mkdir -p "${tmpd}/ctx"
    log "[prepare-runner-images] 构建：${local_ref}（FROM ${base_local}）"
    nerdctl build --build-arg BASE="${base_local}" -f "${tmpd}/Dockerfile" -t "${local_ref}" "${tmpd}/ctx" \
        || die "runner 镜像构建失败：${local_ref}"
    nerdctl push "${local_ref}" || die "runner 镜像推送失败：${local_ref}"
    rm -rf "${tmpd}"
    in_catalog "${repo}" "${tag}" || die "推送后目录未见：${repo}:${tag}"
}

build_runner "${RUNNER_PYTHON_BASE}" "${RUNNER_PYTHON_IMAGE}" '# 共享测试 runner（python 栈）：pytest + bash/ssh/git；包管理走加速镜像源（§十）
ARG BASE
FROM ${BASE}
ARG APT_MIRROR=mirrors.aliyun.com
ARG PIP_INDEX=https://mirrors.aliyun.com/pypi/simple/
RUN sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true && \
    sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list 2>/dev/null || true
RUN apt-get update \
    && apt-get install -y --no-install-recommends bash openssh-client git curl ca-certificates jq \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --index-url "${PIP_INDEX}" pytest pyyaml'

build_runner "${RUNNER_NODE_BASE}" "${RUNNER_NODE_IMAGE}" '# 共享测试 runner（node 栈）：vitest + bash/ssh/git；包管理走加速镜像源（§十）
ARG BASE
FROM ${BASE}
ARG APT_MIRROR=mirrors.aliyun.com
ARG NPM_REGISTRY=https://registry.npmmirror.com
RUN sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true && \
    sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list 2>/dev/null || true
RUN apt-get update \
    && apt-get install -y --no-install-recommends bash openssh-client git curl ca-certificates jq \
    && rm -rf /var/lib/apt/lists/*
RUN npm config set registry "${NPM_REGISTRY}" && npm install -g vitest@3'

build_runner "${RUNNER_GO_BASE}" "${RUNNER_GO_IMAGE}" '# 共享测试 runner（go 栈）：go test + bash/ssh/git；包管理走加速镜像源（§十）
# 基座自带 go 工具链——[禁止] apt install golang（会引入与基座版本不一致的第二份工具链，§4.14 同源要求）
ARG BASE
FROM ${BASE}
ARG APT_MIRROR=mirrors.aliyun.com
ARG GOPROXY=https://goproxy.cn,direct
RUN sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true && \
    sed -i "s|deb.debian.org|${APT_MIRROR}|g" /etc/apt/sources.list 2>/dev/null || true
RUN apt-get update \
    && apt-get install -y --no-install-recommends bash openssh-client git curl ca-certificates jq \
    && rm -rf /var/lib/apt/lists/*
RUN go env -w GOPROXY="${GOPROXY}" && go version'

log "[prepare-runner-images] 完成"
