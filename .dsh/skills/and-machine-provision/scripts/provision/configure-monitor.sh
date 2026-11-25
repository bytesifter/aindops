#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-monitor
# @desc:     配置·监控：从制品缓存安装 Prometheus + Node Exporter + Grafana(OSS)，
#            可顺带监控同机 K8s 集群（kube-state-metrics + kubelet/cAdvisor/apiserver/
#            controller-manager/scheduler/etcd 抓取，含 RBAC 与 Bearer Token），
#            并含时钟健康段（chrony 大步进 + 强制校平 + 偏移阈值）。init 型幂等。
#            自带看板由 prepare-monitor 下载到 CACHE_DIR/dashboards（缺失则降级为仅数据源）。
#            目标侧 payload：由 provision/repair 经 am_pipe_payload 注入。
# @type:      configure（纯配置，零下载 + OS 依赖 apt）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
SERVER_IP="${SERVER_IP:-${NODE_IP}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
IMAGE_REPOSITORY="${REGISTRY}"
KSM_VERSION="${KSM_VERSION:?缺 KSM_VERSION：见 norms/defaults/agents-defaults.yaml 的 machine.versions.ksm（由调用方注入）}"
MONITOR_NS="${MONITOR_NS:?缺 MONITOR_NS：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
STAGE_DIR="/root/andops-monitor"
GRAFANA_DATASOURCE_URL="${GRAFANA_DATASOURCE_URL:?缺 GRAFANA_DATASOURCE_URL：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
DASHBOARDS_DIR="${DASHBOARDS_DIR:-${CACHE_DIR}/dashboards}"
GRAFANA_DASHBOARDS_DIR="${GRAFANA_DASHBOARDS_DIR:?缺 GRAFANA_DASHBOARDS_DIR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
CLOCK_OFFSET_THRESHOLD="${CLOCK_OFFSET_THRESHOLD:?缺 CLOCK_OFFSET_THRESHOLD：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"
[ "${PROXY_ENABLE:?缺 PROXY_ENABLE：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ] || PROXY=""

[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
grep -qE '^ID=ubuntu' /etc/os-release 2>/dev/null || die "仅支持 Ubuntu LTS"
[ "$(uname -m)" = "x86_64" ] || die "仅支持 amd64（当前 $(uname -m)）"
for c in curl tar systemctl; do command -v "${c}" >/dev/null || die "缺少 ${c}"; done
[ -n "${NODE_IP}" ] || die "未设置 NODE_IP"

cache_of() { # $1=组件名
    local line name ver cf
    for line in "${BIN_ARTIFACTS[@]}"; do
        IFS='|' read -r name ver _u cf _d _n <<< "${line}"
        [ "${name}" = "$1" ] || continue
        cf="${cf//\{VERSION\}/${ver}}"; cf="${cf//\{ARCH\}/${ARCH}}"
        printf '%s' "${cf}"; return 0
    done
    return 1
}
from_cache() { # $1=缓存文件名  $2=落盘目标（容错：同名制品可能以变体命名）
    local src="${CACHE_DIR}/${1}" alt
    if [ ! -s "${src}" ]; then
        alt="$(ls "${CACHE_DIR}/${1%%[-_.]*}"*"${1##*.}" 2>/dev/null | head -1)"
        [ -n "${alt}" ] && src="${alt}"
    fi
    [ -s "${src}" ] || { log "[configure-monitor] 制品缓存缺少 ${1}"; return 1; }
    cp -f "${src}" "${2}"
}
ARCH="amd64"

# ---- 稳定性校验（[必须] 先于任何破坏性动作）----
# 三态：① 缓存就绪 -> 允许清理并重建（收敛到声明版本）；② 缓存缺但机器已具备 -> 保留现版本；
#       ③ 两者皆无 -> die，且【不动任何东西】。
# 理由：configure 的安装路径只从缓存读（from_cache），故「缓存有 或 已具备」不是安装前提本身；
#       而破坏性清理 [禁止] 先于本校验——否则机器会从「有」被打成「无」（实测事故）。
PM_TAR="$(cache_of prometheus)" || die "[configure-monitor] BIN_ARTIFACTS 无 prometheus 条目"
NE_TAR="$(cache_of node_exporter)" || die "[configure-monitor] BIN_ARTIFACTS 无 node_exporter 条目"
PM_CACHED=0; NE_CACHED=0; PM_HAVE=0; NE_HAVE=0
if bl_cache_has "${PM_TAR}"; then PM_CACHED=1; fi
if bl_cache_has "${NE_TAR}"; then NE_CACHED=1; fi
if bl_satisfied prometheus; then PM_HAVE=1; fi
if bl_satisfied node_exporter; then NE_HAVE=1; fi
if [ "${PM_CACHED}" = "0" ] && [ "${PM_HAVE}" = "0" ]; then
    die "[configure-monitor] 制品缓存缺 prometheus 且机器未具备——先执行 provision/repair 的 prepare 段（[禁止] 先拆后判）"
fi
if [ "${NE_CACHED}" = "0" ] && [ "${NE_HAVE}" = "0" ]; then
    die "[configure-monitor] 制品缓存缺 node_exporter 且机器未具备——先执行 provision/repair 的 prepare 段（[禁止] 先拆后判）"
fi
log "[configure-monitor] 稳定性校验通过（prometheus 缓存=${PM_CACHED} 已具备=${PM_HAVE}；node_exporter 缓存=${NE_CACHED} 已具备=${NE_HAVE}）"

# ---- [1/9] 清理历史残留（破坏性；仅在稳定性校验通过后）----
# 注：此处只清【可再生】对象（单元 / 配置 / TSDB）。**二进制是「保留现版本」的唯一载体**，
#     由各安装段在【已拿到可装包之后】再移除（见 [5/9] / [6/9]）——先取后拆。
log "[configure-monitor] [1/9] 清理历史残留 ..."
mt_stop_monitor
rm -f /etc/systemd/system/prometheus.service /etc/systemd/system/node_exporter.service
rm -rf /etc/prometheus /var/lib/prometheus
mkdir -p "${STAGE_DIR}"
systemctl daemon-reload 2>/dev/null || true

# ---- [2/9] 系统依赖 ----
log "[configure-monitor] [2/9] 安装系统依赖 ..."
if [ -n "${PROXY}" ] && [ "${PROXY#http}" != "${PROXY}" ]; then export http_proxy="${PROXY}" https_proxy="${PROXY}"; fi
apt-get update >/dev/null 2>&1 || log "[configure-monitor]   apt-get update 有告警，继续"
apt-get install -y curl tar musl libfontconfig1 ca-certificates jq >/dev/null 2>&1 || log "[configure-monitor]   依赖安装有告警"
unset http_proxy https_proxy || true
# 上游看板改写依赖 jq（缺失即 die：无 jq 就无法落 uid/title/tags/description，见 design D5）
command -v jq >/dev/null 2>&1 || die "[configure-monitor] 缺少 jq（上游看板改写依赖，apt 安装失败）"

# ---- [3/9] 时钟健康（chrony 大步进 + 强制校平） ----
log "[configure-monitor] [3/9] 时钟健康：chrony 大步进 + 强制同步 ..."
if ! command -v chronyc >/dev/null 2>&1; then
    apt-get install -y chrony >/dev/null 2>&1 || log "[configure-monitor]   chrony 安装失败（时钟由系统 NTP 兜底）"
fi
if command -v chronyc >/dev/null 2>&1; then
    mkdir -p /etc/chrony/conf.d
    cat > /etc/chrony/conf.d/andops-monitor.conf <<'EOF'
# and-machine-provision：允许任意偏移立即步进（纠正 VM 挂起/宿主机休眠后的时钟大偏移）
makestep 1 -1
EOF
    systemctl restart chrony 2>/dev/null || systemctl restart chronyd 2>/dev/null || true
    chronyc makestep >/dev/null 2>&1 || true
    sleep 1
    log "[configure-monitor]   chrony 已配置大步进并强制同步"
fi

# ---- [4/9] 系统用户 ----
id -u prometheus >/dev/null 2>&1 || useradd --system --no-create-home --shell /sbin/nologin prometheus
id -u node_exporter >/dev/null 2>&1 || useradd --system --no-create-home --shell /sbin/nologin node_exporter

# ---- [5/9] Node Exporter ----
log "[configure-monitor] [5/9] 安装 Node Exporter（缓存优先）..."
ne_tar="$(cache_of node_exporter)"
if from_cache "${ne_tar}" "${STAGE_DIR}/${ne_tar}"; then
    rm -f /usr/local/bin/node_exporter        # 已拿到可装包，方移除旧物（先取后拆）
    tar xf "${STAGE_DIR}/${ne_tar}" -C "${STAGE_DIR}"
    cp -f "${STAGE_DIR}/${ne_tar%.tar.gz}/node_exporter" /usr/local/bin/
    chmod +x /usr/local/bin/node_exporter
    chown node_exporter:node_exporter /usr/local/bin/node_exporter
elif bl_satisfied node_exporter; then
    log "[configure-monitor]   缓存缺包但 node_exporter 机器已具备，保留现版本"
else
    die "[configure-monitor] 制品缓存缺 node_exporter 且机器未具备——先执行 provision/repair 的 prepare 段"
fi
cat > /etc/systemd/system/node_exporter.service <<'EOF'
[Unit]
Description=Node Exporter
After=network.target

[Service]
User=node_exporter
Group=node_exporter
# textfile collector：消费供给写入的 /var/lib/node_exporter/textfile/*.prom
# （非容器消费者如 buildkit executor 的 cgroup 读数，见 §4.12；零新组件）
ExecStart=/usr/local/bin/node_exporter --collector.textfile.directory=/var/lib/node_exporter/textfile
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

# ---- 执行器 cgroup 采样（buildkit executor 不在 containerd 命名空间内，见 §4.12）----
# 由 systemd timer 周期性把 /buildkit/cpu.stat 写成 textfile，node_exporter 抓取时读取。
# [禁止] 期望 containerd 的 container_* 覆盖它：executor 是根级 cgroup，两者视野不相交。
TEXTFILE_DIR=/var/lib/node_exporter/textfile
mkdir -p "${TEXTFILE_DIR}"
chown node_exporter:node_exporter "${TEXTFILE_DIR}" 2>/dev/null || true

cat > /usr/local/lib/andops/buildkit-exec-cpu-metrics.sh <<'EOF'
#!/bin/sh
# 把 buildkit executor 根 cgroup（/buildkit）的读数导出为 Prometheus 文本指标。
# 幂等：整文件重写后原子替换（临时文件放子目录，替代方案见下方说明）。
set -eu
dir="${1:-/var/lib/node_exporter/textfile}"
src=/sys/fs/cgroup/buildkit
out="$dir/buildkit_executor.prom"
# 临时文件 [必须] 落在子目录：textfile collector 读目录内所有文件（含 "." 开头的，
# 已实测），但不下钻子目录；同一文件系统内 mv 是原子替换，抓取不会读到半截文件。
mkdir -p "$dir/.tmp"
tmp="$dir/.tmp/buildkit_executor.prom.$$"

if [ -r "$src/cpu.stat" ]; then
    usage=$(awk '$1=="usage_usec"{print $2}' "$src/cpu.stat")
    throttled=$(awk '$1=="throttled_usec"{print $2}' "$src/cpu.stat")
    periods=$(awk '$1=="nr_periods"{print $2}' "$src/cpu.stat")
    tperiods=$(awk '$1=="nr_throttled"{print $2}' "$src/cpu.stat")
    quota_cores=0
    if [ -r "$src/cpu.max" ]; then
        # shellcheck disable=SC2046
        set -- $(cat "$src/cpu.max")
        if [ "${1:-max}" != "max" ] && [ "${2:-0}" -gt 0 ]; then
            quota_cores=$(awk -v q="$1" -v p="$2" 'BEGIN{printf "%.2f", q/p}')
        fi
    fi
    {
        echo '# HELP andops_buildkit_executor_cpu_present 执行器 cgroup 是否存在'
        echo '# TYPE andops_buildkit_executor_cpu_present gauge'
        echo 'andops_buildkit_executor_cpu_present 1'
        echo '# HELP andops_buildkit_executor_cpu_seconds_total 构建执行器 cgroup 累计 CPU 用量（秒）'
        echo '# TYPE andops_buildkit_executor_cpu_seconds_total counter'
        awk -v v="${usage:-0}" 'BEGIN{printf "andops_buildkit_executor_cpu_seconds_total %.6f\n", v/1e6}'
        echo '# HELP andops_buildkit_executor_cpu_throttled_seconds_total 累计被限流时长（秒）'
        echo '# TYPE andops_buildkit_executor_cpu_throttled_seconds_total counter'
        awk -v v="${throttled:-0}" 'BEGIN{printf "andops_buildkit_executor_cpu_throttled_seconds_total %.6f\n", v/1e6}'
        echo '# HELP andops_buildkit_executor_cpu_periods_total 累计周期数'
        echo '# TYPE andops_buildkit_executor_cpu_periods_total counter'
        printf 'andops_buildkit_executor_cpu_periods_total %s\n' "${periods:-0}"
        echo '# HELP andops_buildkit_executor_cpu_throttled_periods_total 累计被限流周期数'
        echo '# TYPE andops_buildkit_executor_cpu_throttled_periods_total counter'
        printf 'andops_buildkit_executor_cpu_throttled_periods_total %s\n' "${tperiods:-0}"
        echo '# HELP andops_buildkit_executor_cpu_quota_cores 声明上限（核；0=未设）'
        echo '# TYPE andops_buildkit_executor_cpu_quota_cores gauge'
        printf 'andops_buildkit_executor_cpu_quota_cores %s\n' "${quota_cores}"
    } > "${tmp}"
else
    {
        echo '# HELP andops_buildkit_executor_cpu_present 执行器 cgroup 是否存在'
        echo '# TYPE andops_buildkit_executor_cpu_present gauge'
        echo 'andops_buildkit_executor_cpu_present 0'
    } > "${tmp}"
fi
mv -f "${tmp}" "$out"
EOF
chmod +x /usr/local/lib/andops/buildkit-exec-cpu-metrics.sh

cat > /etc/systemd/system/buildkit-exec-metrics.service <<'EOF'
[Unit]
Description=导出 buildkit executor cgroup 读数到 node_exporter textfile（§4.12）

[Service]
Type=oneshot
ExecStart=/usr/local/lib/andops/buildkit-exec-cpu-metrics.sh /var/lib/node_exporter/textfile
EOF

cat > /etc/systemd/system/buildkit-exec-metrics.timer <<'EOF'
[Unit]
Description=周期性刷新 buildkit executor 读数（15s）

[Timer]
OnBootSec=15s
OnUnitActiveSec=15s
AccuracySec=1s
Unit=buildkit-exec-metrics.service

[Install]
WantedBy=timers.target
EOF

# ---- [6/9] Prometheus ----
log "[configure-monitor] [6/9] 安装 Prometheus（缓存优先）..."
pm_tar="$(cache_of prometheus)"
mkdir -p /etc/prometheus /var/lib/prometheus
if from_cache "${pm_tar}" "${STAGE_DIR}/${pm_tar}"; then
    rm -f /usr/local/bin/prometheus /usr/local/bin/promtool   # 已拿到可装包，方移除旧物（先取后拆）
    tar xf "${STAGE_DIR}/${pm_tar}" -C "${STAGE_DIR}"
    cp -f "${STAGE_DIR}/${pm_tar%.tar.gz}/prometheus" /usr/local/bin/
    cp -f "${STAGE_DIR}/${pm_tar%.tar.gz}/promtool" /usr/local/bin/
elif bl_satisfied prometheus; then
    log "[configure-monitor]   缓存缺包但 prometheus 机器已具备，保留现版本"
else
    die "[configure-monitor] 制品缓存缺 prometheus 且机器未具备——先执行 provision/repair 的 prepare 段"
fi
cat > /etc/prometheus/prometheus.yml <<'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'node_exporter'
    static_configs:
      - targets: ['localhost:9100']

  # 组件自证指标（由供给开启，全部仅回环）——消费者级归因 / 制品统计的来源
  - job_name: 'containerd'
    metrics_path: /v1/metrics
    static_configs:
      - targets: ['127.0.0.1:1338']

  - job_name: 'registry'
    static_configs:
      - targets: ['127.0.0.1:5002']

  # 构建级指标（buildkitd 原生 instrument，v0.31.0 起 / 上游 #6736；端点仅回环，见 machine-standards.md §4.13）
  - job_name: 'buildkitd'
    static_configs:
      - targets: ['127.0.0.1:6060']
EOF
chown -R prometheus:prometheus /etc/prometheus /var/lib/prometheus
chmod -R 755 /var/lib/prometheus
cat > /etc/systemd/system/prometheus.service <<'EOF'
[Unit]
Description=Prometheus
After=network.target

[Service]
User=prometheus
Group=prometheus
ExecStart=/usr/local/bin/prometheus \
  --config.file=/etc/prometheus/prometheus.yml \
  --storage.tsdb.path=/var/lib/prometheus
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

# ---- [7/9] Grafana（deb） ----
log "[configure-monitor] [7/9] 安装 Grafana（从缓存 deb）..."
gver=""
for line in "${BIN_ARTIFACTS[@]}"; do
    IFS='|' read -r name ver _u _cf _d _n <<< "${line}"
    [ "${name}" = "grafana" ] || continue; gver="${ver#v}"; break
done
[ -n "${gver}" ] || die "基线清单无 grafana 条目"
gdeb="grafana_${gver}_amd64.deb"
if from_cache "${gdeb}" "${STAGE_DIR}/${gdeb}"; then
    dpkg -i "${STAGE_DIR}/${gdeb}" >/dev/null 2>&1 || apt-get install -yf >/dev/null 2>&1 || die "grafana 安装失败"
elif bl_satisfied grafana; then
    log "[configure-monitor]   缓存缺包但 grafana 机器已具备，保留现版本"
else
    die "[configure-monitor] 制品缓存缺 ${gdeb} 且机器未具备——先执行 provision/repair 的 prepare 段"
fi

# ---- [8/9] 启用服务 ----
log "[configure-monitor] [8/9] 启动服务并设置开机自启 ..."
systemctl daemon-reload
systemctl enable --now node_exporter
# 单元内容变更后 [必须] 让运行中的进程跟着声明走（enable --now 不重启已运行单元）
systemctl restart node_exporter
systemctl enable --now prometheus
systemctl enable --now grafana-server
# 执行器读数：先落一次文件，再交给 timer 周期刷新（幂等）
systemctl enable --now buildkit-exec-metrics.timer
systemctl start buildkit-exec-metrics.service || true

# ---- Grafana provisioning：数据源 + 看板 ----
ds_file="/etc/grafana/provisioning/datasources/prometheus.yaml"
mkdir -p "$(dirname "${ds_file}")"
cat > "${ds_file}" <<EOF
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    orgId: 1
    url: ${GRAFANA_DATASOURCE_URL}
    isDefault: true
    editable: true
EOF
dash_provider="/etc/grafana/provisioning/dashboards/dashboards.yaml"
mkdir -p "$(dirname "${dash_provider}")"
cat > "${dash_provider}" <<EOF
apiVersion: 1
providers:
  - name: 'and-machine-provision'
    orgId: 1
    folder: 'AndOps'
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: ${GRAFANA_DASHBOARDS_DIR}
EOF
# ---- 看板集合在暂存区构建（失败不破坏现场；见 design D4 / D5）----
# 期望集合的文件名 = `<uid>.json`（命名规则见 machine-standards.md §4.12）。
DASH_OUT="${STAGE_DIR}/dashboards-out"
rm -rf "${DASH_OUT}"; mkdir -p "${DASH_OUT}"

# 上游 3 件：按固定 revision 取缓存（prepare 落下），jq 改写 uid / title / tags / description，
# 其余字段（含 panels[].targets[].expr）原样保留。缓存缺失属可降级（configure 不下载）。
UPSTREAM_IN=0; UPSTREAM_OK=0
for row in "${MONITOR_DASHBOARDS[@]}"; do
    IFS='|' read -r source id slug uid title <<< "${row}"
    [ "${source}" = "upstream" ] || continue
    UPSTREAM_IN=$((UPSTREAM_IN+1))
    rev="$(dashboard_revision "${id}")"
    src="${DASHBOARDS_DIR}/${id}-r${rev}.json"
    if [ ! -s "${src}" ]; then
        log "[configure-monitor]   警告：上游看板 ${id}（r${rev}）缓存缺失，跳过（降级）"
        continue
    fi
    orig_title="$(jq -r '.title // ""' "${src}")"
    domain="$(dashboard_domain "${uid}")"
    if jq --arg uid "${uid}" --arg title "${title}" --arg host "${HOST}" \
          --arg id "${id}" --arg rev "${rev}" --arg orig "${orig_title}" --arg domain "${domain}" '
        .uid = $uid
      | .title = $title
      | .tags = ["andops", "machine", "source:upstream", ("domain:" + $domain), ("machine:" + $host)]
      | .description = ("机器 " + $host + " · 上游 grafana.com " + $id + "（" + $orig + "）r" + $rev)
    ' "${src}" > "${DASH_OUT}/${uid}.json"; then
        UPSTREAM_OK=$((UPSTREAM_OK+1))
    else
        rm -f "${DASH_OUT}/${uid}.json"
        log "[configure-monitor]   警告：上游看板 ${id} 改写失败，跳过（降级）"
    fi
done
if [ "${UPSTREAM_IN}" -eq 0 ]; then
    log "[configure-monitor]   警告：无上游看板清单行（读板清单为单一权威，见 lib/monitor-dashboards.lib.sh）"
else
    log "[configure-monitor]   上游看板改写 ${UPSTREAM_OK}/${UPSTREAM_IN}（暂存 ${DASH_OUT}）"
fi

# ---- 供给生成面板（第二类来源：本仓采集项；来源说明见 prepare-monitor 的注释）----
# 面板内容由我们自己的采集面决定 => 属**配置**而非第三方资产；固定 uid/title 覆盖式写入（幂等）。
# [禁止] 引用本机不存在的指标名（如 node_systemd_unit_cpu_*）——unit 级 CPU 不可得（见 §4.12）。
# tags / description 与上游件同一制式（§4.12）；`__HOST__` 由下方 sed 替换为实际机器名。
cat > "${DASH_OUT}/andops-observability.json" <<'EOF'
{
  "uid": "andops-observability",
  "title": "AndOps · 算力占用（整机 / 容器 / 执行器）",
  "description": "机器 __HOST__ · 供给生成（采集项: 整机 CPU / 容器 CPU 与限流 / buildkit 执行器 cgroup / 采集端点存活）",
  "tags": ["andops", "machine", "source:generated", "domain:usage", "machine:__HOST__"],
  "timezone": "browser",
  "schemaVersion": 39,
  "version": 1,
  "refresh": "30s",
  "time": { "from": "now-6h", "to": "now" },
  "panels": [
    {
      "id": 1, "type": "timeseries", "title": "整机 CPU 使用率 (%)",
      "gridPos": { "h": 8, "w": 12, "x": 0, "y": 0 },
      "fieldConfig": { "defaults": { "unit": "percent", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "100 - (avg(rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)", "legendFormat": "整机" } ]
    },
    {
      "id": 2, "type": "timeseries", "title": "消费者 CPU（按命名空间，核）",
      "gridPos": { "h": 8, "w": 12, "x": 12, "y": 0 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "sum by (namespace) (rate(container_cpu_usage_usec_microseconds[5m])) / 1e6", "legendFormat": "{{namespace}}" } ]
    },
    {
      "id": 3, "type": "timeseries", "title": "消费者 CPU（Top10 容器，核）",
      "gridPos": { "h": 8, "w": 12, "x": 0, "y": 8 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "topk(10, sum by (namespace, container_id) (rate(container_cpu_usage_usec_microseconds[5m])) / 1e6)", "legendFormat": "{{namespace}}/{{container_id}}" } ]
    },
    {
      "id": 4, "type": "timeseries", "title": "CPU 限流（配额在咬，次/秒）",
      "gridPos": { "h": 8, "w": 12, "x": 12, "y": 8 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "sum by (namespace) (rate(container_cpu_nr_throttled_total[5m]))", "legendFormat": "{{namespace}}" } ]
    },
    {
      "id": 5, "type": "timeseries", "title": "构建执行器 CPU（核）与声明上限",
      "description": "执行器 cgroup（/buildkit）由供给预建常驻（machine-standards.md §4.11）；兜底线出现 = cgroup 缺失，即限额漂移（oneshot 失败、构建将裸跑），按 legend 指引恢复",
      "gridPos": { "h": 8, "w": 12, "x": 0, "y": 16 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [
        { "refId": "A", "expr": "rate(andops_buildkit_executor_cpu_seconds_total[1m])", "legendFormat": "执行器实际" },
        { "refId": "B", "expr": "andops_buildkit_executor_cpu_quota_cores", "legendFormat": "声明上限" },
        { "refId": "C", "expr": "absent(andops_buildkit_executor_cpu_seconds_total) * 0", "legendFormat": "执行器 cgroup 不存在——查 buildkit-exec-cpu-quota.service / 重跑供给" }
      ]
    },
    {
      "id": 6, "type": "timeseries", "title": "构建执行器限流（次/秒）",
      "description": "兜底线出现 = 执行器 cgroup 缺失（限额漂移信号），按 legend 指引恢复；cgroup 常驻期间本面板数据连续",
      "gridPos": { "h": 8, "w": 12, "x": 12, "y": 16 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [
        { "refId": "A", "expr": "rate(andops_buildkit_executor_cpu_throttled_periods_total[1m])", "legendFormat": "被限流周期" },
        { "refId": "B", "expr": "absent(andops_buildkit_executor_cpu_throttled_periods_total) * 0", "legendFormat": "执行器 cgroup 不存在——查 buildkit-exec-cpu-quota.service / 重跑供给" }
      ]
    },
    {
      "id": 7, "type": "timeseries", "title": "采集端点存活",
      "gridPos": { "h": 6, "w": 24, "x": 0, "y": 24 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0, "max": 1 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "up{job=~\"containerd|registry|node_exporter|prometheus|buildkitd\"}", "legendFormat": "{{job}}" } ]
    }
  ]
}
EOF
sed -i "s|__HOST__|${HOST}|g" "${DASH_OUT}/andops-observability.json"
log "[configure-monitor]   已写入供给生成面板 andops-observability（本仓采集项）"

# ---- 供给生成面板（构建级）：buildkitd 原生 instrument（v0.31.0 起 / #6736；见 machine-standards.md §4.13）----
# duration 为 native histogram，文本端点呈 classic buckets => 经 histogram_quantile / _sum÷_count 可绘；
# [禁止] 留空 panel。固定 uid/title 幂等覆盖。
cat > "${DASH_OUT}/andops-buildkit.json" <<'EOF'
{
  "uid": "andops-buildkit",
  "title": "AndOps · 构建级指标",
  "description": "机器 __HOST__ · 供给生成（采集项: buildkitd 原生 instrument；v0.31.0 起 / 上游 #6736）",
  "tags": ["andops", "machine", "source:generated", "domain:build", "machine:__HOST__"],
  "timezone": "browser",
  "schemaVersion": 39,
  "version": 1,
  "refresh": "30s",
  "time": { "from": "now-6h", "to": "now" },
  "panels": [
    {
      "id": 1, "type": "timeseries", "title": "构建完成数（按状态，次/分）",
      "description": "原生 instrument 懒实例化：buildkitd 启动后首次完成构建才创建序列；灰线「自启动尚无构建」出现 = 序列尚不存在，跑一次构建即点亮",
      "gridPos": { "h": 8, "w": 12, "x": 0, "y": 0 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [
        { "refId": "A", "expr": "sum by (status) (rate(buildkit_builds_total[5m])) * 60", "legendFormat": "{{status}}" },
        { "refId": "B", "expr": "absent(sum by (status) (rate(buildkit_builds_total[5m]))) * 0", "legendFormat": "自启动尚无构建" }
      ]
    },
    {
      "id": 2, "type": "timeseries", "title": "构建步数（按类型，次/分）",
      "description": "原生 instrument 懒实例化：序列随首次构建创建；灰线「自启动尚无构建」出现 = 序列尚不存在，跑一次构建即点亮",
      "gridPos": { "h": 8, "w": 12, "x": 12, "y": 0 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0 }, "overrides": [] },
      "targets": [
        { "refId": "A", "expr": "sum by (kind) (rate(buildkit_builds_steps_total[5m])) * 60", "legendFormat": "{{kind}}" },
        { "refId": "B", "expr": "absent(sum by (kind) (rate(buildkit_builds_steps_total[5m]))) * 0", "legendFormat": "自启动尚无构建" }
      ]
    },
    {
      "id": 3, "type": "timeseries", "title": "构建耗时 p95（秒，无构建时空白属预期）",
      "description": "idle（5 分钟窗口内无构建）时 histogram_quantile 输出 NaN，属零速率正确语义；自启动尚无构建时本面板空白亦属预期",
      "gridPos": { "h": 8, "w": 12, "x": 0, "y": 8 },
      "fieldConfig": { "defaults": { "unit": "s", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "histogram_quantile(0.95, sum by (le) (rate(buildkit_build_duration_seconds_bucket[5m])))", "legendFormat": "p95" } ]
    },
    {
      "id": 4, "type": "timeseries", "title": "构建平均耗时（秒，无构建时空白属预期）",
      "description": "idle（5 分钟窗口内无构建）时 _sum/_count 速率商为 NaN，属零速率正确语义；自启动尚无构建时本面板空白亦属预期",
      "gridPos": { "h": 8, "w": 12, "x": 12, "y": 8 },
      "fieldConfig": { "defaults": { "unit": "s", "min": 0 }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "sum(rate(buildkit_build_duration_seconds_sum[5m])) / sum(rate(buildkit_build_duration_seconds_count[5m]))", "legendFormat": "均值" } ]
    },
    {
      "id": 5, "type": "stat", "title": "构建总数（累计）",
      "description": "sentinel：序列不存在（自启动尚无构建）时显示「尚无构建」；序列存在后显示 buildkitd 本进程累计构建完成数（重启归零）",
      "gridPos": { "h": 6, "w": 12, "x": 0, "y": 16 },
      "fieldConfig": { "defaults": { "unit": "none", "mappings": [ { "type": "value", "options": { "match": "-1", "result": { "text": "尚无构建", "color": "text", "index": 0 } } } ] }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "sum(buildkit_builds_total) or vector(-1)", "legendFormat": "总数" } ]
    },
    {
      "id": 6, "type": "stat", "title": "采集端点（buildkitd）",
      "gridPos": { "h": 6, "w": 12, "x": 12, "y": 16 },
      "fieldConfig": { "defaults": { "unit": "none", "min": 0, "max": 1, "thresholds": { "mode": "absolute", "steps": [ { "color": "red", "value": null }, { "color": "green", "value": 1 } ] } }, "overrides": [] },
      "targets": [ { "refId": "A", "expr": "up{job=\"buildkitd\"}", "legendFormat": "{{job}}" } ]
    }
  ]
}
EOF
sed -i "s|__HOST__|${HOST}|g" "${DASH_OUT}/andops-buildkit.json"
log "[configure-monitor]   已写入供给生成面板 andops-buildkit（构建级 instrument）"

