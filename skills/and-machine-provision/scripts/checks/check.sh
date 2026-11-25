#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/checks/check
# @desc:      只读就绪判定——主机层（OS/架构/依赖/DNS/时钟）+ 运行时层
#             （containerd/nerdctl/registry/k8s/helm/buildkit）+ 监控层
#             （prometheus/node_exporter/grafana）。目标机侧探测经 ssh 执行；
#             本侧收集为机器可读结果。**只读**：不发任何写动作（与 provision/reclaim 分离）。
#             应用层（业务）判定**不在此**（归项目侧）。
# @type:      check（判定，只读）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"
# shellcheck source=../lib/version-compare.lib.sh
. "${SCRIPT_DIR}/../lib/version-compare.lib.sh"

repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        -h|--help) printf '用法: check.sh [--machine <名>] [--repo <路径>] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到当前机器（机器声明面 <声明面根>/machines/active）"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="check"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION
export CLOCK_OFFSET_THRESHOLD="${CLOCK_OFFSET_THRESHOLD:?缺 CLOCK_OFFSET_THRESHOLD：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}"

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

# ---- 宿主基线判定（控制侧；design D9，规定见 machine-standards.md §4.15）----
# 远端 probe 只回采原值（result=RAW），比较一律在这里做——[禁止] 在远端复制第二份比较逻辑。
# 期望值来自注入键（machine.host_baseline 四键），[禁止] 在脚本内写版本字面量。
LIVE_OS_FAMILY=""; LIVE_OS_VERSION=""; LIVE_KERNEL=""; LIVE_APPARMOR=""
baseline_verdict() { # $1=项名  $2=比较方式(eq|ge)  $3=实测  $4=期望
    local name="$1" how="$2" have="$3" want="$4" ok=0 label
    [ "${how}" = "eq" ] && label="期望 ${want}" || label="下限 ${want}"
    if [ -z "${have}" ]; then
        am_record "${name}" FAIL "未测得（${label}）"
        return
    fi
    case "${how}" in
        eq) [ "${have}" = "${want}" ] && ok=1 ;;
        ge) am_version_ge "${have}" "${want}" && ok=1 ;;
    esac
    if [ "${ok}" = "1" ]; then
        am_record "${name}" PASS "实测 ${have}（${label}）"
    else
        am_record "${name}" FAIL "实测 ${have}，${label}（低于要求）"
    fi
}

# ---- 系统版本监测判定（控制侧；design D10，规定见 §4.16）----
# timer 为 hourly（OnCalendar=hourly）：新鲜度上限 = 2 个周期，单次抖动不算停摆。
HOST_WATCH_PERIOD_SEC=3600
HOST_WATCH_MAX_AGE=$(( HOST_WATCH_PERIOD_SEC * 2 ))
monitor_verdict() { # $1=<age>\t<os_family>\t<os_version>\t<kernel>\t<apparmor>\t<drift>\t<drift_fields>
    local age fam ver ker aa dr df detail=""
    IFS=$'\t' read -r age fam ver ker aa dr df <<< "$1"
    if [ -z "${age}" ] || [ "${age}" = "?" ] || [ "${age}" = "" ]; then
        am_record "系统版本监测" FAIL "CHECKED_AT 不可解析（状态文件被改坏？重跑 provision --only ensure-host-watch）"
        return
    fi
    if [ "${age}" -gt "${HOST_WATCH_MAX_AGE}" ]; then
        am_record "系统版本监测" FAIL "监测停摆（CHECKED_AT 距今 ${age}s > ${HOST_WATCH_MAX_AGE}s = 2 个周期；检查 host-baseline-watch.timer）"
        return
    fi
    if [ "${fam}" != "${LIVE_OS_FAMILY}" ] || [ "${ver}" != "${LIVE_OS_VERSION}" ] \
        || [ "${ker}" != "${LIVE_KERNEL}" ] || [ "${aa}" != "${LIVE_APPARMOR}" ]; then
        am_record "系统版本监测" FAIL "监测与实测不一致（状态 ${fam}/${ver}/${ker}/${aa} vs 实测 ${LIVE_OS_FAMILY}/${LIVE_OS_VERSION}/${LIVE_KERNEL}/${LIVE_APPARMOR}）——监测脚本与 check 已分叉"
        return
    fi
    [ "${dr}" = "1" ] && detail="；漂移: ${df}"
    am_record "系统版本监测" PASS "距今 ${age}s（≤ ${HOST_WATCH_MAX_AGE}s）${detail}"
}


