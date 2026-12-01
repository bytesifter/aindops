#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/provision/configure-registry-ui
# @desc:      配置·registry UI（人面向浏览器表面）：以【同源代理】构造本地 registry 的 UI。
#             UI 自身 nginx 代理 `/v2/`，浏览器与 registry API 同源 ⇒ 该面的可用性可在
#             机器**本机视点**判定（不需要机器域不具备的浏览器视点）。
#             [禁止] 退回「直连 + 补 CORS」——那会固化跨源破例并把判定推给浏览器视点。
#             镜像取**本地 registry**（`<REGISTRY>/<规范路径>`，由 prepare-runtime 本地化），
#             运行期 [禁止] 现拉公网。init 型幂等（重建容器）；末段**功能自检 + 条件播报**
#             （未就绪不播报地址）。
#             开关：`REGISTRY_UI=on/off`（off = 该面整体 no-op）。
#             目标侧 payload：由 provision/repair 经 am_pipe_payload 注入（前置 baseline.env）。
# @type:      configure（纯配置，零下载）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
REGISTRY_UI="${REGISTRY_UI:-on}"
REGISTRY_UI_PORT="${REGISTRY_UI_PORT:-5001}"
REGISTRY_TITLE="${REGISTRY_TITLE:-andops registry}"

# ---- 声明面开关：off = 整体 no-op（不建容器、不播报地址）----
if [ "${REGISTRY_UI}" != "on" ]; then
    log "[configure-registry-ui] REGISTRY_UI=off，该面整体 no-op"
    exit 0
fi

[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
for c in nerdctl curl; do command -v "${c}" >/dev/null 2>&1 || die "缺少 ${c}"; done

# ---- 镜像本地名（单一来源：基线清单；版本 pin）----
UI_IMAGE_LOCAL="$(am_registry_ui_image)" || die "基线清单未声明 registry UI 镜像（am_registry_ui_image 无条目）"
UI_IMAGE="${REGISTRY}/${UI_IMAGE_LOCAL}"

# ---- 前置：载体（本地 registry）就绪（ensure-runtime 已拉起）----
_reg_api_up() { curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1; }
_ui_live()   { curl -fsS -m 3 -o /dev/null "http://127.0.0.1:${REGISTRY_UI_PORT}/" 2>/dev/null; }
_ui_up()     { curl -fsS -m 3 "http://127.0.0.1:${REGISTRY_UI_PORT}/v2/_catalog" >/dev/null 2>&1; }

_reg_api_up || die "本地 registry 未就绪（先跑 ensure-runtime）"

# 镜像必须已在本地库（由 prepare-runtime 本地化；[禁止] 运行期现拉公网）
nerdctl image inspect "${UI_IMAGE}" >/dev/null 2>&1 \
    || die "本地缺 UI 镜像 ${UI_IMAGE}（由 prepare-runtime 本地化；运行期 [禁止] 现拉公网）"

# ---- init 型幂等：重建 UI 容器（同源代理：NGINX_PROXY_PASS_URL，[禁止] 直连模式）----
nerdctl rm -f registry-ui >/dev/null 2>&1 && log "[configure-registry-ui] 已移除旧 UI 容器，重建" || true
nerdctl run -d --name registry-ui --hostname registry-ui --restart=always \
    --security-opt apparmor=unconfined \
    -p "${REGISTRY_UI_PORT}:80" \
    -e REGISTRY_TITLE="${REGISTRY_TITLE}" \
    -e SINGLE_REGISTRY=true \
    -e NGINX_PROXY_PASS_URL="http://${REGISTRY}" \
    "${UI_IMAGE}" >/dev/null \
    || die "registry UI 容器启动失败（镜像 ${UI_IMAGE}）"

# ---- 功能自检（同源代理下，本机回环判定 ⇔ 消费方判定）+ 条件播报 ----
ready=0
for _ in $(seq 1 30); do _ui_up && { ready=1; break; }; sleep 2; done

if [ "${ready}" = "1" ]; then
    log "[configure-registry-ui] UI 就绪：http://${NODE_IP}:${REGISTRY_UI_PORT}（同源代理；目录已可读）"
else
    live="down"; _ui_live && live="up"
    log "[configure-registry-ui] UI 未就绪 / 未验证：容器活性=${live}，同源代理取目录失败"
    die "registry UI 功能自检未通过（[禁止] 视为可用；如需关闭该面请声明 REGISTRY_UI=off）"
fi
