#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/tests/observe-readonly
# @desc:      观测只读性测试（证明换轨，见 change make-machine-observe-bounded）：
#             (a)  静态·deny（保留兜底）：观测模块文本内不得出现已知变更动词。
#             (a2) 静态·有界与投影形态：段界键缺省 fail-fast、尺寸采集按段界包裹、
#                  --no-size 投影模式（解析 + usage）存在。
#             (a3) 静态·allowlist 主证：payload 命令头必须全部申报——出现未申报命令头
#                  即红（fail-fast 方向正确）；lib 调用（fl_*/am_*/bl_*）以头部只读契约
#                  为界，模块内定义函数（emit/szof/esc/add 等）动态识别。
#                  局限（如实声明）：按「段首命令头」启发式提取，行内赋值后的命令头可能
#                  漏报——由 deny 腿与行为腿兜底。
#             (b)  行为腿（显式激活 AM_TEST_OBSERVE_BEHAVIOR=1）：preflight 分类
#                  （声明键缺失 → env_missing；目标机不可达 → env_unreachable）后，
#                  以 --no-size 对同一机器连续观测两次，**候选/只读集合（path 集合）**
#                  必须一致——任何写动作会增删/改动对象；尺寸/日志增量漂移不参与比较。
#                  未激活时输出 SKIP 并只跑静态腿（默认批量秒级，不再依赖真机；
#                  激活义务见 machine-standards.md §4.4）。
#             激活用法：AM_TEST_OBSERVE_BEHAVIOR=1 AM_TEST_MACHINE=101 bash observe-readonly.test.sh
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
MODULE="${SKILL}/scripts/observe/observe.sh"
ENTRY="${SKILL}/scripts/machine.sh"
MACHINE="${AM_TEST_MACHINE:-101}"
fail=0

