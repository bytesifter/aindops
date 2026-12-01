#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/version-compare
# @desc:      版本下限比较器 `am_version_ge <实测> <下限>` 单元测试（design D9）：
#             (a) 等值即达标（下限语义，非等值匹配）；
#             (b) 高一位达标、低一位不达标；
#             (c) 内核形如 `7.0.0-42-generic` —— 上游相等时有后缀 >= 无后缀；
#             (d) AppArmor 形如 `5.0.2` —— 多段数值比较；
#             (e) 空值一律非零（fail-closed，[禁止] 把空值当达标）。
#             不依赖 `dpkg --compare-versions` / `sort -V`，离线。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB="${HERE}/../scripts/lib/version-compare.lib.sh"

# shellcheck source=../scripts/lib/version-compare.lib.sh
. "${LIB}"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

ge() { # $1=实测  $2=下限 → 打印 1/0（1=达标）
    if am_version_ge "$1" "$2"; then printf '1'; else printf '0'; fi
}

echo "下限语义：等值即达标"
t "26.04 >= 26.04" "1" "$(ge 26.04 26.04)"
t "7.0.0 >= 7.0.0" "1" "$(ge 7.0.0 7.0.0)"
t "5.0 >= 5.0"     "1" "$(ge 5.0 5.0)"

echo "高一位达标 / 低一位不达标"
t "26.10 >= 26.04" "1" "$(ge 26.10 26.04)"
t "24.04 >= 26.04 假" "0" "$(ge 24.04 26.04)"
t "7.1.0 >= 7.0.0"  "1" "$(ge 7.1.0 7.0.0)"
t "6.8.0 >= 7.0.0 假" "0" "$(ge 6.8.0 7.0.0)"

echo "内核形：上游相等时，有后缀视为更新"
t "7.0.0-42-generic >= 7.0.0" "1" "$(ge 7.0.0-42-generic 7.0.0)"
t "6.8.0-142 >= 7.0.0 假"     "0" "$(ge 6.8.0-142 7.0.0)"

echo "多段数值（AppArmor）"
t "5.0.2 >= 5.0"  "1" "$(ge 5.0.2 5.0)"
t "4.0.1 >= 5.0 假" "0" "$(ge 4.0.1 5.0)"
t "5.0.10 >= 5.0.9（数值非字典序）" "1" "$(ge 5.0.10 5.0.9)"

echo "空值 fail-closed"
t "空实测 非零"     "0" "$(ge "" 26.04)"
t "空下限 非零"     "0" "$(ge 26.04 "")"
t "双空 非零"       "0" "$(ge "" "")"

echo
printf 'version-compare.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
