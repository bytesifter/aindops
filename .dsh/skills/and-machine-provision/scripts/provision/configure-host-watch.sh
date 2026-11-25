#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/provision/configure-host-watch
# @desc:      配置·系统版本监测（machine-standards.md §4.16）：安装周期快照单元
#             （service + timer）与快照脚本，产出两份本机消费面：
#               · /var/lib/andops/host-baseline.state —— check 的「系统版本监测」判定输入；
#               · /var/lib/node_exporter/textfile/host_baseline.prom —— 指标（可接告警）。
#             预置四键下限（来源唯一：agents-defaults.yaml 的 machine.host_baseline），
#             比较实现与 payload 同源导出（[禁止] 在机器上另抄一份）。
#             幂等：文件内容一致即不写、不 `daemon-reload`；状态文件已存在则不重启快照服务。
#             pre 空、risk 空——不依赖 runtime/registry/k8s，旧机也能装监测。
# @type:      configure（写动作；目标侧 payload）
# ================================================================
set -euo pipefail

HOST_BASELINE_OS_FAMILY="${HOST_BASELINE_OS_FAMILY:?缺 HOST_BASELINE_OS_FAMILY：见 norms/defaults/agents-defaults.yaml 的 machine.host_baseline.os_family（由调用方注入）}"
HOST_BASELINE_OS_MIN="${HOST_BASELINE_OS_MIN:?缺 HOST_BASELINE_OS_MIN：见 norms/defaults/agents-defaults.yaml 的 machine.host_baseline.os_min（由调用方注入）}"
HOST_BASELINE_KERNEL_MIN="${HOST_BASELINE_KERNEL_MIN:?缺 HOST_BASELINE_KERNEL_MIN：见 norms/defaults/agents-defaults.yaml 的 machine.host_baseline.kernel_min（由调用方注入）}"
HOST_BASELINE_APPARMOR_MIN="${HOST_BASELINE_APPARMOR_MIN:?缺 HOST_BASELINE_APPARMOR_MIN：见 norms/defaults/agents-defaults.yaml 的 machine.host_baseline.apparmor_min（由调用方注入）}"

log() { printf '[configure-host-watch] %s\n' "$*"; }
die() { printf '[configure-host-watch][ERROR] %s\n' "$*" >&2; exit 1; }

LIB_DIR=/usr/local/lib/andops
CONF="${LIB_DIR}/host-baseline.conf"
WATCH_BIN=/usr/local/sbin/andops-host-baseline-watch
STATE=/var/lib/andops/host-baseline.state
TEXTFILE_DIR=/var/lib/node_exporter/textfile
TEXTFILE="${TEXTFILE_DIR}/host_baseline.prom"
SVC=/etc/systemd/system/host-baseline-watch.service
TMR=/etc/systemd/system/host-baseline-watch.timer

command -v am_version_ge >/dev/null 2>&1 \
    || die "缺 am_version_ge（应由 am_pipe_payload 串接 lib/version-compare.lib.sh；检查转发链）"

STAGE="$(mktemp -d /root/andops-host-watch.XXXXXX)"
trap 'rm -rf "${STAGE}"' EXIT

# ---- 1) 下限配置（字面量只来自注入键，[禁止] 在本脚本内写死版本）----
cat > "${STAGE}/host-baseline.conf" <<EOF
# 由 and-machine-provision ensure-host-watch 生成（[禁止] 手改）
# 下限值来源唯一：norms/defaults/agents-defaults.yaml 的 machine.host_baseline
HOST_BASELINE_OS_FAMILY='${HOST_BASELINE_OS_FAMILY}'
HOST_BASELINE_OS_MIN='${HOST_BASELINE_OS_MIN}'
HOST_BASELINE_KERNEL_MIN='${HOST_BASELINE_KERNEL_MIN}'
HOST_BASELINE_APPARMOR_MIN='${HOST_BASELINE_APPARMOR_MIN}'
EOF

# ---- 2) 比较器：从本次 payload 的同源实现导出（单一来源，[禁止] 手抄）----
{
    printf '#!/usr/bin/env bash\n'
    printf '# 由 and-machine-provision ensure-host-watch 生成（源：lib/version-compare.lib.sh）\n'
    declare -f am_version_ge
} > "${STAGE}/version-compare.lib.sh"

