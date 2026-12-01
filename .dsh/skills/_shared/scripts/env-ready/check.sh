#!/usr/bin/env bash
# ================================================================
# @component: _shared/env-ready/check
# @desc:      只读五面诊断——对当前项目逐面判定：
#               配置（指针 / 声明面 active+env / 机器声明面 machines/<active>.env /
#                     执行环境面 exec-env.local.env / 项目层面 deploy 环境配置 + project.yaml）·
#               skill（工具面 / 副本 / 版本漂移）·
#               机器（环境就绪，**只读**经入口 check --json）·
#               项目实现（入口契约的**可观测形态**：入口存在 / 标准动词具备 / check 形态）·
#               制品（镜像命名合规 / 清单齐备）。
#             逐面产出 绿(PASS)/红(FAIL)/跳过(SKIP) + 原因，支持 --json。**只读**：不发任何写动作。
#             边界：[禁止] 改实现（deploy/* 语义）；[禁止] 机器写（→ aind-machine-provision）；机器 / 实现只读诊断。
#             行为标准唯一权威：references/readiness-standards.md。
# @type:      check（判定，只读）
# ================================================================
set -uo pipefail

# 声明面根探测（宿主无关，与 Python 侧同一规则）：规则正文见
# skills/_shared/references/base-definition.md §六
AD_SHARED_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../_shared" && pwd)"
AD_HOST_DIR=""
# shellcheck source=/dev/null
. "${AD_SHARED_DIR}/declaration_root.sh"

AD_REPO=""
AD_JSON=0

usage() {
    cat <<'EOF'
env-ready 只读五面诊断（diagnose / fix / warm 共用）（配置 / skill / 机器 / 项目实现 / 制品）

用法: check.sh [--repo <路径>] [--json]
  --repo <路径>  仓库根（缺省自 $PWD 上溯找声明面（.opencode/ 或 .dsh/ 下的 aindops.yaml，旧名兼容））
  --json         机器可读结果（JSON）
  -h|--help      本帮助
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --repo) AD_REPO="${2:-}"; shift 2 ;;
        --json) AD_JSON=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) printf '未知参数：%s（用 --help）\n' "$1" >&2; exit 2 ;;
    esac
done

ad_find_root() {
    local d p
    if [ -n "${AD_REPO}" ]; then
        ad_declaration_root "${AD_REPO}" >/dev/null 2>&1 || return 1
        printf '%s' "${AD_REPO}"; return 0
    fi
    d="${PWD}"
    while [ -n "${d}" ] && [ "${d}" != "/" ]; do
        if ad_declaration_root "${d}" >/dev/null 2>&1; then printf '%s' "${d}"; return 0; fi
        p="$(dirname "${d}")"; [ "${p}" = "${d}" ] && break; d="${p}"
    done
    return 1
}

ITEMS=()                                   # "face|id|name|status|detail"
ad_rec() { ITEMS+=("${1}|${2}|${3}|${4}|${5}"); }

ad_jesc() { printf '%s' "${1}" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }

# 从行式 JSON 数组取元素（不引 jq）：manifest_array <文件> <键>
ad_manifest_array() {
    grep -q "\"$2\"[[:space:]]*:[[:space:]]*\[\]" "$1" 2>/dev/null && return 0
    sed -n "/\"$2\": \[/,/\]/p" "$1" \
        | sed -e '1d' -e '$d' -e 's/[",]//g' -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \
        | grep -v '^$'
}

ad_kv() { # 行式取键值（KEY: VALUE）：ad_kv <文件> <键>
    sed -n "s/^[[:space:]]*$2[[:space:]]*:[[:space:]]*//p" "$1" | head -n1 \
        | sed -e 's/#.*$//' -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \
        | sed -e 's/^"//' -e 's/"$//' -e "s/^'//" -e "s/'$//"
}

ad_env() { # 行式取环境键值（KEY=VALUE）：ad_env <文件> <键>
    sed -n "s/^[[:space:]]*$2[[:space:]]*=[[:space:]]*//p" "$1" | head -n1 \
        | sed -e 's/#.*$//' -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' \
        | sed -e 's/^"//' -e 's/"$//' -e "s/^'//" -e "s/'$//"
}

