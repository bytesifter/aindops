#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/host-watch
# @desc:      系统版本监测能力单元静态断言（design D10 / D11 / machine-standards §4.16）：
#             (a) 单元段含三项 timer 指令（OnBootSec / OnCalendar / Persistent）；
#             (b) 状态文件为原子写（临时文件落 .tmp/ 子目录后 mv -f）；
#             (c) 脚本内无版本字面量（期望值一律来自注入键生成的 conf）；
#             (d) textfile 目录字符串与 configure-monitor.sh 一致（两处硬编码同值，防分叉）；
#             (e) 不 source 制品清单 baseline.env；快照逻辑只用 host-baseline.conf。
#             静态只读，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROV="${HERE}/../scripts/provision"
WATCH="${PROV}/configure-host-watch.sh"
MON="${PROV}/configure-monitor.sh"
TSV="${PROV}/capabilities.tsv"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
cnt() { grep -c -e "$1" "$2" 2>/dev/null || true; }
has() { [ "$(cnt "$1" "$2")" -gt 0 ] && echo 1 || echo 0; }

echo "(0) 能力单元登记"
t "capabilities.tsv 含 ensure-host-watch（pre 空、无 risk）" "1" \
    "$(grep -c '^ensure-host-watch||configure-host-watch$' "${TSV}" || true)"

echo "(a) timer 三项"
t "OnBootSec" "1" "$(has '^OnBootSec=2min' "${WATCH}")"
t "OnCalendar=hourly" "1" "$(has '^OnCalendar=hourly' "${WATCH}")"
t "Persistent=true" "1" "$(has '^Persistent=true' "${WATCH}")"
t "AccuracySec" "1" "$(has '^AccuracySec=' "${WATCH}")"
t "Unit= 指向本 service" "1" "$(has '^Unit=host-baseline-watch.service' "${WATCH}")"

echo "(b) 状态文件原子写"
t "临时文件落 .tmp/ 子目录" "1" "$(has '/\.tmp/host-baseline\.state' "${WATCH}")"
t "随后 mv -f 落位" "1" "$(has 'mv -f .*host-baseline.state' "${WATCH}")"
t "指标同样原子写" "1" "$(has 'mv -f .*host_baseline.prom' "${WATCH}")"

echo "(c) 无版本字面量"
for lit in '26\.04' '7\.0\.0' '5\.0'; do
    t "不含 ${lit//\\/}" "0" "$(cnt "${lit}" "${WATCH}")"
done

echo "(d) textfile 路径同值（防两处分叉）"
w="$(sed -n 's|^TEXTFILE_DIR=\(.*\)$|\1|p' "${WATCH}" | head -n1)"
m="$(sed -n 's|.*--collector\.textfile\.directory=\([^ "]*\).*|\1|p' "${MON}" | head -n1)"
t "两边目录均非空" "1" "$([ -n "${w}" ] && [ -n "${m}" ] && echo 1 || echo 0)"
t "目录字符串一致（${w}）" "${m}" "${w}"

echo "(e) 不 source 制品清单"
t "无 baseline.env（制品清单）引用" "0" "$(cnt 'baseline\.env' "${WATCH}")"
t "只用 host-baseline.conf" "1" "$(has 'host-baseline.conf' "${WATCH}")"

echo "(f) 快照判据与漂移留痕"
t "用同源比较器（source version-compare.lib.sh）" "1" "$(has 'version-compare\.lib\.sh' "${WATCH}")"
t "缺 apparmor_parser 记「未安装」而非空值" "1" "$(has 'AppArmor=未安装' "${WATCH}")"
t "漂移只留痕（DRIFT_FIELDS）" "1" "$(has 'DRIFT_FIELDS=' "${WATCH}")"

echo
printf 'host-watch.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