# allowlist 违规提取：stdout = 未申报命令头（空 = 全部已申报）
# 提取口径：剥引语后按命令分隔符切段，取段首 token；赋值 / 模式 / 字符串 / 常量形态剔除
allowlist_violations() { # $1=模块文件
    local f="$1"
    awk '
        {
            gsub(/\\/, "");                                  # 先剥转义（\" 等），防引语配对错位
            gsub(/"[^"]*"/, ""); gsub(/\047[^\047]*\047/, "");
            sub(/#.*$/, "");                                 # 注释先于分段剥离——否则注释内 | 会切成假命令头
            gsub(/\$\(/, "\n"); gsub(/[;&|`]/, "\n");
            n = split($0, seg, "\n");
            for (i = 1; i <= n; i++) {
                s = seg[i]; sub(/^[ \t]+/, "", s);
                m = split(s, w, /[ \t]+/); h = w[1];
                if (h == "") continue;
                if (h !~ /^[a-z_][a-zA-Z0-9_-]*$/) continue;   # 非命令头形态
                if (h ~ /=/) continue;                          # 赋值
                print h
            }
        }' "${f}" \
      | grep -vE '^(fl|am|bl)_' \
      | grep -vE '^(if|then|else|elif|fi|for|while|do|done|case|esac|in|continue|break|return|exit|read|shift|set|local|export|true|false|echo|test|cd|\[|\[\[)$' \
      | grep -vE '^(app|machine|unknown)$' \
      | grep -vxF -e cat -e printf -e grep -e sed -e tr -e head -e awk -e sort -e cut -e du -e curl -e git \
                 -e systemctl -e kubectl -e nerdctl -e buildctl -e command -e timeout -e basename -e dirname -e date \
      | while IFS= read -r h; do
            grep -qE "^[[:space:]]*${h}\(\)" "${f}" || printf '%s\n' "${h}"
        done
}

# ---- (a) 静态·deny：已知变更动词（保留兜底）----
DENY='(^|[^[:alnum:]_])rm[[:space:]]+-|(^|[^[:alnum:]_])mv[[:space:]]|systemctl[[:space:]]+(start|stop|restart|enable|disable|mask)|kubectl[[:space:]]+(apply|delete|patch|create|replace|edit)|nerdctl[[:space:]][^|]*[[:space:]](rm|rmi)([[:space:]]|$)|apt-get[[:space:]]+install|truncate[[:space:]]|(^|[^[:alnum:]_])mkfs'
if hits="$(grep -nE "${DENY}" "${MODULE}" 2>/dev/null)"; then
    echo "FAIL  观测模块含变更动词："; printf '%s\n' "${hits}"; fail=1
else
    echo "PASS  静态：观测模块无变更动词"
fi

# ---- (a2) 静态：观测有界与投影形态 ----
# ① 段界键经转发链到达目标侧，payload 侧缺键 fail-fast（与 CACHE_DIR 同形态）
if grep -q 'OBSERVE_SECTION_TIMEOUT:?缺 OBSERVE_SECTION_TIMEOUT' "${MODULE}" 2>/dev/null; then
    echo "PASS  静态：段界键缺省即 fail-fast（OBSERVE_SECTION_TIMEOUT:?）"
else
    echo "FAIL  静态：段界键缺 fail-fast 形态缺失（OBSERVE_SECTION_TIMEOUT）"; fail=1
fi
# ② 尺寸采集经 timeout 段界包裹（界值生效点）
if grep -qE 'timeout "\$\{OBSERVE_SECTION_TIMEOUT\}" du -sh' "${MODULE}" 2>/dev/null; then
    echo "PASS  静态：尺寸采集经 timeout 段界包裹"
else
    echo "FAIL  静态：尺寸采集未按段界包裹 timeout（OBSERVE_SECTION_TIMEOUT 未生效）"; fail=1
fi
# ③ --no-size 投影：解析分支与 usage 声明都在
if grep -q -- '--no-size)' "${MODULE}" 2>/dev/null && grep -qE '用法.*--no-size' "${MODULE}" 2>/dev/null; then
    echo "PASS  静态：--no-size 投影模式存在（解析 + usage）"
else
    echo "FAIL  静态：--no-size 投影模式缺失（解析或 usage）"; fail=1
fi

# ---- (a3) 静态·allowlist 主证：命令头必须申报 ----
viol="$(allowlist_violations "${MODULE}")"
if [ -z "${viol}" ]; then
    echo "PASS  静态：allowlist 主证——全部命令头已申报（lib 调用与模块内定义自动识别）"
else
    echo "FAIL  静态：allowlist 未申报的命令头（新观测命令 [必须] 同步申报，见 machine-standards.md §4.4）："
    printf '%s\n' "${viol}"; fail=1
fi
# 负向用例：注入写命令的临时副本必须被识别（不触真模块）
NEG="$(mktemp)" || exit 2
trap 'rm -f "${NEG}"' EXIT
{ cat "${MODULE}"; printf '\nrm -rf /tmp/andops-observe-allowlist-negative\n'; } > "${NEG}"
neg_viol="$(allowlist_violations "${NEG}")"
case "${neg_viol}" in
    *rm*) echo "PASS  静态：负向用例——注入写命令被识别（rm 被拒）" ;;
    *)    echo "FAIL  静态：负向用例失效（注入 rm 未被识别）"; fail=1 ;;
esac

# ---- (b) 行为腿：显式激活（默认批量只证静态，秒级）----
if [ "${AM_TEST_OBSERVE_BEHAVIOR:-0}" != "1" ]; then
    echo "SKIP  行为腿（显式激活：AM_TEST_OBSERVE_BEHAVIOR=1；激活义务见 machine-standards.md §4.4）"
    [ "${fail}" -eq 0 ] && { echo "observe-readonly.test: PASS"; exit 0; }
    echo "observe-readonly.test: FAIL"; exit 1
fi

# preflight（秒级失败，分类原因）：缺键 → env_missing；不可达 → env_unreachable
cd "${ROOT}" || exit 2
[ -f "${ENTRY}" ] || { echo "FAIL  入口缺失：${ENTRY}"; exit 2; }
if ! ( set -e; . "${SKILL}/scripts/lib/common.sh"; . "${SKILL}/scripts/lib/ssh.sh"; \
       am_load_machine "$(am_repo_root)" "${MACHINE}" ) >/dev/null 2>&1; then
    echo "FAIL  preflight：env_missing（声明面键未注入或机器配置缺失；见 norms/defaults/agents-defaults.yaml 的 machine 段 + <声明面根>/machines/${MACHINE}.env）"
    exit 1
fi
if ! ( set -e; . "${SKILL}/scripts/lib/common.sh"; . "${SKILL}/scripts/lib/ssh.sh"; \
       am_load_machine "$(am_repo_root)" "${MACHINE}"; am_ssh_reachable ) >/dev/null 2>&1; then
    echo "FAIL  preflight：env_unreachable（目标机 ${MACHINE} 不可达）"
    exit 1
fi
echo "PASS  preflight：声明键齐备、目标机可达"

# ---- (b) 行为：--no-size 双扫描的 path 集合一致 ----
paths() { bash "${ENTRY}" observe --machine "${MACHINE}" --json --no-size 2>/dev/null | grep -o '"path":"[^"]*"' | LC_ALL=C sort; }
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
