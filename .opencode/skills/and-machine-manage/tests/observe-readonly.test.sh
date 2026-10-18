#!/usr/bin/env bash
# ================================================================
# @component: and-machine-manage/tests/observe-readonly
# @desc:      观测只读性测试（两法）：
#             (a) 静态：观测 payload 源码内不得出现变更动词（命令白名单）。
#             (b) 行为：对同一机器连续观测两次，**候选/只读集合（path 集合）**必须一致
#                 —— 任何写动作会增删/改动对象；仅大小/日志增量漂移不参与比较
#                 （日志随机器自身增长，非观测写入）。
#             前置：目标机可达（默认 101）；用法：AM_TEST_MACHINE=101 bash observe-readonly.test.sh
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
MODULE="${ROOT}/skills/and-machine-manage/scripts/observe/observe.sh"
ENTRY="${ROOT}/skills/and-machine-manage/scripts/machine.sh"
MACHINE="${AM_TEST_MACHINE:-101}"
fail=0

# ---- (a) 静态：payload 内不得有变更动词 ----
DENY='(^|[^[:alnum:]_])rm[[:space:]]+-|(^|[^[:alnum:]_])mv[[:space:]]|systemctl[[:space:]]+(start|stop|restart|enable|disable|mask)|kubectl[[:space:]]+(apply|delete|patch|create|replace|edit)|nerdctl[[:space:]][^|]*[[:space:]](rm|rmi)([[:space:]]|$)|apt-get[[:space:]]+install|truncate[[:space:]]|(^|[^[:alnum:]_])mkfs'
if hits="$(grep -nE "${DENY}" "${MODULE}" 2>/dev/null)"; then
    echo "FAIL  观测模块含变更动词："; printf '%s\n' "${hits}"; fail=1
else
    echo "PASS  静态：观测模块无变更动词"
fi

# ---- (b) 行为：两次观测的 path 集合一致 ----
cd "${ROOT}" || exit 2
[ -f "${ENTRY}" ] || { echo "FAIL  入口缺失：${ENTRY}"; exit 2; }
paths() { bash "${ENTRY}" observe --machine "${MACHINE}" --json 2>/dev/null | grep -o '"path":"[^"]*"' | LC_ALL=C sort; }
p1="$(paths)"; r1=$?
p2="$(paths)"; r2=$?
if [ "${r1}" -ne 0 ] || [ "${r2}" -ne 0 ] || [ -z "${p1}" ]; then
    echo "FAIL  观测执行失败或空（rc=${r1}/${r2}；目标机 ${MACHINE} 可达？）"; exit 1
fi
if [ "${p1}" = "${p2}" ]; then
    echo "PASS  行为：两次观测对象集合一致（无状态改变）"
else
    echo "FAIL  两次观测对象集合不一致（疑有写动作）"
    diff <(printf '%s\n' "${p1}") <(printf '%s\n' "${p2}") | head -20
    fail=1
fi

[ "${fail}" -eq 0 ] && { echo "observe-readonly.test: PASS"; exit 0; }
echo "observe-readonly.test: FAIL"; exit 1
