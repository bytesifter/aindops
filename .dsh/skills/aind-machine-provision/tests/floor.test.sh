#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/floor
# @desc:      不变量地板单元测试：对构造的 目标/机制/意图 组合断言 G1–G6 判定
#             （含"未归类默认保守拒绝"）。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../scripts/lib/floor.lib.sh
. "${HERE}/../scripts/lib/floor.lib.sh"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
starts() { case "$3" in "$2"*) return 0 ;; *) return 1 ;; esac; }

# ---- 固定运行时集合（不触发读命令）----
FL_PROTECTED=("/var/lib/buildkit" "/var/lib/containerd" "/var/log/journal")
FL_RETIRE_ONLY=("/root/.andops/repos/")
export AM_MACHINE="101"
# 落点输入（新契约：由机器面声明、经 payload 注入；本测试模拟注入后的状态）
export ANDOPS_HOME="/root/.andops" LOCAL_PATH_DIR="/opt/local-path-provisioner" CACHE_DIR="/var/cache/andops-prep"

echo "G5 入口"
t "未选定机器 -> 拒" "DENY|G5|入口不符（未选定机器/非 aind-machine-provision 入口）" \
    "$( unset AM_MACHINE; fl_guard fs rm /root/andops-x )"

echo "G1 单一归属"
t "未归类 -> 保守拒绝" "DENY|G1|未归类（保守拒绝，[禁止]臆断）" "$( fl_guard fs rm /tmp/nope )"
t "应用域(pod 日志) -> 拒" "DENY|G1|应用域对象（归入口），机器域禁触碰" "$( fl_guard fs rm /var/log/pods/foo )"
t "分支域(fs) -> 拒" "DENY|G1|分支域对象（有主/非 orphan 或非 git 机制）" "$( fl_guard fs rm /root/.andops/worktrees/p/br )"
t "base clone 无 decommission -> 拒" "DENY|G1|仅退役清路径（缺 decommission 意图）：/root/.andops/repos/a.git" "$( fl_guard fs rm /root/.andops/repos/a.git )"
t "一次性域(tmp) -> 机器域（放行至确认）" "NEED_CONFIRM|G4|破坏性动作待确认" "$( AM_YES=0 fl_guard fs rm /root/.andops/tmp/myagent/x )"

echo "G2 可逆性"
t "cluster reset -> 交人" "DENY|G2|不可逆动作，交人（[禁止]自动执行）" "$( fl_guard cluster reset /root/andops-reset )"

echo "G3 组件路由"
t "组件数据 + fs -> 拒" "DENY|G3|组件独占数据：须走组件机制，禁 fs 直删" "$( fl_guard fs rm /var/lib/buildkit )"
t "组件数据 + runtime -> 放行" "ALLOW" "$( fl_guard runtime prune /var/lib/buildkit )"

echo "G4 确认"
t "破坏性 rm 未确认 -> 待确认" "NEED_CONFIRM|G4|破坏性动作待确认" "$( AM_YES=0 fl_guard fs rm /root/andops-x )"
t "破坏性 rm 已确认 -> 放行" "ALLOW" "$( AM_YES=1 fl_guard fs rm /root/andops-x )"

echo "G1+D7 退役清路径放行"
t "base clone + decommission -> 过 G1(authorized)" "NEED_CONFIRM|G4|破坏性动作待确认" \
    "$( AM_YES=0 fl_guard fs rm /root/.andops/repos/a.git decommission )"

echo "G6 留痕"
t "记录字段齐备 -> 通过" "0" "$( fl_record_ok obj machine reversible fs rm /x why ok; echo $? )"
t "记录缺字段 -> 失败" "1" "$( fl_record_ok obj machine '' fs rm /x why ok; echo $? )"

echo "D3 落点输入缺失 -> fail-safe（判据不可得，保守拒绝；[禁止]回落内置默认）"
t "LOCAL_PATH_DIR 缺失 -> 拒" "DENY|G1|未归类（保守拒绝，[禁止]臆断）" \
    "$( unset LOCAL_PATH_DIR; fl_guard fs rm /opt/local-path-provisioner/pvc-abc )"
t "CACHE_DIR 缺失 -> 拒" "DENY|G1|未归类（保守拒绝，[禁止]臆断）" \
    "$( unset CACHE_DIR; fl_guard fs rm /var/cache/andops-prep/foo )"
t "ANDOPS_HOME 缺失 -> 拒" "DENY|G1|未归类（保守拒绝，[禁止]臆断）" \
    "$( unset ANDOPS_HOME; fl_guard fs rm /root/.andops/worktrees/p/br )"