ad_kv_json() { # 取 JSON 字符串值：ad_kv_json <文件> <键>
    sed -n "s/.*\"$2\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p" "$1" | head -n1
}

ROOT="$(ad_find_root)" || { printf '未找到仓库根（缺声明面 aindops.yaml：.opencode/ 或 .dsh/ 下）；用 --repo 指定\n' >&2; exit 2; }
# 声明面根（宿主目录名）：命令替换里赋值无法回传父 shell，故在父 shell 再算一次
AD_HOST_DIR="$(ad_declaration_root "${ROOT}" 2>/dev/null)" || {
    ad_declaration_root "${ROOT}" >&2
    printf '声明面根解析失败：%s\n' "${ROOT}" >&2
    exit 2
}
AD_HOST="${ROOT}/${AD_HOST_DIR}"
PROJ="$(basename "${ROOT}")"
DEPLOY_DIR="${ROOT}/deploy"
YAML="${AD_HOST}/aindops.yaml"
[ -f "${YAML}" ] || YAML="${AD_HOST}/andops.yaml"   # 旧名 andops.yaml 兼容读（更名 AINDops 过渡期）
ACTIVE_FILE="${AD_HOST}/machines/active"
EXECF="${AD_HOST}/exec-env.local.env"

SRC_MODE=0
[ -f "${ROOT}/cli/templates/AGENTS.md.template" ] && SRC_MODE=1

# ================================================================
# 配置面
# ================================================================

# ---- 指针面（先算，为 skill 面提供源仓路径）----
SRC_REPO=""; PTR_STATUS=""; PTR_DETAIL=""
if [ "${SRC_MODE}" = 1 ]; then
    if [ -f "${ROOT}/AGENTS.md" ]; then
        PTR_STATUS=PASS; PTR_DETAIL="源仓库：AGENTS.md 路由表存在"
    else
        PTR_STATUS=FAIL; PTR_DETAIL="源仓库缺 AGENTS.md 路由表"
    fi
else
    if [ ! -f "${ROOT}/AGENTS.md" ]; then
        PTR_STATUS=FAIL; PTR_DETAIL="缺根 AGENTS.md 指针（跑 aind init/update 生成）"
    else
        SRC_REPO="$(sed -n 's#^\([^#`].*\)/AGENTS\.md[[:space:]]*$#\1#p' "${ROOT}/AGENTS.md" | head -n1)"
        SRC_REPO="$(printf '%s' "${SRC_REPO}" | sed -e 's/[[:space:]]*$//')"
        if [ -n "${SRC_REPO}" ] && [ -f "${SRC_REPO}/AGENTS.md" ]; then
            PTR_STATUS=PASS; PTR_DETAIL="指针有效 → ${SRC_REPO}"
        else
            PTR_STATUS=FAIL; PTR_DETAIL="指针无效或源不可达（解析：${SRC_REPO:-空}）"
        fi
    fi
fi
ad_rec 配置 C0 指针面 "${PTR_STATUS}" "${PTR_DETAIL}"

# ---- 声明面（机器 active + env 适用性）----
ACTIVE=""; ENV_VAL=""
if [ ! -f "${YAML}" ]; then
    ad_rec 配置 C1 声明面 FAIL "缺 ${AD_HOST_DIR}/aindops.yaml（跑 aind update 生成）"
else
    [ -f "${ACTIVE_FILE}" ] && ACTIVE="$(sed -n 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; /^$/d; p' "${ACTIVE_FILE}" | head -n1)"
    ENV_VAL="$(ad_kv "${YAML}" env)"
    [ -n "${ENV_VAL}" ] || ENV_VAL="auto"
    if [ -z "${ACTIVE}" ]; then
        ad_rec 配置 C1 声明面 FAIL "未声明当前机器——填 ${AD_HOST_DIR}/machines/active（内容 = 机器名）"
    elif [ "${ENV_VAL}" != "auto" ] && [ "${ENV_VAL}" != "skip" ]; then
        ad_rec 配置 C1 声明面 FAIL "env 取值非法：${ENV_VAL}（应为 auto|skip）"
    else
        ad_rec 配置 C1 声明面 PASS "active=${ACTIVE} env=${ENV_VAL}"
    fi
fi

# ---- 机器声明面（machines/<active>.env 键 schema）----
if [ -z "${ACTIVE}" ]; then
    ad_rec 配置 C2 机器声明面 SKIP "依赖声明面（active 未声明）"
