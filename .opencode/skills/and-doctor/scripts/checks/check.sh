#!/usr/bin/env bash
# ================================================================
# @component: and-doctor/checks/check
# @desc:      只读就绪判定——对 AndOps 在一个项目里的**配置层**落地逐面判定
#             （L0 工具面/漂移 · L1 指针面 · L2 声明面（active + env）·
#              L3 机器声明面 · L4 执行环境面），逐面产出 绿(PASS)/红(FAIL)/跳过(SKIP) + 原因，支持 --json。
#             **只读**：不发任何写动作、不判运行态。
#             边界：只判配置层（.opencode 声明）；部署环境归 ops 三件套、机器归 and-machine，
#             [禁止] 本脚本审 deploy/* 实现、[禁止] 直连集群 / 机器。
#             智能修复（AI 生成/修正声明）归 SKILL.md；本脚本只给机械事实与保守启发。
#             行为标准唯一权威：references/doctor-standards.md。
# @type:      check（判定，只读）
# ================================================================
set -uo pipefail

AD_REPO=""
AD_JSON=0

usage() {
    cat <<'EOF'
and-doctor 只读就绪判定（配置层）

用法: check.sh [--repo <路径>] [--json]
  --repo <路径>  仓库根（缺省自 $PWD 上溯找 .opencode/andops.yaml）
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
    if [ -n "${AD_REPO}" ]; then printf '%s' "${AD_REPO}"; return 0; fi
    local d="${PWD}" p
    while [ -n "${d}" ] && [ "${d}" != "/" ]; do
        if [ -f "${d}/.opencode/andops.yaml" ]; then printf '%s' "${d}"; return 0; fi
        p="$(dirname "${d}")"; [ "${p}" = "${d}" ] && break; d="${p}"
    done
    return 1
}

ITEMS=()                                   # "id|name|status|detail"
ad_rec() { ITEMS+=("${1}|${2}|${3}|${4}"); }

ad_jesc() { printf '%s' "${1}" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }

# 从行式 JSON 数组取元素（不引 jq）：manifest_array <文件> <键>
ad_manifest_array() {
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

ROOT="$(ad_find_root)" || { printf '未找到仓库根（缺 .opencode/andops.yaml）；用 --repo 指定\n' >&2; exit 2; }
PROJ="$(basename "${ROOT}")"

SRC_MODE=0
[ -f "${ROOT}/cli/templates/AGENTS.md.template" ] && SRC_MODE=1

# ---- 指针解析（先算，为 L0 提供源仓路径；L1 记录留到 L0 之后，保证报告按 L0–L3 序）----
SRC_REPO=""; PTR_STATUS=""; PTR_DETAIL=""
if [ "${SRC_MODE}" = 1 ]; then
    if [ -f "${ROOT}/AGENTS.md" ]; then
        PTR_STATUS=PASS; PTR_DETAIL="源仓库：AGENTS.md 路由表存在"
    else
        PTR_STATUS=FAIL; PTR_DETAIL="源仓库缺 AGENTS.md 路由表"
    fi
else
    if [ ! -f "${ROOT}/AGENTS.md" ]; then
        PTR_STATUS=FAIL; PTR_DETAIL="缺根 AGENTS.md 指针（跑 and init/update 生成）"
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

# ---- L0 工具面 / 漂移 ----
MANIFEST="${ROOT}/.opencode/.andops-manifest.json"
if [ ! -f "${MANIFEST}" ]; then
    ad_rec L0 工具面/漂移 FAIL "缺 .opencode/.andops-manifest.json（未安装？跑 and update）"
else
    miss=""
    for id in $(ad_manifest_array "${MANIFEST}" commands); do
        [ -f "${ROOT}/.opencode/commands/${id}.md" ] || miss="${miss} command:${id}"
    done
    for id in $(ad_manifest_array "${MANIFEST}" skills); do
        if [ "${id}" = "_shared" ]; then
            [ -d "${ROOT}/.opencode/skills/_shared" ] || miss="${miss} skills:_shared"
        else
            [ -f "${ROOT}/.opencode/skills/${id}/SKILL.md" ] || miss="${miss} skills:${id}"
        fi
    done
    # 版本比对（源可比才比；源不可达 → 跳过，不失败）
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
        ad_rec L0 工具面/漂移 FAIL "漂移/缺项:${miss}（跑 and update 对齐）"
    else
        ad_rec L0 工具面/漂移 PASS "manifest 与本地副本一致${note}"
    fi
fi

# ---- L1 指针面 ----
ad_rec L1 指针面 "${PTR_STATUS}" "${PTR_DETAIL}"

# ---- L2 声明面（机器 active + env 适用性）----
YAML="${ROOT}/.opencode/andops.yaml"
ACTIVE_FILE="${ROOT}/.opencode/machines/active"
ACTIVE=""; ENV_VAL=""
if [ ! -f "${YAML}" ]; then
    ad_rec L2 声明面 FAIL "缺 .opencode/andops.yaml（跑 and update 生成）"
else
    [ -f "${ACTIVE_FILE}" ] && ACTIVE="$(sed -n 's/#.*$//; s/^[[:space:]]*//; s/[[:space:]]*$//; /^$/d; p' "${ACTIVE_FILE}" | head -n1)"
    ENV_VAL="$(ad_kv "${YAML}" env)"
    [ -n "${ENV_VAL}" ] || ENV_VAL="auto"
    if [ -z "${ACTIVE}" ]; then
        ad_rec L2 声明面 FAIL "未声明当前机器——填 .opencode/machines/active（内容 = 机器名）"
    elif [ "${ENV_VAL}" != "auto" ] && [ "${ENV_VAL}" != "skip" ]; then
        ad_rec L2 声明面 FAIL "env 取值非法：${ENV_VAL}（应为 auto|skip）"
    else
        ad_rec L2 声明面 PASS "active=${ACTIVE} env=${ENV_VAL}"
    fi
fi

# ---- L3 机器声明面 ----
if [ -z "${ACTIVE}" ]; then
    ad_rec L3 机器声明面 SKIP "依赖 L2（active 未声明）"
else
    ENVF="${ROOT}/.opencode/machines/${ACTIVE}.env"
    if [ ! -f "${ENVF}" ]; then
        ad_rec L3 机器声明面 FAIL "active=${ACTIVE} 无对应 machines/${ACTIVE}.env（建该文件并填机器作用域键）"
    else
        req=""; opt=""; der=""
        grep -qE '^[[:space:]]*HOST[[:space:]]*=' "${ENVF}" || req="${req} HOST"
        for k in SSH_USER REGISTRY REGISTRY_REPO BUILD_HOST K8S_VERSION HELM_VERSION DNS_SERVERS PROXY_ENABLE; do
            grep -qE "^[[:space:]]*${k}[[:space:]]*=" "${ENVF}" || opt="${opt} ${k}"
        done
        for k in CARRIER REPO_DIR_ON_TARGET APP_IMAGE_PREFIX IMAGE_PREFIX PROJECT_NAME; do
            grep -qE "^[[:space:]]*${k}[[:space:]]*=" "${ENVF}" && der="${der} ${k}"
        done
        if [ -n "${req}" ]; then
            ad_rec L3 机器声明面 FAIL "machines/${ACTIVE}.env 必填键缺:${req}（补机器作用域键，见 references/doctor-standards.md 机器键 schema）"
        elif [ -n "${der}" ]; then
            ad_rec L3 机器声明面 FAIL "机器面混入应用/项目键:${der}（移出机器面：载体 / 项目派生项归应用侧）"
        elif [ -n "${opt}" ]; then
            ad_rec L3 机器声明面 PASS "machines/${ACTIVE}.env 就绪（建议补:${opt}）"
        else
            ad_rec L3 机器声明面 PASS "machines/${ACTIVE}.env 就绪"
        fi
    fi
fi

# ---- L4 执行环境面 ----
EXECF="${ROOT}/.opencode/exec-env.local.env"
if [ ! -f "${EXECF}" ]; then
    ad_rec L4 执行环境面 PASS "未声明（回退 bash）"
else
    PSHELL="$(ad_env "${EXECF}" POSIX_SHELL)"
    if [ -z "${PSHELL}" ]; then
        ad_rec L4 执行环境面 FAIL "POSIX_SHELL 为空（填运行命令，或删文件回退 bash）"
    elif ! git -C "${ROOT}" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        ad_rec L4 执行环境面 PASS "POSIX_SHELL 已声明（非 git 仓，跳过忽略校验）"
    elif git -C "${ROOT}" check-ignore -q ".opencode/exec-env.local.env" 2>/dev/null; then
        ad_rec L4 执行环境面 PASS "POSIX_SHELL 已声明且被 gitignore"
    else
        ad_rec L4 执行环境面 FAIL "exec-env.local.env 未被 .gitignore 忽略（可能误入库）"
    fi
fi

# ---- 整体结论 ----
OVERALL="ready"
for it in "${ITEMS[@]}"; do
    [ "${it#*|}" = "${it}" ] && continue
    st="$(printf '%s' "${it}" | cut -d'|' -f3)"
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
        iid="${it%%|*}"; rest="${it#*|}"
        iname="${rest%%|*}"; rest="${rest#*|}"
        ist="${rest%%|*}"; idet="${rest#*|}"
        [ "${first}" = 1 ] || printf ','
        first=0
        printf '{"id":"%s","name":"%s","status":"%s","detail":"%s"}' \
            "$(ad_jesc "${iid}")" "$(ad_jesc "${iname}")" "$(ad_jesc "${ist}")" "$(ad_jesc "${idet}")"
    done
    printf ']}\n'
else
    printf 'and-doctor 就绪度报告（配置层）\n'
    printf '  项目   : %s（%s）\n' "${PROJ}" "$([ "${SRC_MODE}" = 1 ] && echo 源仓库模式 || echo 下游模式)"
    printf '  仓库根 : %s\n' "${ROOT}"
    for it in "${ITEMS[@]}"; do
        iid="${it%%|*}"; rest="${it#*|}"
        iname="${rest%%|*}"; rest="${rest#*|}"
        ist="${rest%%|*}"; idet="${rest#*|}"
        printf '  %-4s %-3s %-12s %s\n' "${iid}" "${ist}" "${iname}" "${idet}"
    done
    if [ "${ENV_VAL}" = "skip" ]; then
        printf '  环境层 : 已声明 skip\n'
    else
        printf '  环境层 : auto\n'
    fi
    printf '  结论   : %s\n' "$([ "${OVERALL}" = ready ] && echo 就绪 || echo 未就绪)"
fi

[ "${OVERALL}" = ready ] && exit 0 || exit 1