echo "D3 落点按声明归类（内置默认不再兜底）"
t "LOCAL_PATH_DIR 声明 -> 应用域" "DENY|G1|应用域对象（归入口），机器域禁触碰" \
    "$( LOCAL_PATH_DIR=/data/local-path fl_guard fs rm /data/local-path/pvc-abc )"
t "声明改后，内置默认路径不再算应用域 -> 拒" "DENY|G1|未归类（保守拒绝，[禁止]臆断）" \
    "$( LOCAL_PATH_DIR=/data/local-path fl_guard fs rm /opt/local-path-provisioner/pvc-abc )"
t "CACHE_DIR 声明 -> 机器域" "ALLOW" \
    "$( CACHE_DIR=/data/cache fl_guard runtime prune /data/cache/foo )"

echo "G1 路径分支四态（落点按声明注入）"
t "machine: 组件独占数据" "machine" "$( fl_owner_of /var/lib/buildkit )"
t "machine: 制品缓存" "machine" "$( CACHE_DIR=/var/cache/andops-prep fl_owner_of /var/cache/andops-prep )"
t "app: pod 日志" "app" "$( fl_owner_of /var/log/pods/foo )"
t "app: 应用宿主数据" "app" "$( LOCAL_PATH_DIR=/opt/local-path-provisioner fl_owner_of /opt/local-path-provisioner/pvc-a )"
t "branch: 目标机 worktree" "branch" "$( ANDOPS_HOME=/root/.andops fl_owner_of /root/.andops/worktrees/p/br )"
t "unknown: 无来源线索" "unknown" "$( fl_owner_of /root/accept )"
t "路径对象经三元组入口判定一致" "machine" "$( fl_owner_of_obj runtime prune /var/lib/buildkit )"

echo "G1 非路径对象：镜像引用（runtime:rmi）"
t "悬空镜像(无 tag) -> 机器域" "machine" \
    "$( fl_owner_of_obj runtime rmi sha256:1442d220fcdde0a4eb5344ef0ad24df4673d78c8a71cab38e3b051af46c87a86 )"
t "带 tag 镜像(<REGISTRY>) -> 应用域" "app" \
    "$( fl_owner_of_obj runtime rmi 192.168.56.101:5000/kube-apiserver:v1.37.0 )"
t "带 tag 镜像(docker.io) -> 应用域" "app" \
    "$( fl_owner_of_obj runtime rmi docker.io/library/busybox:latest )"
t "带 digest 镜像 -> 应用域" "app" \
    "$( fl_owner_of_obj runtime rmi 192.168.56.101:5000/etcd@sha256:8349228c9e67268cebaa1cc03a9dee7c86ab3c4a9ea63892eb8ec75c48b245a0 )"
t "无 tag 无 digest -> 未归类" "unknown" "$( fl_owner_of_obj runtime rmi busybox )"
t "悬空镜像 + orphan -> 待确认(G4)" "NEED_CONFIRM|G4|破坏性动作待确认" \
    "$( AM_YES=0 fl_guard runtime rmi sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa orphan )"
t "悬空镜像 + orphan + 确认 -> 放行" "ALLOW" \
    "$( AM_YES=1 fl_guard runtime rmi sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa orphan )"
t "带 tag 镜像 -> 拒(G1)" "DENY|G1|应用域对象（归入口），机器域禁触碰：带 tag 的节点/应用镜像（归入口，[禁止]机器域选择性删除）" \
    "$( fl_guard runtime rmi 192.168.56.101:5000/kube-apiserver:v1.37.0 )"

echo "G1 非路径对象：命名空间（ns 非机器域，选择性删除恒拒；不依赖集群锚）"
t "现存 ns -> 拒(G1)" "DENY|G1|应用域对象（归入口），机器域禁触碰：ns 非机器域（归应用 runtime 域，机器域对环境层只读；选择性删除恒拒）" \
    "$( fl_guard cluster delete-ns myapp )"
t "基线 ns -> 拒(G1)" "DENY|G1|应用域对象（归入口），机器域禁触碰：ns 非机器域（归应用 runtime 域，机器域对环境层只读；选择性删除恒拒）" \
    "$( fl_guard cluster delete-ns kube-system )"
t "确认 + orphan 意图 -> 仍拒(G1，授权不越域)" "DENY|G1|应用域对象（归入口），机器域禁触碰：ns 非机器域（归应用 runtime 域，机器域对环境层只读；选择性删除恒拒）" \
    "$( AM_YES=1 fl_guard cluster delete-ns stale-ns orphan )"
t "取不到集群锚 -> 仍拒(G1)" "DENY|G1|应用域对象（归入口），机器域禁触碰：ns 非机器域（归应用 runtime 域，机器域对环境层只读；选择性删除恒拒）" \
    "$( fl_guard cluster delete-ns whatever )"