else
    ENVF="${AD_HOST}/machines/${ACTIVE}.env"
    if [ ! -f "${ENVF}" ]; then
        ad_rec 配置 C2 机器声明面 FAIL "active=${ACTIVE} 无对应 machines/${ACTIVE}.env（建该文件并填机器作用域键）"
    else
        req=""; opt=""; der=""; retired=""
        grep -qE '^[[:space:]]*HOST[[:space:]]*=' "${ENVF}" || req="${req} HOST"
        for k in SSH_USER REGISTRY BUILD_HOST K8S_VERSION HELM_VERSION DNS_SERVERS PROXY_ENABLE PROXY CACHE_DIR REGISTRY_DATA_DIR MONITOR; do
            grep -qE "^[[:space:]]*${k}[[:space:]]*=" "${ENVF}" || opt="${opt} ${k}"
        done
        for k in CARRIER REPO_DIR_ON_TARGET APP_IMAGE_PREFIX IMAGE_PREFIX PROJECT_NAME; do
            grep -qE "^[[:space:]]*${k}[[:space:]]*=" "${ENVF}" && der="${der} ${k}"
        done
        # 外部入口基域名已退役：由 HOST 派生；机器面出现该键即错位
        grep -qE '^[[:space:]]*BASE_DOMAIN[[:space:]]*=' "${ENVF}" && retired=" BASE_DOMAIN"
        if [ -n "${req}" ]; then
            ad_rec 配置 C2 机器声明面 FAIL "machines/${ACTIVE}.env 必填键缺:${req}（见 references/readiness-standards.md §三 C）"
        elif [ -n "${der}" ]; then
            ad_rec 配置 C2 机器声明面 FAIL "机器面混入应用/项目键:${der}（移出机器面：载体 / 项目派生项归应用侧）"
        elif [ -n "${retired}" ]; then
            ad_rec 配置 C2 机器声明面 FAIL "机器面出现已退役键:${retired}（基域名由 HOST 派生，删除该键）"
        elif [ -n "${opt}" ]; then
            ad_rec 配置 C2 机器声明面 PASS "machines/${ACTIVE}.env 就绪（建议补:${opt}）"
        else
            ad_rec 配置 C2 机器声明面 PASS "machines/${ACTIVE}.env 就绪"
        fi
    fi
fi

# ---- 机器面 HOST（M0 核对 host 的基域名用；从声明面解析，不 source）----
MF_HOST=""
if [ -n "${ACTIVE:-}" ] && [ -f "${AD_HOST}/machines/${ACTIVE}.env" ]; then
    MF_HOST="$(sed -n 's/^[[:space:]]*HOST[[:space:]]*=[[:space:]]*//p' "${AD_HOST}/machines/${ACTIVE}.env" | head -n1 | tr -d '"'"'"'')"
fi

# ---- 执行环境面（exec-env.local.env）----
if [ ! -f "${EXECF}" ]; then
    ad_rec 配置 C3 执行环境面 PASS "未声明（回退 bash）"
else
    PSHELL="$(ad_env "${EXECF}" POSIX_SHELL)"
    if [ -z "${PSHELL}" ]; then
        ad_rec 配置 C3 执行环境面 FAIL "POSIX_SHELL 为空（填运行命令，或删文件回退 bash）"
    elif ! git -C "${ROOT}" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        ad_rec 配置 C3 执行环境面 PASS "POSIX_SHELL 已声明（非 git 仓，跳过忽略校验）"
    elif git -C "${ROOT}" check-ignore -q "${AD_HOST_DIR}/exec-env.local.env" 2>/dev/null; then
        ad_rec 配置 C3 执行环境面 PASS "POSIX_SHELL 已声明且被 gitignore"
    else
        ad_rec 配置 C3 执行环境面 FAIL "exec-env.local.env 未被 .gitignore 忽略（可能误入库）"
    fi
fi

# ---- 项目层面：deploy/envs/<env>.env 齐 / 种类归位 ----
if [ "${ENV_VAL}" = "skip" ]; then
    ad_rec 配置 C4 项目环境配置 SKIP "env=skip（本项目未声明环境层）"
