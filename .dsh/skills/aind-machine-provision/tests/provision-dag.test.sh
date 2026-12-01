#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/provision-dag
# @desc:      供给 DAG 校验：
#             (a) 真实能力清单的拓扑序 [必须] 满足全部 pre；
#             (b) 含环 / 悬空前置的清单 [必须] 被 provision 拒绝（非零）。
#             离线，不需目标机。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../../.." && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
PROV="${SKILL}/scripts/provision/provision.sh"
MAN="${SKILL}/scripts/provision/capabilities.tsv"
cd "${ROOT}" || exit 2
# 注入面先行（同 machine-env-prefix.test.sh L14）：机器域键由【101.env（机器面）+ agents-defaults.yaml
# 的 machine 段（调用方注入）】合成；本测试离线只验证 --plan 拓扑序，声明值 + defaults 值注入即可。
export DNS_SERVERS="223.5.5.5 114.114.114.114"
export REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0"
fail=0

# (a) 真实清单：--plan 输出拓扑序，逐条断言 pre 先于自身
plan="$(AM_CAPABILITIES="${MAN}" bash "${PROV}" --plan --machine 101 2>/dev/null)"
[ -n "${plan}" ] || { echo "FAIL  --plan 无输出"; exit 1; }
order="$(printf '%s\n' "${plan}" | sed -n 's/^  \([^ ]*\) .*/\1/p')"
declare -A POS
i=0; for c in ${order}; do POS[$c]=$i; i=$((i+1)); done
bad=0
while IFS='|' read -r name pre _; do
    case "${name}" in ''|\#*) continue ;; esac
    for p in ${pre}; do
        if [ "${POS[$p]:- -1}" -ge "${POS[$name]:- -1}" ]; then
            echo "FAIL  pre 违序：${p} 未先于 ${name}"; bad=1
        fi
    done
done < "${MAN}"
# (a2) 人面向面 [必须] 在序中且其依赖边成立（防「面被漏挂」——本 change 的回归点）
if [ -z "${POS[ensure-registry-ui]:-}" ]; then
    echo "FAIL  (a) 拓扑序缺 ensure-registry-ui（人面向面未挂载）"; bad=1
elif [ "${POS[ensure-registry-ui]}" -le "${POS[ensure-runtime]:-999}" ]; then
    echo "FAIL  (a) ensure-registry-ui 未晚于 ensure-runtime"; bad=1
fi
[ "${bad}" -eq 0 ] && echo "PASS  (a) 拓扑序满足全部 pre（${i} 能力，含 ensure-registry-ui）" || fail=1

# (b) 坏清单：环 + 悬空前置
TMP="$(mktemp -d)"
printf 'a|b|\nb|a|\n' > "${TMP}/cycle.tsv"
if AM_CAPABILITIES="${TMP}/cycle.tsv" bash "${PROV}" --plan --machine 101 >/dev/null 2>&1; then
    echo "FAIL  (b) 含环清单未被拒绝"; fail=1
else
    echo "PASS  (b) 含环清单被拒绝"
fi
printf 'x|nosuch|\n' > "${TMP}/dangling.tsv"
if AM_CAPABILITIES="${TMP}/dangling.tsv" bash "${PROV}" --plan --machine 101 >/dev/null 2>&1; then
    echo "FAIL  (b) 悬空前置未被拒绝"; fail=1
else
    echo "PASS  (b) 悬空前置被拒绝"
fi
# (c) 监控不依赖 k8s：移除 k8s 单元后仍能排出 ensure-monitor
#     守卫 design D5（"监控与 k8s 本无依赖却被迫排队"）；把 pre 改回 ensure-k8s 时本项必失败。
grep -vE '^ensure-k8s\||^ensure-kubelet-autostart\|' "${MAN}" > "${TMP}/no-k8s.tsv"
if AM_CAPABILITIES="${TMP}/no-k8s.tsv" bash "${PROV}" --plan --machine 101 >/dev/null 2>&1; then
    echo "PASS  (c) 移除 k8s 单元后仍能排出拓扑序"
else
    echo "FAIL  (c) 移除 k8s 单元后无法排出——监控仍被 k8s 前置锁死"; fail=1
fi
# 注：命令替换后再匹配，不用 `provision.sh | grep -q`——`grep -q` 命中即退出，
#     写端会收到 SIGPIPE(141)，在 `set -o pipefail` 下被误判为失败（偶发假红）。
plan_nok8s="$(AM_CAPABILITIES="${TMP}/no-k8s.tsv" bash "${PROV}" --plan --machine 101 2>/dev/null)"
case "${plan_nok8s}" in
    *ensure-monitor*)
        echo "PASS  (c) 无 k8s 清单已排出 ensure-monitor" ;;
    *)
        echo "FAIL  (c) 无 k8s 清单未排出 ensure-monitor"; fail=1 ;;
esac
mon_pre="$(awk -F'|' '$1=="ensure-monitor"{print $2}' "${MAN}")"
case " ${mon_pre} " in
    *" ensure-k8s "*)
        echo "FAIL  (c) ensure-monitor 仍直接依赖 ensure-k8s"; fail=1 ;;
    *)
        echo "PASS  (c) ensure-monitor 不再直接依赖 ensure-k8s（pre=${mon_pre}）" ;;
esac
# (d) risk 注记（机主闸门 G7）：词表闭集 + ensure-k8s 标 env + 三列旧格式兼容 + 非法注记拒绝
risks="$(awk -F'|' '$1 !~ /^#/ && NF>3 {print $4}' "${MAN}" | sort -u)"
bad_r=0
for r in ${risks}; do
    [ "${r}" = "env" ] || { echo "FAIL  (d) risk 注记越闭集：${r}"; bad_r=1; }
done
[ "${bad_r}" -eq 0 ] && echo "PASS  (d) risk 注记在闭集内（空|env）"
k8s_risk="$(awk -F'|' '$1=="ensure-k8s"{print $4}' "${MAN}")"
if [ "${k8s_risk}" = "env" ]; then
    echo "PASS  (d) ensure-k8s 标注 risk=env（环境级破坏，闸门 G7）"
else
    echo "FAIL  (d) ensure-k8s 未标注 risk=env（实际：${k8s_risk}）"; fail=1
fi
printf 'a||netprep\nb|a|\n' > "${TMP}/three-col.tsv"
if AM_CAPABILITIES="${TMP}/three-col.tsv" bash "${PROV}" --plan --machine 101 >/dev/null 2>&1; then
    echo "PASS  (d) 三列旧格式仍可解析（向后兼容）"
else
    echo "FAIL  (d) 三列旧格式被拒绝（兼容破坏）"; fail=1
fi
printf 'x||configure-runtime|bogus\n' > "${TMP}/bad-risk.tsv"
if AM_CAPABILITIES="${TMP}/bad-risk.tsv" bash "${PROV}" --plan --machine 101 >/dev/null 2>&1; then
    echo "FAIL  (d) 非法 risk 注记未被拒绝"; fail=1
else
    echo "PASS  (d) 非法 risk 注记被拒绝（闭集守卫）"
fi
rm -rf "${TMP}"

[ "${fail}" -eq 0 ] && { echo "provision-dag.test: PASS"; exit 0; }
echo "provision-dag.test: FAIL"; exit 1