# ---- ingress 判据梯度 L2 / L3（控制侧；design D4，规定见 machine-standards.md §4.15）----
# L2 = 就绪（pods Ready 且 rollout 完成）**并且**实际生效的 AppArmor 约束非受限。
#      [禁止] 断言某种具体机制（disable_apparmor / appArmorProfile）：只看实际生效值——
#      两种实现都要能判过，也都不能靠「配置写了」代替「行为对了」。
ingress_l2_verdict() { # $1=<ready>/<total>|<replicas>/<updated>/<available>|<约束集合>
    local pods roll label rdy tot rep upd avl
    IFS='|' read -r pods roll label <<< "$1"
    IFS='/' read -r rdy tot <<< "${pods}"
    IFS='/' read -r rep upd avl <<< "${roll}"
    case "${rdy}" in ''|*[!0-9]*) am_record "ingress-L2" FAIL "pods 就绪数未测得（${pods}）"; return ;; esac
    if [ "${tot:-0}" -lt 1 ]; then
        am_record "ingress-L2" FAIL "无 controller pod（${pods}）"
        return
    fi
    if [ "${rdy}" -ne "${tot}" ]; then
        am_record "ingress-L2" FAIL "pods 未全就绪（${pods}）"
        return
    fi
    if [ -z "${rep}" ] || [ "${rep}" != "${upd}" ] || [ "${rep}" != "${avl}" ]; then
        am_record "ingress-L2" FAIL "rollout 未完成（replicas/updated/available=${roll}）"
        return
    fi
    # label = 该 pod **全部容器**的实际生效约束（逗号分隔；`?` = 未测得）。
    # 逐项判：只有**恰好 `unconfined`** 算非受限——堆叠态 `cri-containerd.apparmor.d//&unconfined`
    # 仍让基础 profile 继续生效（实测该态下 SIGURG 持续被 DENIED），[禁止] 用子串匹配放宽。
    # 任一受限即 FAIL（多容器 pod 里只剩一个受限也同样会让 reload 失败）；任一项未测得 fail-closed。
    local v bad="" unknown=0 n=0
    local IFS=','
    for v in ${label}; do
        [ -n "${v}" ] || continue
        n=$((n+1))
        case "${v}" in
            '?') unknown=1 ;;
            'unconfined') : ;;
            *) bad="${bad} ${v}" ;;
        esac
    done
    if [ "${n}" -eq 0 ] || [ "${unknown}" -eq 1 ]; then
        am_record "ingress-L2" FAIL "实际生效的 AppArmor 约束未测得（crictl exec /proc/1/attr/current 与 crictl inspect 均无值）——[禁止] 以「配置已写」代替「行为已验证」"
        return
    fi
    if [ -n "${bad}" ]; then
        am_record "ingress-L2" FAIL "实际生效的 AppArmor 约束仍受限（${bad# }）——SIGHUP 会被拒，reload 不生效"
        return
    fi
    am_record "ingress-L2" PASS "pods ${pods}、rollout ${roll}、实际生效约束=${label}"
}

