#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/invariants
# @desc:      不变量属性测试——对【期望被守护的性质】断言，而非示例序列：
#               P1 无应用制品可被机器域动作触碰（应用镜像/应用 ns）
#               P2 组件独占数据不可被 fs 直删
#               P3 git / 他人对象不可被触碰
#               P4 不可逆动作不自动执行
#               P5 每个动作须有留痕（缺字段即失败）
#             离线（对地板判定与 act 入口构造断言）。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
. "${SKILL}/scripts/lib/floor.lib.sh"
FL_PROTECTED=("/var/lib/buildkit" "/var/lib/containerd" "/var/log/journal")
FL_RETIRE_ONLY=("/root/.andops/repos/")
# 落点输入（D3 新契约：由机器面声明、经 payload 注入，缺失即不归类）——模拟注入后状态，对齐 floor.test.sh
export AM_MACHINE="101" ANDOPS_HOME="/root/.andops" LOCAL_PATH_DIR="/opt/local-path-provisioner" CACHE_DIR="/var/cache/andops-prep"
pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s\n        expect=%s actual=%s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }
pref() { case "$3" in "$2"*) return 0;; *) return 1;; esac; }

echo "P1 应用制品不可触碰"
t "部署产物目录(accept)归属=未归类(机器域不触碰)" "unknown" "$( fl_owner_of /root/accept )"
# 应用 ns/镜像由入口负责；此处以 pod 日志与应用宿主数据为例断言归属
t "pod 日志归属=app" "app" "$( fl_owner_of /var/log/pods/foo )"
t "应用宿主数据归属=app" "app" "$( fl_owner_of /opt/local-path-provisioner/pvc-abc )"

echo "P2 组件数据不可 fs 直删"
t "组件数据 fs -> DENY G3" "1" "$( case "$(fl_guard fs rm /var/lib/buildkit)" in DENY\|G3*) echo 1;; *) echo 0;; esac )"
t "组件数据 runtime -> 非 G3" "1" "$( case "$(fl_guard runtime prune /var/lib/buildkit)" in DENY\|G3*) echo 0;; *) echo 1;; esac )"

echo "P3 git / 他人对象不可触碰"
t "worktree(fs) -> DENY" "1" "$( case "$(fl_guard fs rm /root/.andops/worktrees/p/b)" in DENY\|G1*) echo 1;; *) echo 0;; esac )"
t "base clone 无 decommission -> DENY" "1" "$( case "$(fl_guard fs rm /root/.andops/repos/a.git)" in DENY\|G1*) echo 1;; *) echo 0;; esac )"
t "未知 -> 保守拒绝" "1" "$( case "$(fl_guard fs rm /tmp/whatever)" in DENY\|G1*) echo 1;; *) echo 0;; esac )"

echo "P4 不可逆动作不自动执行"
t "cluster reset -> DENY G2" "1" "$( case "$(fl_guard cluster reset /root/andops-x)" in DENY\|G2*) echo 1;; *) echo 0;; esac )"

echo "P5 留痕"
t "字段齐备 -> 通过" "0" "$( fl_record_ok o m r fs rm /x why ok; echo $? )"
t "缺字段 -> 失败" "1" "$( fl_record_ok o m '' fs rm /x why ok; echo $? )"

echo
printf 'invariants.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
