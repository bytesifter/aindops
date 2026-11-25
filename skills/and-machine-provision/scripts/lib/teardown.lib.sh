#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/lib/teardown
# @desc:      主机层 teardown 原语（mt_*）。供 reclaim（软拆）与 provision 的 init 型
#             幂等清理共用，避免拆解逻辑分散。定义函数、不执行动作、不设 set -e。
#             经 am_ssh_pipe 前缀注入后在目标机执行。
# @type:      lib
# ================================================================

mt_log() { printf '[teardown] %s\n' "$*"; }

# 停/禁用 kubelet（控制面节点组件）
mt_stop_kubelet() { systemctl disable --now kubelet 2>/dev/null || true; }

# 自启保证（修复用）：确保 kubelet 开机自启并运行
mt_enable_kubelet() { systemctl enable --now kubelet 2>/dev/null || true; }

# 停/禁用监控服务（Prometheus / node_exporter / Grafana）
mt_stop_monitor() {
    systemctl stop    prometheus node_exporter grafana-server 2>/dev/null || true
    systemctl disable prometheus node_exporter grafana-server 2>/dev/null || true
}

# 拆 k8s 集群：kubeadm reset + 移除控制面状态（registry 数据不动）
mt_reset_k8s() {
    if command -v kubeadm >/dev/null 2>&1; then
        mt_log "kubeadm reset 清理集群 ..."
        kubeadm reset -f --cri-socket "${CONTAINERD_ENDPOINT:?缺 CONTAINERD_ENDPOINT：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" 2>/dev/null || true
        rm -rf /root/.kube /etc/kubernetes /var/lib/kubelet /var/lib/etcd
    fi
}

# 停运行时：移除 registry 容器 / 单元，停 containerd
# 保留 ${REGISTRY_DATA_DIR}（镜像缓存）——机器基线，不清
mt_stop_runtime() {
    if command -v nerdctl >/dev/null 2>&1 && [ -S /run/containerd/containerd.sock ]; then
        nerdctl rm -f registry registry-ui 2>/dev/null || true
    fi
    systemctl disable --now registry registry-ui 2>/dev/null || true
    systemctl stop containerd 2>/dev/null || true
}

# 主机层软拆：停控制面 / 监控 / 运行时，重置集群。
# 保留制品缓存与二进制；不清应用宿主数据（${LOCAL_PATH_DIR}，归应用层回收）。
mt_teardown_machine() {
    mt_stop_kubelet
    mt_stop_monitor
    mt_reset_k8s
    mt_stop_runtime
}
