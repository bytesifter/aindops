#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/floor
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
t "未选定机器 -> 拒" "DENY|G5|入口不符（未选定机器/非 and-machine-manage 入口）" \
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

echo
printf 'floor.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