# L3 = 数据面通：带 Host 头请求非 5xx，且 controller 日志无 `Error reloading NGINX`。
ingress_l3_verdict() { # $1=<host>|<http_code>|<err_count>
    local host code err
    IFS='|' read -r host code err <<< "$1"
    if [ -z "${host}" ]; then
        am_record "ingress-L3" SKIP "集群内无 ingress 资源（不判红）"
        return
    fi
    case "${code}" in
        ''|000) am_record "ingress-L3" FAIL "${host} 不可达（curl 无状态码；入口未监听或链路断）"; return ;;
        5*)     am_record "ingress-L3" FAIL "${host} 返回 ${code}（5xx：数据面不可用）"; return ;;
    esac
    case "${err}" in ''|*[!0-9]*) err=0 ;; esac
    if [ "${err}" -ne 0 ]; then
        am_record "ingress-L3" FAIL "${host} 返回 ${code}，但日志有 ${err} 条 Error reloading NGINX（配置未真正生效）"
        return
    fi
    am_record "ingress-L3" PASS "${host} 返回 ${code}；日志无 Error reloading NGINX"
}

# 目标机侧只读探测：逐项输出 `name|PASS|FAIL|SKIP|detail`
probe="$(cat <<'PROBE'
p() { printf '%s|%s|%s\n' "$1" "$2" "$3"; }
# 宿主基线四项：**只回采原值**（RAW），比较在控制侧做（design D9；[禁止] 在远端复制比较逻辑）
p "OS发行版" RAW "$(awk -F= '/^ID=/{gsub(/"/,"",$2);print $2}' /etc/os-release 2>/dev/null)"
p "OS版本" RAW "$(awk -F= '/^VERSION_ID=/{gsub(/"/,"",$2);print $2}' /etc/os-release 2>/dev/null)"
p "内核基线" RAW "$(uname -r)"
if command -v apparmor_parser >/dev/null 2>&1; then
    p "AppArmor" RAW "$(apparmor_parser --version 2>/dev/null | awk '{print $NF; exit}')"
else
    p "AppArmor" FAIL "未安装（apparmor_parser 不在 PATH）"
fi
# 系统版本监测：读快照状态文件（只读）；新鲜度按**目标机自身时钟**算（避免控制侧/目标侧时钟差）
_state=/var/lib/andops/host-baseline.state
if [ ! -f "${_state}" ]; then
    p "系统版本监测" FAIL "未安装监测单元（provision --only ensure-host-watch）"
else
    _sv() { sed -n "s/^$1=//p" "${_state}" 2>/dev/null | head -n1; }
    _cat="$(_sv CHECKED_AT)"; _fam="$(_sv OS_FAMILY)"; _ver="$(_sv OS_VERSION)"
    _ker="$(_sv KERNEL)"; _aa="$(_sv APPARMOR)"; _dr="$(_sv DRIFT)"; _df="$(_sv DRIFT_FIELDS)"
    _age="?"
    if [ -n "${_cat}" ]; then
        _ep="$(date -u -d "${_cat}" +%s 2>/dev/null || true)"
        [ -n "${_ep}" ] && _age=$(( $(date -u +%s) - _ep ))
    fi
    p "系统版本监测" RAW "$(printf '%s\t%s\t%s\t%s\t%s\t%s\t%s' "${_age}" "${_fam}" "${_ver}" "${_ker}" "${_aa}" "${_dr}" "${_df}")"
fi
arch="$(uname -m)"
[ "${arch}" = "x86_64" ] && p "架构" PASS "${arch}" || p "架构" FAIL "${arch}"
miss=""
for c in curl tar ss systemctl; do command -v "${c}" >/dev/null 2>&1 || miss="${miss} ${c}"; done
[ -z "${miss}" ] && p "基础依赖" PASS "curl/tar/ss/systemctl 齐全" || p "基础依赖" FAIL "缺失:${miss}"
if command -v getent >/dev/null 2>&1 && timeout 8 getent hosts mirrors.aliyun.com >/dev/null 2>&1; then
    p "DNS" PASS "mirrors.aliyun.com 可解析"
else
    p "DNS" FAIL "mirrors.aliyun.com 不可解析（可经 repair 触发 DNS 自愈修复）"
