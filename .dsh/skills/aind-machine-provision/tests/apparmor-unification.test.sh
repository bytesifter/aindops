#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/apparmor-unification
# @desc:      容器侧 AppArmor 统一收敛的静态断言（design D5–D7 / machine-standards §4.15）：
#             (a) containerd 配置生成后 [必须] 在 **CRI 段内** 置 disable_apparmor = true
#                 并带取值断言（不符即 die）；
#             (b) 两处 `nerdctl run`（registry / registry-ui）[必须] 带
#                 --security-opt apparmor=unconfined（CRI 开关管不到 nerdctl 容器）；
#             (c) 脚本中 [禁止] 出现 `disable_apparmor = false` 字面（回退即故障复发）。
#             静态只读，不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROV="${HERE}/../scripts/provision"
RT="${PROV}/configure-runtime.sh"
UI="${PROV}/configure-registry-ui.sh"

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

echo "(a) CRI 段 disable_apparmor = true（含取值断言）"
t "configure-runtime.sh 含 disable_apparmor 置位逻辑" "1" \
    "$(has 'disable_apparmor' "${RT}")"
t "只在 CRI 段内替换（awk 段内判定）" "1" \
    "$(has 'io\\.containerd\\.grpc\\.v1\\.cri' "${RT}")"
t "置为 true（非 false）" "1" \
    "$(has 'sub(/=\.\*/, "= true")' "${RT}")"
t "置位后 grep 断言不符即 die" "1" \
    "$(has 'disable_apparmor.*true.*|| die\|disable_apparmor\[\[:space:\]\]' "${RT}")"
t "断言失败指向规范" "1" "$(has '4\.15' "${RT}")"
t "段头匹配 [禁止] 用行首硬锚定（containerd 默认子表带 2 空格缩进）" "0" \
    "$(has '\^\\\[plugins' "${RT}")"
t "段头匹配容忍前导空白（awk 与取值断言各一处）" "2" \
    "$(cnt '\[\[:space:\]\]\*\\\[plugins' "${RT}")"

echo "(a2) 功能桩：把脚本里的 awk 程序抽出来跑缩进版 fixture"
# 抽 `awk ' … ' /etc/containerd/config.toml` 之间的程序（首尾行各删一条）
PROG="$(sed -n "/^awk '\$/,/^' \/etc\/containerd\/config.toml >/p" "${RT}" | sed '1d;$d')"
t "成功抽取 awk 程序（非空）" "1" "$([ -n "${PROG}" ] && echo 1 || echo 0)"
TMPF="$(mktemp -d)"
cat > "${TMPF}/config.toml" <<'FIX'
[metrics]
  address = ""
[plugins]
  [plugins."io.containerd.grpc.v1.cri"]
    disable_apparmor = false
    sandbox_image = "pause:3.10.2"
    [plugins."io.containerd.grpc.v1.cri".cni]
      disable_apparmor = false
FIX
GOT="$(printf '%s\n' "${PROG}" > "${TMPF}/prog.awk"; awk -f "${TMPF}/prog.awk" "${TMPF}/config.toml" 2>&1)"
t "缩进的 CRI 段被置为 true" "1" \
    "$(printf '%s\n' "${GOT}" | grep -c '^    disable_apparmor = true$' || true)"
t "子段（.cni）内的同名键不动（段作用域成立）" "1" \
    "$(printf '%s\n' "${GOT}" | grep -c '^      disable_apparmor = false$' || true)"
t "其余键保持不变" "1" \
    "$(printf '%s\n' "${GOT}" | grep -c '^    sandbox_image = "pause:3.10.2"$' || true)"
rm -rf "${TMPF}"

echo "(b) 两处 nerdctl run 带 --security-opt apparmor=unconfined"
t "configure-runtime.sh 的 registry 容器" "1" \
    "$(has '--security-opt apparmor=unconfined' "${RT}")"
t "configure-registry-ui.sh 的 registry-ui 容器" "1" \
    "$(has '--security-opt apparmor=unconfined' "${UI}")"
t "两处合计恰为 2（无多写 / 无漏写）" "2" \
    "$(( $(cnt '--security-opt apparmor=unconfined' "${RT}") + $(cnt '--security-opt apparmor=unconfined' "${UI}") ))"

echo "(c) 禁止回退字面"
t "无 'disable_apparmor = false'" "0" "$(cnt 'disable_apparmor *=[[:space:]]*false' "${RT}")"
t "无 'apparmor=confined'（显式受限）" "0" \
    "$(( $(cnt 'apparmor=confined' "${RT}") + $(cnt 'apparmor=confined' "${UI}") ))"

echo "(d) 失败安全网：停运行时后任何 die 都不得留下停机态"
t "挂 EXIT 哨兵" "1" "$(has 'trap runtime_failure_sentinel EXIT' "${RT}")"
LN_TRAP="$(grep -n 'trap runtime_failure_sentinel EXIT' "${RT}" | cut -d: -f1 | head -1)"
LN_STOP="$(grep -n '^mt_stop_runtime$' "${RT}" | cut -d: -f1 | head -1)"
LN_UP="$(grep -n '^systemctl enable --now containerd$' "${RT}" | cut -d: -f1 | head -1)"
t "哨兵在 mt_stop_runtime 之前注册" "1" \
    "$([ -n "${LN_TRAP}" ] && [ -n "${LN_STOP}" ] && [ "${LN_TRAP}" -lt "${LN_STOP}" ] && echo 1 || echo 0)"
t "哨兵在重启之后解除（解除语句两处：登记 + 关闭）" "1" \
    "$([ -n "${LN_UP}" ] && [ "${LN_TRAP}" -lt "${LN_UP}" ] && [ "$(cnt '^RUNTIME_PENDING=0$' "${RT}")" -ge 2 ] && echo 1 || echo 0)"
t "哨兵会还原备份配置" "1" \
    "$(has 'cp -a "${CONTAINERD_CFG_BAK}" "${CONTAINERD_CFG}"' "${RT}")"

echo
printf 'apparmor-unification.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