# ---- 3) 快照脚本（静态文本；运行时读上面的 conf 与比较器）----
cat > "${STAGE}/host-baseline-watch" <<'WATCH'
#!/usr/bin/env bash
# 宿主基线周期快照（由 and-machine-provision ensure-host-watch 安装；[禁止] 手改）
# 只读宿主值 + 写自有状态文件与 textfile 指标；不发任何配置写动作。
set -uo pipefail
. /usr/local/lib/andops/host-baseline.conf
. /usr/local/lib/andops/version-compare.lib.sh
STATE=/var/lib/andops/host-baseline.state
TEXTFILE=/var/lib/node_exporter/textfile/host_baseline.prom

family="$(awk -F= '/^ID=/{gsub(/"/,"",$2);print $2}' /etc/os-release)"
version="$(awk -F= '/^VERSION_ID=/{gsub(/"/,"",$2);print $2}' /etc/os-release)"
kernel="$(uname -r)"
apparmor=""
if command -v apparmor_parser >/dev/null 2>&1; then
    apparmor="$(apparmor_parser --version 2>/dev/null | awk '{print $NF; exit}')"
fi

ok=1; detail=""
[ "${family}" = "${HOST_BASELINE_OS_FAMILY}" ] \
    || { ok=0; detail="${detail}OS发行版=${family:-未测得}（期望 ${HOST_BASELINE_OS_FAMILY}）;"; }
am_version_ge "${version}" "${HOST_BASELINE_OS_MIN}" \
    || { ok=0; detail="${detail}OS版本=${version:-未测得}（下限 ${HOST_BASELINE_OS_MIN}）;"; }
am_version_ge "${kernel}" "${HOST_BASELINE_KERNEL_MIN}" \
    || { ok=0; detail="${detail}内核=${kernel:-未测得}（下限 ${HOST_BASELINE_KERNEL_MIN}）;"; }
if [ -z "${apparmor}" ]; then
    ok=0; detail="${detail}AppArmor=未安装（下限 ${HOST_BASELINE_APPARMOR_MIN}）;"
elif ! am_version_ge "${apparmor}" "${HOST_BASELINE_APPARMOR_MIN}"; then
    ok=0; detail="${detail}AppArmor=${apparmor}（下限 ${HOST_BASELINE_APPARMOR_MIN}）;"
fi

# 与上次快照比漂移：只留痕，不判红（判红归 check 的基线三项）
drift=0; drift_fields=""
if [ -f "${STATE}" ]; then
    prev="$(sed -n 's/^\(OS_FAMILY\|OS_VERSION\|KERNEL\|APPARMOR\)=//p' "${STATE}" | paste -sd'|' -)"
    old_family="$(printf '%s' "${prev}" | cut -d'|' -f1)"
    old_version="$(printf '%s' "${prev}" | cut -d'|' -f2)"
    old_kernel="$(printf '%s' "${prev}" | cut -d'|' -f3)"
    old_apparmor="$(printf '%s' "${prev}" | cut -d'|' -f4)"
    [ "${old_family}" = "${family}" ]     || { drift=1; drift_fields="${drift_fields}OS发行版(${old_family}->${family}) "; }
    [ "${old_version}" = "${version}" ]   || { drift=1; drift_fields="${drift_fields}OS版本(${old_version}->${version}) "; }
    [ "${old_kernel}" = "${kernel}" ]     || { drift=1; drift_fields="${drift_fields}内核(${old_kernel}->${kernel}) "; }
    [ "${old_apparmor}" = "${apparmor}" ] || { drift=1; drift_fields="${drift_fields}AppArmor(${old_apparmor}->${apparmor}) "; }
    drift_fields="${drift_fields% }"
fi

now="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
next_state="# 由 and-machine-provision ensure-host-watch 周期生成（[禁止] 手改；消费方见 machine-standards.md §4.16）
CHECKED_AT=${now}
OS_FAMILY=${family}
OS_VERSION=${version}
KERNEL=${kernel}
APPARMOR=${apparmor}
BASELINE_OK=${ok}
BASELINE_DETAIL=${detail}
DRIFT=${drift}
DRIFT_FIELDS=${drift_fields}"