fi
if command -v chronyc >/dev/null 2>&1; then
    off="$(chronyc tracking 2>/dev/null | awk -F': ' '/System time/{gsub(/[^0-9.-]/,"",$2); print $2}')"
    if [ -n "${off}" ]; then
        if awk "BEGIN{exit !( ${off#-} <= ${CLOCK_OFFSET_THRESHOLD:?缺 CLOCK_OFFSET_THRESHOLD：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）} )}" 2>/dev/null; then
            p "时钟偏移" PASS "${off}s"
        else
            p "时钟偏移" FAIL "${off}s（阈值 ${CLOCK_OFFSET_THRESHOLD:?缺 CLOCK_OFFSET_THRESHOLD：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}s）"
        fi
    else
        p "时钟偏移" FAIL "chronyc 无输出"
    fi
else
    p "时钟偏移" FAIL "无 chrony（未做时钟同步）"
fi
# ---- 运行时层 ----
systemctl is-active --quiet containerd 2>/dev/null && p "containerd" PASS "运行中" || p "containerd" FAIL "未运行"
command -v nerdctl >/dev/null 2>&1 && p "nerdctl" PASS "$(nerdctl version 2>/dev/null | grep -m1 -oP 'version \K[0-9.]+' || echo 就绪)" || p "nerdctl" FAIL "缺失"
curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1 && p "registry" PASS "127.0.0.1:5000/v2/ 可达" || p "registry" FAIL "registry 不可达"
# registry UI（人面向浏览器表面）：同源代理构造 ⇒ 本机回环判定 ⇔ 消费方（浏览器）判定。
# 判「功能性」（能否取到目录），非仅容器活性——HTTP 直连模式下这里必然假绿，故为回归点。
ui_on="${REGISTRY_UI:-on}"; ui_port="${REGISTRY_UI_PORT:-5001}"
if [ "${ui_on}" != "on" ]; then
    p "registry-ui" SKIP "REGISTRY_UI=off（该面未启用）"
elif ! curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1; then
    p "registry-ui" SKIP "registry 未就绪（载体不可达）"
elif curl -fsS -m 3 "http://127.0.0.1:${ui_port}/v2/_catalog" >/dev/null 2>&1; then
    p "registry-ui" PASS "同源代理就绪（:${ui_port}/v2/_catalog 可取目录）"
elif curl -fsS -m 3 -o /dev/null "http://127.0.0.1:${ui_port}/" 2>/dev/null; then
    p "registry-ui" FAIL "容器活性在、同源代理取目录失败（:${ui_port}）"
else
    p "registry-ui" FAIL "不可达（:${ui_port}）"
fi
# ---- 共享测试 runner 镜像（测试基础设施平台件；非应用制品，machine-standards §4.14）----
# 判定 = 本地 registry 目录含 runner 仓库（键缺失/registry 不可达分别显式报告，不静默）。
if [ -z "${RUNNER_PYTHON_IMAGE:-}" ] || [ -z "${RUNNER_NODE_IMAGE:-}" ] || [ -z "${RUNNER_GO_IMAGE:-}" ]; then
    p "测试runner镜像" FAIL "缺 RUNNER_PYTHON_IMAGE / RUNNER_NODE_IMAGE / RUNNER_GO_IMAGE（norms/defaults/agents-defaults.yaml 的 machine 段，由调用方注入）"
elif ! curl -fsS -m 3 "http://127.0.0.1:5000/v2/" >/dev/null 2>&1; then
    p "测试runner镜像" SKIP "registry 未就绪（载体不可达）"
else
    _rmiss=""
    for _r in "${RUNNER_PYTHON_IMAGE}" "${RUNNER_NODE_IMAGE}" "${RUNNER_GO_IMAGE}"; do
        _repo="${_r%%:*}"; _tag="${_r##*:}"
        curl -fsS -m 5 "http://127.0.0.1:5000/v2/${_repo}/tags/list" 2>/dev/null | grep -q "\"${_tag}\"" \
            || _rmiss="${_rmiss} ${_repo}:${_tag}"
    done
    if [ -z "${_rmiss}" ]; then
        p "测试runner镜像" PASS "本地库含 ${RUNNER_PYTHON_IMAGE} / ${RUNNER_NODE_IMAGE} / ${RUNNER_GO_IMAGE}（tag 级）"
    else
        p "测试runner镜像" FAIL "本地库缺:${_rmiss}（经 provision 的 ensure-runner-images 供给）"
    fi
