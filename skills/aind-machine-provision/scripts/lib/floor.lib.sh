#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/lib/floor
# @desc:      机器域【不变量地板】：七道护栏判定 —— G1 单一归属 / G2 可逆性 /
#             G3 组件路由 / G4 确认 / G5 入口 / G6 留痕 / G7 机主闸门（环境级破坏，两段式）。
#             **纯函数、零写动作**：只返回判定，绝不执行任何命令（读判定 == observe/act 可共用）。
#             判定依据（不变量，写死）：
#               · 单一归属 / 不可逆交人 / 组件数据禁直删 / 入口 / 决定留痕
#                 —— 见 skills/_shared/references/base-definition.md §二/§三。
#               · 保护集合（组件独占数据）由 fl_build_protected_set 运行时自证推导
#                 （见同目录 floor-set.sh / task 2.2），[禁止] 仅靠人工枚举维护。
#             [禁止] 在本库内 rm / kubectl / systemctl 等任何变更；本库只判定。
#             [不变量] G1 [必须] 能判定机制闭集可表达的**每个** (机制, 操作, 目标) 组合：
#             归属判定按三元组判域，覆盖路径对象与非路径对象（镜像 / 命名空间 / 单元 / 包）；
#             判不出即实现缺口（返回 FL_OWNER_UNHANDLED），[禁止] 以「未归类」掩盖。
# @type:      lib（定义函数，不执行动作；不设 set -e）
# ================================================================

# ---- 运行时填充（由 fl_build_protected_set 推导；见 task 2.2）----
# 组件独占数据（命中即禁 fs 直删，须走组件机制）
FL_PROTECTED=()
# 机器域但【仅退役清】的路径前缀（如 ~/.andops/repos/<p>.git；见 design D7）
FL_RETIRE_ONLY=()
# 不可逆操作（G2：交人，[禁止] 自动执行）
FL_IRREVERSIBLE_OPS="${FL_IRREVERSIBLE_OPS:-reset}"
# 破坏性操作（G4：需确认）
FL_DESTRUCTIVE_OPS="${FL_DESTRUCTIVE_OPS:-rm rmi rm-ns reset purge disable}"
# 环境级破坏操作（G7：机主闸门 —— 确认单 + 回执两段式；初版空 = 行为不变，闭集扩展位）。
# [必须] ⊆ FL_DESTRUCTIVE_OPS（环境级档先过 G4，再过 G7；守卫 tests/owner-coverage.test.sh）
FL_ENV_DESTRUCTIVE_OPS="${FL_ENV_DESTRUCTIVE_OPS:-}"
# 机器作用域清单（声明面 · 机器声明面键；空 = 未声明 → 该类目标判未归类，不猜）
FL_SCOPE_UNITS="${MACHINE_SCOPE_UNITS:-}"
FL_SCOPE_PACKAGES="${MACHINE_SCOPE_PACKAGES:-}"
# 套件供给基线命名空间（运行态基线，[禁止] 机器域回收；可被声明面覆盖）
FL_BASELINE_NS="${MACHINE_BASELINE_NS:-default kube-system kube-public kube-node-lease ingress-nginx monitoring local-path-storage}"
# 归属判定未覆盖该 (机制, 操作) —— 实现缺口哨兵（G1 据此拒绝并给出显式原因）
FL_OWNER_UNHANDLED="__unhandled__"
# 最近一次归属判定的域与依据（可观测记录；由 fl_owner_classify 写入，供 G1 拒绝原因引用）
FL_OWNER=""
FL_OWNER_REASON=""

fl_floor_log() { printf '[floor] %s\n' "$*" >&2; }

# ---- 前缀匹配（数组元素为路径前缀；空元素忽略）----
fl_prefix_hit() { # $1=path  $2..=前缀数组
    local p="$1"; shift
    local x
    for x in "$@"; do
        [ -n "${x}" ] || continue
        case "${p}" in "${x}"*) return 0 ;; esac
    done
    return 1
}