elif [ ! -d "${DEPLOY_DIR}/envs" ]; then
    ad_rec 配置 C4 项目环境配置 FAIL "env=auto 但缺 deploy/envs/（项目环境配置面）"
else
    env_cnt=0
    for f in "${DEPLOY_DIR}/envs"/*.env; do
        [ -e "${f}" ] || continue
        b="$(basename "${f}")"
        case "${b}" in example.env|*.local.env|*.secrets.env) continue ;; esac
        env_cnt=$((env_cnt + 1))
    done
    misplaced=""
    for f in "${DEPLOY_DIR}/envs"/*.env; do
        [ -e "${f}" ] || continue
        keys=""
        for k in HOST REGISTRY BUILD_HOST PROXY PROXY_ENABLE NODE_IP K8S_VERSION HELM_VERSION MONITOR BASE_DOMAIN; do
            grep -qE "^[[:space:]]*${k}[[:space:]]*=" "${f}" && keys="${keys} ${k}"
        done
        [ -n "${keys}" ] && misplaced="${misplaced} $(basename "${f}"):${keys}"
    done
    if [ -n "${misplaced}" ]; then
        ad_rec 配置 C4 项目环境配置 FAIL "deploy/envs/ 混入机器作用域键 / 已退役键:${misplaced}（机器事实归 ${AD_HOST_DIR}/machines/<machine>.env；BASE_DOMAIN 已退役，由 HOST 派生）"
    elif [ ! -f "${DEPLOY_DIR}/envs/example.env" ]; then
        ad_rec 配置 C4 项目环境配置 PASS "envs 就绪（${env_cnt} 个环境；缺 example.env 模板）"
    else
        ad_rec 配置 C4 项目环境配置 PASS "deploy/envs/ 就绪（${env_cnt} 个环境 + example.env）"
    fi
fi

# ---- 项目层面：deploy/project.yaml 存在与首键 namespace ----
if [ "${ENV_VAL}" = "skip" ]; then
    ad_rec 配置 C5 项目级声明 SKIP "env=skip（本项目未声明环境层）"
elif [ ! -f "${DEPLOY_DIR}/project.yaml" ]; then
    ad_rec 配置 C5 项目级声明 FAIL "缺 deploy/project.yaml（生成：首键 namespace 自 git remote 派生）"
else
    NS="$(ad_kv "${DEPLOY_DIR}/project.yaml" namespace)"
    if [ -z "${NS}" ]; then
        ad_rec 配置 C5 项目级声明 FAIL "deploy/project.yaml 缺首键 namespace（镜像命名空间）"
    else
        ad_rec 配置 C5 项目级声明 PASS "deploy/project.yaml namespace=${NS}"
    fi
fi

# ================================================================
# skill 面（工具面 / 副本 / 版本漂移）
# ================================================================
MANIFEST="${AD_HOST}/.andops-manifest.json"
if [ ! -f "${MANIFEST}" ]; then
    ad_rec skill S0 工具面/漂移 FAIL "缺 ${AD_HOST_DIR}/.andops-manifest.json（未安装？跑 aind update）"
else
    miss=""
    for id in $(ad_manifest_array "${MANIFEST}" commands); do
        [ -f "${AD_HOST}/commands/${id}.md" ] || miss="${miss} command:${id}"
    done
    for id in $(ad_manifest_array "${MANIFEST}" skills); do
        if [ "${id}" = "_shared" ]; then
            [ -d "${AD_HOST}/skills/_shared" ] || miss="${miss} skills:_shared"
        else
            [ -f "${AD_HOST}/skills/${id}/SKILL.md" ] || miss="${miss} skills:${id}"
        fi
    done
    cmp_repo=""
    if [ "${SRC_MODE}" = 1 ]; then cmp_repo="${ROOT}"
    elif [ -n "${SRC_REPO}" ] && [ -d "${SRC_REPO}" ]; then cmp_repo="${SRC_REPO}"
    fi
    note=""
    if [ -n "${cmp_repo}" ] && [ -f "${cmp_repo}/cli/package.json" ]; then
        mv="$(ad_kv_json "${MANIFEST}" cliVersion)"
        sv="$(ad_kv_json "${cmp_repo}/cli/package.json" version)"
        if [ -n "${mv}" ] && [ -n "${sv}" ] && [ "${mv}" != "${sv}" ]; then
            miss="${miss} 版本漂移(${mv}≠源${sv})"
        else
            note="（版本一致 ${mv}）"
        fi
    elif [ "${SRC_MODE}" != 1 ]; then
        note="（源不可达，跳过源比对）"
    fi
    if [ -n "${miss}" ]; then
        ad_rec skill S0 工具面/漂移 FAIL "漂移/缺项:${miss}（跑 aind update 对齐）"
    else
        ad_rec skill S0 工具面/漂移 PASS "manifest 与本地副本一致${note}"
    fi
fi

# ================================================================
# 项目实现面（入口契约的可观测形态；[禁止] 判语义质量）
# ================================================================
ENTRY="${DEPLOY_DIR}/deploy.sh"
# 一次只读调用：入口 check --json（活跃环境唯一时带 --env）；结果同时供实现面（--json 形态）与机器面（就绪判定）
RUNNER="bash"
command -v timeout >/dev/null 2>&1 && RUNNER="timeout 180 bash"
CAND=""; CAND_MULTI=0
if [ -d "${DEPLOY_DIR}/envs" ]; then
    for f in "${DEPLOY_DIR}/envs"/*.env; do
        [ -e "${f}" ] || continue
        b="$(basename "${f}")"
        case "${b}" in example.env|*.local.env|*.secrets.env) continue ;; esac
        if [ -z "${CAND}" ]; then CAND="${b%.env}"; else CAND_MULTI=1; fi
    done
fi
ENTRY_RC=""; ENTRY_OUT=""; ENTRY_ERR=""; ENTRY_RAN=0
if [ -f "${ENTRY}" ]; then
    _err="$(mktemp)"
    if [ -n "${CAND}" ] && [ "${CAND_MULTI}" = 0 ]; then
        ENTRY_OUT="$(${RUNNER} "${ENTRY}" check --json --env "${CAND}" 2>"${_err}")"; ENTRY_RC=$?
    else
        ENTRY_OUT="$(${RUNNER} "${ENTRY}" check --json 2>"${_err}")"; ENTRY_RC=$?
    fi
    ENTRY_ERR="$(cat "${_err}" 2>/dev/null)"; rm -f "${_err}"
    ENTRY_RAN=1
fi
JSON_BAD=0
if [ "${ENTRY_RAN}" = 1 ]; then
    printf '%s\n%s' "${ENTRY_ERR}" "${ENTRY_OUT}" | grep -qiE '未知参数.*--json|unknown.*--json' && JSON_BAD=1
fi

if [ ! -f "${ENTRY}" ]; then
    if [ "${ENV_VAL}" = "skip" ]; then
        ad_rec 项目实现 I0 入口形态 SKIP "env=skip（无部署入口，不适用）"
    else
        ad_rec 项目实现 I0 入口形态 FAIL "env=auto 但缺标准入口 deploy/deploy.sh"
    fi
else
    help_out="$(bash "${ENTRY}" --help 2>&1 || true)"
    miss_verbs=""
    for v in build up check smoke recycle; do
        printf '%s' "${help_out}" | grep -qE "(^|[^a-z-])${v}([^a-z-]|$)" || miss_verbs="${miss_verbs} ${v}"
    done
    if [ -n "${miss_verbs}" ] || [ "${JSON_BAD}" = 1 ]; then
        probs=""
        [ -n "${miss_verbs}" ] && probs="${probs} 缺标准动词:${miss_verbs};"
        [ "${JSON_BAD}" = 1 ] && probs="${probs} check --json 形态非法（不接受 --json）;"
        ad_rec 项目实现 I0 入口形态 FAIL "入口形态不齐（${probs} 见 norms/flow/AGENTS-deploy.md §三）"
    else
        ad_rec 项目实现 I0 入口形态 PASS "入口形态齐（入口存在 · 标准动词 build/up/check/smoke/recycle 具备 · check --json 形态可调用）"
    fi
fi

# ================================================================
# 机器面（环境就绪 + 机器底座只读转述；只读、不抢判者）
#   M0 环境就绪 ：经入口 check --json 就绪读面（含应用 / 镜像）
#   M1 机器底座 ：只读转述 aind-machine-provision check 的结论（仅 aindops 自用；下游 SKIP）
# ================================================================
if [ "${ENV_VAL}" = "skip" ]; then
    ad_rec 机器 M0 环境就绪 SKIP "env=skip（本项目未声明环境层）"
elif [ ! -f "${ENTRY}" ]; then
    ad_rec 机器 M0 环境就绪 SKIP "无标准入口（deploy/deploy.sh），就绪面不适用"
elif [ -z "${ACTIVE}" ]; then
    ad_rec 机器 M0 环境就绪 SKIP "未声明当前机器（${AD_HOST_DIR}/machines/active）"
elif [ "${JSON_BAD}" = 1 ]; then
    ad_rec 机器 M0 环境就绪 SKIP "入口 check --json 不可用（形态非法，见项目实现面）→ 就绪面无法读取"
else
    overall="$(printf '%s' "${ENTRY_OUT}" | sed -n 's/.*"overall"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)"
    jreason="$(printf '%s' "${ENTRY_OUT}" | sed -n 's/.*"reason"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)"
    jhost="$(printf '%s' "${ENTRY_OUT}" | sed -n 's/.*"host"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)"
    # 外部入口寻址核对（消费方兜底）：入口 host 必须落在机器寻址清单的 base_domain 之下。
    # 只比**配置内容**（界内），不判解析结果；清单缺位 fail-closed（见 norms/flow/AGENTS-deploy.md §4.1）。
    ADDR_MANIFEST="${ADDR_MANIFEST_FILE:-/etc/andops/addressing.json}"
    manifest_problem=""; manifest_mbd=""
    if [ -n "${jhost}" ]; then
        exp_bd="${MF_HOST}.nip.io"
        if [ -z "${MF_HOST}" ]; then
            manifest_problem="机器面缺 HOST，无法核对 host=${jhost}"
        elif [ ! -f "${ADDR_MANIFEST}" ]; then
            manifest_problem="机器寻址清单缺位（${ADDR_MANIFEST}）：无法核对 host=${jhost}；机器未重新供给"
        else
            manifest_host="$(sed -n 's/.*"host"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "${ADDR_MANIFEST}" | head -n1)"
            manifest_mbd="$(sed -n 's/.*"base_domain"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "${ADDR_MANIFEST}" | head -n1)"
            if [ -z "${manifest_mbd}" ]; then
                manifest_problem="机器寻址清单缺 base_domain（${ADDR_MANIFEST}）"
            elif [ -n "${manifest_host}" ] && [ "${manifest_host}" != "${MF_HOST}" ]; then
                manifest_problem="寻址清单 host=${manifest_host} ≠ 机器面 HOST=${MF_HOST}"
            elif [ "${manifest_mbd}" != "${exp_bd}" ]; then
                manifest_problem="寻址清单 base_domain=${manifest_mbd} ≠ 派生值 ${exp_bd}（HOST=${MF_HOST}）"
            else
                case "${jhost}" in
                    *."${manifest_mbd}") ;;
                    *) manifest_problem="入口 host=${jhost} 不在寻址清单 base_domain=${manifest_mbd} 之下" ;;
                esac
            fi
        fi
    fi
    if [ -z "${overall}" ]; then
        # 无 overall：执行机无法驱动入口（位置态 / 无运行时）——[禁止] 记成才就绪红项
        reason="$(printf '%s' "${ENTRY_ERR}" | sed -n '/[^[:space:]]/p' | tail -n1)"
        [ -n "${reason}" ] || reason="$(printf '%s' "${ENTRY_OUT}" | sed -n '/[^[:space:]]/p' | tail -n1)"
        ad_rec 机器 M0 环境就绪 SKIP "入口未产出就绪读面 JSON（缺 overall；rc=${ENTRY_RC:-?}${reason:+ :: ${reason}}）—— 疑似执行机非目标机：须在目标机 worktree 内执行（入口本地执行模型）；若已在目标机仍失败，属入口 / 实现问题，交人"
    elif [ -n "${manifest_problem}" ]; then
        ad_rec 机器 M0 环境就绪 FAIL "外部入口寻址核对失败：${manifest_problem}；env=${CAND:-default} rc=${ENTRY_RC} host=${jhost:-缺}${manifest_mbd:+ manifest_base_domain=${manifest_mbd}} —— 基域名由 HOST 派生；修机器面 HOST / 机器供给清单，或改入口取值（本 skill 不自愈）"
    elif [ "${ENTRY_RC}" = 0 ]; then
        ad_rec 机器 M0 环境就绪 PASS "入口 check 通过：环境就绪（含应用 / 镜像）；env=${CAND:-default} overall=${overall}${jhost:+ host=${jhost}}${manifest_mbd:+ base_domain=${manifest_mbd}}"
    else
        reason="${jreason}"
        [ -n "${reason}" ] || reason="$(printf '%s' "${ENTRY_ERR}" | sed -n '/[^[:space:]]/p' | tail -n1)"
        [ -n "${reason}" ] || reason="$(printf '%s' "${ENTRY_OUT}" | sed -n '/[^[:space:]]/p' | tail -n1)"
        ad_rec 机器 M0 环境就绪 FAIL "入口 check 非零：环境未就绪（含应用 / 镜像）；env=${CAND:-default} rc=${ENTRY_RC} overall=${overall}${jhost:+ host=${jhost}}${manifest_mbd:+ base_domain=${manifest_mbd}}${reason:+ :: ${reason}} —— 整备经入口（check / warm）；机器底座就绪归 aind-machine-provision（本 skill 不自愈、不自推镜像）"
    fi
fi

# ---- M1 机器底座只读转述面（只读、不抢判者）：转述 aind-machine-provision check，[禁止] 重判 / 动写 ----
# aind-machine-provision 为「仅本仓」skill：本仓可用（源或副本）；下游项目不安装 -> 跳过（不适用）。
AM_SKILL=""
for _cand in "${ROOT}/skills/aind-machine-provision" "${AD_HOST}/skills/aind-machine-provision"; do
    if [ -f "${_cand}/scripts/checks/check.sh" ]; then AM_SKILL="${_cand}"; break; fi
done
if [ -z "${AM_SKILL}" ]; then
    ad_rec 机器 M1 机器底座 SKIP "不适用：无 aind-machine-provision（仅本仓 skill，下游项目不安装）"
elif [ -z "${ACTIVE}" ]; then
    ad_rec 机器 M1 机器底座 SKIP "未声明当前机器（${AD_HOST_DIR}/machines/active）→ 无从定位机器底座"
else
    AM_OUT="$(${RUNNER} "${AM_SKILL}/scripts/checks/check.sh" --machine "${ACTIVE}" --repo "${ROOT}" --json 2>/dev/null)"; AM_RC=$?
    if printf '%s' "${AM_OUT}" | grep -q '"items"'; then
        AM_TOTAL="$(printf '%s' "${AM_OUT}" | grep -o '"name":"' | wc -l | tr -d ' ')"
        AM_FAIL="$(printf '%s' "${AM_OUT}" | grep -o '"result":"FAIL"' | wc -l | tr -d ' ')"
        if [ "${AM_RC}" = 0 ]; then
            ad_rec 机器 M1 机器底座 PASS "转述 aind-machine-provision check：机器底座就绪（${AM_TOTAL} 项全通过）"
        else
            ad_rec 机器 M1 机器底座 FAIL "转述 aind-machine-provision check：机器底座未就绪（${AM_TOTAL} 项中 ${AM_FAIL} 项 FAIL）—— 修复经 aind-machine-provision（本 skill 只读转述、不动机器）"
        fi
    else
        ad_rec 机器 M1 机器底座 SKIP "aind-machine-provision check 未产出可转述结果（rc=${AM_RC}）—— 只读转述不可得，交人"
    fi
fi

# ================================================================
# 制品面（镜像命名合规 / 清单齐备）
# ================================================================
if [ ! -d "${DEPLOY_DIR}" ]; then
    ad_rec 制品 A0 镜像清单 SKIP "无 deploy/（项目制品面不适用）"
else
    refs_file="$(mktemp)"
    {
        # 镜像清单 = 仓库内 Dockerfile `FROM`（排除 vendor / 构建产物）∪ `deploy/` 部署清单 `image`
        find "${ROOT}" \
            \( -name .git -o -name node_modules -o -name .venv -o -name venv -o -name dist \) -prune -o \
            -type f \( -name 'Dockerfile' -o -name 'Dockerfile.*' -o -name '*.dockerfile' \) -print 2>/dev/null \
            | while IFS= read -r df; do
                sed -n -E 's/^[[:space:]]*FROM[[:space:]]+([^[:space:]]+).*/\1/Ip' "${df}" 2>/dev/null
              done
        find "${DEPLOY_DIR}" -type f \( -name '*.yaml' -o -name '*.yml' \) 2>/dev/null \
            | while IFS= read -r yf; do
                sed -n -E 's/^[[:space:]]*image:[[:space:]]*["'"'"']?([^"'"'"'[:space:]]+).*/\1/p' "${yf}" 2>/dev/null
              done
    } | sort -u > "${refs_file}"
    ref_cnt="$(grep -c . "${refs_file}" 2>/dev/null)"; [ -n "${ref_cnt}" ] || ref_cnt=0
    # 命名合规判据：浮动 tag `:latest`（保守口径，不误判无 tag 的 helm repository 名 / 多阶段 FROM 别名）
    floating=""; latest_cnt=0
    while IFS= read -r ref; do
        [ -n "${ref}" ] || continue
        case "${ref}" in
            *:latest) latest_cnt=$((latest_cnt + 1)); floating="${floating} ${ref}" ;;
        esac
    done < "${refs_file}"
    rm -f "${refs_file}"
    if [ -n "${floating}" ]; then
        ad_rec 制品 A0 镜像清单 FAIL "镜像命名不合规（浮动 tag ${latest_cnt} 处:${floating}）；齐备性经入口 check --json 判定；红项整备经入口 warm（本 skill 不自推镜像）"
    else
        ad_rec 制品 A0 镜像清单 PASS "镜像命名合规（${ref_cnt} 个引用，无浮动 tag）；清单齐备受入口 check --json 判定"
    fi