fi
if command -v kubectl >/dev/null 2>&1 && kubectl get nodes >/dev/null 2>&1; then
    ready="$(kubectl get nodes --no-headers 2>/dev/null | grep -c Ready || true)"
    notready="$(kubectl get nodes --no-headers 2>/dev/null | grep -cv Ready || true)"
    [ "${notready}" = "0" ] && p "k8s节点" PASS "${ready} Ready" || p "k8s节点" FAIL "${ready} Ready / ${notready} 非 Ready"
else
    p "k8s节点" FAIL "kubectl 不可用或集群不可达"
fi
# ---- 集群就绪判定（吸收原 configure-k8s-verify 的判定项，改为只读）----
if command -v kubectl >/dev/null 2>&1 && kubectl get nodes >/dev/null 2>&1; then
    kubectl get ingressclass nginx >/dev/null 2>&1 && p "ingressclass" PASS "nginx 就绪" || p "ingressclass" FAIL "缺 nginx IngressClass"
    kubectl get storageclass "${STORAGE_CLASS}" >/dev/null 2>&1 && p "storageclass" PASS "${STORAGE_CLASS} 就绪" || p "storageclass" FAIL "缺 ${STORAGE_CLASS} StorageClass"
    # ---- ingress L2 / L3：只回采事实（RAW），判定在控制侧（§4.15 判据梯度）----
    if ! kubectl get deployment ingress-nginx-controller -n ingress-nginx >/dev/null 2>&1; then
        p "ingress-L2" SKIP "未安装 ingress-nginx-controller（该层未供给）"
        p "ingress-L3" SKIP "未安装 ingress-nginx-controller（该层未供给）"
    else
        _roll="$(kubectl get deployment ingress-nginx-controller -n ingress-nginx \
                    -o jsonpath='{.spec.replicas}/{.status.updatedReplicas}/{.status.availableReplicas}' 2>/dev/null)"
        _pods="$(kubectl get pods -n ingress-nginx -l app.kubernetes.io/component=controller --no-headers 2>/dev/null \
                    | awk '{split($2,a,"/"); if (a[1]!="" && a[1]==a[2]) r++} END{print (r+0) "/" NR}')"
        # 容器定位 [必须] 走 pod 作用域：`crictl ps --name controller` 是**容器名** regex，
        # 会同时命中 kube-controller-manager / calico-kube-controllers（都含 "controller"），
        # 取 head -n1 会判到别的 pod 上。故先按 pod 名取 pod id，再列该 pod 的全部容器。
        # 约束判定 [必须] 优先读**进程实际标签**（`/proc/1/attr/current`）——inspect 字段只说明
        # 「请求了什么」，标签才说明「实际生效了什么」（实测见过 inspect 写 unconfined 而进程实际
        # 仍是 `cri-containerd.apparmor.d//&unconfined` 的堆叠态）。exec 不可用（distroless 无
        # cat / 容器非 running）时回退 inspect 的两种字段形态：`apparmorProfile`（CRI/OCI 侧）与
        # `apparmor_profile`（containerd 配置快照侧）。[禁止] 只认一种字段。
        _aa=""
        for _pod in $(kubectl get pods -n ingress-nginx -l app.kubernetes.io/component=controller \
                        -o jsonpath='{.items[*].metadata.name}' 2>/dev/null); do
            _pid="$(crictl pods -q --name "^${_pod}$" 2>/dev/null | head -n1)"
            if [ -z "${_pid}" ]; then
                _aa="${_aa:+${_aa},}?"
                continue
            fi
            for _c in $(crictl ps -q --pod "${_pid}" 2>/dev/null); do
                # 实际标签：去掉 ` (enforce)` / ` (complain)` 后缀，只留 profile 名
                _act="$(crictl exec "${_c}" cat /proc/1/attr/current 2>/dev/null \
                            | tr -d '\0' | sed 's/[[:space:]]*([^)]*)[[:space:]]*$//' | head -n1)"
                if [ -n "${_act}" ]; then
                    _vals="${_act}"
                else
                    _vals="$(crictl inspect "${_c}" 2>/dev/null | tr ',{}' '\n\n\n' \
                                | sed -n -e 's/.*"apparmorProfile"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
                                         -e 's/.*"apparmor_profile"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
                                | grep -v '^[[:space:]]*$' | sort -u | tr '\n' ',')"
                    _vals="${_vals%,}"
                fi
                _aa="${_aa:+${_aa},}${_vals:-?}"
            done
        done
        [ -n "${_aa}" ] || _aa="?"
        p "ingress-L2" RAW "${_pods}|${_roll}|${_aa}"
        _ihost="$(kubectl get ingress -A -o jsonpath='{range .items[*]}{.spec.rules[*].host}{"\n"}{end}' 2>/dev/null \
                    | grep -v '^[[:space:]]*$' | head -n1)"
        if [ -z "${_ihost}" ]; then
            p "ingress-L3" SKIP "集群内无 ingress 资源（不判红）"
        else
            _code="$(curl -s -o /dev/null -w '%{http_code}' -m 5 -H "Host: ${_ihost}" http://127.0.0.1/ 2>/dev/null || true)"
            _err="$(kubectl logs -n ingress-nginx -l app.kubernetes.io/component=controller --tail=3000 2>/dev/null \
                      | grep -c 'Error reloading NGINX' || true)"
            p "ingress-L3" RAW "${_ihost}|${_code}|${_err}"
        fi
    fi
    cat="$(curl -fsS -m 3 "http://127.0.0.1:5000/v2/_catalog" 2>/dev/null)"
    missimg=""
    for key in whoami busybox; do
        printf '%s' "${cat}" | grep -q "${key}" || missimg="${missimg} ${key}"
    done
    [ -z "${missimg}" ] && p "基线镜像" PASS "本地库含 whoami/busybox" || p "基线镜像" FAIL "本地库缺:${missimg}"
