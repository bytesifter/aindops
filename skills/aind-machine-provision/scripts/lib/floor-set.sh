#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/lib/floor-set
# @desc:      保护集合的【机器自证推导】—— 只读命令，运行时填充 floor.lib.sh 的
#             FL_PROTECTED（组件独占数据）/ FL_RETIRE_ONLY（仅退役清路径），
#             并暴露运行时事实（活 ns / 载入镜像）供归属判定。
#             [必须] 与声明面叠加：[禁止] 仅靠人工枚举维护（design D4）。
#             [禁止] 本库发任何写动作（纯只读）。
# @type:      lib（定义 + 只读推导；不设 set -e）
# ================================================================

# ---- 组件独占数据：来自 systemd 单元自证的目录声明 ----
# systemd 约定：StateDirectory/DataDirectory 相对 /var/lib，LogsDirectory 相对 /var/log，
# CacheDirectory 相对 /var/cache；已是绝对路径者原样采用。
fl_protected_systemd() {
    command -v systemctl >/dev/null 2>&1 || return 0
    local u prop val name
    for u in $(systemctl list-units --type=service --all --no-legend --no-pager 2>/dev/null | awk '{print $1}'); do
        systemctl show "${u}" -p StateDirectory -p DataDirectory -p LogsDirectory -p CacheDirectory 2>/dev/null
    done | while IFS='=' read -r prop val; do
        [ -n "${val}" ] || continue
        for name in ${val}; do
            [ "${name}" = "-" ] && continue
            case "${name}" in
                /*) printf '%s\n' "${name}" ;;
                *)
                    case "${prop}" in
                        StateDirectory|DataDirectory) printf '/var/lib/%s\n'  "${name}" ;;
                        LogsDirectory)               printf '/var/log/%s\n'  "${name}" ;;
                        CacheDirectory)              printf '/var/cache/%s\n' "${name}" ;;
                    esac ;;
            esac
        done
    done
}

# ---- 组件独占数据：由 aind-machine-provision 供给的组件落点（声明面推导）----
# 落点键由机器面声明（缺则【不列入】，该子树归入未归类 → 保守拒绝）
fl_protected_declared() {
    [ -n "${REGISTRY_DATA_DIR:-}" ] && printf '%s\n' "${REGISTRY_DATA_DIR}"
    printf '%s\n' \
        /var/lib/containerd \
        /var/lib/buildkit \
        /var/lib/etcd \
        /var/lib/kubelet \
        /etc/kubernetes \
        /var/log/journal
}

# ---- 构建保护集合（去重；只读）----
fl_build_protected_set() {
    local line
    FL_PROTECTED=()
    while IFS= read -r line; do
        [ -n "${line}" ] || continue
        FL_PROTECTED+=("${line}")
    done < <( { fl_protected_systemd; fl_protected_declared; } | sort -u )

    FL_RETIRE_ONLY=()
    [ -n "${ANDOPS_HOME:-}" ] && FL_RETIRE_ONLY=("${ANDOPS_HOME}/repos/")
    # 机器作用域清单 / 基线命名空间（声明面键；随目标机环境传入）
    FL_SCOPE_UNITS="${MACHINE_SCOPE_UNITS:-}"
    FL_SCOPE_PACKAGES="${MACHINE_SCOPE_PACKAGES:-}"
    FL_BASELINE_NS="${MACHINE_BASELINE_NS:-${FL_BASELINE_NS:-default kube-system kube-public kube-node-lease ingress-nginx monitoring local-path-storage}}"
}

# ---- 运行时事实：活 ns（应用/系统之外的命名空间视为可能有主）----
# 快照缓存：调用方预置 FL_LIVE_NS_CACHE 时直接取缓存（观测扫描内 = 点值快照，一次采集一个时点）；
# 未预置（act / provision 等）保持逐调用查询，行为不变（见 change make-machine-observe-bounded）。
fl_live_ns() {
    if [ -n "${FL_LIVE_NS_CACHE:-}" ]; then printf '%s' "${FL_LIVE_NS_CACHE}"; return 0; fi
    command -v kubectl >/dev/null 2>&1 || return 0
    kubectl get ns -o name 2>/dev/null | sed 's|^namespace/||'
}

# ---- 打印保护集合（供验证）----
fl_show_protected_set() { printf '%s\n' "${FL_PROTECTED[@]:-}"; }