mkdir -p "$(dirname "${STATE}")/.tmp"
printf '%s\n' "${next_state}" > "$(dirname "${STATE}")/.tmp/host-baseline.state.$$"
mv -f "$(dirname "${STATE}")/.tmp/host-baseline.state.$$" "${STATE}"

next_prom="# HELP andops_host_baseline_ok 宿主基线是否达标（1=全部达到下限）
# TYPE andops_host_baseline_ok gauge
andops_host_baseline_ok ${ok}
# HELP andops_host_baseline_drift 本次实测与上次快照是否发生漂移（1=有漂移）
# TYPE andops_host_baseline_drift gauge
andops_host_baseline_drift ${drift}
# HELP andops_host_baseline_checked_at_timestamp_seconds 最近一次快照时间（Unix 秒）
# TYPE andops_host_baseline_checked_at_timestamp_seconds gauge
andops_host_baseline_checked_at_timestamp_seconds $(date -u +%s)"
mkdir -p "$(dirname "${TEXTFILE}")"
printf '%s\n' "${next_prom}" > "$(dirname "${TEXTFILE}")/.host_baseline.prom.$$"
mv -f "$(dirname "${TEXTFILE}")/.host_baseline.prom.$$" "${TEXTFILE}"
WATCH

# ---- 4) 单元（三项 timer 指令见 §4.16）----
cat > "${STAGE}/host-baseline-watch.service" <<EOF
[Unit]
Description=andops 宿主基线快照（系统版本漂移留痕）
After=local-fs.target

[Service]
Type=oneshot
ExecStart=${WATCH_BIN}
EOF
cat > "${STAGE}/host-baseline-watch.timer" <<EOF
[Unit]
Description=andops 宿主基线周期快照（开机 2 分钟后 + 每小时）

[Timer]
OnBootSec=2min
OnCalendar=hourly
Persistent=true
AccuracySec=1min
Unit=host-baseline-watch.service

[Install]
WantedBy=timers.target
EOF

# ---- 5) 幂等安装：内容一致即不写（[禁止] 无谓改写触发 daemon-reload）----
changed=0
install_if_changed() { # $1=源  $2=目标  $3=模式
    if [ -f "$2" ] && cmp -s "$1" "$2"; then return 0; fi
    install -D -m "$3" "$1" "$2"
    changed=1
}
mkdir -p "${LIB_DIR}" "$(dirname "${WATCH_BIN}")"
install_if_changed "${STAGE}/host-baseline.conf"      "${CONF}"      0644
install_if_changed "${STAGE}/version-compare.lib.sh"  "${LIB_DIR}/version-compare.lib.sh" 0644
install_if_changed "${STAGE}/host-baseline-watch"     "${WATCH_BIN}" 0755
install_if_changed "${STAGE}/host-baseline-watch.service" "${SVC}"  0644
install_if_changed "${STAGE}/host-baseline-watch.timer"   "${TMR}"  0644

if [ "${changed}" = "1" ]; then
    systemctl daemon-reload
    log "单元 / 脚本已更新并 daemon-reload"
else
    log "内容一致，跳过写入与 daemon-reload"
fi

systemctl enable --now host-baseline-watch.timer >/dev/null 2>&1 \
    || die "host-baseline-watch.timer enable/start 失败"

# 首跑：状态文件缺失才触发（已存在则不重启——重复供给不得扰动快照节奏）
if [ ! -f "${STATE}" ]; then
    systemctl start host-baseline-watch.service || die "快照首跑失败（见 journalctl -u host-baseline-watch）"
fi

# ---- 6) 验证（[禁止] 只看 is-active：必须看到状态文件与指标的实际内容）----
[ -f "${STATE}" ] || die "状态文件未生成：${STATE}"
grep -q '^CHECKED_AT=' "${STATE}" || die "状态文件缺 CHECKED_AT：${STATE}"
[ -s "${TEXTFILE}" ] || die "textfile 指标未生成或为空：${TEXTFILE}"
grep -q '^andops_host_baseline_ok ' "${TEXTFILE}" || die "textfile 缺 andops_host_baseline_ok：${TEXTFILE}"
systemctl is-enabled --quiet host-baseline-watch.timer || die "timer 未 enable"
systemctl is-active --quiet host-baseline-watch.timer || die "timer 未 active"
log "完成（状态 ${STATE}；指标 ${TEXTFILE}；timer hourly）"
