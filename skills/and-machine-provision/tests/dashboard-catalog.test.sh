#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/dashboard-catalog
# @desc:      看板清单守卫（确定性、离线）：断言清单表完整、上游 revision 取自
#             machine.grafana_dashboard_revisions（缺失即 fail-fast、脚本内不出现
#             latest 修订），以及 naming / provisioning 面与规范一致。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
ROOT="$(cd "${SKILL}/../.." && pwd)"
LIB="${SKILL}/scripts/lib/monitor-dashboards.lib.sh"
PREP="${SKILL}/scripts/provision/prepare-monitor.sh"
CFG="${SKILL}/scripts/provision/configure-monitor.sh"
DEFAULTS="${ROOT}/norms/defaults/agents-defaults.yaml"

# 提供 die / log（清单表与两个脚本同源依赖这两个原语）
# shellcheck source=../scripts/lib/baseline.env
. "${SKILL}/scripts/lib/baseline.env"
# shellcheck source=../scripts/lib/monitor-dashboards.lib.sh
. "${LIB}"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

# 注入值唯一来源：agents-defaults.yaml（测试不复制一份字面版本）
GRAFANA_DASHBOARD_REVISIONS="$(sed -n 's/^  grafana_dashboard_revisions:[[:space:]]*"\(.*\)"/\1/p' "${DEFAULTS}" | head -1 | tr -d '\r')"
export GRAFANA_DASHBOARD_REVISIONS

echo "清单表（单一权威：lib/monitor-dashboards.lib.sh）"
t "行数为 5" "5" "${#MONITOR_DASHBOARDS[@]}"
uids="$(for r in "${MONITOR_DASHBOARDS[@]}"; do IFS='|' read -r _s _i _sl u _ti <<< "${r}"; printf '%s\n' "${u}"; done)"
t "uid 唯一" "5" "$(printf '%s\n' "${uids}" | sort -u | wc -l | tr -d ' ')"
t "uid 全部 andops- 前缀" "0" "$(printf '%s\n' "${uids}" | grep -vc '^andops-')"
titles="$(for r in "${MONITOR_DASHBOARDS[@]}"; do IFS='|' read -r _s _i _sl _u ti <<< "${r}"; printf '%s\n' "${ti}"; done)"
t "标题全部「AndOps · 」前缀" "0" "$(printf '%s\n' "${titles}" | grep -vc '^AndOps · ')"
t "上游 3 行 / 自产 2 行" "3/2" "$(printf '%s\n' "${MONITOR_DASHBOARDS[@]}" | grep -c '^upstream')/$(printf '%s\n' "${MONITOR_DASHBOARDS[@]}" | grep -c '^generated')"

echo "上游 revision：取自 machine.grafana_dashboard_revisions"
t "defaults 键存在且可解析" "1860:46,13332:12,16367:1" "${GRAFANA_DASHBOARD_REVISIONS}"
t "1860" "46" "$(dashboard_revision 1860)"
t "13332" "12" "$(dashboard_revision 13332)"
t "16367" "1" "$(dashboard_revision 16367)"

echo "prepare-monitor：按固定 revision 下载，不回落 latest"
t "prepare-monitor 无 latest 下载" "0" "$(grep -c 'revisions/latest\|revisions/${rev}/latest' "${PREP}" || true)"
t "prepare-monitor 按 revision 拼 URL" "1" "$(grep -c 'revisions/${rev}/download' "${PREP}")"
t "prepare-monitor 从清单表取行（不硬编码 grafana.com id）" "0" "$(grep -c 'for pair in .*1860' "${PREP}" || true)"

echo "revision 缺失：fail-fast 且提示指向默认值键"
err="$(GRAFANA_DASHBOARD_REVISIONS="" dashboard_revision 1860 2>&1)" && rc=0 || rc=$?
t "缺失时非零退出" "non-zero" "$([ "${rc:-1}" -ne 0 ] && echo non-zero || echo zero)"
t "stderr 指向 machine.grafana_dashboard_revisions" "1" "$(case "${err}" in *machine.grafana_dashboard_revisions*) echo 1 ;; *) echo 0 ;; esac)"

echo "下载段落盘命名（假 am_dl 桩，不触网）"
tmpdir="$(mktemp -d)"
mkdir -p "${tmpdir}/dashboards"
: > "${tmpdir}/dashboards/1860-node-exporter-full.json"   # 旧命名遗留件，应被幂等清理
{
    printf 'CACHE_DIR=%q\n' "${tmpdir}"
    printf 'GRAFANA_DASHBOARD_REVISIONS=%q\n' "${GRAFANA_DASHBOARD_REVISIONS}"
    cat "${SKILL}/scripts/lib/baseline.env"
    printf '\nam_dl() { : > "$2"; }\n'
    cat "${LIB}"
    printf '\n'
    awk '/^# ---- 下载监控自带看板/{f=1} /^# ---- 验证/{f=0} f' "${PREP}"
} > "${tmpdir}/run-download.sh"
bash "${tmpdir}/run-download.sh" >/dev/null 2>&1
t "落盘文件数为 3" "3" "$(find "${tmpdir}/dashboards" -maxdepth 1 -name '*.json' 2>/dev/null | wc -l | tr -d ' ')"
t "落盘文件名带固定 revision" "13332-r12.json 16367-r1.json 1860-r46.json" \
    "$(find "${tmpdir}/dashboards" -maxdepth 1 -name '*.json' -printf '%f\n' 2>/dev/null | sort | tr '\n' ' ' | sed 's/ $//')"