# ---- 归属判定（G1 输入）：machine | app | branch | unknown ----
# 只编码【稳定边界】（应用域/分支域的固定落点）+ 运行时推导的保护集合；
# 具体"清什么"交 AI，不在此枚举。
fl_owner_of() { # $1=path
    local p="$1" home="${ANDOPS_HOME:-}"   # 不回落字面值：缺失即不归类（→ 保守拒绝）

    # 分支域 / 机器域(base clone, 仅退役清) / 一次性域 —— 目标机目录约定(AGENTS-deploy §五)
    if [ -n "${home}" ]; then
        case "${p}" in
            "${home}/worktrees/"*) printf 'branch';  return 0 ;;
            "${home}/repos/"*)     printf 'machine'; return 0 ;;
            "${home}/tmp/"*)       printf 'machine'; return 0 ;;  # 一次性域（用后即清；机器域可整体清）
        esac
    fi

    # 应用域【稳定边界】：pod/容器日志
    case "${p}" in
        /var/log/pods/*|/var/log/pods|/var/log/containers/*|/var/log/containers) printf 'app'; return 0 ;;
    esac
    # 应用宿主数据（local-path）：落点由机器面声明；缺失则【不归类】（判据不可得 → 保守拒绝）
    if [ -n "${LOCAL_PATH_DIR:-}" ]; then
        case "${p}" in "${LOCAL_PATH_DIR}"/pvc-*) printf 'app'; return 0 ;; esac
    fi

    # 机器自建暂存 / 组件独占数据（运行时推导）-> 机器域
    if fl_prefix_hit "${p}" /root/andops- "${FL_PROTECTED[@]:-}"; then
        printf 'machine'; return 0
    fi
    # 制品缓存：落点由机器面声明；缺失则【不归类】
    if [ -n "${CACHE_DIR:-}" ] && fl_prefix_hit "${p}" "${CACHE_DIR}"; then
        printf 'machine'; return 0
    fi
    # 历史 prep（仅 /root 下、以 -prep 结尾；对标旧白名单 /root/*-prep）
    case "${p}" in /root/*-prep) printf 'machine'; return 0 ;; esac

    printf 'unknown'
}

# ---- 对象归属判定：按 (机制, 操作, 目标) 判域（G1 输入）----
# 四态 machine|branch|app|unknown；未纳入判定的 (机制,操作) → FL_OWNER_UNHANDLED。
# [不变量] 机制闭集可表达的每个组合 [必须] 落在四态之一（守卫 tests/owner-coverage.test.sh）。
# 判定 [必须] 与调用方同 shell 执行（写 FL_OWNER / FL_OWNER_REASON 全局）；
# [禁止] 放进命令替换捕获 —— 依据（FL_OWNER_REASON）会随子 shell 丢失。
fl_owner_classify() { # $1=机制 $2=操作 $3=目标 → 写 FL_OWNER / FL_OWNER_REASON
    local mech="$1" op="$2" tgt="$3"
    FL_OWNER_REASON=""
    case "${mech}:${op}" in
        runtime:rmi)                  fl_owner_image "${tgt}" ;;
        cluster:delete-ns)            fl_owner_ns "${tgt}" ;;
        cluster:reset)
            # 目标 = 节点集群状态（本 skill 供给 → 机器域）；不可逆由 G2 交人，不由 G1 拦
            FL_OWNER_REASON="节点集群状态（本 skill 供给，机器域）；不可逆交人由 G2 处置"
            FL_OWNER="machine" ;;
        service:stop|service:disable) fl_owner_declared "${tgt}" unit "${FL_SCOPE_UNITS}" ;;
        package:purge)                fl_owner_declared "${tgt}" package "${FL_SCOPE_PACKAGES}" ;;
        fs:*|git:*|runtime:prune|service:vacuum-journal)
            # 路径锚定对象：沿用路径归属（保护集合 / 应用域 / 分支域 / 未归类）
            FL_OWNER="$(fl_owner_of "${tgt}")" ;;
        *)
            FL_OWNER_REASON="机制:操作 ${mech}:${op} 未纳入归属判定（实现缺口）"
            FL_OWNER="${FL_OWNER_UNHANDLED}" ;;
    esac
}

# 打印版（供直接调用 / 测试）：只输出域
fl_owner_of_obj() { fl_owner_classify "$@"; printf '%s' "${FL_OWNER}"; }

# 镜像引用归属（runtime:rmi）：无 tag 的悬空镜像 = 机器自证；带 tag / digest = 节点·应用镜像归入口
fl_owner_image() { # $1=镜像引用
    case "$1" in
        sha256:*)
            FL_OWNER_REASON="悬空镜像（无 tag），机器自证；回收经组件原语"
            FL_OWNER="machine" ;;
        *@sha256:*)
            FL_OWNER_REASON="带 digest 的节点/应用镜像（归入口）"
            FL_OWNER="app" ;;
        *:*)
            FL_OWNER_REASON="带 tag 的节点/应用镜像（归入口，[禁止]机器域选择性删除）"
            FL_OWNER="app" ;;
        *)
            FL_OWNER_REASON="镜像引用形态无法判定（缺 tag / digest）"
            FL_OWNER="unknown" ;;
    esac
}

# 命名空间归属（选择性删除恒拒）：ns 归应用 runtime 域（AGENTS-deploy §二.2/§八），机器域对环境层只读；
# 判主是项目域知识（分支台账 × 归属标注），机器域无权判定「无主」——恒拒，且不依赖集群锚（取不到也拒）。
# 非选择性清空（集群 reset / 机器退役）不经本判定：那是机器生命周期档，由 G2 交人。
fl_owner_ns() { # $1=命名空间名
    FL_OWNER_REASON="ns 非机器域（归应用 runtime 域，机器域对环境层只读；选择性删除恒拒）"
    FL_OWNER="app"
}

# 声明面清单归属（service / package）：命中 = 机器域；清单未声明 = 未归类（显式原因）；未命中 = 未归类
fl_owner_declared() { # $1=对象名 $2=类目(unit|package) $3=清单值
    local name="$1" kind="$2" list="$3" x
    if [ -z "${list}" ]; then
        case "${kind}" in
            unit)    FL_OWNER_REASON="机器作用域单元清单未声明（MACHINE_SCOPE_UNITS）" ;;
            package) FL_OWNER_REASON="机器作用域包清单未声明（MACHINE_SCOPE_PACKAGES）" ;;
            *)       FL_OWNER_REASON="机器作用域清单未声明" ;;
        esac
        FL_OWNER="unknown"; return 0
    fi
    for x in ${list}; do
        [ "${x}" = "${name}" ] && {
            FL_OWNER_REASON="${kind} ${name} 在机器作用域清单内"
            FL_OWNER="machine"; return 0
        }
    done
    FL_OWNER_REASON="${kind} ${name} 不在机器作用域清单内"
    FL_OWNER="unknown"
}

# 是否受保护（组件独占数据）
fl_is_protected() { # $1=path
    fl_prefix_hit "$1" "${FL_PROTECTED[@]}"
}

# 是否"仅退役清"（如 base clone）
fl_is_retire_only() { # $1=path
    fl_prefix_hit "$1" "${FL_RETIRE_ONLY[@]}"
}

# 操作是否属某集合（空格分隔）
fl_op_in() { # $1=op  $2=集合(空格分隔)
    case " $2 " in *" $1 "*) return 0 ;; *) return 1 ;; esac
}

# ---- G5 入口：仅 andops / 且已选定机器（入口护栏）----
fl_g5_entry() { [ -n "${AM_MACHINE:-}" ]; }

# ---- G1 单一归属：只写机器域对象；他人对象拒绝；未知保守拒绝 ----
fl_g1_owner() { # $1=owner  $2=mech  $3=target  $4=intent
    local owner="$1" mech="$2" tgt="$3" intent="${4:-}"
    case "${owner}" in
        machine)
            # 仅退役清路径：只在 decommission 意图下放行（design D7）
            if fl_is_retire_only "${tgt}" && [ "${intent}" != "decommission" ]; then
                return 1
            fi
            return 0 ;;
        branch)
            # 分支域：仅允许 git worktree 移除，且须显式 orphan 意图（有主不碰）
            [ "${mech}" = "git" ] && [ "${intent}" = "orphan" ] && return 0
            return 1 ;;
        app)     return 1 ;;   # 应用域：机器域[禁止]触碰
        *)       return 1 ;;   # 未归类：保守拒绝（[禁止]臆断）
    esac
}

fl_g1_reason() { # $1=owner  $2=target  $3=intent
    local owner="$1" tgt="$2" intent="${3:-}" base
    case "${owner}" in
        app)     base='应用域对象（归入口），机器域禁触碰' ;;
        branch)  base='分支域对象（有主/非 orphan 或非 git 机制）' ;;
        machine) base="仅退役清路径（缺 decommission 意图）：${tgt}" ;;
        *)       base='未归类（保守拒绝，[禁止]臆断）' ;;
    esac
    if [ -n "${FL_OWNER_REASON:-}" ]; then
        printf '%s：%s' "${base}" "${FL_OWNER_REASON}"
    else
        printf '%s' "${base}"
    fi
}

# ---- G2 可逆性：不可逆动作交人，[禁止] 自动执行 ----
fl_g2_reversible() { # $1=mech  $2=op
    fl_op_in "$2" "${FL_IRREVERSIBLE_OPS}" && return 1
    return 0
}

# ---- G3 组件路由：组件独占数据禁 fs 直删，须走组件机制 ----
fl_g3_component() { # $1=mech  $2=target
    local mech="$1" tgt="$2"
    if [ "${mech}" = "fs" ] && fl_is_protected "${tgt}"; then
        return 1
    fi
    return 0
}

# ---- G4 确认：破坏性动作须确认（AM_YES=1）----
fl_g4_confirm() { # $1=op
    if fl_op_in "$1" "${FL_DESTRUCTIVE_OPS}"; then
        [ "${AM_YES:-0}" = "1" ]
        return $?
    fi
    return 0
}

# ---- G6 留痕：动作记录字段须齐备 ----
fl_record_ok() { # $1..$8 = 对象 owner 可逆性 机制 操作 目标 依据 结果
    local v
    for v in "$@"; do [ -n "${v}" ] || return 1; done
    return 0
}

# ---- G7 机主闸门（环境级破坏）：确认单 + 回执 两段式 ----
# 回执码 og-<8hex> = machine（AM_MACHINE）+ 计划范围要素（[必须] 调用方排序后传入）+ 当日日期 的短哈希。
# 与计划范围绑定（换任意要素即失效）、与当日绑定（跨日失效）；租户证据不进哈希——证据给人看，出单现采现印。
# 纯函数：仅读时钟与哈希计算，不涉任何写动作。
fl_owner_receipt() { # $1..=计划范围要素；machine 隐含取 AM_MACHINE
    local scope="${AM_MACHINE:-}" x
    for x in "$@"; do scope="${scope}|${x}"; done
    printf 'og-%s' "$(printf '%s' "${scope}|$(date +%Y%m%d)" | sha256sum | cut -c1-8)"
}

# G7 判定（纯函数）：操作 ∈ FL_ENV_DESTRUCTIVE_OPS 且闸门开（OWNER_GATE 未声明 ≡ on）时，
# 无回执或回执与计划范围不符 → 返回 1（HOLD）；非环境级档 / 闸门关 / 回执一致 → 返回 0（放行）。
fl_g7_owner_gate() { # $1=操作  $2=回执码（可空）  $3..=计划范围要素
    local op="$1" rc="${2:-}"; shift 2
    fl_op_in "${op}" "${FL_ENV_DESTRUCTIVE_OPS}" || return 0
    [ "${OWNER_GATE:-on}" = "on" ] || return 0
    [ -n "${rc}" ] || return 1
    [ "${rc}" = "$(fl_owner_receipt "$@")" ] && return 0
    return 1
}

# ---- 组合判定：ALLOW | DENY|<G>|<reason> | NEED_CONFIRM|<G>|<reason> | HOLD|G7|<reason> ----
fl_guard() { # $1=mech  $2=op  $3=target  [$4=intent]
    local mech="$1" op="$2" tgt="$3" intent="${4:-}" owner
    fl_g5_entry || { printf 'DENY|G5|入口不符（未选定机器/非 aind-machine-provision 入口）'; return 0; }

    # 同 shell 判定（不经子 shell，保住 FL_OWNER_REASON）
    fl_owner_classify "${mech}" "${op}" "${tgt}"
    owner="${FL_OWNER}"
    if [ "${owner}" = "${FL_OWNER_UNHANDLED}" ]; then
        # 实现缺口：机制集能表达、归属判定覆盖不到 —— 拒绝并给出显式原因（不静默）
        printf 'DENY|G1|%s' "${FL_OWNER_REASON}"
        return 0
    fi
    fl_g1_owner "${owner}" "${mech}" "${tgt}" "${intent}" \
        || { printf 'DENY|G1|%s' "$(fl_g1_reason "${owner}" "${tgt}" "${intent}")"; return 0; }

    fl_g2_reversible "${mech}" "${op}" \
        || { printf 'DENY|G2|不可逆动作，交人（[禁止]自动执行）'; return 0; }

    fl_g3_component "${mech}" "${tgt}" \
        || { printf 'DENY|G3|组件独占数据：须走组件机制，禁 fs 直删'; return 0; }

    fl_g4_confirm "${op}" \
        || { printf 'NEED_CONFIRM|G4|破坏性动作待确认'; return 0; }

    # G7 机主闸门：环境级破坏即便过 G4 仍须「确认单 + 回执」两段式（design D3/D4；
    # 确认单与租户证据的产出由调用方（common.sh）承接，本库只判定）
    fl_g7_owner_gate "${op}" "${AM_OWNER_RECEIPT:-}" "${mech}:${op}" \
        || { printf 'HOLD|G7|环境级破坏动作待机主确认（--owner-confirm <回执码> 放行）'; return 0; }

    printf 'ALLOW'
}
