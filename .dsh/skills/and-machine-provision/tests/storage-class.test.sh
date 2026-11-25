#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/storage-class
# @desc:      StorageClass 归机器面（design D4）单元测试：声明面（机器面 / agents-defaults.yaml）
#             为唯一来源，供就绪判定与供给注解消费；脚本 [禁止] 硬编码 `local-path`。
#             失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS="${HERE}/../scripts"
NORMROOT="${HERE}/../../.."

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
cnt() { grep -c "$1" "$2" 2>/dev/null || true; }

echo "就绪判定：按声明探测（不再硬编码）"
t "check.sh 无 'storageclass local-path'" "0" "$(cnt 'storageclass local-path' "${SCRIPTS}/checks/check.sh")"
t "check.sh 用 STORAGE_CLASS" "1" "$([ "$(cnt 'kubectl get storageclass "${STORAGE_CLASS}"' "${SCRIPTS}/checks/check.sh")" -gt 0 ] && echo 1 || echo 0)"
t "check.sh 提示串用声明的 SC 名" "1" "$([ "$(cnt '缺 ${STORAGE_CLASS} StorageClass' "${SCRIPTS}/checks/check.sh")" -gt 0 ] && echo 1 || echo 0)"

echo "供给：默认 StorageClass 注解/校验按声明"
t "configure-k8s.sh 无 'grep -q local-path'" "0" "$(cnt 'grep -q local-path' "${SCRIPTS}/provision/configure-k8s.sh")"
t "configure-k8s.sh 注解用声明" "1" "$([ "$(cnt 'annotate storageclass "${STORAGE_CLASS}"' "${SCRIPTS}/provision/configure-k8s.sh")" -gt 0 ] && echo 1 || echo 0)"
t "configure-k8s.sh 缺 SC 报错用声明" "1" "$([ "$(cnt 'die "${STORAGE_CLASS} StorageClass 缺失"' "${SCRIPTS}/provision/configure-k8s.sh")" -gt 0 ] && echo 1 || echo 0)"

echo "声明面：默认值落点在 agents-defaults.yaml"
t "agents-defaults.yaml 有 storage_class 键" "1" "$([ "$(cnt '^  storage_class:' "${NORMROOT}/norms/defaults/agents-defaults.yaml")" -gt 0 ] && echo 1 || echo 0)"
t "common.sh 装载 STORAGE_CLASS" "1" "$([ "$(cnt '^    STORAGE_CLASS=' "${SCRIPTS}/lib/common.sh")" -gt 0 ] && echo 1 || echo 0)"

echo "行为：STORAGE_CLASS 缺失即非零退出（机制甲）"
line="$(grep -m1 '^STORAGE_CLASS=' "${SCRIPTS}/provision/configure-k8s.sh")"
out="$(env -u STORAGE_CLASS bash -c "${line}" 2>&1)"; rc=$?
t "缺失即非零退出" "1" "$([ "${rc}" -ne 0 ] && echo 1 || echo 0)"
case "${out}" in
    *STORAGE_CLASS*) t "提示含键名" "1" "1" ;;
    *)               t "提示含键名" "1" "0" ;;
esac

echo
printf 'storage-class.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
