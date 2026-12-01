#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/owner-coverage
# @desc:      不变量守卫（design D4）：**G1 [必须] 能判定机制闭集可表达的每个 (机制, 操作, 目标) 组合**。
#             以 act.sh 的 MECHS / MECH_OPS 为单一权威（不重抄闭集），遍历每个 机制:操作，
#             断言归属判定落在显式四态（machine|branch|app|unknown）之内，
#             [禁止] 落到「判定函数不认识该机制」的哨兵（=实现缺口）。
#             反证：临时新增一个未配套归属规则的机制时，本测试必须失败。
#             离线（不连目标机）。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
ACT="${SKILL}/scripts/act/act.sh"
# shellcheck source=../scripts/lib/floor.lib.sh
. "${SKILL}/scripts/lib/floor.lib.sh"

FL_PROTECTED=("/var/lib/buildkit" "/var/lib/containerd" "/var/log/journal")
FL_RETIRE_ONLY=("/root/.andops/repos/")
export AM_MACHINE="101"
pass=0; fail=0
t() { if [ "$2" = "$3" ]; then printf '  PASS  %s\n' "$1"; pass=$((pass+1)); else printf '  FAIL  %s\n        expect=%s actual=%s\n' "$1" "$2" "$3"; fail=$((fail+1)); fi; }

[ -f "${ACT}" ] || { echo "FAIL  act 入口缺失：${ACT}"; exit 2; }

# ---- 从 act.sh 提取闭集与操作表（单一权威：不在此重抄）----
MECHS="$(sed -n 's/^MECHS="\(.*\)"$/\1/p' "${ACT}")"
PAIRS="$(sed -n '/^declare -A MECH_OPS=(/,/^)/p' "${ACT}" \
    | sed -n 's/^[[:space:]]*\[\([a-z]*\)\]="\(.*\)"[[:space:]]*$/\1|\2/p')"

t "闭集非空" "1" "$( [ -n "${MECHS}" ] && echo 1 || echo 0 )"
t "操作表非空" "1" "$( [ -n "${PAIRS}" ] && echo 1 || echo 0 )"

# 闭集自洽：MECHS 的每个机制 [必须] 在操作表内，反之亦然
for m in ${MECHS}; do
    t "闭集机制 ${m} 有操作表项" "1" "$( printf '%s\n' "${PAIRS}" | grep -q "^${m}|" && echo 1 || echo 0 )"
done
while IFS='|' read -r m _ops; do
    [ -n "${m}" ] || continue
    t "操作表机制 ${m} 在闭集内" "1" "$( case " ${MECHS} " in *" ${m} "*) echo 1 ;; *) echo 0 ;; esac )"
done <<<"${PAIRS}"

echo "覆盖率：每个 机制:操作 [必须] 判得出显式四态"
n=0
while IFS='|' read -r m ops; do
    [ -n "${m}" ] || continue
    for op in ${ops}; do
        n=$((n+1))
        probe="/tmp/coverage-probe"
        [ "${m}" = "cluster" ] && probe="coverage-probe-ns"
        fl_owner_classify "${m}" "${op}" "${probe}"
        case "${FL_OWNER}" in
            machine|branch|app|unknown) pass=$((pass+1)) ;;
            "${FL_OWNER_UNHANDLED}")
                printf '  FAIL  %s:%s 未纳入归属判定（实现缺口）\n' "${m}" "${op}"; fail=$((fail+1)) ;;
            *)
                printf '  FAIL  %s:%s 返回非四态：%s\n' "${m}" "${op}" "${FL_OWNER}"; fail=$((fail+1)) ;;
        esac
    done
done <<<"${PAIRS}"
echo "  已覆盖 机制:操作 组合数 = ${n}"
t "至少覆盖一个组合" "1" "$( [ "${n}" -gt 0 ] && echo 1 || echo 0 )"

echo "ns 退出机器域：机制闭集不含 cluster:delete-ns（selective ns 删除归应用 runtime 域）"
t "MECH_OPS[cluster] 不含 delete-ns" "0" "$( printf '%s\n' "${PAIRS}" | grep -q '^cluster|.*delete-ns' && echo 1 || echo 0 )"

echo "G7 机主闸门：不新增机制闭集动作，环境级档 ⊆ G4 破坏集合"
t "闭集机制数不变（6：fs/service/package/runtime/cluster/git）" "6" \
    "$( printf '%s\n' ${MECHS} | wc -l | tr -d ' ' )"
NOPS=0
while IFS='|' read -r _m _ops; do
    [ -n "${_m}" ] || continue
    for _o in ${_ops}; do NOPS=$((NOPS+1)); done
done <<<"${PAIRS}"
t "机制:操作 总数不变（9：闸门只加判定档位，[禁止] 借机扩闭集）" "9" "${NOPS}"
t "FL_ENV_DESTRUCTIVE_OPS 每项 ∈ FL_DESTRUCTIVE_OPS（G4 先拦，G7 只加严不加动作）" "1" "$(
    _bad=0
    for _op in ${FL_ENV_DESTRUCTIVE_OPS}; do
        fl_op_in "${_op}" "${FL_DESTRUCTIVE_OPS}" || _bad=$((_bad+1))
    done
    [ "${_bad}" -eq 0 ] && echo 1 || echo 0
)"

echo "反证：未配套规则的机制 [必须] 落到哨兵（守卫有效）"
fl_owner_classify fake melt /tmp/x
t "假机制 -> 哨兵" "${FL_OWNER_UNHANDLED}" "${FL_OWNER}"

echo
printf 'owner-coverage.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
