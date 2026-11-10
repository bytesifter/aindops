# 声明面根探测（POSIX shell 实现，与 declaration_root.py 同一规则）
# 规则正文唯一权威：skills/_shared/references/base-definition.md §六
#
# 用法：ad_declaration_root <project_dir>
#   成功：stdout 输出宿主目录名（`.opencode` 或 `.dsh`），退出 0
#   分裂：stderr 说明，退出 2（两个宿主目录都有 andops.yaml，fail-closed）
#   未装：无输出，退出 1

ad_declaration_root() {
    _adr_root="$1"
    _adr_hits=""
    for _adr_d in .opencode .dsh; do
        if [ -f "${_adr_root}/${_adr_d}/andops.yaml" ]; then
            _adr_hits="${_adr_hits}${_adr_hits:+ }${_adr_d}"
        fi
    done
    case "${_adr_hits}" in
        "")
            return 1
            ;;
        *" "*)
            printf '声明面分裂：%s 下同时存在 .opencode/andops.yaml 与 .dsh/andops.yaml；请删除多余的一份（本工具不自动删）\n' \
                "${_adr_root}" >&2
            return 2
            ;;
        *)
            printf '%s' "${_adr_hits}"
            return 0
            ;;
    esac
}
