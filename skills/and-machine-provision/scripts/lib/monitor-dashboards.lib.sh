#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/lib/monitor-dashboards
# @desc:      监控看板清单（单一权威）：prepare-monitor（按 revision 下载）与
#             configure-monitor（供给 / 改写元数据）共用同一张表，
#             避免 id/slug 与 uid/title 两处各写一半而漂移。
#             命名规则见 references/machine-standards.md §4.12。
#             由 provision.sh 前置到两个 monitor payload（不新增独立转发点）。
# @type:      lib（定义表与函数，不执行动作；不设 set -e）
# ================================================================

# 字段：source|id|slug|uid|title
#   upstream  = 来源 grafana.com（id / slug 用于取数；revision 见 machine.grafana_dashboard_revisions）
#   generated = 供给自绘（id / slug 留空）
MONITOR_DASHBOARDS=(
    "upstream|1860|node-exporter-full|andops-node|AndOps · 节点资源总览"
    "upstream|13332|kube-state-metrics-v2|andops-kube-state|AndOps · 集群对象与配额"
    "upstream|16367|kubernetes-compute-resources-node-pods|andops-kube-compute|AndOps · 节点容器资源"
    "generated|||andops-observability|AndOps · 算力占用（整机 / 容器 / 执行器）"
    "generated|||andops-buildkit|AndOps · 构建级指标"
)

# 上游件 revision：唯一来源 norms/defaults/agents-defaults.yaml 的 machine.grafana_dashboard_revisions。
# 缺失即 fail-fast：[禁止] 回落 revisions/latest —— 那正是两台机器对不齐的根因。
dashboard_revision() { # $1=grafana.com id
    local id="$1" pair
    for pair in $(printf '%s' "${GRAFANA_DASHBOARD_REVISIONS:-}" | tr ',' ' '); do
        case "${pair}" in
            "${id}:"*) printf '%s' "${pair#*:}"; return 0 ;;
        esac
    done
    die "看板 ${id} 的 revision 缺失：见 norms/defaults/agents-defaults.yaml 的 machine.grafana_dashboard_revisions（[禁止] 回落 latest 修订）"
}

# 看板域（tags 的 domain:<域>）：按 uid 派生，避免清单表多一列与域定义两处维护。
dashboard_domain() { # $1=uid
    case "$1" in
        andops-node) printf 'node' ;;
        andops-kube-state) printf 'kube' ;;
        andops-kube-compute) printf 'compute' ;;
        andops-observability) printf 'usage' ;;
        andops-buildkit) printf 'build' ;;
        *) printf 'misc' ;;
    esac
}
