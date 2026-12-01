#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/check-ingress-probe
# @desc:      ingress 判据梯度 L2 / L3 的判定语义（design D4 / §4.15）：
#             L2 = pods Ready + rollout 完成 + **实际生效**的 AppArmor 约束非受限
#                  （[禁止] 断言具体机制：cri-containerd 的 apparmorProfile 与 containerd
#                   配置快照的 apparmor_profile 两种形态都要能判过）；
#                  pod 多容器时**任一容器受限即 FAIL**（[禁止] 只看第一个容器）；
#             L3 = 带 Host 头非 5xx + 日志无 `Error reloading NGINX`；无 ingress 资源记 SKIP。
#             **桩化 probe 输出**验证三态逻辑：不在共享机上制造故障
#             （[禁止] 在 101 上把 patch 改回 RuntimeDefault 来「验收」探针）。
#             不连目标机。失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="${HERE}/../scripts/checks/check.sh"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}
tg() { # $1=desc  $2=子串  $3=文本
    case "$3" in
        *"$2"*) printf '  PASS  %s\n' "$1"; pass=$((pass+1)) ;;
        *) printf '  FAIL  %s（未命中：%s）\n' "$1" "$2"; fail=$((fail+1)) ;;
    esac
}

# ---- 桩化目标机：最小仓库根（机器声明面）+ 假 ssh ----
TMP="$(mktemp -d)"
MACHREPO="${TMP}/repo"
mkdir -p "${MACHREPO}/.opencode/machines" "${TMP}/bin"
printf 'env: auto\n' > "${MACHREPO}/.opencode/andops.yaml"
printf 'env: auto\n' > "${MACHREPO}/.opencode/andops.yaml"
printf '101\n' > "${MACHREPO}/.opencode/machines/active"
printf 'HOST=192.0.2.10\nSSH_USER=root\n' > "${MACHREPO}/.opencode/machines/101.env"
cat > "${TMP}/bin/ssh" <<'EOF'
#!/usr/bin/env bash
cat >/dev/null   # 排空 stdin：避免写端 SIGPIPE(141)
printf '%s\n' "${FAKE_LINES:-}"
exit 0
EOF
chmod +x "${TMP}/bin/ssh"
FAKE_LINES=""; export FAKE_LINES

export DNS_SERVERS="223.5.5.5 114.114.114.114" \
    REGISTRY_PORT="5000" REGISTRY_UI_PORT="5001" CACHE_DIR="/data/cache" \
    REGISTRY_DATA_DIR="/srv/registry" LOCAL_PATH_DIR="/opt/local-path-provisioner" \
    STORAGE_CLASS="local-path" CONTAINERD_ENDPOINT="unix:///run/containerd/containerd.sock" \
    CLOCK_OFFSET_THRESHOLD="1" ARCH="amd64" \
    HOST_BASELINE_OS_FAMILY="ubuntu" HOST_BASELINE_OS_MIN="26.04" \
    HOST_BASELINE_KERNEL_MIN="7.0.0" HOST_BASELINE_APPARMOR_MIN="5.0"

run_check() {
    PATH="${TMP}/bin:${PATH}" bash "${CHECK}" --machine 101 --repo "${MACHREPO}" 2>&1
}

# 只回放 ingress 两项（其余项不参与判定，模拟"只有这些事实"）
probe_lines() { FAKE_LINES="$(printf '%s\n' "$@")"; }

echo "(a) L2：就绪 + 实际生效约束非受限 -> PASS"
probe_lines "ingress-L2|RAW|1/1|1/1/1|unconfined"
OUT="$(run_check)"; RC=$?
t "退出 0" "0" "${RC}"
tg "进程实际标签 unconfined 判非受限" "PASS ingress-L2" "${OUT}"
tg "PASS 文案带出实际生效约束" "实际生效约束=unconfined" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/1|unconfined,unconfined"
OUT="$(run_check)"; RC=$?
t "多容器全 unconfined 亦 PASS" "0" "${RC}"

echo "(b) L2：就绪面不达标 -> FAIL"
probe_lines "ingress-L2|RAW|0/1|1/0/0|unconfined"
OUT="$(run_check)"; RC=$?
t "pods 未全就绪退出 1" "1" "${RC}"
tg "点名 pods 未全就绪" "FAIL ingress-L2（pods 未全就绪（0/1））" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/0|unconfined"
OUT="$(run_check)"; RC=$?
t "rollout 未完成退出 1" "1" "${RC}"
tg "点名 rollout 未完成" "rollout 未完成" "${OUT}"

