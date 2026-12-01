#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/lib/version-compare
# @desc:      版本下限比较（纯 awk 分段；控制侧与目标机同一实现）。
#             语义：`am_version_ge <实测> <下限>` —— 实测 >= 下限 返回 0，否则非零。
#             分段：先按 `-` 分「上游 / 后缀」；上游按 `.` 逐段数值比较；
#             上游相等时 无后缀 < 有后缀；后缀逐段（纯数字段按数值，其余按字典序）。
#             [禁止] 依赖 `dpkg --compare-versions`（控制侧 Git Bash 无）与 `sort -V`
#             （目标侧行为需另验）；[禁止] 在此提供版本字面默认值。
# @type:      lib（定义函数，不执行动作；不设 set -e）
# ================================================================

am_version_ge() { # $1=实测  $2=下限 → 0=达标
    local have="${1:-}" want="${2:-}"
    [ -n "${have}" ] && [ -n "${want}" ] || return 1
    awk -v a="${have}" -v b="${want}" '
        function cmp_suffix(pa, pb, na, nb,   i, sa, sb, m) {
            m = (na > nb) ? na : nb
            for (i = 2; i <= m; i++) {
                sa = (i <= na) ? pa[i] : ""
                sb = (i <= nb) ? pb[i] : ""
                if (sa == sb) continue
                if (sa == "") return 1
                if (sb == "") return 0
                if (sa ~ /^[0-9]+$/ && sb ~ /^[0-9]+$/) return (sa + 0 > sb + 0) ? 0 : 1
                return (sa > sb) ? 0 : 1
            }
            return 0
        }
        BEGIN {
            sub(/^v/, "", a); sub(/^v/, "", b)
            na = split(a, ap, "-"); nb = split(b, bp, "-")
            ca = split(ap[1], ax, "."); cb = split(bp[1], bx, ".")
            n = (ca > cb) ? ca : cb
            for (i = 1; i <= n; i++) {
                va = ((i <= ca) ? ax[i] : "0") + 0
                vb = ((i <= cb) ? bx[i] : "0") + 0
                if (va > vb) exit 0
                if (va < vb) exit 1
            }
            if (na > 1 && nb == 1) exit 0
            if (na == 1 && nb > 1) exit 1
            if (na == 1 && nb == 1) exit 0
            exit cmp_suffix(ap, bp, na, nb)
        }
    '
}