else
    p "ingressclass" SKIP "集群不可达"
    p "storageclass" SKIP "集群不可达"
    p "ingress-L2" SKIP "集群不可达"
    p "ingress-L3" SKIP "集群不可达"
    p "基线镜像" SKIP "集群不可达"
fi
command -v helm >/dev/null 2>&1 && p "helm" PASS "$(helm version --short 2>/dev/null)" || p "helm" FAIL "缺失"
systemctl is-active --quiet buildkitd 2>/dev/null && p "buildkit" PASS "运行中" || p "buildkit" FAIL "未运行"
# 算力容量策略（只判定，不改配置；见 §4.11）。上限须落在**执行构建的** cgroup：
# buildkit 的 executor 自建根级 /buildkit（不在 buildkitd.service 子树内），
# unit 的 CPUQuota 只约束守护进程，故单位置通过不代表构建受约束（实测）。
bq="$(systemctl show buildkitd -p CPUQuotaPerSecUSec 2>/dev/null | awk -F= '{print $2}')"
bq_exec="$(cat /sys/fs/cgroup/buildkit/cpu.max 2>/dev/null || true)"
case "${bq_exec}" in ''|"max "*) bq_exec="" ;; esac
if { [ -z "${bq}" ] || [ "${bq}" = "infinity" ]; } && [ -z "${bq_exec}" ]; then
    p "算力限额:buildkitd" FAIL "未设限额（unit 与 executor cgroup 均无上限；供给未写入或未生效）"
