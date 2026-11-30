# 声明面根探测（POSIX shell 实现，与 declaration_root.py 同一规则、同一清单权威）
# 规则正文唯一权威：skills/_shared/references/base-definition.md §六
# 候选清单唯一权威：norms/agents-defaults.yaml 的 `hosts` 段（读不到即回落内置兜底并记因）
#
# 用法：ad_declaration_root <project_dir>
#   成功：stdout 输出宿主目录名，退出 0
#   分裂：stderr 给处置三要素（保留哪份 / 依据 / 删除命令），退出 2（fail-closed）
#   未装：无输出，退出 1

ad_declaration_root() {
    _adr_root="$1"
    _adr_dirs=""
    _adr_marker=""
    # 读 defaults hosts 段（轻量行解析；失败回落兜底同值并 stderr 记因）
    _adr_defaults="${_adr_root}/norms/agents-defaults.yaml"
    if [ -f "${_adr_defaults}" ]; then
        _adr_block="$(grep -A3 '^hosts:' "${_adr_defaults}")"
        _adr_dirs="$(printf '%s\n' "${_adr_block}" | grep 'dirs:' | head -1 \
            | sed 's/.*\[//' | sed 's/\].*//' | tr ',' ' ')"
        _adr_marker="$(printf '%s\n' "${_adr_block}" | grep 'marker:' | head -1 \
            | sed 's/.*marker:[[:space:]]*//' | sed 's/[[:space:]]*#.*//' | tr -d ' "\x27')"
    fi
    if [ -z "${_adr_dirs}" ] || [ -z "${_adr_marker}" ]; then
        printf '[declaration-root] 未读到 norms/agents-defaults.yaml 的 hosts 段，回落内置兜底清单\n' >&2
        _adr_dirs=".opencode .dsh"
        _adr_marker="aindops.yaml"
    fi
    _adr_hits=""
    _adr_facts=""
    _adr_delete=""
    for _adr_d in ${_adr_dirs}; do
        if [ -f "${_adr_root}/${_adr_d}/${_adr_marker}" ]; then
            _adr_hits="${_adr_hits}${_adr_hits:+ }${_adr_d}"
        fi
    done
    # 旧名 andops.yaml 兼容识别（产品更名 AINDops 过渡期；写入一律新名）
    if [ -z "${_adr_hits}" ] && [ "${_adr_marker}" = "aindops.yaml" ]; then
        for _adr_d in ${_adr_dirs}; do
            if [ -f "${_adr_root}/${_adr_d}/andops.yaml" ]; then
                printf '[declaration-root] 旧名 andops.yaml 兼容识别（已更名 aindops.yaml；aind update 将写新名）\n' >&2
                _adr_hits="${_adr_hits}${_adr_hits:+ }${_adr_d}"
            fi
        done
    fi
    case "${_adr_hits}" in
        "")
            return 1
            ;;
        *" "*)
            for _adr_d in ${_adr_hits}; do
                _adr_facts="${_adr_facts}${_adr_facts:+；}${_adr_d}/${_adr_marker}"
            done
            # 处置三要素：保留第一份（本 shell 面不做评分排序；排序判据由 Python 面给出）
            for _adr_d in ${_adr_hits}; do
                if [ "${_adr_d}" != "${_adr_hits%% *}" ]; then
                    _adr_delete="${_adr_delete}${_adr_delete:+；}rm -rf ${_adr_d}/"
                fi
            done
            printf '声明面分裂：%s 下同时存在 %s。建议保留 %s/%s（依据：见 Python 面评分；本面只列事实）。处置：删除多余面 %s（[禁止] 自动执行，须人确认后手工删除）\n' \
                "${_adr_root}" "${_adr_facts}" "${_adr_hits%% *}" "${_adr_marker}" "${_adr_delete}" >&2
            return 2
            ;;
        *)
            printf '%s' "${_adr_hits}"
            return 0
            ;;
    esac
}
