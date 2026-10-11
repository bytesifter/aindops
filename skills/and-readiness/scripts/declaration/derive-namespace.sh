#!/usr/bin/env bash
# ================================================================
# @component: and-readiness/declaration/derive-namespace
# @desc:      只读：从 git remote origin 派生项目镜像命名空间（生成 deploy/project.yaml 的
#             首键 namespace 用）。规则 = git remote get-url origin | basename | 去 .git |
#             归一化（小写、非字母数字转 -、折叠 / 去首尾 -、≤63）。[禁止] 用工作目录名派生。
#             只读，不写任何文件。行为标准：references/readiness-standards.md §四。
# @type:      check（派生，只读）
# ================================================================
set -uo pipefail

DR_REPO=""

usage() {
    cat <<'EOF'
derive-namespace 只读：从 git remote origin 派生项目镜像命名空间

用法: derive-namespace.sh [--repo <路径>]
  --repo <路径>  仓库根（缺省 $PWD）
  -h|--help      本帮助
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --repo) DR_REPO="${2:-}"; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) printf '未知参数：%s（用 --help）\n' "$1" >&2; exit 2 ;;
    esac
done
[ -n "${DR_REPO}" ] || DR_REPO="${PWD}"

url="$(git -C "${DR_REPO}" remote get-url origin 2>/dev/null || true)"
if [ -z "${url}" ]; then
    printf '未取到 git remote origin（在 %s）；请在仓库内配置 origin 后用 --repo 指定\n' "${DR_REPO}" >&2
    exit 2
fi
base="$(basename "${url}")"
name="${base%.git}"
ns="$(printf '%s' "${name}" | tr '[:upper:]' '[:lower:]' \
        | sed -E 's/[^a-z0-9]+/-/g; s/-+/-/g; s/^-+//; s/-+$//' | cut -c1-63)"
if [ -z "${ns}" ]; then
    printf '从 remote 派生命名空间为空：%s\n' "${url}" >&2
    exit 2
fi
printf '%s\n' "${ns}"
