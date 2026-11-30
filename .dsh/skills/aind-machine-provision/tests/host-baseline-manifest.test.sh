#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/host-baseline-manifest
# @desc:      宿主基线断言清单静态校验（design D9 / D10）：
#             (a) 清单非空，四行覆盖 OS 家族 / OS 版本 / 内核 / AppArmor；
#             (b) 每条为「名称<TAB>探针<TAB>比较方式<TAB>期望键」四段，段段非空；
#             (c) 比较方式 ∈ {ge, eq} 闭集；
#             (d) 期望键 ∈ 四个 host_baseline 注入键；
#             (e) 文件内不带版本字面量——期望值来源唯一在 agents-defaults.yaml。
#             只读静态断言，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MAN="${HERE}/../scripts/lib/host-baseline.env"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

t "断言清单存在" "1" "$([ -f "${MAN}" ] && echo 1 || echo 0)"

# 取非注释、非空行
rows() { grep -v '^[[:space:]]*#' "${MAN}" | grep -v '^[[:space:]]*$' || true; }

total="$(rows | grep -c . || true)"
t "清单非空" "1" "$([ "${total}" -ge 4 ] && echo 1 || echo 0)"

echo "四段齐备：名称 | 探针 | 比较方式 | 期望键"
while IFS= read -r line; do
    [ -n "${line}" ] || continue
    name="$(printf '%s' "${line}" | cut -f1)"
    probe="$(printf '%s' "${line}" | cut -f2)"
    how="$(printf '%s' "${line}" | cut -f3)"
    key="$(printf '%s' "${line}" | cut -f4)"
    t "${name}: 四段且段段非空" "1" \
        "$([ -n "${name}" ] && [ -n "${probe}" ] && [ -n "${how}" ] && [ -n "${key}" ] && echo 1 || echo 0)"
    case "${how}" in
        ge|eq) t "${name}: 比较方式 ∈ {ge,eq}" "1" "1" ;;
        *)     t "${name}: 比较方式 ∈ {ge,eq}" "1" "0（实际 '${how}'）" ;;
    esac
    case "${key}" in
        HOST_BASELINE_OS_FAMILY|HOST_BASELINE_OS_MIN|HOST_BASELINE_KERNEL_MIN|HOST_BASELINE_APPARMOR_MIN|ARCH)
            t "${name}: 期望键为注入键" "1" "1" ;;
        *)  t "${name}: 期望键为注入键" "1" "0（实际 '${key}'）" ;;
    esac
done <<EOF
$(rows)
EOF

echo "五个断言面齐备"
for want in 架构 OS发行版 OS版本 内核基线 AppArmor; do
    t "含「${want}」" "1" "$(rows | cut -f1 | grep -qx "${want}" && echo 1 || echo 0)"
done

echo "无版本字面量（期望值来源唯一）"
for lit in '26\.04' '7\.0\.0' '5\.0'; do
    t "不含 ${lit//\\/}" "0" "$(grep -c "${lit}" "${MAN}" || true)"
done

echo
printf 'host-baseline-manifest.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