elif [ -z "${bq_exec}" ]; then
    p "算力限额:buildkitd" FAIL "executor cgroup 无上限（/buildkit/cpu.max=${bq_exec:-不可读}）；unit 配额约束不到构建负载"
else
    p "算力限额:buildkitd" PASS "unit=${bq:-未设} executor=/buildkit ${bq_exec}"
fi
# ---- 供给自证端点（消费者级归因 / 制品统计；由 configure-runtime 开启，仅回环；见 §4.12）----
curl -fsS -m 3 "http://127.0.0.1:1338/v1/metrics" >/dev/null 2>&1 \
    && p "自证:containerd指标" PASS "127.0.0.1:1338/v1/metrics 可达" \
    || p "自证:containerd指标" FAIL "不可达（[metrics] 未开启或未监听回环）"
curl -fsS -m 3 "http://127.0.0.1:5002/metrics" >/dev/null 2>&1 \
    && p "自证:registry指标" PASS "127.0.0.1:5002/metrics 可达" \
    || p "自证:registry指标" FAIL "不可达（registry 未启用 debug: prometheus）"
# 构建级指标端点（--debugaddr 仅回环；见 machine-standards.md §4.13）
curl -fsS -m 3 "http://127.0.0.1:6060/metrics" >/dev/null 2>&1 \
    && p "自证:buildkit指标" PASS "127.0.0.1:6060/metrics 可达" \
    || p "自证:buildkit指标" FAIL "不可达（--debugaddr 未开启或未监听回环）"
# GC 策略已收敛（§4.6）：buildctl du 的 Total <= 配置上限（数值判定，只读）
_gc_cap="$(sed -n 's/.*maxUsedSpace[ =]*"\([^"]*\)".*/\1/p' /etc/buildkit/buildkitd.toml 2>/dev/null | head -1)"
_du_total="$(buildctl du 2>/dev/null | awk '/^Total:/{print $NF}')"
if [ -z "${_gc_cap}" ] || [ -z "${_du_total}" ]; then
    p "GC策略:收敛" FAIL "无法判定（cap=${_gc_cap:-未读} du=${_du_total:-未读}）"
else
    _gc_verdict="$(awk -v cap="${_gc_cap}" -v du="${_du_total}" 'BEGIN{
        nc=cap; sub(/[A-Za-z]+/,"",nc); uc=cap; gsub(/[0-9.]/,"",uc)
        nd=du;  sub(/[A-Za-z]+/,"",nd); ud=du;  gsub(/[0-9.]/,"",ud)
        mc=1;   if(uc=="KB"||uc=="kB")mc=1e3;  else if(uc=="MB")mc=1e6; else if(uc=="GB")mc=1e9; else if(uc=="TB")mc=1e12
        md=1;   if(ud=="KB"||ud=="kB")md=1e3;  else if(ud=="MB")md=1e6; else if(ud=="GB")md=1e9; else if(ud=="TB")md=1e12
        print ((nd+0)*(md) <= (nc+0)*(mc)) ? "converged" : "over"
    }')"
    if [ "${_gc_verdict}" = "converged" ]; then
        p "GC策略:收敛" PASS "Total ${_du_total} <= 上限 ${_gc_cap}"
    else
        p "GC策略:收敛" FAIL "Total ${_du_total} > 上限 ${_gc_cap}（GC 未收敛）"
    fi
fi
# 执行器级归因：configure-monitor 落盘的 textfile + node_exporter 抓取（见 §4.12 / design D6）。
# builder executor 不在 containerd 命名空间内，只有这条链能看见它。
_ne_metrics="$(curl -fsS -m 3 "http://127.0.0.1:9100/metrics" 2>/dev/null || true)"
_exec_present="$(printf '%s\n' "${_ne_metrics}" | awk '$1=="andops_buildkit_executor_cpu_present"{print $2}')"
_exec_quota="$(printf '%s\n' "${_ne_metrics}" | awk '$1=="andops_buildkit_executor_cpu_quota_cores"{print $2}')"
if [ "${_exec_present:-0}" = "1" ]; then
    p "自证:执行器指标" PASS "9100 暴露 andops_buildkit_executor_*（quota=${_exec_quota:-?}核）"
else
    p "自证:执行器指标" FAIL "未暴露或 present=${_exec_present:-无}（textfile 采集面 / 采样 timer 未就绪）"
fi
# ---- 监控层 ----
if [ "${MONITOR:?缺 MONITOR：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" = "on" ]; then
    for s in prometheus node_exporter grafana-server; do
        systemctl is-active --quiet "${s}" 2>/dev/null && p "监控:${s}" PASS "运行中" || p "监控:${s}" FAIL "未运行"
    done
    for port in 9090 9100 3000; do
        curl -fsS -m 3 "http://127.0.0.1:${port}/" >/dev/null 2>&1 && p "监控端口:${port}" PASS "可达" || p "监控端口:${port}" FAIL "不可达"
    done
else
    p "监控层" SKIP "MONITOR=off（未启用）"
fi
# ---- 外部入口泛解析（基域名由 HOST 派生：配置在界内、解析结果在界外）----
if reason="$(addressing_ready 2>&1)"; then
    p "外部入口泛解析" PASS "配置就位：*.$(addressing_derive_base_domain) -> ${HOST}"
else
    p "外部入口泛解析" FAIL "${reason}"
fi
if addressing_probe_resolves; then
    p "外部入口泛解析:advisory" PASS "解析探测命中 ${HOST}（advisory，不参与就绪）"
else
    p "外部入口泛解析:advisory" SKIP "解析未命中（DNS / 网络属基础设施结果，不影响就绪）"
fi
PROBE
)"

