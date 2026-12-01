#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/proxy-no-proxy-invariant
# @desc:      代理激活路径的【本地直连不变量】守卫：PROXY_ENABLE=on 时
#             containerd / buildkitd 出公网走代理，但运行期与构建期对
#             本地 registry 恒直连（machine-standards.md §4.5 不变量）。
#             静态断言两处豁免面存在：
#               ① configure-runtime.sh 的 NO_PROXY_LIST 含
#                  ${NODE_IP} / ${SERVICE_CIDR} / ${POD_SUBNET}（运行期）
#               ② configure-buildkit.sh 的 NO_PROXY 含 RFC1918 三段（构建期）
#             防未来改动把本地 registry 拉取绑死到代理可用性上。
#             纯静态断言，无需 root / 目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS="${HERE}/../scripts"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

rt_file="${SCRIPTS}/provision/configure-runtime.sh"
bk_file="${SCRIPTS}/provision/configure-buildkit.sh"

[ -f "$rt_file" ] || { printf 'FAIL  找不到 %s\n' "$rt_file"; exit 1; }
[ -f "$bk_file" ] || { printf 'FAIL  找不到 %s\n' "$bk_file"; exit 1; }

echo "运行期：configure-runtime 的 NO_PROXY_LIST 豁免面"
rt_line="$(grep -m1 '^NO_PROXY_LIST=' "$rt_file" || true)"
t "configure-runtime: NO_PROXY_LIST 有赋值行" "1" "$([ -n "$rt_line" ] && echo 1 || echo 0)"
for v in '${NODE_IP}' '${SERVICE_CIDR}' '${POD_SUBNET}'; do
    case "$rt_line" in
        *"$v"*) t "NO_PROXY_LIST 含 $v" "1" "1" ;;
        *)      t "NO_PROXY_LIST 含 $v" "1" "0" ;;
    esac
done

echo "构建期：configure-buildkit 的 NO_PROXY 豁免面"
bk_line="$(grep -m1 'NO_PROXY=' "$bk_file" || true)"
t "configure-buildkit: NO_PROXY 有配置行" "1" "$([ -n "$bk_line" ] && echo 1 || echo 0)"
for v in '10.0.0.0/8' '172.16.0.0/12' '192.168.0.0/16'; do
    case "$bk_line" in
        *"$v"*) t "NO_PROXY 含 $v" "1" "1" ;;
        *)      t "NO_PROXY 含 $v" "1" "0" ;;
    esac
done

echo
printf 'proxy-no-proxy-invariant.test: pass=%d fail=%d\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
