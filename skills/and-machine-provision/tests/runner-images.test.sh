#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/runner-images
# @desc:      共享测试 runner 镜像供给契约（测试基础设施平台件；非应用制品）：
#             (a) capabilities.tsv 挂载 ensure-runner-images（pre 含 ensure-artifacts
#                 与 ensure-buildkit），且 --plan 拓扑序晚于两个前置；
#             (b) prepare-runner-images.sh 六键缺失即非零退出 + 提示键名 + agents-defaults.yaml；
#             (c) RUNNER_* 键无字面默认（无 ${X:-值} 形式）；
#             (d) check.sh 含「测试runner镜像」就绪判定项；
#             (e) runner Dockerfile 存在、含 BASE ARG、包管理走加速镜像源（含 Go 栈：基座自带
#                 go、走 GOPROXY、[禁止] apt install golang 引入第二份工具链）；
#             (f) agents-defaults.yaml machine 段登记 runner 六键；
#             (g) common.sh 的 AM_MACHINE_ENV_KEYS 含六键（两条转发链）；
#             (h) runner_go_* 的版本段与 toolchain.go 单点对齐（防版本漂移）；
#             (i) check.sh 的判定项对三镜像逐一点名（缺 go 时点名 RUNNER_GO_IMAGE）。
#             离线，不需目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="${HERE}/.."
SCRIPTS="${SKILL}/scripts"
DEFAULTS="${ROOT}/norms/defaults/agents-defaults.yaml"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

# ---- (a) capabilities.tsv 挂载 + 拓扑序 ----
line="$(grep -E '^ensure-runner-images\|' "${SCRIPTS}/provision/capabilities.tsv" || true)"
t "capabilities.tsv 含 ensure-runner-images 行" "1" "$([ -n "${line}" ] && echo 1 || echo 0)"
case "${line}" in
    *ensure-artifacts*ensure-buildkit*|*ensure-buildkit*ensure-artifacts*)
        t "pre 同时含 ensure-artifacts 与 ensure-buildkit" "1" "1" ;;
    *) t "pre 同时含 ensure-artifacts 与 ensure-buildkit" "1" "0" ;;
esac
export DNS_SERVERS="223.5.5.5 114.114.114.114"
export REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0"
plan="$(AM_CAPABILITIES="${SCRIPTS}/provision/capabilities.tsv" \
    bash "${SCRIPTS}/provision/provision.sh" --plan --machine 101 2>/dev/null)"
[ -n "${plan}" ] || { echo "FAIL  --plan 无输出"; exit 1; }
order="$(printf '%s\n' "${plan}" | sed -n 's/^  \([^ ]*\) .*/\1/p')"
declare -A POS; i=0
for c in ${order}; do POS[$c]=$i; i=$((i+1)); done
if [ -z "${POS[ensure-runner-images]:-}" ]; then
    t "--plan 拓扑序含 ensure-runner-images" "1" "0"
else
    t "--plan 拓扑序含 ensure-runner-images" "1" "1"
    t "ensure-runner-images 晚于 ensure-artifacts" "1" \
        "$([ "${POS[ensure-runner-images]}" -gt "${POS[ensure-artifacts]:--1}" ] && echo 1 || echo 0)"
    t "ensure-runner-images 晚于 ensure-buildkit" "1" \
        "$([ "${POS[ensure-runner-images]}" -gt "${POS[ensure-buildkit]:--1}" ] && echo 1 || echo 0)"
fi

# ---- (b) 四键缺失即 die（机制甲）----
check_key() { # $1=脚本相对路径  $2=键名
    local rel="$1" v="$2" f line2 out rc
    f="${SCRIPTS}/${rel}"
    line2="$(grep -m1 "^${v}=" "${f}" || true)"
    if [ -z "${line2}" ]; then
        t "${rel}: ${v} 有赋值行" "1" "0"; return
    fi
    out="$(env -u "${v}" bash -c "${line2}" 2>&1)"; rc=$?
    t "${rel}: ${v} 缺失即非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
    case "${out}" in *"${v}"*) t "${rel}: ${v} 提示含键名" "1" "1" ;; *) t "${rel}: ${v} 提示含键名" "1" "0" ;; esac
    case "${out}" in
        *agents-defaults.yaml*) t "${rel}: ${v} 提示指向规范默认值落点" "1" "1" ;;
        *)                      t "${rel}: ${v} 提示指向规范默认值落点" "1" "0" ;;
    esac
}
for k in RUNNER_PYTHON_BASE RUNNER_NODE_BASE RUNNER_GO_BASE RUNNER_PYTHON_IMAGE RUNNER_NODE_IMAGE RUNNER_GO_IMAGE; do
    check_key provision/prepare-runner-images.sh "${k}"
done