echo "G1 非路径对象：声明面清单（service / package）"
FL_SCOPE_UNITS="containerd buildkitd kubelet node_exporter prometheus grafana-server"
FL_SCOPE_PACKAGES="chrony"
t "清单内 unit -> 机器域" "machine" "$( fl_owner_of_obj service stop buildkitd )"
t "清单外 unit -> 未归类" "unknown" "$( fl_owner_of_obj service stop docker )"
t "清单内 package -> 机器域" "machine" "$( fl_owner_of_obj package purge chrony )"
t "清单外 package -> 未归类" "unknown" "$( fl_owner_of_obj package purge ollama )"
t "清单内 unit + stop -> 放行(非破坏)" "ALLOW" "$( fl_guard service stop buildkitd )"
t "清单外 unit -> 拒(G1)" "DENY|G1|未归类（保守拒绝，[禁止]臆断）：unit docker 不在机器作用域清单内" \
    "$( fl_guard service stop docker )"
t "清单内 unit + disable -> 待确认(G4)" "NEED_CONFIRM|G4|破坏性动作待确认" "$( AM_YES=0 fl_guard service disable buildkitd )"
FL_SCOPE_UNITS=""
t "清单未声明 unit -> 未归类(显式原因)" "DENY|G1|未归类（保守拒绝，[禁止]臆断）：机器作用域单元清单未声明（MACHINE_SCOPE_UNITS）" \
    "$( fl_guard service stop buildkitd )"
FL_SCOPE_UNITS="containerd buildkitd kubelet node_exporter prometheus grafana-server"
t "清单未声明 package -> 未归类(显式原因)" "DENY|G1|未归类（保守拒绝，[禁止]臆断）：机器作用域包清单未声明（MACHINE_SCOPE_PACKAGES）" \
    "$( FL_SCOPE_PACKAGES='' fl_guard package purge chrony )"

echo "G1 实现缺口哨兵（未纳入判定的机制组合）"
t "未知机制组合 -> 显式原因(非静默未归类)" "DENY|G1|机制:操作 fake:melt 未纳入归属判定（实现缺口）" \
    "$( fl_guard fake melt /var/lib/buildkit )"

echo "G7 机主闸门（环境级破坏：确认单 + 回执两段式）"
t "初版集合空 + 已确认 -> 放行（行为不变）" "ALLOW" \
    "$( unset AM_OWNER_RECEIPT; AM_YES=1 fl_guard fs rm /root/andops-x )"
FL_ENV_DESTRUCTIVE_OPS="rm"   # 注入环境级档（初版空，此处验证判定矩阵；节末还原）
G7_RC_OK="$(fl_owner_receipt "fs:rm")"
t "环境级档 + 未过 G4 -> 仍 NEED_CONFIRM|G4（G4 先拦，G7 只加严）" "NEED_CONFIRM|G4|破坏性动作待确认" \
    "$( AM_YES=0 fl_guard fs rm /root/andops-x )"
t "环境级档 + 闸门 on（缺省）+ 无回执 -> HOLD" "HOLD|G7|环境级破坏动作待机主确认（--owner-confirm <回执码> 放行）" \
    "$( unset AM_OWNER_RECEIPT; AM_YES=1 fl_guard fs rm /root/andops-x )"
t "环境级档 + 回执错 -> 仍 HOLD" "HOLD|G7|环境级破坏动作待机主确认（--owner-confirm <回执码> 放行）" \
    "$( AM_OWNER_RECEIPT=og-00000000 AM_YES=1 fl_guard fs rm /root/andops-x )"
t "环境级档 + 回执一致（绑定计划范围 fs:rm）-> 放行" "ALLOW" \
    "$( AM_OWNER_RECEIPT="${G7_RC_OK}" AM_YES=1 fl_guard fs rm /root/andops-x )"
t "计划范围变化（多一单元）-> 回执失效仍 HOLD" "HOLD|G7|环境级破坏动作待机主确认（--owner-confirm <回执码> 放行）" \
    "$( AM_OWNER_RECEIPT="$(fl_owner_receipt "fs:rm" "extra-unit")" AM_YES=1 fl_guard fs rm /root/andops-x )"
t "闸门 off + 已确认 -> 回退 G4 放行" "ALLOW" \
    "$( OWNER_GATE=off AM_OWNER_RECEIPT= AM_YES=1 fl_guard fs rm /root/andops-x )"
t "闸门 off + 未确认 -> 回退 G4 待确认" "NEED_CONFIRM|G4|破坏性动作待确认" \
    "$( OWNER_GATE=off AM_YES=0 fl_guard fs rm /root/andops-x )"
FL_ENV_DESTRUCTIVE_OPS=""

echo
printf 'floor.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