probe_input="$(cat "${SCRIPT_DIR}/../lib/addressing.lib.sh"; printf '\n'; printf '%s\n' "${probe}")"
probe_out="$(am_ssh_pipe "export $(am_machine_env_prefix) HOST='${HOST}'" <<<"${probe_input}")"
probe_rc=$?
if [ "${probe_rc}" -ne 0 ]; then
    am_record "目标机探测" FAIL "探测执行失败（rc=${probe_rc}；检查 ssh 前缀/连接）"
else
    while IFS='|' read -r name result detail; do
        [ -n "${name}" ] || continue
        case "${result}" in
            RAW)
                # 远端只回采原值，判定一律在控制侧（design D9；[禁止] 在远端复制比较逻辑）
                case "${name}" in
                    OS发行版) LIVE_OS_FAMILY="${detail}"
                              baseline_verdict "${name}" eq "${detail}" "${HOST_BASELINE_OS_FAMILY}" ;;
                    OS版本)   LIVE_OS_VERSION="${detail}"
                              baseline_verdict "${name}" ge "${detail}" "${HOST_BASELINE_OS_MIN}" ;;
                    内核基线) LIVE_KERNEL="${detail}"
                              baseline_verdict "${name}" ge "${detail}" "${HOST_BASELINE_KERNEL_MIN}" ;;
                    AppArmor) LIVE_APPARMOR="${detail}"
                              baseline_verdict "${name}" ge "${detail}" "${HOST_BASELINE_APPARMOR_MIN}" ;;
                    系统版本监测) monitor_verdict "${detail}" ;;
                    ingress-L2) ingress_l2_verdict "${detail}" ;;
                    ingress-L3) ingress_l3_verdict "${detail}" ;;
                    *) am_record "${name}" FAIL "未知 RAW 项（probe 与 check 判定面已分叉）" ;;
                esac
                ;;
            *)
                am_record "${name}" "${result}" "${detail}"
                ;;
        esac
    done <<<"${probe_out}"
    # 空结果 = 探测没跑成，[禁止] 当成"零 FAIL 即达标"
    if [ "${#AM_ITEMS[@]}" -eq 0 ]; then
        am_record "目标机探测" FAIL "探测无输出（probe 未执行？）"
    fi
fi

am_emit
am_overall || exit 1