# ---- (c) 无字面默认 ----
lit="$(grep -rEn '^RUNNER_[A-Z_]+="\$\{[A-Z0-9_]+:-[^}]' "${SCRIPTS}/provision" || true)"
t "RUNNER_* 键无内置字面默认" "0" "$(printf '%s' "${lit}" | grep -c . || true)"

# ---- (d) check.sh 就绪判定项 ----
t "check.sh 含「测试runner镜像」判定项" "1" "$(grep -q '测试runner镜像' "${SCRIPTS}/checks/check.sh" && echo 1 || echo 0)"

# ---- (e) Dockerfile 契约（内嵌于 prepare-runner-images.sh：payload 经 ssh stdin 管道，自包含）----
sh="${SCRIPTS}/provision/prepare-runner-images.sh"
t "prepare-runner-images.sh 存在" "1" "$([ -f "${sh}" ] && echo 1 || echo 0)"
[ -f "${sh}" ] || sh="/dev/null"
t "含三段 runner Dockerfile（FROM \${BASE} ×3）" "3" "$(grep -cE '^FROM \$\{BASE\}' "${sh}" || true)"
case "$(cat "${sh}")" in
    *mirrors.aliyun.com*|*npmmirror*|*pypi/simple*)
        t "包管理走加速镜像源" "1" "1" ;;
    *) t "包管理走加速镜像源" "1" "0" ;;
esac
case "$(cat "${sh}")" in
    *'--build-arg BASE="${base_local}"'*)
        t "构建 FROM 经本地 registry 基座（不直连公网）" "1" "1" ;;
    *) t "构建 FROM 经本地 registry 基座（不直连公网）" "1" "0" ;;
esac
t "构建不直用公网 base 引用" "0" "$(grep -c -- '--build-arg BASE="\${base}"' "${sh}" || true)"

# ---- (e2) Go 栈契约（D1 / D2）----
t "Go runner 走 GOPROXY 加速源" "1" "$(grep -c 'goproxy.cn' "${sh}" || true)"
t "Go runner 不安装第二份工具链（无 apt install golang）" "0" "$(grep -cE 'apt-get install[^&]*golang' "${sh}" || true)"
t "Go runner 复用基座工具链（go env -w / go version）" "1" "$(grep -cE 'go (env -w|version)' "${sh}" || true)"

# ---- (f) defaults machine 段登记 ----
for k in runner_python_base runner_node_base runner_go_base \
         runner_python_image runner_node_image runner_go_image; do
    t "agents-defaults.yaml machine 段含 ${k}" "1" "$(grep -cE "^  ${k}:" "${DEFAULTS}" || true)"
done

# ---- (h) 版本单点对齐（runner_go_* 版本段 == toolchain.go）----
gover="$(sed -n 's/^  go:[[:space:]]*"\{0,1\}\([^"]*\)"\{0,1\}[[:space:]]*$/\1/p' "${DEFAULTS}" | head -1)"
t "toolchain.go 可读（版本单点存在）" "1" "$([ -n "${gover}" ] && echo 1 || echo 0)"
gobase="$(sed -n 's/^  runner_go_base:[[:space:]]*//p' "${DEFAULTS}" | head -1)"
t "runner_go_base 版本段 == toolchain.go（${gover}，基座变体后缀不参与比较、无独立版本键）" \
    "${gover}" "$(printf '%s' "${gobase##*:}" | sed 's/-.*$//')"
t "runner_go_image == andops/runner-go:${gover}" "1" \
    "$(awk -v k="  runner_go_image: andops/runner-go:${gover}" '$0==k{c++} END{print c+0}' "${DEFAULTS}")"

# ---- (g) 两条转发链 ----
for k in RUNNER_PYTHON_BASE RUNNER_NODE_BASE RUNNER_GO_BASE \
         RUNNER_PYTHON_IMAGE RUNNER_NODE_IMAGE RUNNER_GO_IMAGE; do
    t "AM_MACHINE_ENV_KEYS 含 ${k}" "1" "$(grep -c "${k}" "${SCRIPTS}/lib/common.sh" || true)"
done

# ---- (i) 判定项对三镜像逐一点名 ----
t "check.sh 判定键守卫含 RUNNER_GO_IMAGE" "1" \
    "$([ "$(grep -c 'RUNNER_GO_IMAGE' "${SCRIPTS}/checks/check.sh" || true)" -gt 0 ] && echo 1 || echo 0)"
t "check.sh 判定循环遍历三镜像" "1" \
    "$(grep -c 'for _r in .*RUNNER_PYTHON_IMAGE.*RUNNER_NODE_IMAGE.*RUNNER_GO_IMAGE' "${SCRIPTS}/checks/check.sh" || true)"

echo
printf 'runner-images.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
