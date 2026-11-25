#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/prepare-monitor
# @desc:      制品准备·监控：下载 node_exporter/prometheus（tarball）与 grafana（deb）到缓存
#             （只增不清），并把 KSM 镜像 seed 进本地 registry。
#             安装与 systemd/抓取配置归 configure-monitor（从缓存，零下载）。
#             目标侧 payload：由 provision.sh 经 am_pipe_payload 注入。
# @type:      prepare（纯下载 + seed）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
ARCH="${ARCH:?缺 ARCH：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
IMAGE_REPOSITORY="${REGISTRY}"
K8S_IMAGE_MIRROR="${K8S_IMAGE_MIRROR:?缺 K8S_IMAGE_MIRROR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

command -v curl >/dev/null || die "缺少 curl"
command -v tar  >/dev/null || die "缺少 tar"
mkdir -p "${CACHE_DIR}"

# ---- 下载 node_exporter / prometheus tarball ----
found=0
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver url cachefile _instdir _instname <<< "${line}"
    case "${name}" in node_exporter|prometheus) ;; *) continue ;; esac
    found=1
    u="${url//\{VERSION\}/${ver}}"; u="${u//\{ARCH\}/${ARCH}}"
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    dest="${CACHE_DIR}/${cf}"
    if bl_cache_has "${cf}"; then log "已缓存 ${name}，跳过下载"; continue; fi
    if bl_satisfied "${name}"; then log "${name} 机器已具备，免下载"; continue; fi
    log "下载 ${name} ${ver} ..."
    am_dl "${u}" "${dest}" || die "prepare-monitor：${name} 下载失败（configure 段硬依赖缓存；[禁止] 静默降级）"
done

# ---- 下载 grafana deb（与 configure-monitor 的安装方式一致） ----
gver=""; gdest=""
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver _url _cf _instdir _instname <<< "${line}"
    [ "${name}" = "grafana" ] || continue
    gver="${ver#v}"
    break
done
[ -n "${gver}" ] || die "BIN_ARTIFACTS 无 grafana 条目（清单是版本单一来源；[禁止] 写死默认版本）"
gdest="${CACHE_DIR}/grafana_${gver}_amd64.deb"
if bl_cache_has "grafana_${gver}_amd64.deb"; then
    log "已缓存 grafana deb，跳过"
elif bl_satisfied grafana; then
    log "grafana 机器已具备且 deb 体积大（~376MB），免下载（configure 段保留现版本）"
else
    log "下载 grafana deb ${gver} ..."
    am_dl "https://dl.grafana.com/oss/release/grafana_${gver}_amd64.deb" "${gdest}" || die "prepare-monitor：grafana deb 下载失败（configure 段硬依赖缓存；[禁止] 静默降级）"
fi

# ---- seed KSM 镜像 ----
if command -v nerdctl >/dev/null 2>&1 && curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1; then
    for line in "${DEPLOY_IMAGES[@]}"; do
        IFS='|' read -r src target <<< "${line}"
        case "${src}" in *kube-state-metrics*) ;; *) continue ;; esac
        repo="${target%:*}"; tag="${target##*:}"
        if curl -fsS -m 3 "http://127.0.0.1:5000/v2/${repo}/tags/list" 2>/dev/null | grep -q "${tag}"; then
            log "KSM 镜像已存在，跳过"
            break
        fi
        pull_src="${src}"
        case "${pull_src}" in registry.k8s.io/*) pull_src="${K8S_IMAGE_MIRROR}/${pull_src#registry.k8s.io/}" ;; esac
        log "seed KSM（拉取 ${pull_src}）..."
        nerdctl pull "${pull_src}"
        nerdctl tag "${pull_src}" "${IMAGE_REPOSITORY}/${target}"
        nerdctl push "${IMAGE_REPOSITORY}/${target}"
        break
    done
else
    log "registry/nerdctl 未就绪，跳过 KSM seed（configure 后再补）"
fi

# ---- 下载监控自带看板（grafana.com，固定 revision；失败不致命，configure 段降级为仅数据源） ----
# 面板来源有两类，勿混淆：
#   [1] 社区大盘（本节）：id / slug 取自清单表（lib/monitor-dashboards.lib.sh），
#       按 machine.grafana_dashboard_revisions 的固定 revision 下载（[禁止] 用 latest）。
#   [2] 本仓采集项的自绘面板：由 configure-monitor 以**配置方式**生成（见该脚本的面板段），
#       不在本节下载——本仓自有的采集项在上游没有对应大盘。
# [禁止] 误以为所有面板都来自 grafana.com（新增采集项的面板不适用该路径）。
mkdir -p "${CACHE_DIR}/dashboards"
DASHBOARDS_FETCHED=0
DASHBOARDS_TOTAL=0
for row in "${MONITOR_DASHBOARDS[@]}"; do
    IFS='|' read -r source id slug _uid _title <<< "${row}"
    [ "${source}" = "upstream" ] || continue
    DASHBOARDS_TOTAL=$((DASHBOARDS_TOTAL+1))
    # revision 缺失即 die（不回落 latest：那正是两台机器对不齐的根因）
    rev="$(dashboard_revision "${id}")"
    dst="${CACHE_DIR}/dashboards/${id}-r${rev}.json"
    # 旧命名缓存件（<id>-<slug>.json）已不再被任何消费者读取：随缓存键迁移收敛（幂等）
    rm -f "${CACHE_DIR}/dashboards/${id}-${slug}.json"
    if [ -s "${dst}" ]; then DASHBOARDS_FETCHED=$((DASHBOARDS_FETCHED+1)); continue; fi
    if am_dl "https://grafana.com/api/dashboards/${id}/revisions/${rev}/download" "${dst}" 2>/dev/null; then
        # 时区归一化 utc -> browser（幂等；仅替换 utc）
        sed -i 's|"timezone"[[:space:]]*:[[:space:]]*"utc"|"timezone": "browser"|g' "${dst}" 2>/dev/null || true
        DASHBOARDS_FETCHED=$((DASHBOARDS_FETCHED+1))
    else
        rm -f "${dst}"
        log "[prepare-monitor] 警告：看板 ${id}（r${rev}）下载失败（configure 段将降级为仅数据源）"
    fi
done
log "[prepare-monitor] 自带看板 ${DASHBOARDS_FETCHED}/${DASHBOARDS_TOTAL} 已缓存（${CACHE_DIR}/dashboards）"

# ---- 验证（就绪 = 已缓存 或 机器已具备；两者皆无即 die——[禁止] 把「未就绪」当「完成」）----
n=0; total=0
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver _url cachefile _instdir _instname <<< "${line}"
    case "${name}" in node_exporter|prometheus) ;; *) continue ;; esac
    total=$((total+1))
    cf="${cachefile//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
    if [ -s "${CACHE_DIR}/${cf}" ] || bl_satisfied "${name}"; then n=$((n+1)); fi
done
total=$((total+1))
if [ -s "${gdest}" ] || bl_satisfied grafana; then n=$((n+1)); fi
log "[prepare-monitor] 监控制品 ${n}/${total} 已就绪（已缓存 或 机器已具备）"
[ "${n}" = "${total}" ] || die "监控制品未就绪（缓存缺且机器不具备）——[禁止] 静默降级"
log "[prepare-monitor] 完成"