t "旧命名缓存件已收敛清理" "0" "$(find "${tmpdir}/dashboards" -maxdepth 1 -name '*-node-exporter-full.json' 2>/dev/null | wc -l | tr -d ' ')"
rm -rf "${tmpdir}"

echo "configure-monitor：folder / jq 依赖 / 迁移窗口"
t "provider folder 为 AndOps" "1" "$(grep -cF "folder: 'AndOps'" "${CFG}")"
t "不留 General 空 folder" "0" "$(grep -cF "folder: ''" "${CFG}" || true)"
t "apt 依赖含 jq" "1" "$(grep -cE 'apt-get install -y .*jq' "${CFG}")"
t "jq 缺失即 die" "1" "$(grep -cF 'command -v jq >/dev/null 2>&1 || die' "${CFG}")"
t "写前清空旧 JSON" "1" "$(grep -cF 'rm -f "${GRAFANA_DASHBOARDS_DIR}"/*.json' "${CFG}")"
t "迁移窗口 ≥12s" "1" "$(grep -cF 'sleep 12' "${CFG}")"
t "日志明示迁移窗口" "1" "$(grep -cF '迁移窗口：清空' "${CFG}")"

echo "自产看板：uid / 标题与清单行一致（design D6）"
for row in "${MONITOR_DASHBOARDS[@]}"; do
    IFS='|' read -r src id slug uid title <<< "${row}"
    [ "${src}" = "generated" ] || continue
    t "自产 ${uid} 的 uid 与清单一致" "1" "$(grep -cF "\"uid\": \"${uid}\"" "${CFG}")"
    t "自产 ${uid} 的标题与清单一致" "1" "$(grep -cF "\"title\": \"${title}\"" "${CFG}")"
done

echo "上游件 jq 改写（假样本，不触网）"
if ! command -v jq >/dev/null 2>&1; then
    t "jq 可用（上游改写前置）" "1" "0"
else
    rt="$(mktemp -d)"
    mkdir -p "${rt}/cache"
    for row in "${MONITOR_DASHBOARDS[@]}"; do
        IFS='|' read -r src id slug uid title <<< "${row}"
        [ "${src}" = "upstream" ] || continue
        rev="$(dashboard_revision "${id}")"
        printf '{"uid":"orig-%s","title":"Upstream %s","tags":["upstream"],"panels":[{"targets":[{"expr":"keep_me_%s"}]}]}\n' \
            "${id}" "${id}" "${id}" > "${rt}/cache/${id}-r${rev}.json"
    done
    {
        printf 'STAGE_DIR=%q\n' "${rt}"
        printf 'DASHBOARDS_DIR=%q\n' "${rt}/cache"
        printf 'HOST=%q\n' "test-host"
        printf 'GRAFANA_DASHBOARD_REVISIONS=%q\n' "${GRAFANA_DASHBOARD_REVISIONS}"
        cat "${SKILL}/scripts/lib/baseline.env"
        cat "${LIB}"
        printf '\n'
        awk '/^# ---- 看板集合在暂存区构建/{f=1} /^# ---- 供给生成面板（第二类来源/{f=0} f' "${CFG}"
    } > "${rt}/run-rewrite.sh"
    bash "${rt}/run-rewrite.sh" >/dev/null 2>&1
    out="${rt}/dashboards-out"
    t "改写后文件数为 3" "3" "$(find "${out}" -maxdepth 1 -name '*.json' 2>/dev/null | wc -l | tr -d ' ')"
    t "文件名 = <uid>.json" "andops-kube-compute.json andops-kube-state.json andops-node.json" \
        "$(find "${out}" -maxdepth 1 -name '*.json' -printf '%f\n' 2>/dev/null | sort | tr '\n' ' ' | sed 's/ $//')"
    for row in "${MONITOR_DASHBOARDS[@]}"; do
        IFS='|' read -r src id slug uid title <<< "${row}"
        [ "${src}" = "upstream" ] || continue
        rev="$(dashboard_revision "${id}")"
        f="${out}/${uid}.json"
        t "${uid} uid 已改写" "${uid}" "$(jq -r '.uid' "${f}" 2>/dev/null)"
        t "${uid} 标题取自清单" "${title}" "$(jq -r '.title' "${f}" 2>/dev/null)"
        t "${uid} tags 五项且含 source:upstream / machine:test-host" "5|1|1" \
            "$(jq -r '[(.tags|length), ([.tags[]|select(.=="source:upstream")]|length), ([.tags[]|select(.=="machine:test-host")]|length)] | map(tostring) | join("|")' "${f}" 2>/dev/null)"
        t "${uid} description 含 grafana.com id" "1" \
            "$(jq -r '.description' "${f}" 2>/dev/null | grep -cF "grafana.com ${id}")"
        t "${uid} description 含 r${rev}" "1" "$(jq -r '.description' "${f}" 2>/dev/null | grep -cF "r${rev}")"
        t "${uid} 面板查询原样保留" "keep_me_${id}" "$(jq -r '.panels[0].targets[0].expr' "${f}" 2>/dev/null)"
    done
    rm -rf "${rt}"
fi

echo
printf 'dashboard-catalog.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