# ---- 迁移：写前清空 → 等一个 provisioning 周期 → 写新集合（design D4）----
# 依据：provider disableDeletion=false，文件移除即删除对应 dashboard；
#       uid 变更后旧记录 [必须] 先消失，否则 DB 里会留下无法被任何文件管理的孤儿。
# 集合比较：文件集合一致时不清空（避免无意义的可视窗口）；不一致才进入迁移窗口。
desired="$(find "${DASH_OUT}" -maxdepth 1 -name '*.json' -printf '%f\n' 2>/dev/null | sort)"
mkdir -p "${GRAFANA_DASHBOARDS_DIR}"
current="$(find "${GRAFANA_DASHBOARDS_DIR}" -maxdepth 1 -name '*.json' -printf '%f\n' 2>/dev/null | sort)"
if [ "${current}" = "${desired}" ]; then
    log "[configure-monitor]   看板集合已一致（$(printf '%s\n' "${desired}" | grep -c .) 件命名制式）——跳过迁移窗口"
else
    log "[configure-monitor]   迁移窗口：清空 ${GRAFANA_DASHBOARDS_DIR} 的旧看板，等待 12s（provider 周期 10s + 余量）..."
    rm -f "${GRAFANA_DASHBOARDS_DIR}"/*.json 2>/dev/null || true
    sleep 12
fi
cp -f "${DASH_OUT}"/*.json "${GRAFANA_DASHBOARDS_DIR}"/
log "[configure-monitor]   已写入看板 $(find "${GRAFANA_DASHBOARDS_DIR}" -maxdepth 1 -name '*.json' | wc -l) 个（folder AndOps）"

systemctl restart grafana-server

# ---- [9/9] K8s 集群监控（可选） ----
has_k8s() {
    command -v kubectl >/dev/null 2>&1 || return 1
    kubectl get nodes >/dev/null 2>&1 || return 1
    curl -fsS --max-time 5 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1 || return 1
    return 0
}

if has_k8s; then
    log "[configure-monitor] [9/9] 配置 K8s 集群监控 ..."
    node_name="$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')"
    [ -n "${node_name}" ] || die "无法获取节点名"
    curl -fsS --max-time 5 "http://127.0.0.1:5000/v2/kube-state-metrics/kube-state-metrics/tags/list" 2>/dev/null | grep -q "${KSM_VERSION}" \
        || die "本地库缺 KSM 镜像（prepare 未完成）"
    kubectl create namespace "${MONITOR_NS}" >/dev/null 2>&1 || true

    kubectl apply -f - <<EOF
apiVersion: v1
kind: ServiceAccount
metadata: { name: prometheus, namespace: ${MONITOR_NS} }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: { name: prometheus-metrics-reader }
rules:
  - apiGroups: [""]
    resources: ["nodes", "nodes/metrics", "nodes/spec", "nodes/proxy", "pods", "services", "endpoints", "namespaces"]
    verbs: ["get", "list", "watch"]
  - nonResourceURLs: ["/metrics"]
    verbs: ["get"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata: { name: prometheus-metrics-reader }
roleRef: { apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: prometheus-metrics-reader }
subjects:
  - kind: ServiceAccount
    name: prometheus
    namespace: ${MONITOR_NS}
---
apiVersion: v1
kind: Secret
metadata:
  name: prometheus-token
  namespace: ${MONITOR_NS}
  annotations: { kubernetes.io/service-account.name: prometheus }
type: kubernetes.io/service-account-token
EOF

    token="$(kubectl get secret prometheus-token -n "${MONITOR_NS}" -o jsonpath='{.data.token}' | base64 -d)"
    [ -n "${token}" ] || die "无法获取 Prometheus SA token"
    printf '%s' "${token}" > /etc/prometheus/kubelet-token
    chown prometheus:prometheus /etc/prometheus/kubelet-token
    chmod 600 /etc/prometheus/kubelet-token

    kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kube-state-metrics
  namespace: ${MONITOR_NS}
  labels: { app.kubernetes.io/name: kube-state-metrics }
spec:
  replicas: 1
  selector:
    matchLabels: { app.kubernetes.io/name: kube-state-metrics }
  template:
    metadata:
      labels: { app.kubernetes.io/name: kube-state-metrics }
    spec:
      serviceAccountName: kube-state-metrics
      containers:
        - name: kube-state-metrics
          image: ${IMAGE_REPOSITORY}/kube-state-metrics/kube-state-metrics:${KSM_VERSION}
          ports:
            - { containerPort: 8080, name: http-metrics }
            - { containerPort: 8081, name: telemetry }
---
apiVersion: v1
kind: Service
metadata:
  name: kube-state-metrics
  namespace: ${MONITOR_NS}
  labels: { app.kubernetes.io/name: kube-state-metrics }
spec:
  type: NodePort
  ports:
    - { name: http-metrics, port: 8080, targetPort: 8080, nodePort: 30808 }
  selector: { app.kubernetes.io/name: kube-state-metrics }
---
apiVersion: v1
kind: ServiceAccount
metadata: { name: kube-state-metrics, namespace: ${MONITOR_NS} }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: { name: kube-state-metrics }
rules:
  - apiGroups: [""]
    resources: ["configmaps","secrets","nodes","pods","services","serviceaccounts","resourcequotas","replicationcontrollers","limitranges","persistentvolumeclaims","persistentvolumes","namespaces","endpoints"]
    verbs: ["list","watch"]
  - apiGroups: ["apps"]
    resources: ["statefulsets","daemonsets","deployments","replicasets"]
    verbs: ["list","watch"]
  - apiGroups: ["batch"]
    resources: ["cronjobs","jobs"]
    verbs: ["list","watch"]
  - apiGroups: ["autoscaling"]
    resources: ["horizontalpodautoscalers"]
    verbs: ["list","watch"]
  - apiGroups: ["networking.k8s.io"]
    resources: ["networkpolicies","ingressclasses","ingresses"]
    verbs: ["list","watch"]
  - apiGroups: ["storage.k8s.io"]
    resources: ["storageclasses","volumeattachments"]
    verbs: ["list","watch"]
  - apiGroups: ["policy"]
    resources: ["poddisruptionbudgets"]
    verbs: ["list","watch"]
  - apiGroups: ["coordination.k8s.io"]
    resources: ["leases"]
    verbs: ["list","watch"]
  - apiGroups: ["certificates.k8s.io"]
    resources: ["certificatesigningrequests"]
    verbs: ["list","watch"]
  - apiGroups: ["discovery.k8s.io"]
    resources: ["endpointslices"]
    verbs: ["list","watch"]
  - apiGroups: ["admissionregistration.k8s.io"]
    resources: ["mutatingwebhookconfigurations","validatingwebhookconfigurations"]
    verbs: ["list","watch"]
  - apiGroups: ["rbac.authorization.k8s.io"]
    resources: ["clusterrolebindings","clusterroles","rolebindings","roles"]
    verbs: ["list","watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata: { name: kube-state-metrics }
roleRef: { apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: kube-state-metrics }
subjects:
  - kind: ServiceAccount
    name: kube-state-metrics
    namespace: ${MONITOR_NS}
EOF
    kubectl rollout status deploy/kube-state-metrics -n "${MONITOR_NS}" --timeout=120s

    cat >> /etc/prometheus/prometheus.yml <<EOF

  - job_name: 'kubernetes-apiservers'
    scheme: https
    tls_config: { insecure_skip_verify: true }
    authorization: { credentials_file: /etc/prometheus/kubelet-token }
    static_configs:
      - targets: ['127.0.0.1:6443']
    relabel_configs:
      - { target_label: cluster, replacement: kubernetes }

  - job_name: 'kubernetes-nodes'
    scheme: https
    tls_config: { insecure_skip_verify: true }
    authorization: { credentials_file: /etc/prometheus/kubelet-token }
    static_configs:
      - targets: ['127.0.0.1:10250']
    relabel_configs:
      - { source_labels: [__address__], target_label: instance, replacement: '${SERVER_IP}' }
      - { target_label: cluster, replacement: kubernetes }
      - { target_label: node, replacement: "${node_name}" }

  - job_name: 'kubernetes-nodes-cadvisor'
    scheme: https
    metrics_path: /metrics/cadvisor
    tls_config: { insecure_skip_verify: true }
    authorization: { credentials_file: /etc/prometheus/kubelet-token }
    static_configs:
      - targets: ['127.0.0.1:10250']
    relabel_configs:
      - { source_labels: [__address__], target_label: instance, replacement: '${SERVER_IP}' }
      - { target_label: cluster, replacement: kubernetes }
      - { target_label: node, replacement: "${node_name}" }

  - job_name: 'kube-state-metrics'
    static_configs:
      - targets: ['127.0.0.1:30808']
    relabel_configs:
      - { target_label: cluster, replacement: kubernetes }

  - job_name: 'kubernetes-controller-manager'
    scheme: https
    tls_config: { insecure_skip_verify: true }
    authorization: { credentials_file: /etc/prometheus/kubelet-token }
    static_configs:
      - targets: ['127.0.0.1:10257']
    relabel_configs:
      - { target_label: cluster, replacement: kubernetes }

  - job_name: 'kubernetes-scheduler'
    scheme: https
    tls_config: { insecure_skip_verify: true }
    authorization: { credentials_file: /etc/prometheus/kubelet-token }
    static_configs:
      - targets: ['127.0.0.1:10259']
    relabel_configs:
      - { target_label: cluster, replacement: kubernetes }

  - job_name: 'etcd'
    scheme: http
    static_configs:
      - targets: ['127.0.0.1:2381']
    relabel_configs:
      - { target_label: cluster, replacement: kubernetes }
EOF
    chown prometheus:prometheus /etc/prometheus/prometheus.yml
    systemctl restart prometheus
else
    log "[configure-monitor] [9/9] 未检测到本机 K8s 集群/本地 registry，跳过 K8s 监控（仅本机三件套）"
fi

# ---- 验证 ----
log "[configure-monitor] 验证 ..."
ok=1
for port_svc in "9090 prometheus" "9100 node_exporter" "3000 grafana-server"; do
    port="${port_svc%% *}"; svc="${port_svc##* }"
    for i in $(seq 1 10); do
        curl -fsS --max-time 5 "http://127.0.0.1:${port}" >/dev/null 2>&1 && break
        [ "${i}" = "10" ] || sleep 2
    done
    if curl -fsS --max-time 5 "http://127.0.0.1:${port}" >/dev/null 2>&1; then
        log "[configure-monitor]   OK  ${svc} 监听 ${port}"
    else
        log "[configure-monitor]   FAIL ${svc} 端口 ${port} 不可达"; ok=0
    fi
done
promtool check config /etc/prometheus/prometheus.yml >/dev/null 2>&1 \
    && log "[configure-monitor]   OK  promtool check config 通过" \
    || { log "[configure-monitor]   FAIL prometheus 配置不合法"; ok=0; }
if command -v chronyc >/dev/null 2>&1; then
    sys_time="$(chronyc tracking 2>/dev/null | awk '/System time/ {print $4; exit}')"
    if [ -n "${sys_time}" ] && awk -v t="${CLOCK_OFFSET_THRESHOLD}" "BEGIN{exit !(${sys_time} <= t)}"; then
        log "[configure-monitor]   OK  时钟偏移 ${sys_time}s（阈值 ${CLOCK_OFFSET_THRESHOLD}s）"
    else
        log "[configure-monitor]   FAIL 时钟偏移 ${sys_time:-未知}（阈值 ${CLOCK_OFFSET_THRESHOLD}s）"; ok=0
    fi
fi
[ -f /etc/grafana/provisioning/datasources/prometheus.yaml ] \
    && log "[configure-monitor]   OK  Grafana 数据源已配置" \
    || { log "[configure-monitor]   FAIL Grafana 数据源缺失"; ok=0; }
[ "${ok}" = "1" ] || die "监控验证失败（见上）"
# 供给卫生：清理本段暂存（用完即弃；对齐 configure-buildkit / configure-helm / configure-runtime）
rm -rf "${STAGE_DIR}"
log "[configure-monitor] 完成（Grafana: http://${SERVER_IP}:3000 admin/admin；Prometheus: http://${SERVER_IP}:9090）"