echo "(c) L2：行为面不达标 -> FAIL（[禁止] 以配置代替行为）"
probe_lines "ingress-L2|RAW|1/1|1/1/1|cri-containerd.apparmor.d"
OUT="$(run_check)"; RC=$?
t "受限 profile 退出 1" "1" "${RC}"
tg "点名仍受限" "实际生效的 AppArmor 约束仍受限" "${OUT}"
tg "点明后果（reload 不生效）" "reload 不生效" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/1|cri-containerd.apparmor.d//&unconfined"
OUT="$(run_check)"; RC=$?
t "堆叠态仍受限（基础 profile 继续生效）退出 1" "1" "${RC}"
tg "堆叠态不被子串匹配放过" "实际生效的 AppArmor 约束仍受限（cri-containerd.apparmor.d//&unconfined）" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/1|?"
OUT="$(run_check)"; RC=$?
t "未测得退出 1（fail-closed）" "1" "${RC}"
tg "未测得不可当达标" "实际生效的 AppArmor 约束未测得" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/1|"
OUT="$(run_check)"; RC=$?
t "空集合退出 1（fail-closed）" "1" "${RC}"
tg "空集合判未测得" "实际生效的 AppArmor 约束未测得" "${OUT}"

echo "(d) L2：多容器 pod 任一受限即 FAIL（[禁止] 只看第一个）"
probe_lines "ingress-L2|RAW|1/1|1/1/1|unconfined,cri-containerd.apparmor.d"
OUT="$(run_check)"; RC=$?
t "混合约束退出 1" "1" "${RC}"
tg "带出受限项（不带 unconfined）" "实际生效的 AppArmor 约束仍受限（cri-containerd.apparmor.d）" "${OUT}"
probe_lines "ingress-L2|RAW|1/1|1/1/1|unconfined,?"
OUT="$(run_check)"; RC=$?
t "其中一项未测得亦 fail-closed" "1" "${RC}"
tg "未测得优先报未测得" "实际生效的 AppArmor 约束未测得" "${OUT}"

echo "(e) L3：数据面通 -> PASS"
probe_lines "ingress-L3|RAW|app.example.com|200|0"
OUT="$(run_check)"; RC=$?
t "退出 0" "0" "${RC}"
tg "带 Host 头 200 且日志干净" "PASS ingress-L3（app.example.com 返回 200；日志无 Error reloading NGINX）" "${OUT}"

echo "(f) L3：数据面 / 日志不达标 -> FAIL"
probe_lines "ingress-L3|RAW|app.example.com|500|0"
OUT="$(run_check)"; RC=$?
t "5xx 退出 1" "1" "${RC}"
tg "判 5xx" "FAIL ingress-L3（app.example.com 返回 500（5xx" "${OUT}"
probe_lines "ingress-L3|RAW|app.example.com|200|3"
OUT="$(run_check)"; RC=$?
t "日志有 ERROR 退出 1" "1" "${RC}"
tg "判日志计数" "但日志有 3 条 Error reloading NGINX" "${OUT}"
probe_lines "ingress-L3|RAW|app.example.com|000|0"
OUT="$(run_check)"; RC=$?
t "不可达退出 1" "1" "${RC}"
tg "判不可达" "不可达（curl 无状态码" "${OUT}"

echo "(g) 三态的第三态：SKIP 不计入就绪"
probe_lines "ingress-L2|SKIP|未安装 ingress-nginx-controller（该层未供给）" \
            "ingress-L3|SKIP|集群内无 ingress 资源（不判红）"
OUT="$(run_check)"; RC=$?
t "SKIP 不判红（退出 0）" "0" "${RC}"
tg "L2 记 SKIP" "SKIP ingress-L2（未安装" "${OUT}"
tg "L3 记 SKIP 且写明不判红" "SKIP ingress-L3（集群内无 ingress 资源（不判红））" "${OUT}"

echo "(h) 静态：容器定位按 pod 作用域、实际标签优先、两种字段回退"
t "[禁止] 用容器名 regex 定位（会命中 kube-controller-manager）" "0" \
    "$(grep -c 'crictl ps -q --name controller' "${CHECK}" || true)"
t "按 pod 名取 pod id" "1" "$(grep -c 'crictl pods -q --name' "${CHECK}" || true)"
t "按 pod id 列该 pod 全部容器" "1" "$(grep -c 'crictl ps -q --pod' "${CHECK}" || true)"
t "优先读进程实际标签 /proc/1/attr/current" "1" \
    "$(grep -c 'crictl exec "${_c}" cat /proc/1/attr/current' "${CHECK}" || true)"
t "回退识别 apparmorProfile" "1" "$(grep -c '\"apparmorProfile\"' "${CHECK}" || true)"
t "回退识别 apparmor_profile" "1" "$(grep -c '\"apparmor_profile\"' "${CHECK}" || true)"
t "[禁止] 用子串匹配放过堆叠态" "0" "$(grep -c "'\*unconfined\*'" "${CHECK}" || true)"

rm -rf "${TMP}"
echo
printf 'check-ingress-probe.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