fi

# ================================================================
# 整体结论
# ================================================================
OVERALL="ready"
for it in "${ITEMS[@]}"; do
    st="$(printf '%s' "${it}" | cut -d'|' -f4)"
    [ "${st}" = "FAIL" ] && OVERALL="not-ready"
done

# ---- 输出 ----
if [ "${AD_JSON}" = 1 ]; then
    printf '{"project":"%s","repo":"%s","source_mode":%s,"env":"%s","overall":"%s","surfaces":[' \
        "$(ad_jesc "${PROJ}")" "$(ad_jesc "${ROOT}")" \
        "$([ "${SRC_MODE}" = 1 ] && echo true || echo false)" \
        "$(ad_jesc "${ENV_VAL:-auto}")" "${OVERALL}"
    first=1
    for it in "${ITEMS[@]}"; do
        iface="${it%%|*}"; rest="${it#*|}"
        iid="${rest%%|*}"; rest="${rest#*|}"
        iname="${rest%%|*}"; rest="${rest#*|}"
        ist="${rest%%|*}"; idet="${rest#*|}"
        [ "${first}" = 1 ] || printf ','
        first=0
        printf '{"id":"%s","face":"%s","name":"%s","status":"%s","detail":"%s"}' \
            "$(ad_jesc "${iid}")" "$(ad_jesc "${iface}")" "$(ad_jesc "${iname}")" \
            "$(ad_jesc "${ist}")" "$(ad_jesc "${idet}")"
    done
    printf ']}\n'
else
    printf 'env-ready 就绪度报告（五面：配置 / skill / 机器 / 项目实现 / 制品）\n'
    printf '  项目   : %s（%s）\n' "${PROJ}" "$([ "${SRC_MODE}" = 1 ] && echo 源仓库模式 || echo 下游模式)"
    printf '  仓库根 : %s\n' "${ROOT}"
    for it in "${ITEMS[@]}"; do
        iface="${it%%|*}"; rest="${it#*|}"
        iid="${rest%%|*}"; rest="${rest#*|}"
        iname="${rest%%|*}"; rest="${rest#*|}"
        ist="${rest%%|*}"; idet="${rest#*|}"
        printf '  %-8s %-4s %-3s %-14s %s\n' "${iface}" "${iid}" "${ist}" "${iname}" "${idet}"
    done
    printf '  环境层 : %s\n' "${ENV_VAL:-auto}"
    printf '  结论   : %s\n' "$([ "${OVERALL}" = ready ] && echo 就绪 || echo 未就绪)"
fi

[ "${OVERALL}" = ready ] && exit 0 || exit 1
