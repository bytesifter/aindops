#!/usr/bin/env bash
# ================================================================
# @component: aindops/deploy/entry
# @desc:      aindops 部署域入口（**零工作负载项目**）——规范 norms/flow/AGENTS-deploy.md §三。
#             生产镜像清单为空：build 幂等成功且不产出镜像；up 仅幂等建 ns；
#             test 以 ns 内 Job（共享 runner 镜像 + hostPath 挂载本 worktree，零镜像构建）
#             执行分层测试并落证据（证据见 `norms/flow/AGENTS-test-flow.md` §1.2）；e2e = 部署域全动词演练；
#             recycle 幂等回收 ns（本仓无应用镜像 tag）。
#             [必须] 在目标机（worktree 内）本地执行；机器事实读本仓机器声明面
#             （<宿主目录>/machines/，即 .opencode 或 .dsh），runner 引用读本仓 `norms/agents-defaults.yaml` machine 段。
# @type:      entry（入口）
# ================================================================
set -uo pipefail

# ---------- 定位 ----------
ENTRY_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"   # 绝对化：e2e 演练子调用发生在 cd REPO_ROOT 之后，相对路径必炸
DEPLOY_DIR="$(cd "$(dirname "${ENTRY_PATH}")" && pwd)"
REPO_ROOT="$(cd "${DEPLOY_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

die() { printf 'deploy: %s\n' "$*" >&2; exit 1; }
log() { printf '[deploy] %s\n' "$*" >&2; }   # 进度一律 stderr（§3.1：stdout 不承载进度）
say() { if [ "${AM_JSON:-0}" = "1" ]; then printf '%s\n' "$*" >&2; else printf '%s\n' "$*"; fi; }   # 人读面：--json 时让出 stdout

usage() {
    cat <<'EOF'
用法: deploy.sh <动词> [参数]
  build                                      零清单幂等成功（不产出镜像）
  up --env <env> --branch <分支>              幂等建 ns（零工作负载）
  check --json                               就绪读面（overall / reason）
  test --layer <unit|systest|e2e|static> [--app <被测单位>] --env <env> --branch <分支>
                [--iteration <迭代目录名>]           显式钉证据根（不派生 ns；优先于 EV_ROOT / EV_LATEST）
                [--async | --collect --job <句柄>]     异步提交形态 / 收证形态（同 test 动词）
  wait --job <句柄> [--branch <分支>] [--max-wait N] [--timeout S] [--json]
                                             burst 式等待 Job 终态（rc 词汇 0/1/2/3）
  smoke                                      ns 与入口自身存活快判
  recycle --env <env> --branch <分支> [--ns <ns>] [--reclaim-stale]   幂等回收（--reclaim-stale 仅对「全部 Running 均为超 deadline 的 Job pod」生效）
  prune [--dry-run] [--yes] [--scope images|tmp|ns|all] [--candidate <ref>]... [--candidates-file <path>] [--keep <ref>]...
                                             应用制品 / 一次性域 / 契约测试 ns 存量清理（人工确认后执行；无候选即空操作）
EOF
}

# ---------- 项目声明面（deploy/project.yaml：首键 namespace；可选 ns_prefix；test_units 被测单位）----------
NAMESPACE="$(sed -n 's/^namespace:[[:space:]]*//p' deploy/project.yaml | head -1 | tr -d '\"')"
NAMESPACE="${NAMESPACE:?deploy/project.yaml 缺 namespace 首键}"
NS_PREFIX_CFG="$(sed -n 's/^ns_prefix:[[:space:]]*//p' deploy/project.yaml | head -1 | tr -d '\"')"

test_units_for() { # $1=layer(unit|systest) -> 负有该层义务的被测单位（每行「unit carrier」；schema norms/flow/AGENTS-deploy.md §10.1）
    # 受限解析（合法输入域 = 两空格缩进平铺 + # 注释；锚点/流式/折叠不可解析 -> fail-closed，与合并门禁同规则）；
    # carrier 形状（取值 local/in-image/shared-runner）随解析一并校验（§10.1 必填）；
    # 未声明 test_units -> 退化单位 _project（整项目一个单位，AGENTS-test.md §1.1；无 carrier 声明，入口按默认装配）；
    # 派生为空属声明错误，快速失败。
    python3 - "${1}" deploy/project.yaml <<'PYEOF'
import sys
layer, path = sys.argv[1], sys.argv[2]
CARRIERS = ("local", "in-image", "shared-runner")   # §10.1 执行载体枚举
try:
    lines = open(path, encoding="utf-8-sig").read().splitlines()
except OSError as e:
    sys.exit(f"deploy: project.yaml 不可读：{e}")
units, cur, in_layers, section, err = [], None, False, False, None
declared_key = False
for i, raw in enumerate(lines, 1):
    line = raw.split("#", 1)[0].rstrip()
    if not line.strip():
        continue
    if not line.startswith(" "):          # 顶层：仅认 test_units: 开段
        section = (line.strip() == "test_units:")
        if section:
            declared_key = True
        elif raw.strip().startswith(("test_units:", "- ", "[")):  # 流式 / 内联形状不可解析
            err = f"test_units 含流式或内联语法（第 {i} 行）"
            break
        cur, in_layers = None, False
        continue
    if not section:
        continue
    indent = len(line) - len(line.lstrip(" "))
    s = line.strip()
    if indent % 2 != 0 or indent not in (2, 4, 6):
        err = f"缩进不符形状（两空格倍数；第 {i} 行）"
        break
    body = s[2:].strip() if s.startswith("- ") else s
    # 值位语法检查（§10.1 [禁止]）：& 锚点 / * 引用 / > | 多行折叠指示符（含修饰形态）。
    # 与合并门禁 skills/_shared/worktree_merge_check.py `test_units_of` 同构同规则，
    # 两侧修改 [必须] 同轮同步。
    if body.split(":", 1)[-1].strip().startswith(("&", "*", ">", "|")):
        err = f"test_units 段含锚点 / 引用 / 多行折叠语法（第 {i} 行；§10.1 [禁止]）"
        break
    if s.startswith("- "):
        if indent == 2:
            cur = {"name": None, "layers": [], "carrier": None}
            units.append(cur)
            in_layers = False
            kv = s[2:].strip()
            if kv.startswith("name:"):
                cur["name"] = kv[5:].strip()
            elif kv:
                err = f"列表项仅支持 name 键起头（第 {i} 行）"
                break
        elif indent == 6 and in_layers and cur is not None:
            cur["layers"].append(s[2:].strip())
        else:
            err = f"列表项缩进不符形状（第 {i} 行）"
            break
    else:
        k, _, v = s.partition(":")
        k, v = k.strip(), v.strip()
        if indent != 4 or cur is None:
            err = f"键缩进不符形状（第 {i} 行）"
            break
        if k == "name":
            cur["name"] = v
        elif k == "carrier":
            cur["carrier"] = v
        elif k == "layers":
            if v:                          # 值位置内联列表 = 流式，不可解析
                err = f"layers 含流式语法（第 {i} 行）"
                break
            in_layers = True
        else:
            err = f"未知键 {k}（第 {i} 行；仅 name / layers / carrier）"
            break
if err:
    sys.exit(f"deploy: project.yaml 的 test_units 声明不可解析：{err}（形状见 norms/flow/AGENTS-deploy.md §10.1）")
if not declared_key:
    print("_project")                      # 退化：整项目视为一个被测单位（AGENTS-test.md §1.1；无 carrier，入口按默认装配）
    raise SystemExit(0)
bad = [u for u in units
       if not u["name"]
       or (u["layers"] and not set(u["layers"]) <= {"unit", "systest"})
       or u.get("carrier") not in CARRIERS]
if bad or not units:
    sys.exit("deploy: test_units 形状不符：每项须含 name，layers 取值仅 unit / systest，carrier 取值仅 local / in-image / shared-runner（norms/flow/AGENTS-deploy.md §10.1）")
owed = [u for u in units if layer in u["layers"]]
if not owed:
    sys.exit(f"deploy: test_units 无单位声明 {layer} 层义务（norms/core/AGENTS-test.md §1.1）")
for u in owed:
    print(f'{u["name"]} {u["carrier"]}')
PYEOF
}

static_checks_for() { # -> 每行「name<TAB>unit<TAB>cmd」（未声明 / 显式空列表 -> 无输出；畸形 -> stderr + rc=1）
    # 静态检查声明（norms/flow/AGENTS-deploy.md §10.1；判定口径 norms/flow/AGENTS-test-flow.md §2.4）。
    # 受限解析与 test_units 同规则（两空格平铺 + # 注释；锚点/流式/折叠不可解析 -> fail-closed）；
    # `unit` 只决定用哪个单位的 carrier 跑，不决定检查哪个目录（cmd 工作目录恒为 /work）。
    # 与合并门禁 skills/_shared/worktree_merge_check.py `static_checks_of` 同构同规则，
    # 两侧修改 [必须] 同轮同步。
    python3 - deploy/project.yaml <<'PYEOF'
import sys
path = sys.argv[1]
try:
    lines = open(path, encoding="utf-8-sig").read().splitlines()
except OSError as e:
    sys.exit(f"deploy: project.yaml 不可读：{e}")
checks, cur, section, declared, err = [], None, False, False, None
for i, raw in enumerate(lines, 1):
    line = raw.split("#", 1)[0].rstrip()
    if not line.strip():
        continue
    if not line.startswith(" "):                    # 顶层：仅认 static_checks 开段 / 显式空列表
        s = line.strip()
        if s == "static_checks:":
            section, declared = True, True
        elif s == "static_checks: []":
            section, declared = False, True
        elif s.startswith("static_checks:"):
            err = f"static_checks 含流式或内联语法（第 {i} 行）"
            break
        else:
            section = False
        cur = None
        continue
    if not section:
        continue
    indent = len(line) - len(line.lstrip(" "))
    s = line.strip()
    if indent % 2 != 0 or indent not in (2, 4):
        err = f"缩进不符形状（列表项两空格、键四空格；第 {i} 行）"
        break
    body = s[2:].strip() if s.startswith("- ") else s
    if body.split(":", 1)[-1].strip().startswith(("&", "*", ">", "|")):
        err = f"static_checks 段含锚点 / 引用 / 多行折叠语法（第 {i} 行；§10.1 [禁止]）"
        break
    if s.startswith("- "):
        if indent != 2:
            err = f"列表项缩进不符形状（第 {i} 行）"
            break
        cur = {"name": None, "cmd": None, "unit": None, "_line": i}
        checks.append(cur)
        kv = s[2:].strip()
        if kv.startswith("name:"):
            cur["name"] = kv[5:].strip()
        elif kv:
            err = f"列表项仅支持 name 键起头（第 {i} 行）"
            break
    else:
        if indent != 4 or cur is None:
            err = f"键缩进不符形状（第 {i} 行）"
            break
        k, _, v = s.partition(":")
        k, v = k.strip(), v.strip()
        if k == "name":
            cur["name"] = v
        elif k == "cmd":
            cur["cmd"] = v
        elif k == "unit":
            cur["unit"] = v
        else:
            err = f"未知键 {k}（第 {i} 行；仅 name / cmd / unit）"
            break
if err:
    sys.exit(f"deploy: project.yaml 的 static_checks 声明不可解析：{err}（形状见 norms/flow/AGENTS-deploy.md §10.1）")
if not declared:
    raise SystemExit(0)                            # 未声明：无事可做（不阻断，AGENTS-test-flow.md §2.4）
for c in checks:
    for key in ("name", "cmd", "unit"):
        if not c[key]:
            sys.exit(f"deploy: static_checks 形状不符：第 {c['_line']} 行起的项 [必须] 含 name / cmd / unit（缺 {key}）")
names = [c["name"] for c in checks]
dup = sorted({n for n in names if names.count(n) > 1})
if dup:
    sys.exit(f"deploy: static_checks 检查名重复 {dup}（证据按 name 寻址，[禁止] 重名）")
for c in checks:
    sys.stdout.write(f"{c['name']}\t{c['unit']}\t{c['cmd']}\n")
PYEOF
}

# ---------- 声明面根（宿主目录）+ 机器声明面 + defaults（runner 引用）----------
# 规则正文唯一权威：skills/_shared/references/base-definition.md §六；
# 候选清单一唯一权威：norms/agents-defaults.yaml 的 `hosts` 段；本段 [禁止] 内联清单
# （漂移即声明面分裂风险，见 change harden-declaration-face-uniqueness）。
# shellcheck source=../skills/_shared/declaration_root.sh
. "${REPO_ROOT}/skills/_shared/declaration_root.sh"
HOST_DIR=""
_adr_rc=0
HOST_DIR="$(ad_declaration_root "${REPO_ROOT}" 2>/dev/null)" || _adr_rc=$?
case "${_adr_rc}" in
    0) : ;;
    2) die "声明面分裂：宿主目录并存（[禁止] 双面并存；处置见 declaration_root.py 输出的三要素）" ;;
    *) die "未安装：缺 <宿主目录>/aindops.yaml（旧名 andops.yaml 兼容识别；候选清单见 norms/agents-defaults.yaml 的 hosts 段）" ;;
esac
MACHINE="$(sed -n 's/^[^#]*$/&/p' "${HOST_DIR}/machines/active" 2>/dev/null | grep -v '^[[:space:]]*$' | tail -1 | tr -d '[:space:]')"
[ -n "${MACHINE:-}" ] || die "未读到当前机器（${HOST_DIR}/machines/active）"
MACHINE_ENV="${HOST_DIR}/machines/${MACHINE}.env"
[ -f "${MACHINE_ENV}" ] || die "缺机器声明面：${MACHINE_ENV}"
# shellcheck disable=SC1090
# 显式预设 REGISTRY（契约测试桩接管机器域事实的钩子）优先于机器声明面；未预设时机器面为权威
PRSET_REGISTRY="${REGISTRY:-}"
source "${MACHINE_ENV}"
HOST="${HOST:?机器声明面缺 HOST}"
REGISTRY_PORT="${REGISTRY_PORT:-5000}"
REGISTRY="${PRSET_REGISTRY:-${REGISTRY:-${HOST}:${REGISTRY_PORT}}}"
def_key() { sed -n '/^machine:/,/^[a-z_]*:$/p' norms/agents-defaults.yaml | sed -n "s/^  ${2}:[[:space:]]*//p" | head -1 | tr -d '\"'; }
RUNNER_PYTHON_IMAGE="${RUNNER_PYTHON_IMAGE:-$(def_key x runner_python_image)}"
RUNNER_NODE_IMAGE="${RUNNER_NODE_IMAGE:-$(def_key x runner_node_image)}"
DEPLOY_KEY_PATH="${DEPLOY_KEY_PATH:-$(def_key x deploy_key_path)}"

# ---------- ns 派生（§四：ns = <namespace>[-<ns_prefix>]-<分支归一>，DNS-1123；超长截断+哈希）----------
ns_derive() { # $1=分支
    local b="$1" norm full
    norm="$(printf '%s' "${b}" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]/-/g; s/--*/-/g; s/^-//; s/-$//')"
    full="${NAMESPACE}${NS_PREFIX_CFG:+-${NS_PREFIX_CFG}}-${norm}"
    if [ "${#full}" -gt 63 ]; then
        local h; h="$(printf '%s' "${b}" | sha256sum | cut -c1-8)"
        full="$(printf '%s' "${full}" | cut -c1-54)-${h}"
    fi
    printf '%s' "${full}"
}

# ---------- home 根解析（D-47：AINDOPS_HOME > 旧名 ANDOPS_HOME（告警一次）> ${HOME:-/root}/.aindops）----------
_AINDOPS_HOME_LEGACY_WARNED="${_AINDOPS_HOME_LEGACY_WARNED:-0}"
resolve_aindops_home() {
    if [ -n "${AINDOPS_HOME:-}" ]; then
        printf '%s' "${AINDOPS_HOME}"
        return 0
    fi
    if [ -n "${ANDOPS_HOME:-}" ]; then
        if [ "${_AINDOPS_HOME_LEGACY_WARNED}" != "1" ]; then
            printf '%s\n' "deploy: ANDOPS_HOME 已退役，请改用 AINDOPS_HOME；本次按旧名兼容读取（窗口期一个部署周期）" >&2
            _AINDOPS_HOME_LEGACY_WARNED=1
        fi
        printf '%s' "${ANDOPS_HOME}"
        return 0
    fi
    printf '%s' "${HOME:-/root}/.aindops"
}

# ---------- 执行树快照（F-59 / design D2，路径派生与身份留痕）----------
andops_tmp_root() { printf '%s' "$(resolve_aindops_home)/tmp/${NAMESPACE}"; }
job_domain_of() { printf '%s/%s/%s' "$(andops_tmp_root)" "$1" "$2"; }
tree_of_ns_fp8() { printf '%s/%s/_tree/%s' "$(andops_tmp_root)" "$1" "$2"; }
fp8_of() { fingerprint | cut -c1-8; }

_dirty_paths() { # 排除面之外的未提交 / 未跟踪路径（一次一行；空 = 干净；排除面单一权威 = worktree_merge_check）
    local py
    py="$(command -v python3 || command -v python)" || return 1
    REPO_ROOT="${REPO_ROOT}" "${py}" -c '
import os, subprocess, sys
root = os.environ["REPO_ROOT"]
sys.path.insert(0, os.path.join(root, "skills", "_shared"))
from worktree_merge_check import FINGERPRINT_EXCLUDES, load_fingerprint_excludes
ex = [str(p).strip("/") for p in list(FINGERPRINT_EXCLUDES) + list(load_fingerprint_excludes(root) or []) if str(p).strip()]
out = subprocess.run(["git", "-C", root, "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout
for line in out.splitlines():
    path = line[3:].strip().strip(chr(34)) if len(line) > 3 else ""
    if not path or " -> " in path:
        path = path.split(" -> ")[-1] if path else ""
    if not path:
        continue
    if any(path == e or path.startswith(e + "/") or ("/" + e + "/") in path for e in ex):
        continue
    print(path)
'
}

dirty_guard() { # 提交前置（D4）：排除面外脏树 fail-closed；ANDOPS_ALLOW_DIRTY=1 仅契约测试旁路
    [ "${ANDOPS_ALLOW_DIRTY:-0}" = "1" ] && return 0
    local first
    first="$(_dirty_paths 2>/dev/null | head -1)" || return 0
    [ -n "${first}" ] || return 0
    die "提交前置：工作树在指纹排除面之外仍有未提交改动（首个：${first}）——快照取 HEAD 内容，放行会使证据与执行内容分叉；处置：先固化（commit）再取"
}

tree_snapshot_to() { # $1=ns $2=期望 fp8 → stdout 共享快照目录（失败 die；同 (ns, 指纹) 幂等复用）
    local ns="$1" want="$2" tree pin fp expect count
    tree="$(tree_of_ns_fp8 "${ns}" "${want}")"
    pin="$(git -C "${REPO_ROOT}" rev-parse HEAD)" || die "快照：无法读取 HEAD（${REPO_ROOT}）"
    if [ ! -f "${tree}/tree.meta" ] || ! grep -qxF "sha=${pin}" "${tree}/tree.meta" || ! grep -qxF "fp8=${want}" "${tree}/tree.meta"; then
        rm -rf "${tree}" && mkdir -p "${tree}" || die "快照目录创建失败：${tree}"
        git -C "${REPO_ROOT}" archive --format=tar "${pin}" | tar -x -C "${tree}" || die "快照物化失败（git archive | tar）：${tree}"
        fp="$(_fingerprint_compute)" || die "快照：指纹计算失败（单一权威实现不可得）"
        [ "${fp:0:8}" = "${want}" ] || die "快照指纹与期望不符（当前 ${fp:0:8} / 期望 ${want}）：${tree}"
        printf 'source=HEAD\nsha=%s\nfp8=%s\ncreated_at=%s\n' "${pin}" "${want}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"${tree}/tree.meta"
        [ "$(git -C "${REPO_ROOT}" rev-parse HEAD)" = "${pin}" ] || die "提交期间树被改动（HEAD 漂移）"
    fi
    expect="$(git -C "${REPO_ROOT}" ls-tree -r --full-tree "${pin}" | wc -l | tr -d ' ')"
    count="$(find "${tree}" -type f ! -name tree.meta | wc -l | tr -d ' ')"   # tree.meta 是身份件，不计入条目数
    [ "${count}" = "${expect}" ] || die "快照不完整（条目 ${count} ≠ ${expect}）：${tree}"
    printf '%s' "${tree}"
}

snapshot_release() { # $1=ns $2=fp8 → 无认领引用即清共享快照（D6；无证据面信息则保留，交年龄门）
    # 引用判定面 = 本轮证据面内全部 .handle 认领锚（latest/<layer>/<unit>/.handle + latest/checks/.handle）：
    # 任一行句柄以 `-<fp8>` 结尾即视为仍有在途 / 未收证引用，快照保留。
    local ns="$1" fp8="$2" ev refs
    ev="${EV_ROOT:-}"
    [ -n "${ev}" ] || return 0
    refs="$(cat "${ev}/${EV_LATEST:-latest}"/*/*/.handle "${ev}/${EV_LATEST:-latest}/checks/.handle" 2>/dev/null | grep -E -- "-${fp8}$" || :)"
    [ -z "${refs}" ] || return 0
    rm -rf "$(tree_of_ns_fp8 "${ns}" "${fp8}")" && log "快照清理：${fp8}（无认领引用，D6）"
}

ns_ensure() { # $1=ns  幂等建 + 归属注记
    kubectl get ns "$1" >/dev/null 2>&1 && return 0
    kubectl create ns "$1" >/dev/null || return 1
    kubectl annotate ns "$1" "andops-ns-owner=${BRANCH:-}" >/dev/null 2>&1 || true
}

feat_dir() { # $1=分支 → 证据目录名（纯组织标签，不参与判定：剥 feature/ 前缀、余斜杠转连字符；门禁按 code_fingerprint 寻址证据）
    printf '%s' "$1" | sed 's#^feature/##; s#/#-#g'
}

iter_dir() { # $1=分支 → stdout=迭代目录（命中）；未命中 stdout 空 + stderr 原因；同名目录页脚不符 -> 返回 1（fail-closed）
    # 迭代目录 = dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/（AGENTS-docs.md §1.8 顶层动作分类学：
    # 迭代收进 feature/；批次粒度 = 受理日，adjust-iteration-batch-granularity）。
    # 批次只能从既有目录名读取，[禁止] 入口用 date +%Y.%m.%d 自行发明批次（会与受理日漂移）；
    # 身份权威 = 迭代 README.md 页脚声明（声明制 §1.8：**批次** + **change 清单**；
    # **分支** 行已删除——页脚无分支行 + 目录名唯一命中 = 声明制形态，放行（F-02 前置，
    # 2026-11-23 用户裁决本轮落地）；页脚声明分支且不符 -> fail-closed；多候选歧义 -> fail-closed）。
    # 解析失败：缺失 / 歧义 -> 空命中交 evidence_root 拒跑（回落收容已退役）；
    # [禁止] 静默复用（否则证据写进别人的迭代目录）。
    local b="${1:-}" feat d name footer match="" cand="" amb="" amb_name="" nobranch="" nobranch_cnt=0
    if [ -z "${b}" ]; then
        printf '迭代目录未命中：分支为空（回落收容已退役，将由 evidence_root 拒跑）\n' >&2
        return 0
    fi
    feat="$(feat_dir "${b}")"
    for d in "${REPO_ROOT}"/dev-notes/feature/*-"${feat}"; do
        [ -d "${d}" ] || continue
        name="$(basename "${d}")"
        case "${name}" in
            20[0-9][0-9].[0-9][0-9].[0-9][0-9]-*) : ;;
            *) continue ;;
        esac
        # 页脚取值：全角 / 半角冒号各写一条表达式（[禁止] 把多字节字符放进 sed 方括号字符类——
        # Git Bash 的 sed 会按字节集解释，把「：」拆成 0xEF 与 0xBC 0x9A 两段，取值只剩残字节）；
        # tr -d '\r' 兜 CRLF 转写的尾字节。
        footer="$(sed -n -e 's/^\*\*分支\*\*：//p' -e 's/^\*\*分支\*\*://p' "${d}/README.md" 2>/dev/null | tr -d '\r' | head -1)"
        if [ "${footer}" = "${b}" ]; then
            if [ -n "${match}" ]; then
                amb="${amb}${d} "
            else
                match="${d}"
            fi
        elif [ -z "${footer}" ]; then
            # 声明制形态（页脚无 **分支** 行）：记录候选，唯一时放行（F-02 前置）
            nobranch="${nobranch}${d} "
            nobranch_cnt=$((nobranch_cnt + 1))
        else
            cand="${cand}  ${d}（页脚：${footer}）\n"
        fi
    done
    if [ -n "${match}" ] && [ -z "${amb}" ]; then
        printf '%s\n' "${match}"
        return 0
    fi
    if [ -n "${amb}" ]; then
        printf '迭代目录歧义（多个目录页脚均声明分支 %s）：%s / %s——空命中交 evidence_root 拒跑\n' \
            "${b}" "${match}" "${amb}" >&2
        return 0
    fi
    if [ "${nobranch_cnt}" -eq 1 ] && [ -z "${match}" ]; then
        printf '%s\n' "${nobranch% }"   # 剥候选累积引入的尾随空格——路径带空格会整树落错目录（本轮实证）
        return 0
    fi
    if [ "${nobranch_cnt}" -gt 1 ]; then
        printf '迭代目录歧义（多个目录页脚均无 **分支** 行，声明制无法消歧，分支 %s）：%s——空命中交 evidence_root 拒跑\n' \
            "${b}" "${nobranch}" >&2
        return 0
    fi
    if [ -n "${cand}" ]; then
        printf '迭代目录页脚与当前分支（%s）不符：\n%s——[禁止] 静默复用同名迭代目录\n' \
            "${b}" "$(printf '%b' "${cand}")" >&2
        return 1
    fi
    printf '缺迭代目录：未找到 dev-notes/feature/<YYYY.MM.DD>-%s/（入口不发明批次；由 evidence_root 拒跑）\n' "${feat}" >&2
    return 0
}

iter_dir_named() { # $1=目录名 $2=分支（可空）→ stdout=迭代目录；形态非法 / 不存在 / 页脚冲突 -> 1（fail-closed）
    # 按名精确解析（F-02）：--iteration 的语义是「声明」而非「暗示」——[禁止] 后缀 / 前缀模糊匹配、
    # [禁止] 发明目录；形态 = 单段 <YYYY.MM.DD>-<feat_dir>，须在 dev-notes/feature/ 下实际存在。
    # 页脚声明了与当前分支不符的 **分支** 行 -> 拒绝（与 --branch 派生的 fail-closed 同口径；
    # 页脚无 **分支** 行 = 声明制形态，放行）。
    local n="${1:-}" b="${2:-}" d footer
    case "${n}" in
        "") printf '迭代目录名非法：--iteration 不接受空值（期望单段 <YYYY.MM.DD>-<feat_dir>）\n' >&2; return 1 ;;
        */*|*\\*) printf '迭代目录名非法：--iteration 只接受单段目录名（收到 %s；期望 <YYYY.MM.DD>-<feat_dir>）\n' "${n}" >&2; return 1 ;;
        20[0-9][0-9].[0-9][0-9].[0-9][0-9]-?*) : ;;
        *) printf '迭代目录名非法：缺批次前缀 <YYYY.MM.DD>-（收到 %s）\n' "${n}" >&2; return 1 ;;
    esac
    d="${REPO_ROOT}/dev-notes/feature/${n}"
    if [ ! -d "${d}" ]; then
        printf '迭代目录不存在：%s（--iteration 按名解析，入口不发明目录）\n' "${d}" >&2
        return 1
    fi
    footer="$(sed -n -e 's/^\*\*分支\*\*：//p' -e 's/^\*\*分支\*\*://p' "${d}/README.md" 2>/dev/null | tr -d '\r' | head -1)"
    if [ -n "${footer}" ] && [ -n "${b}" ] && [ "${footer}" != "${b}" ]; then
        printf '迭代目录页脚声明分支（%s）与当前分支（%s）不符：%s——[禁止] 静默复用同名迭代目录\n' "${footer}" "${b}" "${d}" >&2
        return 1
    fi
    printf '%s\n' "${d}"
}

# ---------- EV_ROOT 合法性（F-71）：绝对路径 + 无损坏字符 + 落点范围 ----------
# 判据权威：norms/core/evidence-contract.md §四/§五。非法值 [禁止] 建任何目录（fail-closed）。
_norm_ev_path() { printf '%s' "$1" | sed -e 's#\\#/#g' | sed -E 's#^([A-Za-z]):/#/\L\1/#'; }
_assert_ev_root() { # $1=值 → 0 合法 / 1 非法（stderr 写原因；[禁止] 建目录）
    local v="$1" nv nroot nhome ntmp
    case "${v}" in
        *：*) printf 'EV_ROOT 含全角冒号（疑似路径已损坏）：%s\n' "${v}" >&2; return 1 ;;
        *\\*) printf 'EV_ROOT 含反斜杠（应为 / 分隔）：%s\n' "${v}" >&2; return 1 ;;
    esac
    case "${v}" in
        /*|[A-Za-z]:/*) : ;;
        *) printf 'EV_ROOT 不是绝对路径（期望 / 或 X:/ 起头）：%s\n' "${v}" >&2; return 1 ;;
    esac
    nv="$(_norm_ev_path "${v}")"
    nroot="$(_norm_ev_path "${REPO_ROOT}")"
    nhome="$(_norm_ev_path "${HOME:-/root}")"
    ntmp="$(_norm_ev_path "${TMPDIR:-/tmp}")"
    case "${nv}" in
        "${nroot}"/*|"${nhome}"/.aindops/*|"/root/.aindops"/*|"${nhome}"/.andops/*|"/root/.andops"/*|"${ntmp}"/*|"/tmp"/*|"/var/tmp"/*) : ;;
        *) printf 'EV_ROOT 落点越界（须在仓库根 %s、~/.aindops（旧 ~/.andops 兼容）或执行机临时根内）：%s\n' "${nroot}" "${v}" >&2; return 1 ;;
    esac
    return 0
}
_assert_ev_latest() { # $1=值 → 0 合法（"." 或单段目录名）
    local v="$1"
    case "${v}" in
        ""|*/*|*\\*|*：*) printf 'EV_LATEST 非法（期望 "." 或单段目录名）：%s\n' "${v}" >&2; return 1 ;;
    esac
    return 0
}

evidence_root() { # $1=分支 → stdout 两行：EV_ROOT、EV_LATEST 段（迭代内=latest，master=档案袋平铺`.`）；缺迭代目录 -> 拒跑返回 1
    local b="$1" it
    # 显式迭代优先（F-02）：--iteration 只钉证据根，不派生 ns（ns 恒由 --branch 派生）。
    # 与双段显式 EV_ROOT / EV_LATEST 同时给时以 --iteration 为准，并明示被忽略的环境值。
    if [ -n "${ITERATION:-}" ]; then
        if [ -n "${EV_ROOT:-}" ] || [ -n "${EV_LATEST:-}" ]; then
            printf 'evidence_root：--iteration 优先，已忽略 EV_ROOT=%s / EV_LATEST=%s\n' "${EV_ROOT:-}" "${EV_LATEST:-}" >&2
        fi
        it="$(iter_dir_named "${ITERATION}" "${b}")" || return 1
        _assert_ev_root "${it}/test-reports" || return 1
        printf '%s\n%s\n' "${it}/test-reports" "latest"
        return 0
    fi
    # 环境显式 EV_ROOT / EV_LATEST 优先（F-27）：admit T2 逐层调用经同一显式证据面钉住本轮
    # 档案袋目录（一次 admit 一个目录），契约沙箱同理；缺省段按分支形态推导补齐；
    # 双段显式完全采用环境值（跳过迭代解析——钉目录即显式声明证据面）。
    if [ -n "${EV_ROOT:-}" ] && [ -n "${EV_LATEST:-}" ]; then
        _assert_ev_root "${EV_ROOT}" || return 1
        _assert_ev_latest "${EV_LATEST}" || return 1
        printf '%s\n%s\n' "${EV_ROOT}" "${EV_LATEST}"
        return 0
    fi
    it="$(iter_dir "${b}")" || return 1
    local d_root d_latest
    if [ -n "${it}" ]; then
        d_root="${it}/test-reports"; d_latest="latest"
    elif [ "${b}" = "master" ]; then
        # AGENTS-test-flow.md §1.2：master 集成验证证据随 admit 档案袋平铺（无 latest/ 指针层，
        # EV_LATEST=`.` 使 ${EV_ROOT}/${EV_LATEST}/<层>/ 拼接语义成立）；runs 落 evidence/runs/。
        # 按调用时刻现造 = 独立取证轮；admit T2 须经显式 EV_ROOT 钉住本轮目录（integration-standards）。
        d_root="${REPO_ROOT}/dev-notes/governance/$(date +%Y%m%d-%H%M%S)/evidence"; d_latest="."
    else
        # 回落收容已退役（retire-fallback-evidence-face）：缺迭代目录 = 拒跑（fail-closed，
        # AGENTS-test-flow.md §1.2 修订）。两种合法路径：建迭代目录（三件套随迭代建立）/
        # 显式 EV_ROOT 沙箱模式（非迭代执行单元；双段显式时上方已短路采用，不会走到这里）。
        printf '缺迭代目录：未找到 dev-notes/feature/<YYYY.MM.DD>-%s/（回落收容已退役——建迭代目录 / 显式 EV_ROOT 沙箱两种合法路径）\n' "$(feat_dir "${b}")" >&2
        return 1
    fi
    _assert_ev_root "${EV_ROOT:-${d_root}}" || return 1
    printf '%s\n%s\n' "${EV_ROOT:-${d_root}}" "${EV_LATEST:-${d_latest}}"
}

FP_CACHE=""   # 动词调用级缓存（进程生命周期 = 单次动词执行；执行期内树冻结假设与 collect 指纹校验一致，design D8）
_fingerprint_compute() { # 单次指纹计算（fingerprint 的可覆写内层——契约测试以计数桩断言调用级缓存，design D8）
    local py
    py="$(command -v python3 || command -v python)" || return 1
    REPO_ROOT="${REPO_ROOT}" "${py}" -c 'import os, sys; sys.path.insert(0, os.path.join(os.environ["REPO_ROOT"], "skills", "_shared")); from worktree_merge_check import code_fingerprint; sys.stdout.write(code_fingerprint(os.environ["REPO_ROOT"]) or "")'
}
fingerprint() { # 被测代码树指纹（§3.2：单一权威 = _shared/worktree_merge_check.code_fingerprint，含证据目录与治理报告排除；[禁止] 在入口另行实现算法——漂移会致证据永不对上门禁寻址）
    # 调用级缓存：同一次动词执行内（句柄 fp8 / run_root / evidence_emit）只计算一次，重复调用返回缓存。
    if [ -n "${FP_CACHE}" ]; then
        printf '%s' "${FP_CACHE}"
        return 0
    fi
    FP_CACHE="$(_fingerprint_compute)"
    printf '%s' "${FP_CACHE}"
}

SCHEME_CACHE=""   # 口径标识调用级缓存（与 FP_CACHE 同生命周期；口径 = 排除面 + 算法，见 design D1）
_scheme_compute() { # 单次口径计算（fingerprint_scheme 的可覆写内层，契约测试可计数桩）
    local py
    py="$(command -v python3 || command -v python)" || return 1
    REPO_ROOT="${REPO_ROOT}" "${py}" -c 'import os, sys; sys.path.insert(0, os.path.join(os.environ["REPO_ROOT"], "skills", "_shared")); from worktree_merge_check import fingerprint_scheme; sys.stdout.write(fingerprint_scheme() or "")'
}
fp_scheme() { # 指纹口径标识（design D1：单一权威 = _shared/worktree_merge_check.fingerprint_scheme；[禁止] 在入口另行实现口径算法）
    if [ -n "${SCHEME_CACHE}" ]; then
        printf '%s' "${SCHEME_CACHE}"
        return 0
    fi
    SCHEME_CACHE="$(_scheme_compute)"
    printf '%s' "${SCHEME_CACHE}"
}

evidence_emit() { # $1=layer $2=status $3=reason $4=junit路径(可空) $5=runs子目录 $6=counts覆盖JSON(可空) $7=附加产物目录(可空) $8=unit被测单位(可空;e2e整项目无单位) $9=carrier执行载体(可空;取自声明面test_units.carrier,e2e/退化无声明时空)
    local layer="$1" status="$2" reason="$3" junit="$4" rundir="$5"
    local counts_json="${6:-}" extra_dir="${7:-}" unit="${8:-}" carrier="${9:-}" steps_arg="${10:-}"
    local latest
    if [ "${layer}" = "e2e" ]; then   # §3.2 契约：端到端整项目一份，<latest>/e2e/ 无被测单位段（与 G3 门禁解析口径一致）
        latest="${EV_ROOT:-${REPO_ROOT}/dev-notes/test-reports/$(feat_dir "${BRANCH}")}/${EV_LATEST:-latest}/e2e"
    else
        latest="${EV_ROOT:-${REPO_ROOT}/dev-notes/test-reports/$(feat_dir "${BRANCH}")}/${EV_LATEST:-latest}/${layer}/${unit}"
    fi
    local fp ts scheme
    fp="$(fingerprint)"; ts="$(date -Is)"; scheme="$(fp_scheme)"
    mkdir -p "${latest}" "${rundir}"
    python3 - "${latest}" "${rundir}" "${layer}" "${unit}" "${status}" "${reason}" "${fp}" "${ts}" "${junit}" "${counts_json}" "${extra_dir}" "${carrier}" "${EVIDENCE_TIMING_JSON:-}" "${EVIDENCE_PARALLELISM_JSON:-}" "${scheme}" "${steps_arg}" <<'PYEOF'
import json, sys, xml.etree.ElementTree as ET, pathlib, re, shutil
argv = sys.argv[1:]
latest, rundir, layer, unit, status, reason, fp, ts, junit = argv[:9]
unit = unit or None   # e2e 整项目一份，无被测单位（§3.2：unit 记 null）
carrier = argv[11] if len(argv) > 11 else ""
carrier = carrier or None   # 端到端 / 退化单位无声明 -> 省略 carrier 字段，不写 null（AGENTS-test-flow.md §1.2；历史证据无字段，门禁放行）
scheme = argv[14] if len(argv) > 14 else ""
scheme = scheme or None    # 口径标识（design D1）：旧证据无字段合法，门禁判 missing
counts_json = argv[9] if len(argv) > 9 else ""
extra_dir = argv[10] if len(argv) > 10 else ""
timing_json = argv[12] if len(argv) > 12 else ""      # 阶段计量（design D6）：submit/terminal/collected 三点 + elapsed，可选字段
parallelism_json = argv[13] if len(argv) > 13 else ""  # 并行度留痕（design D7）：本轮 worker 数 + 控制律输入摘要，可选字段
steps_json = argv[15] if len(argv) > 15 else ""       # e2e 逐动词 rc（F-168）：步骤事实进机器读面，可选字段（历史证据无字段合法）
counts = {"cases": None, "passed": None, "failed": None, "errors": None, "skipped": None, "not_executed": None}
src = pathlib.Path(junit) if junit and pathlib.Path(junit).exists() else None
if src:
    root = ET.parse(src).getroot()
    ss = root.findall(".//testsuite")
    if ss:
        # pytest 的聚合属性在 <testsuite> 子节点上（<testsuites> 根节点不带属性），[必须] 逐子节点求和
        g = lambda k: sum(int(float(s.get(k) or 0)) for s in ss)
        t, f, e, s = g("tests"), g("failures"), g("errors"), g("skipped")
    else:
        # node --test junit reporter 无 testsuite 层（testcase 直挂 <testsuites> 根），失败/跳过以子元素表达
        t = len(root.findall(".//testcase")); f = len(root.findall(".//testcase/failure"))
        e = len(root.findall(".//testcase/error")); s = len(root.findall(".//testcase/skipped"))
    counts = {"cases": t, "passed": t - f - e - s,
              "failed": f, "errors": e, "skipped": s, "not_executed": 0}
if counts_json:  # 层适配计数（如 systest 单位=套件），权威于 junit 推导
    counts = json.loads(counts_json)
summary = {"layer": layer, "unit": unit, "status": status, "code_fingerprint": fp,
           **({"fingerprint_scheme": scheme} if scheme else {}), "timestamp": ts,
           "counts": counts, **({"carrier": carrier} if carrier else {}),
           **({"reason": reason} if status != "pass" and reason else {})}
if timing_json:       # 可选字段：存量证据（无字段）合法，门禁寻址只按指纹 + 层×单位
    try:
        summary["timing"] = json.loads(timing_json)
    except ValueError:
        pass
if parallelism_json:  # 可选字段：本轮 worker 数 + 控制律输入摘要（可审计可回滚）
    try:
        summary["parallelism"] = json.loads(parallelism_json)
    except ValueError:
        pass
if steps_json:        # 可选字段：e2e 逐动词 rc（步骤事实；历史证据无字段合法）
    try:
        summary["steps"] = json.loads(steps_json)
    except ValueError:
        pass
path = pathlib.Path(latest) / "summary.json"
path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
c = summary["counts"]
note = ""
if layer == "systest" and counts_json:
    note = "- 计数单位：测试套件（systest，源自 suites.rc）"
elif layer == "e2e" and counts_json:
    note = "- 计数单位：演练整包计 1 例（e2e，整项目一份；任一步失败即整包 fail）"
lines = [f"# {layer} 层测试报告 —— {unit or '项目'}", "",
         f"- status: **{status}**" + (f"（{reason}）" if status != "pass" and reason else ""),
         f"- code_fingerprint: `{fp}`"] + \
        ([f"- fingerprint_scheme: `{scheme}`"] if scheme else []) + \
        ([f"- carrier: {carrier}"] if carrier else []) + \
        [f"- 时间: {ts}", "",
         "| 用例 | 通过 | 失败 | 错误 | 跳过 |", "|---|---|---|---|---|",
         f"| {c['cases']} | {c['passed']} | {c['failed']} | {c['errors']} | {c['skipped']} |"] + \
        ([note] if note else []) + [""]
(pathlib.Path(latest) / "report.md").write_text("\n".join(lines), encoding="utf-8")
if src: shutil.copy(src, pathlib.Path(rundir) / src.name)
shutil.copy(path, pathlib.Path(rundir) / "summary.json")
if extra_dir:
    ed = pathlib.Path(extra_dir)
    for name in ("suites.rc", "rc.txt"):   # runs 留档闭集（F-32）：仅机器可消费原始件；suites.log 零机器消费，退出证据面
        if (ed / name).exists():
            shutil.copy(ed / name, pathlib.Path(rundir) / name)
PYEOF
}

evidence_emit_check() { # $1=name $2=unit $3=cmd $4=/out 目录 $5=runs 子目录 —— 落 latest/checks/<name>.json
    # 静态检查证据（norms/flow/AGENTS-test-flow.md §2.4）：独立于层证据、不进 summary.json 的 counts；
    # 新鲜度用与层证据同一 code_fingerprint（改代码即失效）。容器侧 rc 缺失 -> 127（Job 未跑完命令）。
    local name="$1" unit="$2" cmd="$3" outdir="$4" rundir="$5"
    local latest fp ts rc scheme
    latest="${EV_ROOT:-${REPO_ROOT}/dev-notes/test-reports/$(feat_dir "${BRANCH}")}/${EV_LATEST:-latest}/checks"
    fp="$(fingerprint)"; ts="$(date -Is)"; scheme="$(fp_scheme)"
    rc="$(sed -n 's/^check rc=//p' "${outdir}/checks/${name}.rc" 2>/dev/null | head -1)"
    [ -n "${rc}" ] || rc=127
    mkdir -p "${latest}" "${rundir}"
    python3 - "${latest}/${name}.json" "${name}" "${unit}" "${cmd}" "${rc}" "${fp}" "${ts}" "${scheme}" <<'PYEOF'
import json, sys, pathlib
path, name, unit, cmd, rc, fp, ts, scheme = sys.argv[1:9]
payload = {"name": name, "unit": unit, "cmd": cmd, "rc": int(rc),
           "code_fingerprint": fp, **({"fingerprint_scheme": scheme} if scheme else {}), "ts": ts}
pathlib.Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
PYEOF
    for f in "${outdir}/checks/${name}.json" "${outdir}/checks/${name}.rc"; do   # F-32：.log 零机器消费，不入 runs 留档
        [ -f "${f}" ] && cp "${f}" "${rundir}/"
    done
    return 0
}

# ---------- 长动作守门（本入口长动作均为快动作；心跳语义：每步 stderr 进度）----------

verb_build() {
    log "build：生产镜像清单为空（零工作负载项目），幂等成功、零镜像产出"
    return 0
}

verb_up() {
    while [ $# -gt 0 ]; do
        case "$1" in
            --env) shift 2 ;;
            --branch) BRANCH="$2"; shift 2 ;;
            *) die "up：未知参数 $1" ;;
        esac
    done
    local ns; ns="$(ns_derive "${BRANCH}")"
    log "up：幂等确保 ns ${ns}（零工作负载）"
    ns_ensure "${ns}" || die "ns 创建失败：${ns}"
    return 0
}

verb_smoke() {
    while [ $# -gt 0 ]; do
        case "$1" in
            --env) shift 2 ;;
            --branch) BRANCH="$2"; shift 2 ;;
            *) die "smoke：未知参数 $1" ;;
        esac
    done
    local ns; ns="$(ns_derive "${BRANCH}")"
    kubectl get ns "${ns}" >/dev/null 2>&1 || die "smoke：ns 不存在（${ns}）"
    log "smoke：ns ${ns} 存活，入口自身正常"
    return 0
}

verb_check() {
    local overall="pass" reason=""
    # F-91：--json 位序无关 —— 主解析器遇 --env / --ns 等动词私有参数即 break（公共缝），
    # `--json` 排在 `--env <env>` 之后时 AM_JSON 永不置位（标准文档形态 `check --env <env> --json`
    # 因此静默走文本通道、就绪时零输出）。此处 verb 层兜底置位，形态同 verb_recycle；
    # `--env` 为动词私有参数，只跳过其取值；未知参数 fail-fast（[禁止] 静默吞参）。
    while [ $# -gt 0 ]; do
        case "$1" in
            --json) AM_JSON=1; shift ;;
            --env) shift 2 ;;
            *) die "check：未知参数 $1" ;;
        esac
    done
    if ! kubectl get ns >/dev/null 2>&1; then
        overall="fail"; reason="kubectl 不可用（目标机集群未就绪）"
    elif [ -z "${RUNNER_PYTHON_IMAGE}" ] || [ -z "${RUNNER_NODE_IMAGE}" ]; then
        overall="fail"; reason="缺 runner 镜像引用（norms/agents-defaults.yaml machine 段 runner_*）"
    else
        local miss="" r repo tag
        for r in "${RUNNER_PYTHON_IMAGE}" "${RUNNER_NODE_IMAGE}"; do
            repo="${r%%:*}"; tag="${r##*:}"
            curl -fsS -m 5 "http://${REGISTRY%/}/v2/${repo}/tags/list" 2>/dev/null | grep -q "\"${tag}\"" \
                || miss="${miss} ${repo}:${tag}"
        done
        if [ -n "${miss}" ]; then
            overall="fail"; reason="本地 registry 缺 runner 镜像:${miss}（经 aind-machine-provision 的 ensure-runner-images 供给）"
        fi
    fi
    if [ "${AM_JSON:-0}" = "1" ] || [ "${1:-}" = "--json" ]; then
        if [ "${overall}" = "pass" ]; then
            printf '{"overall":"pass"}\n'
        else
            printf '{"overall":"fail","reason":"%s"}\n' "${reason//\"/\\\"}"
        fi
    else
        [ "${overall}" = "pass" ] || die "未就绪：${reason}"
    fi
    [ "${overall}" = "pass" ]
}

compose_machine_env() { # 机器域键合成 → kubectl env 列表（YAML 行）：机器面 + defaults 平面键（机器面为权威，重复键只保留前者）
    set +u
    local k v out="" K line
    while IFS='=' read -r k v; do
        case "${k}" in ''|\#*|*[!A-Za-z0-9_]*) continue ;; esac
        printf -v line -- '- {name: %s, value: "%s"}\n' "${k}" "$(printf '%s' "${v%%$'\r'}" | sed 's/"/\\"/g')"
        out+="${line}"
    done < "${MACHINE_ENV}"
    for k in ssh_user arch registry_port registry_ui_port cache_dir registry_data_dir local_path_dir \
             aindops_home storage_class containerd_endpoint buildkitd_addr deploy_key_path \
             dns_servers netprep_dns_fallback netprep_probe_domain monitor \
             runner_python_image runner_node_image; do
        K="$(printf '%s' "${k}" | tr '[:lower:]' '[:upper:]')"
        case "${out}" in *"{name: ${K},"*) continue ;; esac   # 已由机器声明面注入，[禁止] 重复（apply 会报 hides previous）
        v="$(def_key x "${k}")"
        [ -n "${v}" ] || continue
        printf -v line -- '- {name: %s, value: "%s"}\n' "${K}" "$(printf '%s' "${v%%$'\r'}" | sed 's/"/\\"/g')"
        out+="${line}"
    done
    printf '%s' "${out}"
    set -u
}

# ---------- 容器脚本（单引号字面量：${rc} 等在容器运行时展开；按 层 × app 装配）----------
UNIT_PY_SCRIPT='set -uo pipefail
mkdir -p /out
cd /work
rc=0
python3 -m pytest skills/_shared/tests skills/aind-article-validate/tests -q --junitxml=/out/junit.xml || rc=1
echo "runner rc=${rc}" > /out/rc.txt
exit 0'

SYSTEST_SCRIPT='set -uo pipefail
mkdir -p /out/suites.d
cd /work
# systest 内容 = shell 套件（AGENTS-test.md §1.2 替身边界：pytest 纯函数内容归 unit，不在本层重跑——
# 并行去重修正，design D3）；判定 = rc.txt + suites.rc（junit 门不适用 systest）。
# worker 池（design D2/D7）：N 并发轮转分片（套件按序号 % N 分配 worker，零 IPC、跨平台稳、
# 结果与分片数无关的确定性组装），每套件 timeout 包裹（超时 rc=124 按失败计，防卡死烧满 Job 预算）。
NWORK="${ANDOPS_SUITE_WORKERS:-4}"
STIMEOUT="${ANDOPS_SUITE_TIMEOUT:-600}"
: > /out/suites-manifest
i=0
for t in skills/*/tests/*.test.sh; do
  i=$((i+1))
  printf "%s %s\n" "$i" "$t" >> /out/suites-manifest
done
run_one() { # $1=序号 $2=套件路径 —— 单套件执行：限时 → 独立日志/独立 rc 行（按序号落盘，零竞争）
  # stdin 切断（< /dev/null）：套件内的 stub kubectl -f - 等命令会读 stdin——不切断会吞掉 worker
  # 正在读的 manifest 行，致 worker 提前 EOF 退出（回归实证：首轮真集群 8/28 套件即此因）。
  local idx="$1" t="$2" r s
  s=$(date +%s)
  if command -v timeout >/dev/null 2>&1; then
    timeout "$STIMEOUT" bash "$t" < /dev/null > "/out/suites.d/${idx}.log" 2>&1
  else
    bash "$t" < /dev/null > "/out/suites.d/${idx}.log" 2>&1
  fi
  r=$?
  s=$(( $(date +%s) - s ))
  printf "suite %s rc=%s elapsed=%s\n" "$t" "$r" "$s" > "/out/suites.d/${idx}.rc"
  [ "$r" -eq 0 ] || echo 1 >> /out/suite-fails
}
worker() { # $1=worker 号 —— 轮转认领：只跑 序号 % NWORK == 本号的套件
  local w="$1" idx t
  while read -r idx t; do
    [ -n "${idx}" ] || continue
    [ "$((idx % NWORK))" = "$w" ] || continue
    run_one "$idx" "$t"
  done < /out/suites-manifest
}
w=0
while [ "$w" -lt "$NWORK" ]; do worker "$w" & w=$((w+1)); done
wait
rc=0
[ -s /out/suite-fails ] && rc=1
: > /out/suites.rc
: > /out/suites.log
while read -r idx t; do
  printf "=== suite: %s\n" "$t" >> /out/suites.log
  cat "/out/suites.d/${idx}.log" >> /out/suites.log 2>/dev/null
  cat "/out/suites.d/${idx}.rc" >> /out/suites.rc 2>/dev/null
done < /out/suites-manifest
echo "runner rc=${rc}" > /out/rc.txt
exit 0'

UNIT_CLI_SCRIPT='set -uo pipefail
mkdir -p /out
cd /work/cli
rc=0
if ! npm ci --no-audit --no-fund; then
  echo "runner rc=2" > /out/rc.txt
  exit 0
fi
npm run build || rc=1
if [ "${rc}" -eq 0 ]; then
  node --test --test-concurrency="${ANDOPS_SUITE_WORKERS:-4}" --test-reporter=junit --test-reporter-destination=/out/junit.xml --test-reporter=spec --test-reporter-destination=stdout test/*.test.mjs || rc=1
fi
echo "runner rc=${rc}" > /out/rc.txt
exit 0'

# 静态检查容器脚本（norms/flow/AGENTS-test-flow.md §2.4）：检查名 / 单位 / 命令经 env 注入（
# 不走字符串拼接，避免引号转义）；在 /work（整棵源码树）下以 bash -c 执行，仅凭 rc 判定。
# 产物：/out/checks/<name>.json（{name, unit, cmd, rc, ts}）+ .log（输出）+ .rc（判定用）。
STATIC_CHECK_SCRIPT='set -uo pipefail
mkdir -p /out/checks
cd /work
rc=0
bash -c "${ANDOPS_CHECK_CMD}" > "/out/checks/${ANDOPS_CHECK_NAME}.log" 2>&1 || rc=$?
esc() { local s="${1//\\/\\\\}"; s="${s//\"/\\\"}"; printf "%s" "${s}"; }
printf "{\"name\":\"%s\",\"unit\":\"%s\",\"cmd\":\"%s\",\"rc\":%s,\"ts\":\"%s\"}\n" \
  "$(esc "${ANDOPS_CHECK_NAME}")" "$(esc "${ANDOPS_CHECK_UNIT}")" "$(esc "${ANDOPS_CHECK_CMD}")" \
  "${rc}" "$(date -Is)" > "/out/checks/${ANDOPS_CHECK_NAME}.json"
echo "check rc=${rc}" > "/out/checks/${ANDOPS_CHECK_NAME}.rc"
exit 0'

yaml_esc() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'; }

check_env_yaml() { # $1=name $2=unit $3=cmd -> Job env 列表行（由 job_run 统一缩进）
    printf -- '- {name: ANDOPS_CHECK_NAME, value: "%s"}\n' "$(yaml_esc "$1")"
    printf -- '- {name: ANDOPS_CHECK_UNIT, value: "%s"}\n' "$(yaml_esc "$2")"
    printf -- '- {name: ANDOPS_CHECK_CMD, value: "%s"}\n' "$(yaml_esc "$3")"
}

job_image_for() { # $1=层 $2=app → runner 镜像引用（REGISTRY 相对）
    if [ "$2" = "cli" ]; then printf '%s' "${RUNNER_NODE_IMAGE}"; else printf '%s' "${RUNNER_PYTHON_IMAGE}"; fi
}

job_script_for() { # $1=层 $2=app → 容器脚本
    if [ "$2" = "cli" ]; then printf '%s' "${UNIT_CLI_SCRIPT}"
    elif [ "$1" = "systest" ]; then printf '%s' "${SYSTEST_SCRIPT}"
    else printf '%s' "${UNIT_PY_SCRIPT}"; fi
}

# 本地载体（carrier: local，AGENTS-deploy.md §10.1 / AGENTS-test-flow.md §1.2）：把容器脚本的
# `/work` 映射到入口所在机器的仓库检出、`/out` 映射到临时域，在**入口所在机器**本机执行同一份
# 脚本（不启容器）——证据形态与容器路径保持同构（rc.txt + junit.xml）。注意：local 指
# 「目标机本机」，不是「开发机」；[禁止] 用它跑环境相关层（systest/e2e）。
local_run() { # $1=层 $2=app → 设 JOB_OUT（含 rc.txt / junit.xml）
    local layer="$1" app="$2" out script
    out="$(mktemp -d)"
    JOB_OUT="${out}"
    script="$(job_script_for "${layer}" "${app}" \
        | sed -e "s#/out#${out}#g" -e "s#/work#${REPO_ROOT}#g")"
    echo "[deploy] test carrier=local：${layer}/${app}（本地执行，cwd=${REPO_ROOT}）" >&2
    bash -c "${script}" >"${out}/stdout.log" 2>&1 </dev/null || true
    [ -f "${out}/rc.txt" ] || echo "runner rc=1" >"${out}/rc.txt"
}

local_static_run() { # $1=name $2=unit $3=cmd → 本地执行静态检查（checks/<name>.rc/.log）
    local name="$1" cmd="$3" out rc
    out="$(mktemp -d)"
    JOB_OUT="${out}"
    mkdir -p "${out}/checks"
    ( cd "${REPO_ROOT}" && bash -c "${cmd}" ) >"${out}/checks/${name}.log" 2>&1 </dev/null
    rc=$?
    echo "check rc=${rc}" >"${out}/checks/${name}.rc"
}

# 等待预算（秒）：默认对齐 Job 自身 activeDeadlineSeconds=3600；ANDOPS_ 前缀变量为测试缝、
# 仅测试注入（契约测试 (7-c) 以短预算验证超时兜底出口），不入 deploy/README.md 契约面。
JOB_WAIT_BUDGET="${ANDOPS_JOB_WAIT_BUDGET:-3600}"

# wait 动词默认值（design D7：deploy.pulse_interval / deploy.burst_wait 两键——5.2 落 agents-defaults.yaml，
# 规范只引用不写死 §六.5；键未落时退化内置兜底）。ANDOPS_PULSE_INTERVAL 为测试缝（关键实现约束），仅测试注入。
def_deploy_key() { sed -n '/^deploy:/,/^[a-z_]*:$/p' norms/agents-defaults.yaml | sed -n "s/^  ${1}:[[:space:]]*//p" | head -1 | tr -d '"'; }
PULSE_INTERVAL="${ANDOPS_PULSE_INTERVAL:-$(def_deploy_key pulse_interval)}"
[ -n "${PULSE_INTERVAL}" ] || PULSE_INTERVAL=10
BURST_WAIT_DEFAULT="$(def_deploy_key burst_wait)"
[ -n "${BURST_WAIT_DEFAULT}" ] || BURST_WAIT_DEFAULT=300

# systest 套件并行缺省（design D2/D7；键见 norms/agents-defaults.yaml deploy 段）：
#   SUITE_WORKERS / SUITE_TIMEOUT 经 env 注入容器脚本；WORKERS_MAX / STAGE_TARGET / TUNING_WINDOW 为控制律参数。
# ANDOPS_SUITE_WORKERS 为测试缝（强制覆盖控制律输出，契约测试用），仅测试注入不入契约面。
SUITE_WORKERS="${ANDOPS_SUITE_WORKERS:-$(def_deploy_key suite_workers)}"
[ -n "${SUITE_WORKERS}" ] || SUITE_WORKERS=4
SUITE_TIMEOUT="$(def_deploy_key suite_timeout_seconds)"
[ -n "${SUITE_TIMEOUT}" ] || SUITE_TIMEOUT=600
WORKERS_MAX="$(def_deploy_key workers_max)"
[ -n "${WORKERS_MAX}" ] || WORKERS_MAX=8
STAGE_TARGET="$(def_deploy_key stage_target_seconds)"
[ -n "${STAGE_TARGET}" ] || STAGE_TARGET=240
TUNING_WINDOW="$(def_deploy_key tuning_window)"
[ -n "${TUNING_WINDOW}" ] || TUNING_WINDOW=3
case "${SUITE_WORKERS}" in *[!0-9]*) SUITE_WORKERS=4 ;; esac
case "${SUITE_TIMEOUT}" in *[!0-9]*) SUITE_TIMEOUT=600 ;; esac

# Job 持有期（秒）：终态后由 apiserver 自动删除（ttlSecondsAfterFinished），与流程是否走完无关——
# 兜底不依赖 skill 崩溃与否。下限 = activeDeadlineSeconds(3600) + 收证窗口 120s（失败现场必须先收证，
# 见 AGENTS-test-flow.md §1.2 与 collect 义务）；取值走 norms/agents-defaults.yaml 的 deploy.job_ttl（§六.5），
# ANDOPS_JOB_TTL 为测试缝。
JOB_TTL="${ANDOPS_JOB_TTL:-$(def_deploy_key job_ttl)}"
[ -n "${JOB_TTL}" ] || JOB_TTL=7200
case "${JOB_TTL}" in
    *[!0-9]*) die "deploy：job_ttl 非数字（${JOB_TTL}）" ;;
esac
[ "${JOB_TTL}" -ge 3720 ] || die "deploy：job_ttl=${JOB_TTL} 小于下限 3720（activeDeadlineSeconds + 收证窗口），会先于收证销毁失败现场"

# 测试 Job 资源申报（F-170 / design D5）：[必须] 声明 requests，[禁止] 声明 limits——
# limits 会触发 cgroup 节流与容器内 OOM-kill，实测形态即「junit 残缺 + 连锁红」（先例：myagent
# deploy.sh 的 vitest/asyncio 用例在 1500m 节流下连锁失败）。携带者只申报体量，竞争由调度侧
# 与「层内并发折减」（D6）收敛，不在单 pod 内硬切。取值走 agents-defaults 的 deploy 段（§六.5），
# ANDOPS_JOB_CPU_REQUEST / ANDOPS_JOB_MEM_REQUEST 为测试缝。
JOB_CPU_REQUEST="${ANDOPS_JOB_CPU_REQUEST:-$(def_deploy_key job_cpu_request)}"
[ -n "${JOB_CPU_REQUEST}" ] || JOB_CPU_REQUEST=500m
JOB_MEM_REQUEST="${ANDOPS_JOB_MEM_REQUEST:-$(def_deploy_key job_mem_request)}"
[ -n "${JOB_MEM_REQUEST}" ] || JOB_MEM_REQUEST=512Mi

job_probe_state() { # $1=job 名 $2=ns → stdout: absent | active | terminal:<Complete|Failed> | unknown
    # F-60：提交前只读探测（[禁止] 变更动作）。`kubectl apply` 对同名且 spec 未变的 Job 返回
    # 成功（unchanged），**不报 AlreadyExists**（`create` 才报）——故「重名由 apiserver 报错」
    # 的旧假设不成立，不探测就会静默复用旧（可能已卡死的）Job。
    local out rc
    out="$(kubectl get job "$1" -n "$2" --ignore-not-found \
        -o 'jsonpath={.status.active}{"|"}{.status.conditions[*].type}' 2>/dev/null)"; rc=$?
    if [ "${rc}" -ne 0 ]; then printf 'unknown'; return 0; fi
    if [ -z "${out}" ]; then printf 'absent'; return 0; fi
    case "${out}" in
        *Complete*) printf 'terminal:Complete' ;;
        *Failed*) printf 'terminal:Failed' ;;
        *) printf 'active' ;;
    esac
}

job_submit() { # $1=job名 $2=层 $3=env注入(YAML列表) $4=镜像(REGISTRY相对引用) $5=容器脚本 [$6=一次性域路径覆盖] —— 装配 + apply 投递即返（无等待段），stdout 输出句柄（=Job 名），经全局 JOB_OUT 暴露一次性域路径
    # 底座拆分（design D8）：提交段独立可调用，异步动词族（test --async / wait / collect）与同步形态共用同一底座。
    # 一次性域缺省嵌套 ns（`<ns>/<job>`，消歧继承 ns_derive）；第 6 参供同步 job_run 保持现行
    # 形态 `<job>`（D6「同步路径不动」——hostPath 与清理语义保持现状）。
    # 提交即返约束（D1）：[禁止] 同名替换——无 delete 前置；同名存在性由 job_probe_state 前置探测判定
    # （F-60：apply 对同名未变对象返回成功，不报 AlreadyExists，故不能依赖 apiserver 报错）。
    local job="$1" layer="$2" envs="$3" image="$4" script="$5" out_path="${6:-}" ns ssh_dir tree
    ns="$(ns_derive "${BRANCH}")"
    ns_ensure "${ns}" || die "ns 创建失败：${ns}"
    dirty_guard
    tree="$(tree_snapshot_to "${ns}" "$(fp8_of)")" || die "执行树快照不可得（ns ${ns}）"
    JOB_OUT="$(job_domain_of "${ns}" "${job}")"
    [ -n "${out_path}" ] && JOB_OUT="${out_path}"
    ssh_dir="${DEPLOY_KEY_PATH%/*}"; ssh_dir="${ssh_dir:-/root/.ssh}"
    # F-60 同名句柄探测（三分支；fail-closed 于探测失败）——[禁止] 静默返回旧句柄
    local jstate
    jstate="$(job_probe_state "${job}" "${ns}")"
    case "${jstate}" in
        absent) : ;;
        active)
            die "Job 不可复用（非终态）：${job}（ns ${ns}；同名 Job 仍在运行或已卡死，active>0 / 无终态 condition）。处置：wait --job ${job} 等终态后 test --collect --job ${job}；若已卡死记因交人，或 recycle --ns ${ns} 收域后重提；[禁止] 重试同一句柄" ;;
        terminal:*)
            die "Job 不可复用（终态未收证）：${job}（ns ${ns}；同名 Job 已终态 ${jstate#terminal:}，尚未收证）。处置：test --collect --job ${job}（收证后即删 Job），或 recycle --ns ${ns} 收域后重提；[禁止] 重试同一句柄" ;;
        *)
            die "Job 同名探测失败（不可判定是否可复用）：${job}（ns ${ns}）。处置：核对 kubectl 连通性后重试；[禁止] 探测失败时提交（fail-closed）" ;;
    esac
    local script_indent
    script_indent="$(printf 'cp -a /src/. /work/ || exit 1\n%s\n' "${script}" | sed 's/^/          /')"   # /src 只读共享快照 → pod 内可写 /work（D2）
    kubectl apply -n "${ns}" -f - >/dev/null <<EOF || die "Job 提交失败（apply 拒绝，竞态下同名对象刚出现）：${job}（ns ${ns}；错误含 AlreadyExists 时为重名竞态）。处置：test --collect --job ${job} 或 recycle --ns ${ns} 收域后重提；[禁止] 重试同一句柄"
apiVersion: batch/v1
kind: Job
metadata:
  name: ${job}
  labels: {andops-test-layer: "${layer}", andops-ns-owner: "${ns}"}
spec:
  backoffLimit: 0
  activeDeadlineSeconds: 3600
  ttlSecondsAfterFinished: ${JOB_TTL}
  template:
    spec:
      restartPolicy: Never
      containers:
      - name: runner
        image: ${REGISTRY}/${image}
        resources:
          requests:
            cpu: "${JOB_CPU_REQUEST}"
            memory: "${JOB_MEM_REQUEST}"
        command: ["/bin/bash","-c"]
        args:
        - |
${script_indent}
        env:
$(printf '%s' "${envs}" | sed 's/^/        /')
        volumeMounts:
        - {name: src, mountPath: /src, readOnly: true}
        - {name: work, mountPath: /work}
        - {name: out, mountPath: /out}
        - {name: ssh, mountPath: /root/.ssh, readOnly: true}
      volumes:
      - name: work
        emptyDir: {}
      - name: src
        hostPath: {path: ${tree}, type: Directory}
      - name: out
        hostPath: {path: ${JOB_OUT}, type: DirectoryOrCreate}
      - name: ssh
        hostPath: {path: ${ssh_dir}, type: Directory}
EOF
    printf '%s\n' "${job}"
}

job_poll() { # $1=job名 $2=ns → 单次 conditions 判定（判定权威 = 被等 Job 的真实终态，§3.3）：0=Complete；1=Failed（stderr 含 Job 名与首要 reason）；3=进行态（空 conditions / GET 失败——range 空数组与无 conditions 键在 jsonpath 面同为空输出，一档覆盖两态；线索缺失不构成失败，交调用方继续轮询）
    # 观测面全局（verb_wait / collect 消费，D2/D5）：每次调用复位。
    #   JOB_POLL_GET_OK=1/0 —— GET 本身成功与否（rc=3 的两态在此拆分）；
    #   JOB_POLL_NOTFOUND=1/0 —— GET 失败且 stderr 命中 NotFound（查无此 Job：句柄与派生 ns 不符或对象已消失；
    #       与连接类观测中断分型——§三 wait/collect NotFound 分类语义，首轮拒绝 / 轮中提前失败 / 连接类续报）；
    #   JOB_POLL_REASON —— Failed 首要 reason 文本（--json 面复用）。
    JOB_POLL_GET_OK=1 JOB_POLL_REASON="" JOB_POLL_NOTFOUND=0
    local job="$1" ns="$2" conds line reason="" poll_err
    poll_err="$(mktemp)"
    conds="$(kubectl get job "${job}" -n "${ns}" -o jsonpath='{range .status.conditions[*]}{.type}{"="}{.reason}{"\n"}{end}' 2>"${poll_err}")" || {
        conds=""
        JOB_POLL_GET_OK=0
        if grep -qi 'not found' "${poll_err}"; then
            JOB_POLL_NOTFOUND=1
        fi
    }
    rm -f "${poll_err}"
    while IFS= read -r line; do
        [ -n "${line}" ] || continue
        case "${line}" in
            Complete=*) return 0 ;;
            Failed=*)
                reason="${line#Failed=}"
                JOB_POLL_REASON="${reason:-unknown}"
                log "Job ${job} Failed (reason=${reason:-unknown})"
                return 1 ;;
        esac
    done <<< "${conds}"
    return 3
}

job_pulse() { # $1=job名 $2=ns → 事件脉搏一段（D3 轮询回放 + D5 B2 双腿）：ns 全量拉取 events、客户端 `<job>-`
    # 尾连字符前缀过滤、时间戳+对象+reason 三元组去重（重叠事件恰转述一次；断连缺口重连首轮补齐）；
    # 新转述行经 log 落 stderr（§3.1 进度不进 stdout），本轮新增条数经 JOB_PULSE_NEW 全局暴露。
    # 桩数据形态出处：events custom-columns 五列行（TS COUNT KIND NAME REASON，与 spike 同构）。
    JOB_PULSE_NEW=0
    local job="$1" ns="$2" rows row ts name rs key words
    rows="$(kubectl get events -n "${ns}" -o custom-columns=TS:.lastTimestamp,COUNT:.count,KIND:.kind,NAME:.involvedObject.name,REASON:.reason 2>/dev/null)" || rows=""
    while IFS= read -r row; do
        [ -n "${row}" ] || continue
        words="$(printf '%s\n' "${row}" | wc -w)"
        [ "${words}" -ge 5 ] || continue   # 列缺失（如空 count 致字段位移）保守跳过——脉搏是可观测辅助不是判定依据（D2）
        ts="$(printf '%s\n' "${row}" | awk '{print $1}')"
        name="$(printf '%s\n' "${row}" | awk '{print $4}')"
        rs="$(printf '%s\n' "${row}" | awk '{print $5}')"
        case "${name}" in "${job}-"*) ;; *) continue ;; esac   # B2 客户端前缀过滤（<job>- 尾连字符，D5 spike 钉死）
        key="${ts}|${name}|${rs}"
        printf '%s' "${JOB_PULSE_SEEN:-}" | grep -qxF -- "${key}" && continue
        JOB_PULSE_SEEN="${JOB_PULSE_SEEN:-}${key}
"
        log "脉搏：${row}"
        JOB_PULSE_NEW=$((JOB_PULSE_NEW+1))
    done <<< "${rows}"
}

job_run() { # $1=job名 $2=层 $3=env注入(YAML列表) $4=镜像(REGISTRY相对引用) $5=容器脚本 —— 同步形态 = job_submit + 轮询 job_poll 组合（底座复用，design D8；外部行为与谓词化等待等价——先准入者为准）
    # 同步路径保留段（行为等价约束）：delete 同名重跑防御（D1 禁令仅约束异步路径）+ 一次性域现行
    # 形态 `<job>`（D6「同步路径不动」，经 job_submit 第 6 参覆盖）+ 超时兜底出口与失败
    # 诊断 logs 转储。轮询判定权威与四态语义归 job_poll（§3.3）。
    local job="$1" layer="$2" envs="$3" image="$4" script="$5" ns rc_poll
    ns="$(ns_derive "${BRANCH}")"
    kubectl delete job "${job}" -n "${ns}" --ignore-not-found >/dev/null 2>&1
    job_submit "${job}" "${layer}" "${envs}" "${image}" "${script}" \
        "$(andops_tmp_root)/${job}" || return 1
    log "等待 Job ${job} 终态（轮询 conditions，任一终态即返回）…"
    local deadline=$(( $(date +%s) + JOB_WAIT_BUDGET ))
    while :; do
        rc_poll=0; job_poll "${job}" "${ns}" || rc_poll=$?
        case "${rc_poll}" in
            0) return 0 ;;
            1) kubectl logs -n "${ns}" "job/${job}" --tail=50 >&2 || true; return 1 ;;
            *)  # rc=3 进行态（含 GET 失败：线索缺失不改变判定与超时兜底，§3.3）
                if [ "$(date +%s)" -ge "${deadline}" ]; then
                    log "Job ${job} 等待超时（预算 ${JOB_WAIT_BUDGET}s 内未达任一终态，超时兜底出口）"
                    kubectl logs -n "${ns}" "job/${job}" --tail=50 >&2 || true
                    return 1
                fi
                sleep 3 ;;
        esac
    done
}

_sweep_jobs_account() { # $1=ns → 对象侧对账（只记账，不删对象：主删除归 TTL 与 collect，§八 集群一次性负载）
    local ns="$1" rows row jname
    rows="$(kubectl get job -n "${ns}" -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.conditions[?(@.type=="Complete")].status}{" "}{.status.conditions[?(@.type=="Failed")].status}{"\n"}{end}' 2>/dev/null)" || return 0
    while IFS= read -r row; do
        [ -n "${row//[[:space:]]/}" ] || continue
        jname="${row%% *}"
        case "${row}" in
            *False*) log "Job 对账：${jname} 不应删（附因：进行态，等 TTL 或收证）" ;;
            *)       log "Job 对账：${jname} 不应删（附因：终态待 collect/TTL 主裁；本函数只记账）" ;;
        esac
    done <<< "${rows}"
}

sweep_orphans() { # $1=ns $2=latest 基座（${EV_ROOT}/${EV_LATEST}）→ 一次性清扫「终态且无认领行」孤儿域（design D6，幂等：单次判定不等待）
    # 判定面 = <layer>/<unit>/.handle 认领锚集合（逐行句柄集合锚）：域目录名不在集合且
    # job_poll 判终态（0=Complete / 1=Failed）即清；进行态与 GET 失败（rc=3）保守保留——
    # 清扫是垃圾回收辅助，不构成失败出口（线索缺失不改变行为，§3.3 同源纪律）。
    local ns="$1" ev="$2" dom rc_sweep claim_set t fp8 age
    local dom_root; dom_root="$(andops_tmp_root)/${ns}"
    [ -d "${dom_root}" ] || return 0
    claim_set="$(cat "${ev}"/*/*/.handle "${ev}/checks/.handle" 2>/dev/null || :)"
    for dom in "${dom_root}"/*; do
        [ -d "${dom}" ] || continue
        dom="${dom##*/}"
        case "${dom}" in andops-*) ;; *) continue ;; esac
        printf '%s\n' "${claim_set}" | grep -qxF -- "${dom}" && continue   # 认领行在 → 在途 waiter 的域，保留
        rc_sweep=0; job_poll "${dom}" "${ns}" >/dev/null 2>&1 || rc_sweep=$?
        case "${rc_sweep}" in
            0|1) rm -rf "${dom_root}/${dom}" && log "孤儿域清扫：${dom}（终态且无认领行）" ;;
            *) : ;;
        esac
    done
    # 共享执行树快照（F-59 / D6）：只清「年龄 ≥ JOB_TTL 且无认领行引用」的 _tree/<fp8>。
    # 年龄门防止误删另一进程刚提交、认领行尚未写入的在跑 Job 源树（提交 → 写认领之间的窗口）。
    [ -d "${dom_root}/_tree" ] || return 0
    for t in "${dom_root}/_tree"/*; do
        [ -d "${t}" ] || continue
        fp8="${t##*/}"
        printf '%s\n' "${claim_set}" | grep -qE -- "-${fp8}$" && continue
        age=$(( $(date +%s) - $(stat -c %Y "${t}" 2>/dev/null || date +%s) ))
        [ "${age}" -ge "${JOB_TTL}" ] || continue
        rm -rf "${t}" && log "孤儿快照清扫：${fp8}（年龄 ${age}s ≥ JOB_TTL=${JOB_TTL}s 且无认领行）"
    done
}

gc_domain() { # $1=ns → 整 ns 一次性域连带 GC（design D6）：ns 确认删除后调用，域根随 ns 消失；
    # 幂等（目录不存在即无事可做）；句柄是 Job 身份、域根由 ns 派生，ns 已删则全部域必然无主。
    local ns="$1"
    rm -rf "$(andops_tmp_root)/${ns}"
}

suite_env_yaml() { # $1=worker数 $2=timeout秒 -> Job env 注入行（systest worker 池参数，design D2/D7）
    printf -- '- {name: ANDOPS_SUITE_WORKERS, value: "%s"}\n' "$1"
    printf -- '- {name: ANDOPS_SUITE_TIMEOUT, value: "%s"}\n' "$2"
}

control_law_workers() { # $1=layer $2=unit $3=同层单位数（缺省 1）-> 设 CL_WORKERS / CL_PARALLELISM_JSON（控制律 v1，design D6/D7）
    # git 历史即账本：读本 worktree 已提交证据（迭代袋 + governance 档案袋的 latest / runs 归档）中
    # 最近 TUNING_WINDOW 轮同层同单位的 terminal_elapsed 与上轮 workers；中位数对目标比值缩放；
    # 噪声免疫（>=5 样本离群剔除 + 中位数）、钳位 [1, WORKERS_MAX]、收益递减下界（最长套件≈总耗时不加 N）。
    # 无历史（冷启动）→ suite_workers 缺省。只读证据、零状态存储；每轮结论经 summary.parallelism 留痕（可审计可回滚）。
    # **层内折减（design D6）**：同层 N 个单位并行 → 每 Job 份额 = floor(CL_WORKERS / N)，下限 1；
    # evidence 记 units / unit_share，使「为什么这轮只给 2 个 worker」可事后复算。
    # 仅 systest 入控制律（e2e 内容性瓶颈 / static 轻量 / unit 已并行，design Non-Goals）。
    local units="${3:-1}" share
    case "${units}" in ''|*[!0-9]*) units=1 ;; esac
    [ "${units}" -ge 1 ] || units=1
    CL_WORKERS="${SUITE_WORKERS}"
    CL_PARALLELISM_JSON=""
    if [ "$1" != "systest" ]; then
        share=$(( CL_WORKERS / units ))
        [ "${share}" -ge 1 ] || share=1
        CL_WORKERS="${share}"
        CL_PARALLELISM_JSON="$(printf '{"workers":%s,"units":%s,"unit_share":%s,"target_seconds":%s,"window":%s,"law":"v1"}' \
            "${CL_WORKERS}" "${units}" "${share}" "${STAGE_TARGET}" "${TUNING_WINDOW}")"
        return 0
    fi
    local unit="${2:-}" py
    py="$(command -v python3 || command -v python)" || return 0
    CL_WORKERS="$(REPO_ROOT="${REPO_ROOT}" UNIT="${unit}" DEFAULT_N="${SUITE_WORKERS}" N_MAX="${WORKERS_MAX}" TARGET="${STAGE_TARGET}" WINDOW="${TUNING_WINDOW}" "${py}" - <<'PYEOF'
import json, os, glob, statistics
root = os.environ["REPO_ROOT"]; unit = os.environ["UNIT"]
default_n = int(os.environ["DEFAULT_N"]); n_max = int(os.environ["N_MAX"])
target = int(os.environ["TARGET"]); window = int(os.environ["WINDOW"])
patterns = [
    f"{root}/dev-notes/feature/*/test-reports/runs/*/systest/{unit}/summary.json",
    f"{root}/dev-notes/feature/*/test-reports/latest/systest/{unit}/summary.json",
    f"{root}/dev-notes/governance/*/evidence/runs/*/systest/{unit}/summary.json",
    f"{root}/dev-notes/governance/*/evidence/latest/systest/{unit}/summary.json",
]
rows = []
seen = set()
for p in sum((glob.glob(pat) for pat in patterns), []):
    if p in seen:
        continue
    seen.add(p)
    try:
        d = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        continue
    t = (d.get("timing") or {}).get("terminal_elapsed")
    if not isinstance(t, (int, float)) or t <= 0:
        continue
    par = d.get("parallelism") or {}
    rows.append({"elapsed": float(t), "workers": int(par.get("workers") or default_n),
                 "suite_max": float(par.get("suite_max_elapsed") or 0),
                 "ts": (d.get("timing") or {}).get("terminal_at") or d.get("timestamp") or ""})
rows.sort(key=lambda r: r["ts"])
rows = rows[-window:]
if not rows:
    print(default_n)
    raise SystemExit
els = sorted(r["elapsed"] for r in rows)
med = statistics.median(els)
if len(els) >= 5 and els[-1] > 2.5 * statistics.median(els[:-1]):
    els = els[:-1]
    med = statistics.median(els)          # 离群剔除：机器忙 / pending 噪声轮不计入（design D7）
n_prev = int(statistics.median([r["workers"] for r in rows]))
if med <= 0:
    print(default_n)
    raise SystemExit
n = round(n_prev * med / target)       # 方向：慢于目标（med>target）加 worker，快于目标按比例收回
if max((r["suite_max"] for r in rows), default=0) >= 0.75 * med:
    n = min(n, n_prev)                     # 收益递减：最长套件封顶墙钟，加 N 无益
print(max(1, min(n, n_max)))
PYEOF
)" || CL_WORKERS="${SUITE_WORKERS}"
    case "${CL_WORKERS}" in ''|*[!0-9]*) CL_WORKERS="${SUITE_WORKERS}" ;; esac
    share=$(( CL_WORKERS / units ))
    [ "${share}" -ge 1 ] || share=1
    CL_WORKERS="${share}"
    CL_PARALLELISM_JSON="$(printf '{"workers":%s,"units":%s,"unit_share":%s,"target_seconds":%s,"window":%s,"law":"v1"}' \
        "${CL_WORKERS}" "${units}" "${share}" "${STAGE_TARGET}" "${TUNING_WINDOW}")"
}

derive_verdict() { # $1=一次性域目录 $2=本 Job 终态（0=Complete / 1=Failed） $3=层 -> 设 DV_STATUS / DV_REASON / DV_COUNTS / DV_SUITES_MAX
    # 「诚实判定五关」的唯一实现（design D1：同步与 collect 共用，[禁止] 第二份判定）：
    # runner rc（rc.txt，rc=2=依赖安装前置失败 -> not_executed）→ junit 存在 → 用例数>0 →
    # 失败/错误用例 → systest 套件失败（计数按套件覆盖）。只读事实，不写证据。
    # 层感知（design D3）：systest 判定 = rc.txt + suites.rc（junit 门不适用——pytest 已从 systest
    # 内容去除，AGENTS-test.md §1.2 替身边界修正）；unit 保持 junit 五关不变。
    local out="$1" jt="${2:-0}" layer="${3:-}" rrc="" tjs=0 bad=0 errs=0 skip=0 invalid=0 suites_total=0 suites_bad=0 suites_max=0
    DV_STATUS="fail" DV_REASON="" DV_COUNTS="" DV_SUITES_MAX="0"
    [ -f "${out}/rc.txt" ] && rrc="$(sed -n 's/^runner rc=//p' "${out}/rc.txt" | head -1 | tr -d '\r')"
    if [ -z "${rrc}" ]; then
        DV_REASON="runner rc 缺失（rc.txt 未产出，Job 未跑完命令）"; return 0
    fi
    if [ "${rrc}" = "2" ]; then
        DV_STATUS="not_executed"; DV_REASON="依赖安装前置失败（runner rc=2，非被测行为失败）"; return 0
    fi
    if [ "${layer}" = "systest" ]; then
        # suites.rc 解析（design D3/D2）：新格式「suite <path> rc=<n> elapsed=<s>」（worker 池写入）与
        # 旧格式「suite <path> rc=<n>」（历史证据兼容）统一按 rc= 字段扫描；elapsed 取最大值入 DV_SUITES_MAX
        # （控制律收益递减判据的输入，design D7）。
        if [ -f "${out}/suites.rc" ]; then
            eval "$(awk '{n++; bad=0; for(i=1;i<=NF;i++){if(substr($i,1,3)=="rc=" && $i!="rc=0")bad=1; if(substr($i,1,8)=="elapsed="){v=substr($i,9)+0; if(v>m)m=v}} if(bad)b++} END{printf "suites_total=%d suites_bad=%d suites_max=%d", n+0, b+0, m+0}' "${out}/suites.rc")"
        fi
    else
        if [ ! -s "${out}/junit.xml" ]; then
            DV_REASON="junit 缺失（runner rc=${rrc}）"; return 0
        fi
        eval "$(python3 - "${out}/junit.xml" 2>/dev/null <<'PYEOF' || printf 'tjs=0 bad=1 errs=1 skip=0 invalid=0'
import sys, xml.etree.ElementTree as ET
r = ET.parse(sys.argv[1]).getroot()
ss = r.findall(".//testsuite")
if ss:
    g = lambda k: sum(int(float(s.get(k) or 0)) for s in ss)
    tjs, bad, errs, skip = g("tests"), g("failures"), g("errors"), g("skipped")
else:
    # node --test junit reporter 无 testsuite 层（testcase 直挂根），失败/跳过以子元素表达
    tjs = len(r.findall(".//testcase")); bad = len(r.findall(".//testcase/failure"))
    errs = len(r.findall(".//testcase/error")); skip = len(r.findall(".//testcase/skipped"))

# 跳过理由有效性（norms/flow/AGENTS-test-flow.md §1.2）：<skipped> 的 message/type 为**文本**才算理由；
# 空值 / 布尔序列化（"true" / "false"，来自 node:test 的 { skip: <boolean> }）视为**无理由**，
# 计入 invalid_skips 并使该证据 fail（[禁止] 静默 pass）。
invalid = 0
for _tc in r.iter("testcase"):
    for _ch in _tc:
        if _ch.tag != "skipped":
            continue
        _msg = (_ch.get("message") or "").strip()
        _typ = (_ch.get("type") or "").strip()
        if _msg in ("", "true", "false") and _typ in ("", "skipped", "true", "false"):
            invalid += 1
print(f"tjs={tjs} bad={bad} errs={errs} skip={skip} invalid={invalid}")
PYEOF
)"
    fi
    DV_SUITES_MAX="${suites_max}"
    if [ "${layer}" = "systest" ]; then
        # systest 计数单位 = 套件（norms/flow/AGENTS-test-flow.md §1.2）；无论 pass / fail 都按套件覆盖，
        # 否则失败证据会回落到 junit 用例计数（323 例），与「28 套件 1 失败」的语义不符。
        DV_COUNTS="{\"cases\":${suites_total},\"passed\":$((suites_total - suites_bad)),\"failed\":${suites_bad},\"errors\":0,\"skipped\":0,\"not_executed\":0}"
    fi
    if [ "${jt}" != "0" ]; then
        DV_REASON="Job 终态 Failed（runner rc=${rrc}；失败现场可收证）"; return 0
    fi
    if [ "${rrc}" != "0" ]; then
        DV_REASON="runner rc=${rrc}（用例或执行失败）"; return 0
    fi
    if [ "${layer}" != "systest" ] && [ "${tjs}" -eq 0 ]; then
        DV_REASON="junit 用例数为 0（收集失败不得判 pass）"; return 0
    fi
    if [ "${layer}" = "systest" ] && [ "${suites_total}" -eq 0 ]; then
        DV_REASON="systest 套件数为 0（suites.rc 为空，套件 glob 未命中）"; return 0
    fi
    if [ "${invalid}" -gt 0 ]; then
        DV_REASON="跳过理由无效（invalid_skips=${invalid}；AGENTS-test-flow.md §1.2 空理由判 fail）"; return 0
    fi
    if [ "${bad}" -gt 0 ] || [ "${errs}" -gt 0 ]; then
        DV_REASON="存在失败/错误用例（failures=${bad} errors=${errs}）"; return 0
    fi
    if [ "${layer}" = "systest" ] && [ "${suites_bad}" -gt 0 ]; then
        DV_REASON="存在失败套件（${suites_bad}/${suites_total}，明细见 suites.rc）"; return 0
    fi
    DV_STATUS="pass" DV_REASON=""
    return 0
}

resolve_env() { # $1=--env 原值 -> stdout=环境名；空值按「唯一 *.env」解析；多/零 -> stderr 原因 + rc1
    # 解析顺序（design D3）：--env > deploy/envs/ 唯一 *.env（排除 example / *.local / *.secrets）> 快速失败。
    # ANDOPS_ENVS_DIR 为测试缝（仅测试注入），不属契约面。
    local given="${1:-}" dir="${ANDOPS_ENVS_DIR:-${REPO_ROOT}/deploy/envs}" f b envs=()
    if [ -n "${given}" ]; then printf '%s' "${given}"; return 0; fi
    for f in "${dir}"/*.env; do
        [ -e "${f}" ] || continue
        b="$(basename "${f}")"
        case "${b}" in example.env|*.local.env|*.secrets.env) continue ;; esac
        envs+=("${b%.env}")
    done
    case "${#envs[@]}" in
        1) printf '%s' "${envs[0]}" ;;
        0) printf 'deploy/envs/ 无可用环境（%s）\n' "${dir}" >&2; return 1 ;;
        *) printf '缺 --env：deploy/envs/ 有多个环境（%s），[必须] 显式指定\n' "${envs[*]}" >&2; return 1 ;;
    esac
}

verb_test() {
    local layer="" envname="" app="" async=0 collect=0 job=""   # --app 为可选过滤（默认空 = 层内全部义务被测单位）；--async 异步提交形态（design D1）；--collect 收证形态（design D6）
    while [ $# -gt 0 ]; do
        case "$1" in
            --layer) layer="$2"; shift 2 ;;
            --env) envname="$2"; shift 2 ;;
            --app) app="$2"; shift 2 ;;
            --async) async=1; shift ;;
            --collect) collect=1; shift ;;
            --job) job="$2"; shift 2 ;;
            --branch) BRANCH="$2"; shift 2 ;;
            --iteration) ITERATION="$2"; shift 2 ;;
            *) die "test：未知参数 $1" ;;
        esac
    done
    [ -n "${BRANCH}" ] || die "test：缺 --branch"
    [ "${async}" = "1" ] && [ "${layer}" = "e2e" ] && die "test：e2e 演练 [禁止] --async（整项目一份语义保持同步，见 proposal 非目标）"
    # 迭代目录解析（AGENTS-docs.md §1.8）：命中 -> 证据落迭代内 test-reports/；
    # 未命中（缺迭代目录）-> 拒跑（回落收容已退役——建迭代目录 / 显式 EV_ROOT 沙箱两种合法路径）；
    # 同名目录页脚与当前分支不符 -> die（fail-closed，不静默复用）。
    local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"   # 显式继承：裸 local 会清空环境值（bash local-shadow，F-27 T2 实证）——环境值穿透至 evidence_root
    EV_ROOT="$(evidence_root "${BRANCH}")" || { die "test：迭代目录解析失败（见上方原因）——[禁止] 静默复用同名迭代目录"; }
    EV_LATEST="$(printf '%s\n' "${EV_ROOT}" | sed -n 2p)"
    EV_ROOT="$(printf '%s\n' "${EV_ROOT}" | sed -n 1p)"
    _assert_ev_root "${EV_ROOT}" || die "test：证据根非法（见上方原因）——[禁止] 以非法落点写证据"
    _assert_ev_latest "${EV_LATEST}" || die "test：EV_LATEST 非法（见上方原因）"
    mkdir -p "${EV_ROOT}" 2>/dev/null || die "test：证据根不可创建：${EV_ROOT}"
    _assert_ev_root "${EV_ROOT}" || { rmdir "${EV_ROOT}" 2>/dev/null || true; die "test：证据根创建后形态回查失败（已尝试清理空目录）：${EV_ROOT}"; }
    if [ "${collect}" = "1" ]; then
        # collect 收证形态（design D6 五步：校验 → 终态确认 → 收证 → 移除认领行 → 清域）：
        # layer/unit 从句柄解析（句柄自带身份，--layer 不参与）；终态确认含 Failed（失败现场
        # 证据价值最高）；防重收由「域已清」承担（收证即清域，二次 collect 域不存在显式报错）。
        [ -n "${job}" ] || die "test --collect：缺 --job（句柄必填，来自 test --async 的 stdout）"
        local col_layer col_tail col_unit col_fp8 ns_col dom_rc latest_rc handle_file rc_poll job_terminal carrier fp_full fp_cur rundir col_sha col_expect col_count meta_fp8
        case "${job}" in
            andops-*) : ;;
            *) die "test --collect：句柄 ${job} 格式非法（期望 andops-<layer>-<unit>-<fp8>，见 test --async 输出）" ;;
        esac
        col_layer="${job#andops-}"; col_layer="${col_layer%%-*}"
        col_tail="${job#andops-*-}"
        col_unit="${col_tail%-*}"
        col_fp8="${col_tail##*-}"
        case "${col_layer}" in
            unit|systest|static) ;;
            *) die "test --collect：句柄 ${job} 格式非法（layer 段须 unit|systest|static；期望 andops-<layer>-<身份段>-<fp8>，static 身份段 = 检查名）" ;;
        esac
        [ -n "${col_unit}" ] || die "test --collect：句柄 ${job} 格式非法（缺身份段）"
        printf '%s' "${col_fp8}" | grep -qE '^[0-9a-f]{8}$' || die "test --collect：句柄 ${job} 格式非法（fp8 段须 8 位 hex 指纹）"
        ns_col="$(ns_derive "${BRANCH}")"
        dom_rc="$(job_domain_of "${ns_col}" "${job}")"
        if [ "${col_layer}" = "static" ]; then
            latest_rc="${EV_ROOT}/${EV_LATEST}/checks"          # static 证据寻址 = checks/<name>.json（§4.4）
        else
            latest_rc="${EV_ROOT}/${EV_LATEST}/${col_layer}/${col_unit}"
        fi
        handle_file="${latest_rc}/.handle"
        rc_poll=0; job_poll "${job}" "${ns_col}" || rc_poll=$?
        case "${rc_poll}" in
            0|1) : ;;   # 终态（Complete / Failed 均可收证——判定权威 conditions，§3.3）
            *)
                if [ "${JOB_POLL_GET_OK:-1}" != "1" ]; then
                    die "test --collect：句柄 ${job} 不在预期 ns ${ns_col}（kubectl 查无此 Job——$(branch_ns_hint "${BRANCH}")）"
                fi
                die "test --collect：句柄 ${job} 未达终态（进行态——先用 wait --job ${job} 等待终态再收证）" ;;
        esac
        [ -d "${dom_rc}" ] || die "test --collect：一次性域 ${dom_rc} 不存在（Job 未产出或已被清扫/收证——防重收由域已清承担，D6）"
        # 快照身份（F-59 / design D5）：句柄 fp8 = 快照记录 = 当前树；无记录即拒收（含旧入口版本提交，无兼容窗口）
        local col_tree
        col_tree="$(tree_of_ns_fp8 "${ns_col}" "${col_fp8}")"
        [ -f "${col_tree}/tree.meta" ] || die "test --collect：快照身份缺失（${col_tree}/tree.meta 不存在）——本 Job 由旧入口版本提交（无兼容窗口）：[禁止] 收证；请 recycle --ns ${ns_col} 清域后按本轮入口重新提交（合法路径要求收证先于合并，跨版本存活视为弃单 / 调试遗留）"
        if ! grep -qxF "fp8=${col_fp8}" "${col_tree}/tree.meta"; then
            meta_fp8="$(sed -n 's/^fp8=//p' "${col_tree}/tree.meta" 2>/dev/null | head -1 | tr -d '\r')"
            die "test --collect：快照指纹与句柄不符（tree.meta fp8=${meta_fp8:-缺失} / 句柄 ${col_fp8}；域被改动或句柄伪造）：[禁止] 收证（快照、域与认领行保留）"
        fi
        # 判据二（F-59 / design D5）：快照目录仍完整——以 tree.meta 的 sha 复算条目数，被外力清空 / 截断即拒收。
        col_sha="$(sed -n 's/^sha=//p' "${col_tree}/tree.meta" 2>/dev/null | head -1 | tr -d '\r')"
        printf '%s' "${col_sha}" | grep -qE '^[0-9a-f]{40}$' || die "test --collect：快照身份记录的 sha 缺失或非法（${col_tree}/tree.meta）：[禁止] 收证（快照、域与认领行保留）"
        col_expect="$(git -C "${REPO_ROOT}" ls-tree -r --full-tree "${col_sha}" 2>/dev/null | wc -l | tr -d ' ')"
        [ "${col_expect}" -ge 1 ] || die "test --collect：快照 sha 不在本仓库对象库（${col_sha}）：[禁止] 收证（快照、域与认领行保留）"
        col_count="$(find "${col_tree}" \( -type f -o -type l \) ! -name tree.meta | wc -l | tr -d ' ')"
        [ "${col_count}" = "${col_expect}" ] || die "test --collect：快照不完整（条目 ${col_count} ≠ ${col_expect}，sha ${col_sha}）：[禁止] 收证（快照、域与认领行保留）"
        # 收证即派生（design D1）：指纹校验 → derive_verdict → evidence_emit（latest 双文件 + runs 归档）。
        # [禁止] 把一次性域裸文件直接 cp 进 latest：双文件形状是 §3.2 契约，裸文件既不可寻址也会残留。
        fp_full="$(fingerprint)"; fp_cur="${fp_full:0:8}"
        [ "${fp_cur}" = "${col_fp8}" ] || die "test --collect：执行树已固定为快照 ${col_fp8}（sha ${col_sha}），当前树指纹已漂移为 ${fp_cur}——证据对当前树无效：[禁止] 收证（快照、域与认领行保留）；处置：把当前树恢复到快照 sha（见 ${col_tree}/tree.meta）后重收"
        carrier="$(test_units_for "${col_layer}" 2>/dev/null | tr -d '\r' | awk -v u="${col_unit}" '$1==u{print $2; exit}')"
        job_terminal=0; [ "${rc_poll}" = "1" ] && job_terminal=1
        if [ "${col_layer}" = "static" ]; then
            # static 收证（design D4）：声明驱动——检查名不在当前 static_checks 声明即拒绝（[禁止] 收已变更声明的旧证据）；
            # 判定 = 域内 checks/<name>.rc（check rc，AGENTS-test-flow.md §2.4 口径，不产 summary.json）；
            # 认领锚 = latest/checks/.handle（design D4，恰好命中孤儿清扫既有 glob 形态）。
            local col_line col_cmd col_unit2 col_rc_seen
            col_line="$(static_checks_for | tr -d '\r' | awk -F '\t' -v n="${col_unit}" '$1==n{print; exit}')"
            col_cmd="$(printf '%s' "${col_line}" | cut -f3)"
            col_unit2="$(printf '%s' "${col_line}" | cut -f2)"
            [ -n "${col_cmd}" ] || die "test --collect：句柄 ${job} 的检查 ${col_unit} 不在 static_checks 声明中（声明面变更后 [禁止] 收旧证据，fail-closed）"
            col_rc_seen="$(sed -n 's/^check rc=//p' "${dom_rc}/checks/${col_unit}.rc" 2>/dev/null | head -1)"
            [ -n "${col_rc_seen}" ] || col_rc_seen=127   # 域内 rc 缺失 = Job 未跑完命令（同步路径同口径）
            rundir="${EV_ROOT}/runs/$(date +%Y%m%d-%H%M%S)-${fp_full:0:7}/checks/${col_unit}"
            evidence_emit_check "${col_unit}" "${col_unit2}" "${col_cmd}" "${dom_rc}" "${rundir}"
            log "收证：${dom_rc}/ -> ${latest_rc}/${col_unit}.json（${job}；check rc=${col_rc_seen}）"
        else
            derive_verdict "${dom_rc}" "${job_terminal}" "${col_layer}"
            # 阶段计量（design D7）+ 并行度留痕（design D6/D7）：terminal 时点 = 本次终态确认，
            # collected = 收证时刻；submit_at 读提交时写入一次性域的 submit_at.txt（跨进程仍可算 elapsed）。
            local col_workers col_units col_share col_submit collected_at
            col_workers="$(sed -n 's/^workers=//p' "${dom_rc}/parallelism.txt" 2>/dev/null | head -1)"
            col_units="$(sed -n 's/^units=//p' "${dom_rc}/parallelism.txt" 2>/dev/null | head -1)"
            col_share="$(sed -n 's/^unit_share=//p' "${dom_rc}/parallelism.txt" 2>/dev/null | head -1)"
            case "${col_workers}" in ''|*[!0-9]*) col_workers="${SUITE_WORKERS}" ;; esac
            case "${col_units}" in ''|*[!0-9]*) col_units=1 ;; esac
            case "${col_share}" in ''|*[!0-9]*) col_share="${col_workers}" ;; esac
            col_submit="$(sed -n 's/^submit_at=//p' "${dom_rc}/submit_at.txt" 2>/dev/null | head -1)"
            case "${col_submit}" in ''|*[!0-9]*) col_submit="" ;; esac
            collected_at="$(date +%s)"
            if [ -n "${col_submit}" ]; then
                EVIDENCE_TIMING_JSON="$(printf '{"submit_at":%s,"terminal_at":%s,"collected_at":%s,"terminal_elapsed":%s}' \
                    "${col_submit}" "${collected_at}" "${collected_at}" "$((collected_at - col_submit))")"
            else
                EVIDENCE_TIMING_JSON="$(printf '{"submit_at":null,"terminal_at":%s,"collected_at":%s,"terminal_elapsed":null}' "${collected_at}" "${collected_at}")"
            fi
            EVIDENCE_PARALLELISM_JSON="$(printf '{"workers":%s,"units":%s,"unit_share":%s,"suite_max_elapsed":%s,"target_seconds":%s,"law":"v1"}' \
                "${col_workers}" "${col_units}" "${col_share}" "${DV_SUITES_MAX:-0}" "${STAGE_TARGET}")"
            rundir="${EV_ROOT}/runs/$(date +%Y%m%d-%H%M%S)-${fp_full:0:7}/${col_layer}/${col_unit}"
            # OOM 取证（design D7）：删 Job 之前抓容器终态原因（Job 收证即删，事后不可采）
            local pod_reason
            pod_reason="$(kubectl get pods -n "${ns_col}" -o jsonpath='{range .items[*]}{range .status.containerStatuses[*]}{.lastState.terminated.reason}{"\n"}{end}{end}' 2>/dev/null | grep -v '^$' | sort -u | head -1 || true)"
            evidence_emit "${col_layer}" "${DV_STATUS}" "${DV_REASON}" "${dom_rc}/junit.xml" "${rundir}" "${DV_COUNTS}" "${dom_rc}" "${col_unit}" "${carrier}"
            if [ -n "${pod_reason:-}" ] && [ -s "${latest_rc}/summary.json" ]; then
                python3 - "${latest_rc}/summary.json" "${pod_reason}" <<'PYEOF'
import json, sys
path, reason = sys.argv[1], sys.argv[2]
with open(path, encoding="utf-8") as f:
    doc = json.load(f)
doc.setdefault("runner", {})["last_terminated_reason"] = reason
with open(path, "w", encoding="utf-8") as f:
    f.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
PYEOF
            fi
            # 证据落盘断言（design D7）：collect 自报成功却零证据 = 结论不可复核，[禁止] 静默通过
            if [ ! -s "${latest_rc}/summary.json" ]; then
                printf 'collect：证据未落盘（%s/summary.json 缺失或为空）——[禁止] 以「完成」冒充已取证\n' "${latest_rc}" >&2
                return 1
            fi
            log "收证：${dom_rc}/ -> ${latest_rc}/（${job}；status=${DV_STATUS}）"
        fi
        if [ -f "${handle_file}" ]; then
            grep -vxF -- "${job}" "${handle_file}" >"${handle_file}.tmp" || :
            mv "${handle_file}.tmp" "${handle_file}"
            log "认领行移除：${handle_file}（本句柄已收证，孤儿清扫判定面更新，D6）"
        fi
        snapshot_release "${ns_col}" "${col_fp8}"   # 无认领引用即清共享执行树快照（D6）
        rm -rf "${dom_rc}"
        # 收证即清对象（§八 集群一次性负载）：删除 Job 连带其 pod。主删除归此处，TTL 只是兜底；
        # 删除请求失败只记账（不改变已收证结论，判定只读 summary.json）。
        if kubectl delete job "${job}" -n "${ns_col}" --ignore-not-found >/dev/null 2>&1; then
            log "Job 清理：${job}（收证后即清；TTL=${JOB_TTL}s 兜底）"
        else
            log "Job 清理：${job} 删除请求失败（记账；TTL=${JOB_TTL}s 兜底）"
        fi
        # 对象侧对账（§八 集群一次性负载）：只记账不删除——主删除归上一步与 TTL。
        # 落在 collect 而非 sweep：async 提交路径 [禁止] 任何 get job 轮询（契约测试 (9-c)）。
        _sweep_jobs_account "${ns_col}"
        log "test --collect：完成（${col_layer}/${col_unit}，一次性域用后即清 §五）"
        return 0
    fi
    [ -n "${layer}" ] || die "test：缺 --layer"
    EVIDENCE_TIMING_JSON=""; EVIDENCE_PARALLELISM_JSON=""   # 计量字段每次 emit 前按层重设（design D6/D7；空 = 不写字段）
    local rc=0 junit out reason="" status job_terminal=0
    local rundir="" spec_apps="" spec_app any_fail=0 run_root=""
    case "${layer}" in
        unit|systest)
            # §3.2 契约：unit / systest 证据每**被测单位**一份（义务清单 = 声明面 test_units，AGENTS-test.md §1.1）；--app 可过滤单单位复跑。
            # 清单每行「unit carrier」对（§10.1 执行载体声明）；carrier 分派装配——本仓实现 shared-runner（ns 内 Job + 共享 runner 镜像栈），
            # 退化单位（_project，无 carrier 声明）走同一默认装配（声明面缺省 = 入口默认，不算静默回退）；其余原型 die fail-closed。
            spec_manifest="$(test_units_for "${layer}" | tr -d '\r')"   # tr：Windows 宿主 python 的 stdout 换行归一（目标机 Linux 无影响）
            if [ -n "${app}" ]; then
                filtered="$(printf '%s\n' "${spec_manifest}" | while read -r u c; do [ "${u}" = "${app}" ] && printf '%s %s\n' "${u}" "${c}"; done)"
                if [ -z "${filtered}" ]; then
                    die "test：未声明的被测单位 ${app}（--layer ${layer} 的义务单位：$(printf '%s\n' "${spec_manifest}" | awk '{printf "%s ", $1}')；见 deploy/project.yaml 的 test_units）"
                fi
                spec_manifest="${filtered}"
            fi
            # 同层单位数（design D6 折减输入）：本层实际要提交的单位个数（--app 过滤后）
            units_n="$(printf '%s\n' "${spec_manifest}" | grep -c . || true)"
            case "${units_n}" in ''|*[!0-9]*) units_n=1 ;; esac
            [ "${units_n}" -ge 1 ] || units_n=1
            if [ "${async}" = "1" ]; then
                # 异步提交形态（design D1/D6）：孤儿清扫（幂等，提交前）→ 装配 + job_submit（一次性域
                # 缺省嵌套 ns）→ 写认领行 → stdout 句柄（逐单位一行），提交即返。认领行 [必须] 在
                # apply 成功后写入（失败提交不留认领——die 即进程退出，天然不留）；stdout 不承载
                # 进度（§3.1），句柄是唯一机器读面（wait/collect 的句柄入参）。
                local ns_async fp8 handle
                ns_async="$(ns_derive "${BRANCH}")"
                sweep_orphans "${ns_async}" "${EV_ROOT}/${EV_LATEST}"
                fp8="$(fingerprint | cut -c1-8)"
                while read -r spec_app spec_carrier; do
                    [ -n "${spec_app}" ] || continue
                    case "${spec_carrier}" in
                        shared-runner|"") ;;
                        local) die "test --async：carrier=local 不支持异步提交（本地即时执行，请用同步 test --layer ${layer}）" ;;
                        *) die "test：carrier=${spec_carrier} 的装配未实现（${layer}/${spec_app}；当前入口实现 shared-runner / local，见 norms/flow/AGENTS-deploy.md §10.1）" ;;
                    esac
                    handle="andops-${layer}-${spec_app}-${fp8}"
                    control_law_workers "${layer}" "${spec_app}" "${units_n}"   # 并行度自适应 + 层内折减（design D6）
                    local spec_envs
                    spec_envs="$(compose_machine_env)
$(suite_env_yaml "${CL_WORKERS}" "${SUITE_TIMEOUT}")"
                    case "${layer}/${spec_app}" in
                        systest/*|unit/cli) : ;;   # 已带 suite env（F-170：unit/cli 的并发度此前从未接线）
                        *) spec_envs="$(compose_machine_env)" ;;
                    esac
                    job_submit "${handle}" "${layer}" "${spec_envs}" \
                        "$(job_image_for "${layer}" "${spec_app}")" "$(job_script_for "${layer}" "${spec_app}")" >/dev/null </dev/null
                    mkdir -p "${JOB_OUT}"   # 桩模式 / 提交早期：宿主侧先建一次性域（真实集群由 hostPath DirectoryOrCreate 兜底）
                    printf 'workers=%s\nunits=%s\nunit_share=%s\n' "${CL_WORKERS}" "${units_n}" "${CL_WORKERS}" >"${JOB_OUT}/parallelism.txt"   # 并行度留痕（D6/D7）
                    printf 'submit_at=%s\n' "$(date +%s)" >"${JOB_OUT}/submit_at.txt"   # 阶段计量：collect 侧算 terminal_elapsed（D7）
                    mkdir -p "${EV_ROOT}/${EV_LATEST}/${layer}/${spec_app}"
                    printf '%s\n' "${handle}" >>"${EV_ROOT}/${EV_LATEST}/${layer}/${spec_app}/.handle"
                    log "test --async：已提交 ${layer}/${spec_app}，句柄=${handle}（等待用 wait --job ${handle}，收证用 test --collect --job ${handle}）"
                    printf '%s\n' "${handle}"   # 句柄 stdout（--async 机器读面；job_submit 自身 stdout 丢弃，句柄出口收敛于此）
                done <<< "${spec_manifest}"
                return 0
            fi
            run_root="${EV_ROOT}/runs/$(date +%Y%m%d-%H%M%S)-$(fingerprint | cut -c1-7)"
            local sync_job="" sync_job_submitted=0   # F-83：收证后即删 Job（collect 同款），变量供删除段引用
            while read -r spec_app spec_carrier; do
                [ -n "${spec_app}" ] || continue
                case "${spec_carrier}" in
                    shared-runner|"") ;;
                    local) ;;
                    *) die "test：carrier=${spec_carrier} 的装配未实现（${layer}/${spec_app}；当前入口实现 shared-runner / local，见 norms/flow/AGENTS-deploy.md §10.1）" ;;
                esac
                job_terminal=0
                sync_job_submitted=0   # F-83：逐单位复位（混合 carrier 时 local 不复用上一单位的删除状态）
                control_law_workers "${layer}" "${spec_app}" "${units_n}"   # 并行度自适应 + 层内折减（design D6）
                local spec_envs submit_ts terminal_ts
                spec_envs="$(compose_machine_env)
$(suite_env_yaml "${CL_WORKERS}" "${SUITE_TIMEOUT}")"
                case "${layer}/${spec_app}" in
                    systest/*|unit/cli) : ;;   # 已带 suite env（F-170：unit/cli 的并发度此前从未接线）
                    *) spec_envs="$(compose_machine_env)" ;;
                esac
                submit_ts="$(date +%s)"
                if [ "${spec_carrier}" = "local" ]; then
                    local_run "${layer}" "${spec_app}"
                else
                    JOB_OUT=""
                    sync_job="andops-${layer}-${spec_app}-$(date +%s)"
                    job_run "${sync_job}" "${layer}" "${spec_envs}" \
                        "$(job_image_for "${layer}" "${spec_app}")" "$(job_script_for "${layer}" "${spec_app}")" </dev/null || job_terminal=1
                    sync_job_submitted=1
                fi
                terminal_ts="$(date +%s)"
                out="${JOB_OUT}/junit.xml"
                rundir="${run_root}/${layer}/${spec_app}"
                # 判定唯一实现 = derive_verdict（design D1）：单单位只看**本 Job** 事实（job_terminal + rc.txt / junit / suites.rc），
                # 聚合只由末行 any_fail 承担——[禁止] 把「本层已有失败」的聚合状态带进单份证据判定（会污染后续单位）。
                derive_verdict "${JOB_OUT}" "${job_terminal}" "${layer}"
                status="${DV_STATUS}"; reason="${DV_REASON}"
                # 阶段计量（design D6）+ 并行度留痕（design D7）：submit/terminal/collected 三点 + 本轮 worker 数与套件最长耗时。
                EVIDENCE_TIMING_JSON="$(printf '{"submit_at":%s,"terminal_at":%s,"collected_at":%s,"terminal_elapsed":%s}' \
                    "${submit_ts}" "${terminal_ts}" "$(date +%s)" "$((terminal_ts - submit_ts))")"
                EVIDENCE_PARALLELISM_JSON=""
                [ "${layer}" = "systest" ] && EVIDENCE_PARALLELISM_JSON="$(printf '{"workers":%s,"suite_max_elapsed":%s,"target_seconds":%s,"law":"v1"}' \
                    "${CL_WORKERS}" "${DV_SUITES_MAX:-0}" "${STAGE_TARGET}")"
                evidence_emit "${layer}" "${status}" "${reason}" "${out}" "${rundir}" "${DV_COUNTS}" "${JOB_OUT}" "${spec_app}" "${spec_carrier}"
                rm -rf "${JOB_OUT}"   # 一次性域用后即清（§五）：证据已先归档进 runs/
                # F-83 收证即清对象（§八 集群一次性负载）：同步路径与 collect 同款删 Job（连带其 pod）。
                # 删除请求失败只记账（不改判定与退出码，collect 同口径），TTL 兜底不变；local 载体无集群对象跳过。
                if [ "${sync_job_submitted}" = "1" ]; then
                    if kubectl delete job "${sync_job}" -n "$(ns_derive "${BRANCH}")" --ignore-not-found >/dev/null 2>&1; then
                        log "Job 清理：${sync_job}（同步收证后即清；TTL=${JOB_TTL}s 兜底）"
                    else
                        log "Job 清理：${sync_job} 删除请求失败（记账；TTL=${JOB_TTL}s 兜底）"
                    fi
                fi
                log "test ${layer}/${spec_app}：status=${status}，证据已落 ${EV_ROOT}/${EV_LATEST}/${layer}/${spec_app}"
                if [ "${status}" = "fail" ]; then any_fail=1; fi
            done <<< "${spec_manifest}"
            snapshot_release "$(ns_derive "${BRANCH}")" "$(fingerprint | cut -c1-8)"   # 同步收尾：无认领引用即清（D6）
            [ "${any_fail}" -eq 0 ] || rc=1   # 聚合判定：任一单位 fail 即整体失败（not_executed 仅记账不阻断，由 G3 门禁裁决）
            ;;
        e2e)
            local drc=0 reason="" e2e_env submit_ts terminal_ts e2e_steps="" e2e_recycle_seen=0
            e2e_env="$(resolve_env "${envname}")" || die "test --layer e2e：缺 --env（未解析到唯一活跃环境，见上方 deploy/envs/ 说明）"
            [ -f "${ANDOPS_ENVS_DIR:-${REPO_ROOT}/deploy/envs}/${e2e_env}.env" ] || die "test --layer e2e：环境声明不存在 deploy/envs/${e2e_env}.env"
            # F-168：e2e 证据可复算——逐动词 rc 落 summary.steps（机器读面），阶段计量落 timing。
            e2e_step() { # $1=动词（二次 recycle 记 recycle_reentry）；其余参数原样透传
                local verb="$1" step_rc=0
                shift
                log "e2e step: ${verb} $*"
                bash "${ENTRY_PATH}" "${verb}" "$@" >/dev/null 2>&1 || step_rc=$?
                if [ "${verb}" = "recycle" ] && [ "${e2e_recycle_seen}" = "1" ]; then
                    e2e_steps="${e2e_steps}\"recycle_reentry\":${step_rc},"
                else
                    [ "${verb}" = "recycle" ] && e2e_recycle_seen=1
                    e2e_steps="${e2e_steps}\"${verb}\":${step_rc},"
                fi
                return "${step_rc}"
            }
            log "e2e：部署域全动词演练（build → up → check → smoke → recycle ×2，自闭环）"
            submit_ts="$(date +%s)"
            e2e_step build || { drc=1; reason="演练步失败：build"; }
            [ "${drc}" -eq 0 ] && { e2e_step up --env "${e2e_env}" --branch "${BRANCH}" || { drc=1; reason="演练步失败：up"; }; }
            [ "${drc}" -eq 0 ] && { e2e_step check --json || { drc=1; reason="演练步失败：check"; }; }
            [ "${drc}" -eq 0 ] && { e2e_step smoke --env "${e2e_env}" --branch "${BRANCH}" || { drc=1; reason="演练步失败：smoke"; }; }
            [ "${drc}" -eq 0 ] && { e2e_step recycle --env "${e2e_env}" --branch "${BRANCH}" || { drc=1; reason="演练步失败：recycle"; }; }
            [ "${drc}" -eq 0 ] && { e2e_step recycle --env "${e2e_env}" --branch "${BRANCH}" || { drc=1; reason="演练步失败：recycle(重入)"; }; }
            if [ "${drc}" -eq 0 ] && [ -z "${AM_CONTRACT_GUARD:-}" ]; then
                # 入口契约测试挂宿主侧（runner 容器无 kubectl，systest glob 不扩）；GUARD=1 防递归：契约测试 (6) 调本入口 e2e 演练时截断此步
                log "e2e step: entry-contract（宿主侧入口契约校验）"
                # F-46：契约步不继承本轮证据面（调用方显式 EV_ROOT/EV_LATEST 会让用例按默认落点断言而必 fail）；
                # 其余演练步保持本轮证据面不变。
                if env -u EV_ROOT -u EV_LATEST bash "${REPO_ROOT}/deploy/tests/entry-contract.test.sh" >/dev/null 2>&1; then
                    e2e_steps="${e2e_steps}\"entry-contract\":0,"
                else
                    e2e_steps="${e2e_steps}\"entry-contract\":1,"
                    drc=1; reason="演练步失败：entry-contract"
                fi
            fi
            terminal_ts="$(date +%s)"
            EVIDENCE_TIMING_JSON="$(printf '{"submit_at":%s,"terminal_at":%s,"collected_at":%s,"terminal_elapsed":%s}' \
                "${submit_ts}" "${terminal_ts}" "$(date +%s)" "$((terminal_ts - submit_ts))")"
            EVIDENCE_PARALLELISM_JSON=""
            [ "${drc}" -eq 0 ] && status="pass" || status="fail"
            # e2e 计数口径（norms/flow/AGENTS-test-flow.md §1.2）：演练整包计 1 例——整项目一份，
            # 任一步失败即整包 fail；[禁止] 留 counts 全 null（那会让「通过了几步」不可复核）。
            if [ "${status}" = "pass" ]; then
                local e2e_counts='{"cases":1,"passed":1,"failed":0,"errors":0,"skipped":0,"not_executed":0}'
            else
                local e2e_counts='{"cases":1,"passed":0,"failed":1,"errors":0,"skipped":0,"not_executed":0}'
            fi
            local e2e_steps_json; e2e_steps_json="{${e2e_steps%,}}"
            evidence_emit "e2e" "${status}" "${reason}" "" \
                "${EV_ROOT}/runs/$(date +%Y%m%d-%H%M%S)-$(fingerprint | cut -c1-7)/e2e" "${e2e_counts}" "" "" "" "${e2e_steps_json}"
            [ "${status}" = "pass" ] || rc=1
            ;;
        static)
            # 静态检查（AGENTS-test-flow.md §2.4）：**声明驱动**——未声明 / 显式空列表 -> 无事可做（不阻断）；
            # 声明后逐条在**绑定单位的载体**上执行（复用 carrier 与同一份源码树），
            # 证据落 latest/checks/<name>.json，独立于层证据（不进 summary.json 的 counts）。
            local manifest c_name c_unit c_cmd c_carrier check_root rc_seen
            manifest="$(static_checks_for | tr -d '\r')" || die "test --layer static：静态检查声明不可解析（见上方报错）"
            if [ -z "${manifest}" ]; then
                log "test static：未声明静态检查（static_checks 缺省或为空），无事可做"
                return 0
            fi
            if [ "${async}" = "1" ]; then
                # static 异步提交形态（design D4；§三 async 条目）：孤儿清扫（幂等）→ 逐检查装配投递
                # → 认领锚 latest/checks/.handle 追加行 → stdout 句柄 andops-static-<检查名>-<fp8>，提交即返。
                # 提交义务覆盖层内全部声明检查（--app 过滤断言除外，§三 层内并行执行语义）。
                local ns_static fp8_static s_handle
                ns_static="$(ns_derive "${BRANCH}")"
                sweep_orphans "${ns_static}" "${EV_ROOT}/${EV_LATEST}"
                fp8_static="$(fingerprint | cut -c1-8)"
                while IFS="$(printf '\t')" read -r c_name c_unit c_cmd; do
                    [ -n "${c_name}" ] || continue
                    if [ -n "${app}" ] && [ "${c_unit}" != "${app}" ]; then continue; fi
                    c_carrier="$(printf '%s\n%s\n' "$(test_units_for unit 2>/dev/null)" "$(test_units_for systest 2>/dev/null)" \
                        | awk -v u="${c_unit}" '$1 == u {print $2; exit}')"
                    if [ -z "${c_carrier}" ]; then
                        die "test static：检查 ${c_name} 的 unit=${c_unit} 不在 test_units 声明中（声明面自相矛盾，fail-closed）"
                    fi
                    case "${c_carrier}" in
                        shared-runner|"") ;;
                        local) die "test --async：carrier=local 不支持异步提交（本地即时执行，请用同步 test --layer static）" ;;
                        *) die "test：carrier=${c_carrier} 的装配未实现（static/${c_name}；当前入口实现 shared-runner / local，见 norms/flow/AGENTS-deploy.md §10.1）" ;;
                    esac
                    s_handle="andops-static-${c_name}-${fp8_static}"
                    job_submit "${s_handle}" static \
                        "$(compose_machine_env)
$(check_env_yaml "${c_name}" "${c_unit}" "${c_cmd}")" \
                        "$(job_image_for unit "${c_unit}")" "${STATIC_CHECK_SCRIPT}" >/dev/null </dev/null
                    mkdir -p "${EV_ROOT}/${EV_LATEST}/checks"
                    printf '%s\n' "${s_handle}" >>"${EV_ROOT}/${EV_LATEST}/checks/.handle"   # 认领锚（design D4）
                    log "test --async：已提交 static/${c_name}，句柄=${s_handle}（等待用 wait --job ${s_handle}，收证用 test --collect --job ${s_handle}）"
                    printf '%s\n' "${s_handle}"   # 句柄 stdout（--async 机器读面）
                done <<< "${manifest}"
                return 0
            fi
            check_root="${EV_ROOT}/runs/$(date +%Y%m%d-%H%M%S)-$(fingerprint | cut -c1-7)"
            local sync_job="" sync_job_submitted=0   # F-83：收证后即删 Job（collect 同款），变量供删除段引用
            while IFS="$(printf '\t')" read -r c_name c_unit c_cmd; do
                [ -n "${c_name}" ] || continue
                if [ -n "${app}" ] && [ "${c_unit}" != "${app}" ]; then continue; fi
                sync_job_submitted=0   # F-83：逐检查复位（同 (7) 组逐单位复位口径）
                c_carrier="$(printf '%s\n%s\n' "$(test_units_for unit 2>/dev/null)" "$(test_units_for systest 2>/dev/null)" \
                    | awk -v u="${c_unit}" '$1 == u {print $2; exit}')"
                if [ -z "${c_carrier}" ]; then
                    die "test static：检查 ${c_name} 的 unit=${c_unit} 不在 test_units 声明中（声明面自相矛盾，fail-closed）"
                fi
                case "${c_carrier}" in
                    shared-runner|"") ;;
                    local) ;;
                    *) die "test static：carrier=${c_carrier} 的装配未实现（${c_name}；当前入口实现 shared-runner / local，见 norms/flow/AGENTS-deploy.md §10.1）" ;;
                esac
                if [ "${c_carrier}" = "local" ]; then
                    local_static_run "${c_name}" "${c_unit}" "${c_cmd}"
                else
                    JOB_OUT=""
                    sync_job="andops-static-${c_name}-$(date +%s)"
                    job_run "${sync_job}" static \
                        "$(compose_machine_env)
$(check_env_yaml "${c_name}" "${c_unit}" "${c_cmd}")" \
                        "$(job_image_for unit "${c_unit}")" "${STATIC_CHECK_SCRIPT}" </dev/null || rc=1
                    sync_job_submitted=1
                fi
                evidence_emit_check "${c_name}" "${c_unit}" "${c_cmd}" "${JOB_OUT}" "${check_root}/checks/${c_name}"
                rc_seen="$(sed -n 's/^check rc=//p' "${JOB_OUT}/checks/${c_name}.rc" 2>/dev/null | head -1)"
                if [ -z "${rc_seen}" ]; then rc=1; fi
                log "test static/${c_name}：rc=${rc_seen:-缺失}（unit=${c_unit}），证据已落 ${EV_LATEST}/checks/${c_name}.json"
                rm -rf "${JOB_OUT}"
                # F-83 收证即清对象（§八 集群一次性负载）：同步 static 与 collect 同款删 Job；
                # 删除请求失败只记账（不改判定与退出码），TTL 兜底不变；local 载体无集群对象跳过。
                if [ "${sync_job_submitted}" = "1" ]; then
                    if kubectl delete job "${sync_job}" -n "$(ns_derive "${BRANCH}")" --ignore-not-found >/dev/null 2>&1; then
                        log "Job 清理：${sync_job}（同步收证后即清；TTL=${JOB_TTL}s 兜底）"
                    else
                        log "Job 清理：${sync_job} 删除请求失败（记账；TTL=${JOB_TTL}s 兜底）"
                    fi
                fi
            done <<< "${manifest}"
            snapshot_release "$(ns_derive "${BRANCH}")" "$(fingerprint | cut -c1-8)"   # 同步 static 收尾（D6）
            ;;
        *) die "test：未知层 ${layer}（unit|systest|e2e|static）" ;;
    esac
    return "${rc}"
}

# ---------- wait（判据权威：design D2/D3/D4/D5；norms/flow/AGENTS-deploy.md §3.3 等待语义） ----------

runner_rc_of() { # $1=job $2=ns -> stdout=一次性域 rc.txt 的 runner rc（文件缺失输出空）——仅作事实转述，不作判定
    local f; f="$(job_domain_of "${2}" "${1}")/rc.txt"
    [ -f "${f}" ] || return 0
    sed -n 's/^runner rc=//p' "${f}" | head -1 | tr -d '\r'
}

branch_ns_hint() { # $1=BRANCH → stdout：括号内处置句（detached 形态给显式 --branch 指引，否则原文案）
    # 纯函数：不调 git、不改全局状态；触发条件 = BRANCH 匹配 detached-<7 位以上 hex>（:1907 的自动值形态）。
    local b="${1:-}" sha
    case "${b}" in
        detached-*) sha="${b#detached-}" ;;
        *) printf '%s' '核对 --branch 与提交分支一致'; return 0 ;;
    esac
    case "${sha}" in
        ''|*[!0-9a-f]*) printf '%s' '核对 --branch 与提交分支一致'; return 0 ;;
    esac
    if [ "${#sha}" -lt 7 ]; then
        printf '%s' '核对 --branch 与提交分支一致'; return 0
    fi
    printf '当前树为 detached（HEAD %s）：ns 由缺省派生，与提交侧不同——请显式传 --branch <提交分支>（T2 场景为 --branch master）' "${sha}"
}

verb_wait() {
    # burst 式等待（D2）：判定权威 = Job conditions（job_poll 单次判定复用）；rc 词汇 0/1/2/3——
    # complete / failed 含 reason / --timeout 用尽（超时认负）/ burst 尽仍在跑（节拍非错误，消费方转述
    # 脉搏后驱动下一轮 burst）。观测中断（GET 失败，JOB_POLL_GET_OK=0）按 §3.3 [禁止] 早失败——
    # 心跳诚实续报至 --timeout。预算交互：每轮先查 --timeout（硬出口）再查 --max-wait（节拍出口），
    # burst 预算至少跑满（严格大于才退），timeout 优先级恒高于 burst。
    local job="" max_wait="" timeout="" json=0
    while [ $# -gt 0 ]; do
        case "$1" in
            --job) job="$2"; shift 2 ;;
            --branch) BRANCH="$2"; shift 2 ;;
            --max-wait) max_wait="$2"; shift 2 ;;
            --timeout) timeout="$2"; shift 2 ;;
            --json) json=1; shift ;;
            *) die "wait：未知参数 $1" ;;
        esac
    done
    [ -n "${job}" ] || die "wait：缺 --job"
    [ -n "${BRANCH}" ] || die "wait：缺 --branch"
    max_wait="${max_wait:-${BURST_WAIT_DEFAULT}}"
    timeout="${timeout:-${JOB_WAIT_BUDGET}}"
    local ns rc_poll start elapsed fails=0 new_events runner_rc rc_json round=0
    ns="$(ns_derive "${BRANCH}")"
    JOB_PULSE_SEEN=""
    start="$(date +%s)"
    while :; do
        round=$((round+1))
        rc_poll=0; job_poll "${job}" "${ns}" || rc_poll=$?
        case "${rc_poll}" in
            0)
                job_pulse "${job}" "${ns}"   # 终态确认即补一轮脉搏（D3 回放语义）：快速完成时序下
                # （首轮 poll 进行态 → 次轮即终态），Pod 级事件（拉取/启动）在第一轮脉搏时点尚未发生、
                # 之后不再有进行态轮次——终态轮补拉把窗口内积累事件转述齐，双腿谱与 spike 结论一致。
                # runner 事实面（design D2）：Job Complete 只表达「命令跑完」，域内 rc.txt 才是 runner 结果。
                # 退出码 0 = Complete 且未见失败事实（runner_rc 缺失或 0）；[禁止] 把已观测的 runner 失败报成成功。
                runner_rc="$(runner_rc_of "${job}" "${ns}")"; rc_json="${runner_rc:-null}"
                if [ -z "${runner_rc}" ] || [ "${runner_rc}" = "0" ]; then
                    [ "${json}" = "1" ] && printf '{"phase":"complete","rc":0,"runner_rc":%s,"reason":""}\n' "${rc_json}"
                    return 0
                fi
                [ "${json}" = "1" ] && printf '{"phase":"complete","rc":1,"runner_rc":%s,"reason":"runner rc=%s（判定以 collect 证据为准）"}\n' "${rc_json}" "${runner_rc}"
                log "Job ${job} Complete 但 runner rc=${runner_rc}（失败事实可见；判定唯一输入 = collect 后 summary.json）"
                return 1 ;;
            1)
                job_pulse "${job}" "${ns}"   # 同上：failed 终态轮补齐窗口内事件（失败现场事件价值最高，D6 同源）
                runner_rc="$(runner_rc_of "${job}" "${ns}")"; rc_json="${runner_rc:-null}"
                [ "${json}" = "1" ] && printf '{"phase":"failed","rc":1,"runner_rc":%s,"reason":"%s"}\n' "${rc_json}" "${JOB_POLL_REASON}"
                return 1 ;;
        esac
        # NotFound 分型（§三 wait NotFound 分类语义，design D5）：查无此 Job 不是观测中断——
        # 首轮 = 句柄与派生 ns 不符（调用方错误）[必须] 显式拒绝；轮中 = 对象已消失 [必须] 提前失败
        # （等不出终态）；[禁止] 烧满 --timeout。连接类失败继续走中断续报路径。
        if [ "${JOB_POLL_GET_OK}" != "1" ] && [ "${JOB_POLL_NOTFOUND}" = "1" ]; then
            if [ "${round}" -eq 1 ]; then
                die "wait：句柄 ${job} 不在预期 ns ${ns}（kubectl 查无此 Job——$(branch_ns_hint "${BRANCH}")）"
            fi
            log "Job ${job} 对象已消失（NotFound，等不出终态，提前失败）"
            [ "${json}" = "1" ] && printf '{"phase":"failed","rc":1,"runner_rc":null,"reason":"对象消失（NotFound）"}\n'
            return 1
        fi
        elapsed=$(( $(date +%s) - start ))
        job_pulse "${job}" "${ns}"; new_events="${JOB_PULSE_NEW:-0}"
        if [ "${JOB_POLL_GET_OK}" != "1" ]; then
            fails=$((fails+1))
            log "心跳：phase=interrupted elapsed=${elapsed}s 连续查询失败=${fails}（观测中断不早失败，续报至 --timeout ${timeout}s，D4）"
        elif [ "${new_events}" -eq 0 ]; then
            log "心跳：phase=waiting elapsed=${elapsed}s 空闲合成心跳（本轮无新事件，§3.1 全静默禁令，D4）"
        fi
        if [ "${elapsed}" -ge "${timeout}" ]; then
            log "Job ${job} 等待超时（--timeout ${timeout}s 用尽认负，观测中断与进行态均续报至此刻，D2）"
            [ "${json}" = "1" ] && printf '{"phase":"timeout","rc":2,"reason":""}\n'
            return 2
        fi
        if [ "${elapsed}" -gt "${max_wait}" ]; then
            log "burst 尽（--max-wait ${max_wait}s 到期仍在跑，节拍非错误；消费方转述脉搏后驱动下一轮 burst，D2）"
            [ "${json}" = "1" ] && printf '{"phase":"burst","rc":3,"reason":""}\n'
            return 3
        fi
        sleep "${PULSE_INTERVAL}"
    done
}

# ---------- recycle（判据权威：norms/flow/AGENTS-deploy.md §3.2 四步；本仓 = 机制骨架范本，registry 深查询留接口） ----------

# 快照类型闭集（§3.2 [禁止] 以对象类型裁剪而漏掉一次性负载）：deploy/sts/ds/rs/job
# 模板路径同构合一条采集；cronjob（jobTemplate 两层嵌套）与 pod（直接 spec）各一条。
_recycle_collect_into() { # $1=类型组 $2=jsonpath $3=输出文件 → rc；失败时把 kubectl 的 stderr 摘要写入全局 COLLECT_ERR
    local errf; errf="$(mktemp)"
    COLLECT_ERR=""
    if kubectl get "$1" -A -o jsonpath="$2" >"$3" 2>"${errf}"; then
        rm -f "${errf}"; return 0
    fi
    COLLECT_ERR="$(tr '\n' ' ' <"${errf}" | sed 's/[[:space:]]*$//' | cut -c1-160)"
    rm -f "${errf}"
    return 1
}

_recycle_image_digest() { # <image-ref> -> digest（stdout）；rc0=本 registry 已解析；rc8=死引用（registry 无此 manifest，404）；rc9=非本 registry（调用方按原串保守比较）；rc1=解析失败
    local ref="$1" base="${REGISTRY%/}" repo tag hdr http_rc=0
    case "${ref}" in
        "${base}"/*) ref="${ref#"${base}"/}" ;;
        *) return 9 ;;
    esac
    case "${ref}" in
        *:*) repo="${ref%%:*}"; tag="${ref##*:}" ;;
        *) return 1 ;;
    esac
    http_rc=0
    hdr="$(curl -fsS -m 5 -o /dev/null -D - \
        -H 'Accept: application/vnd.oci.image.index.v1+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.docker.distribution.manifest.v2+json' \
        "http://${base}/v2/${repo}/manifests/${tag}" 2>/dev/null)" || http_rc=$?
    [ "${http_rc}" -eq 22 ] && return 8   # 404：registry 无此 manifest = 死引用（不可能再拉起，也不贡献保留集）
    [ "${http_rc}" -ne 0 ] && return 1    # 其余失败（超时/网络等）：解析失败，调用方全停
    local digest
    digest="$(printf '%s' "${hdr}" | tr -d '\r' | sed -n 's/^[Dd]ocker-[Cc]ontent-[Dd]igest:[[:space:]]*//p' | head -n 1)"
    [ -n "${digest}" ] || return 1
    printf '%s' "${digest}"
}

def_deploy_reclaim_grace() { # 读 norms/agents-defaults.yaml deploy.reclaim_stale_grace_seconds；缺键兜底 300
    local raw
    raw="$(sed -n 's/^[[:space:]]*reclaim_stale_grace_seconds:[[:space:]]*//p' norms/agents-defaults.yaml 2>/dev/null | head -1 | tr -d ' "')"
    case "${raw}" in ''|*[!0-9]*) printf '300' ;; *) printf '%s' "${raw}" ;; esac
}

def_deploy_tmp_age_days() { # 读 norms/agents-defaults.yaml deploy.tmp_reclaim_age_days；缺键兜底 7
    local raw
    raw="$(sed -n 's/^[[:space:]]*tmp_reclaim_age_days:[[:space:]]*//p' norms/agents-defaults.yaml 2>/dev/null | head -1 | tr -d ' "')"
    case "${raw}" in ''|*[!0-9]*) printf '7' ;; *) printf '%s' "${raw}" ;; esac
}

def_deploy_contract_ns_age_days() { # 读 norms/agents-defaults.yaml deploy.contract_ns_reclaim_age_days；缺键兜底 7
    local raw
    raw="$(sed -n 's/^[[:space:]]*contract_ns_reclaim_age_days:[[:space:]]*//p' norms/agents-defaults.yaml 2>/dev/null | head -1 | tr -d ' "')"
    case "${raw}" in ''|*[!0-9]*) printf '7' ;; *) printf '%s' "${raw}" ;; esac
}

_prune_tmp() { # $1=dry $2=yes → 0 成功（含空集）/ 1 有失败；一次性域回收（F-100）
    local dry="$1" yes="$2" root parent age
    root="$(andops_tmp_root)" || return 1
    parent="$(dirname "${root}")"
    age="$(def_deploy_tmp_age_days)"
    if [ ! -d "${parent}" ]; then
        printf 'prune(tmp): 候选=空集（%s 不存在：非目标机或未产生一次性域）\n' "${parent}"
        printf '状态: not_applicable\n'
        return 0
    fi
    local list; list="$(mktemp)"
    { find "${root}" -mindepth 1 -maxdepth 1 -type d -mtime +"${age}" 2>/dev/null;
      find "${parent}" -mindepth 1 -maxdepth 1 -type f -mtime +"${age}" 2>/dev/null; } | sort >"${list}"
    if [ ! -s "${list}" ]; then
        printf 'prune(tmp): 候选=空集（年龄门 >%s 天无命中）\n' "${age}"
        printf '状态: not_applicable\n'
        rm -f "${list}"
        return 0
    fi
    printf 'prune(tmp): 候选=%d 项（年龄门 >%s 天；根 %s）\n' "$(wc -l <"${list}")" "${age}" "${parent}"
    local p bytes mtime
    while IFS= read -r p; do
        [ -n "${p}" ] || continue
        bytes="$(du -sb "${p}" 2>/dev/null | awk '{print $1}')"; bytes="${bytes:-0}"
        mtime="$(date -d "@$(stat -c %Y "${p}" 2>/dev/null || echo 0)" '+%Y-%m-%d' 2>/dev/null || true)"
        printf '  - %s | %s B | mtime=%s\n' "${p}" "${bytes}" "${mtime:-unknown}"
    done <"${list}"
    if [ "${dry}" -eq 1 ] || [ "${yes}" -ne 1 ]; then
        printf '状态: 计划输出（未执行）——人工确认后以 --yes 重跑\n'
        rm -f "${list}"
        return 0
    fi
    local fail=0 ok=0 gone=0
    while IFS= read -r p; do
        [ -n "${p}" ] || continue
        if [ ! -e "${p}" ]; then printf '  - %s：已不存在\n' "${p}"; gone=$((gone+1)); continue; fi
        if rm -rf -- "${p}" 2>/dev/null && [ ! -e "${p}" ]; then
            printf '  - %s：已回收\n' "${p}"; ok=$((ok+1))
        else
            printf '  - %s：失败\n' "${p}"; fail=$((fail+1))
        fi
    done <"${list}"
    rm -f "${list}"
    printf 'prune(tmp): 已回收=%d 已不存在=%d 失败=%d\n' "${ok}" "${gone}" "${fail}"
    [ "${fail}" -eq 0 ] && return 0
    return 1
}

_prune_ns_active() { # $1=ns → 0 = 存在活动对象（Running/Pending pod 或 active>0 的 Job）；[禁止] 据此删除
    local ns="$1" n
    n="$(kubectl get pods -n "${ns}" -o jsonpath='{range .items[*]}{.status.phase}{"\n"}{end}' 2>/dev/null | grep -cE '^(Running|Pending)$' || true)"
    [ "${n:-0}" -gt 0 ] && return 0
    n="$(kubectl get jobs -n "${ns}" -o jsonpath='{range .items[*]}{.status.active}{"\n"}{end}' 2>/dev/null | grep -cE '^[1-9]' || true)"
    [ "${n:-0}" -gt 0 ] && return 0
    return 1
}

_prune_ns_candidates() { # → stdout 每行候选 ns；rc=2 = kubectl / python 不可用（判据不可得）
    # 候选面 = ns_derive("contract-<ts>") 形态（`<namespace>-contract-<数字>`）+ 年龄门（§3.2）；
    # [禁止] 泛前缀匹配（会把手工造的 contract- 分支 ns 纳入删除面）。
    local age py
    age="$(def_deploy_contract_ns_age_days)"
    command -v kubectl >/dev/null 2>&1 || return 2
    py="$(command -v python3 || command -v python)" || return 2
    kubectl get ns -o json 2>/dev/null | "${py}" -c '
import json, re, sys, datetime
age = float(sys.argv[1])
pat = re.compile(r"^[A-Za-z0-9-]+-contract-[0-9]+$")
now = datetime.datetime.now(datetime.timezone.utc)
try:
    doc = json.load(sys.stdin)
except Exception:
    sys.exit(2)
for it in doc.get("items") or []:
    meta = it.get("metadata") or {}
    name = meta.get("name") or ""
    ts = meta.get("creationTimestamp") or ""
    if not pat.match(name) or not ts:
        continue
    try:
        t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        continue
    if (now - t).total_seconds() <= age * 86400:
        continue
    print(name)
' "${age}" | tr -d '\r'   # Windows 宿主 python 的 stdout 会把 \n 写成 CRLF；候选行 [禁止] 带 CR
}

_prune_ns() { # $1=dry $2=yes → 0 成功（含空集）/ 1 有删除失败；契约测试 ns 存量收敛（F-33）
    local dry="$1" yes="$2" age list
    if ! command -v kubectl >/dev/null 2>&1; then
        printf 'prune(ns): 候选=空集（无 kubectl：非目标机）\n'
        printf '状态: not_applicable\n'
        return 0
    fi
    age="$(def_deploy_contract_ns_age_days)"
    list="$(mktemp)"
    if ! _prune_ns_candidates >"${list}" 2>/dev/null; then
        rm -f "${list}"
        printf 'prune(ns): 判据不可得（kubectl / python 不可用）——[禁止] 降级为「无候选」删除\n'
        printf '状态: not_applicable\n'
        return 0
    fi
    if [ ! -s "${list}" ]; then
        printf 'prune(ns): 候选=空集（形态 <ns>-contract-<ts> 且年龄门 >%s 天无命中）\n' "${age}"
        printf '状态: not_applicable\n'
        rm -f "${list}"
        return 0
    fi
    printf 'prune(ns): 候选=%d 项（形态 <ns>-contract-<ts>；年龄门 >%s 天；活跃性守卫=有活动对象即跳过）\n' "$(wc -l <"${list}")" "${age}"
    local ns ok=0 gone=0 live=0 fail=0 plan=0
    while IFS= read -r ns; do
        ns="$(printf '%s' "${ns}" | tr -d '\r')"
        [ -n "${ns}" ] || continue
        if ! kubectl get ns "${ns}" >/dev/null 2>&1; then
            printf '  - %s：已不存在\n' "${ns}"; gone=$((gone + 1)); continue
        fi
        if _prune_ns_active "${ns}"; then
            printf '  - %s：仍在使用（活动 pod / 未终态 Job 存在，跳过）\n' "${ns}"; live=$((live + 1)); continue
        fi
        if [ "${dry}" -eq 1 ] || [ "${yes}" -ne 1 ]; then
            printf '  - %s：待删（计划输出）\n' "${ns}"; plan=$((plan + 1)); continue
        fi
        if kubectl delete ns "${ns}" --ignore-not-found --wait=true >/dev/null 2>&1; then
            printf '  - %s：已回收\n' "${ns}"; ok=$((ok + 1))
        else
            printf '  - %s：删除失败\n' "${ns}"; fail=$((fail + 1))
        fi
    done <"${list}"
    rm -f "${list}"
    if [ "${dry}" -eq 1 ] || [ "${yes}" -ne 1 ]; then
        printf 'prune(ns): 待删=%d 仍在使用=%d 已不存在=%d（计划输出未执行——人工确认后以 --yes 重跑）\n' "${plan}" "${live}" "${gone}"
        printf '状态: 计划输出（未执行）\n'
        return 0
    fi
    printf 'prune(ns): 已回收=%d 已不存在=%d 仍在使用=%d 删除失败=%d\n' "${ok}" "${gone}" "${live}" "${fail}"
    [ "${fail}" -eq 0 ] && return 0
    return 1
}

verb_prune() {
    # 应用制品 / 缓存占用清理（F-53）+ 目标机一次性域回收（F-100，§3.2 只增面不换判据）。
    #   - 候选由调用方显式指认（--candidate / --candidates-file；PRUNE_CANDIDATES 环境变量为兼容通道）
    #   - `--scope tmp` 只枚举年龄门内的一次性域目录与根级一次性件；`--scope ns` 只枚举契约派生形态
    #   幂等：重复调用 = not_applicable（空操作）；[禁止] 直连 registry 枚举全集（本动词只判已指认候选）
    local dry=0 yes=0 scope="images" cand="" keep="" line
    while [ $# -gt 0 ]; do
        case "$1" in
            --dry-run) dry=1; shift ;;
            --yes)     yes=1; shift ;;
            --scope)   scope="$2"; shift 2 ;;
            --candidate) cand="$(_append_line "${cand}" "$2")"; shift 2 ;;
            --candidates-file)
                [ -r "$2" ] || die "prune: 候选文件不可读：$2"
                while IFS= read -r line; do
                    case "${line}" in ''|'#'*) continue ;; esac
                    cand="$(_append_line "${cand}" "${line}")"
                done < <(tr -d '\r' <"$2")
                shift 2 ;;
            --keep) keep="$(_append_line "${keep}" "$2")"; shift 2 ;;
            *) die "prune: 未知参数 $1" ;;
        esac
    done
    case "${scope}" in
        images|tmp|ns|all) : ;;
        *) die "prune: --scope 只接受 images|tmp|ns|all（收到 ${scope}）" ;;
    esac
    local prc=0
    if [ "${scope}" = "images" ] || [ "${scope}" = "all" ]; then _prune_images "${dry}" "${yes}" "${cand}" "${keep}" || prc=$?; fi
    if [ "${scope}" = "tmp" ] || [ "${scope}" = "all" ]; then _prune_tmp "${dry}" "${yes}" || prc=$?; fi
    if [ "${scope}" = "ns" ] || [ "${scope}" = "all" ]; then _prune_ns "${dry}" "${yes}" || prc=$?; fi
    return "${prc}"
}

_append_line() { # $1=累积值 $2=新行 → stdout（多行累积，空值安全）
    if [ -n "${1:-}" ]; then printf '%s\n%s' "$1" "$2"; else printf '%s' "$2"; fi
}

_prune_snapshot_to() { # $1=输出文件 → 0 成功 / 1 任一类型采集失败（判据不可得）；§3.2 第 2 步同源采集
    local out="$1" t tmp rc=0
    tmp="$(mktemp)"
    : >"${tmp}"
    for t in deploy sts ds rs job; do
        kubectl get "${t}" -A -o jsonpath='{range .items[*]}{range .spec.template.spec.containers[*]}{.image}{"\n"}{end}{range .spec.template.spec.initContainers[*]}{.image}{"\n"}{end}{end}' 2>/dev/null >>"${tmp}" || rc=1
    done
    kubectl get cronjob -A -o jsonpath='{range .items[*]}{range .spec.jobTemplate.spec.template.spec.containers[*]}{.image}{"\n"}{end}{range .spec.jobTemplate.spec.template.spec.initContainers[*]}{.image}{"\n"}{end}{end}' 2>/dev/null >>"${tmp}" || rc=1
    kubectl get pod -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{range .spec.initContainers[*]}{.image}{"\n"}{end}{end}' 2>/dev/null >>"${tmp}" || rc=1
    tr -d '\r' <"${tmp}" | sed 's/[[:space:]]*$//' | grep -v '^$' | sort -u >"${out}"
    rm -f "${tmp}"
    return "${rc}"
}

_prune_veto_digests() { # $1=快照引用文件 $2=keep 文件 → stdout 每行 digest；rc=1 = 保留集解析失败（判据不可得）
    local snap="$1" keep="$2" all ref d rc=0
    all="$(mktemp)"
    { cat "${snap}" 2>/dev/null; cat "${keep}" 2>/dev/null; } | tr -d '\r' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$' | sort -u >"${all}"
    while IFS= read -r ref; do
        [ -n "${ref}" ] || continue
        d="$(_recycle_image_digest "${ref}")"; rc=$?
        case "${rc}" in
            0) printf '%s\n' "${d}" ;;
            8|9) : ;;   # 死引用 / 非本 registry：不贡献保留集（也不可能成为候选）
            *) rm -f "${all}"; return 1 ;;
        esac
    done <"${all}"
    rm -f "${all}"
    return 0
}

_prune_images() { # $1=dry $2=yes $3=候选（换行分隔；空即回退 PRUNE_CANDIDATES）$4=keep（换行分隔）
    # 判据：norms/flow/AGENTS-deploy.md §3.2 prune 三条——候选由调用方显式指认（[禁止] 入口自行枚举
    # registry 全集）；保留集 ⊇ 引用快照 ∪ 镜像清单全集 ∪ 显式保留项；删除以 digest 为单位并事后复验。
    local dry="$1" yes="$2" cands="$3" keeps="$4"
    local snap keepf veto ref digest rc repo
    if [ -z "${cands}" ]; then
        cands="$(printf '%s' "${PRUNE_CANDIDATES:-}" | tr ',' '\n')"
    fi
    cands="$(printf '%s\n' "${cands}" | tr -d '\r' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$' || true)"
    if [ -z "${cands}" ]; then
        printf 'prune: 候选=%s\n' '空集（调用方未显式指认；本仓应用镜像清单为空，按 AGENTS-deploy §3.2 免采）'
        printf '状态: not_applicable\n'
        return 0
    fi
    printf 'prune: 候选=%d 项（调用方显式指认）\n' "$(printf '%s\n' "${cands}" | grep -c .)"
    snap="$(mktemp)"; keepf="$(mktemp)"; veto="$(mktemp)"
    printf '%s\n' "${keeps}" | tr -d '\r' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$' >"${keepf}" || true
    if ! _prune_snapshot_to "${snap}"; then
        printf 'prune: 判据不可得（引用快照采集失败）——候选一律不删（§3.2 第 2 步）\n'
        printf '状态: 不应删（判据不可得）\n'
        rm -f "${snap}" "${keepf}" "${veto}"
        return 0
    fi
    if ! _prune_veto_digests "${snap}" "${keepf}" >"${veto}"; then
        printf 'prune: 判据不可得（保留集解析失败）——候选一律不删\n'
        printf '状态: 不应删（判据不可得）\n'
        rm -f "${snap}" "${keepf}" "${veto}"
        return 0
    fi
    local ok=0 gone=0 kept=0 fail=0 plan=0
    while IFS= read -r ref; do
        [ -n "${ref}" ] || continue
        digest="$(_recycle_image_digest "${ref}")"; rc=$?
        case "${rc}" in
            8) printf '  - %s：已不存在（registry 无此 manifest）\n' "${ref}"; gone=$((gone + 1)); continue ;;
            9) printf '  - %s：判据不可得（非本 registry 引用）\n' "${ref}"; kept=$((kept + 1)); continue ;;
            0) : ;;
            *) printf '  - %s：删除失败（digest 解析失败）\n' "${ref}"; fail=$((fail + 1)); continue ;;
        esac
        if grep -qx -- "${digest}" "${veto}" 2>/dev/null; then
            printf '  - %s：仍被引用（veto 命中：引用快照 / 镜像清单 / --keep）\n' "${ref}"; kept=$((kept + 1)); continue
        fi
        if [ "${dry}" -eq 1 ] || [ "${yes}" -ne 1 ]; then
            printf '  - %s：待删（计划输出；digest=%s）\n' "${ref}" "${digest}"; plan=$((plan + 1)); continue
        fi
        repo="${ref}"
        case "${repo}" in "${REGISTRY%/}"/*) repo="${repo#"${REGISTRY%/}"/}" ;; esac
        repo="${repo%%:*}"
        if curl -fsS -m 5 -X DELETE "http://${REGISTRY%/}/v2/${repo}/manifests/${digest}" >/dev/null 2>&1; then
            if curl -fsS -m 5 -o /dev/null "http://${REGISTRY%/}/v2/${repo}/manifests/${digest}" 2>/dev/null; then
                printf '  - %s：删除失败（删除后仍可读）\n' "${ref}"; fail=$((fail + 1))
            else
                printf '  - %s：已回收（%s）\n' "${ref}" "${digest}"; ok=$((ok + 1))
            fi
        else
            printf '  - %s：删除失败（DELETE 请求被拒）\n' "${ref}"; fail=$((fail + 1))
        fi
    done <<<"${cands}"
    rm -f "${snap}" "${keepf}" "${veto}"
    if [ "${dry}" -eq 1 ] || [ "${yes}" -ne 1 ]; then
        printf 'prune: 待删=%d 仍被引用=%d 已不存在=%d（计划输出未执行——人工确认后以 --yes 重跑）\n' "${plan}" "${kept}" "${gone}"
        printf '状态: 计划输出（未执行）\n'
        return 0
    fi
    printf 'prune: 已回收=%d 已不存在=%d 仍被引用=%d 删除失败=%d\n' "${ok}" "${gone}" "${kept}" "${fail}"
    [ "${fail}" -eq 0 ] && return 0
    return 1
}

ns_state() { # $1=ns → stdout = present|absent|unreachable（F-82：执行侧判据唯一分类器）
    # kubectl 二进制缺失 / GET 失败且 stderr 非 NotFound → unreachable（执行侧无 kubectl 或集群不可达）；
    # stderr 命中 not found → absent（真幂等重入对象）。NotFound 分类先例 = job_poll（§3.3 分型语义）。
    command -v kubectl >/dev/null 2>&1 || { printf 'unreachable'; return 0; }
    local st_err; st_err="$(mktemp)"
    kubectl get ns "$1" >/dev/null 2>"${st_err}"
    local rc=$?
    if [ "${rc}" -eq 0 ]; then printf 'present'
    elif grep -qi 'not found' "${st_err}"; then printf 'absent'
    else printf 'unreachable'
    fi
    rm -f "${st_err}"
    return 0
}

verb_recycle() {
    local ns="" reclaim_stale=0
    while [ $# -gt 0 ]; do
        case "$1" in
            --ns) ns="$2"; shift 2 ;;
            --env) shift 2 ;;
            --branch) BRANCH="$2"; shift 2 ;;
            --reclaim-stale) reclaim_stale=1; shift ;;
            --json) AM_JSON=1; shift ;;   # --json 可出现在 --env/--branch 之后（主解析器遇 --ns/--env 即 break），此处兜底置位
            *) die "recycle：未知参数 $1" ;;
        esac
    done
    [ -n "${ns}" ] || ns="$(ns_derive "${BRANCH}")"

    local items="" n_ok=0 n_absent=0 n_ref=0 n_fail=0 hard_stop=""

    # ---- F-82 探针（AGENTS-deploy §3.2 段一）：执行侧判据不可得 → fail-closed 全停 ----
    # kubectl 缺失 / 集群不可达 [禁止] 记 absent（假幂等 = 漏回收，F-82 实测 ns 存活 48m）：
    # 记 retained 附因（指名执行侧）+ rc=2 全停（零删除、不清一次性域）；回收须在目标机执行。
    local ns_state_v
    ns_state_v="$(ns_state "${ns}")"
    if [ "${ns_state_v}" = "unreachable" ]; then
        items+="retained|ns ${ns}|判据不可得（执行侧无 kubectl / 集群不可达；回收须在目标机执行）"$'\n'
        n_ref=$((n_ref+1))
        hard_stop="判据不可得：执行侧 kubectl 不可用或集群不可达——ns 判据无法建立，零删除全停（AGENTS-deploy §3.2 段一）"
    fi

    # ---- F-36 防护（§3.2 前置）：目标 ns 含运行中 pod -> 拒收回 ----
    # 理由：回收含 Running pod 的 ns 时，候选镜像的引用快照会排除目标 ns 自撑，
    # 使「仅被该 ns 的 Job 模板引用的共享 runner 镜像」被判无引用而删除（实测可复现）。
    # F-82：防护自身读取失败（连接类）[禁止] 视为「无 Running」静默放行——NotFound = ns 已消失
    # （跳过防护，交幂等路径收口），其余失败 = 判据不可得（hard_stop，零删除全停）。
    if [ -z "${hard_stop}" ]; then
        local guard_err guard_rc=0 pod_json job_json pod_f job_f verdict
        guard_err="$(mktemp)"
        pod_json="$(kubectl -n "${ns}" get pods -o json 2>"${guard_err}")" || guard_rc=$?
        job_json="$(kubectl -n "${ns}" get jobs -o json 2>>"${guard_err}")" || guard_rc=$?
        if [ "${guard_rc}" -ne 0 ] && ! grep -qi 'not found' "${guard_err}"; then
            hard_stop="判据不可得：F-36 防护读运行态失败（$(head -c 200 "${guard_err}" | tr '\n' ' ')；保守不回收，零删除全停）"
        elif [ "${guard_rc}" -eq 0 ]; then
            pod_f="$(mktemp)"; job_f="$(mktemp)"
            printf '%s' "${pod_json}" >"${pod_f}"
            printf '%s' "${job_json}" >"${job_f}"
            local py grace
            grace="$(def_deploy_reclaim_grace)"
            if ! py="$(command -v python3 || command -v python)"; then
                hard_stop="判据不可得：F-36 防护分类需要 python（执行侧缺失）——零删除全停"
            else
                verdict="$("${py}" - "${pod_f}" "${job_f}" "${reclaim_stale}" "${grace}" <<'PYEOF'
import datetime, json, sys

pod_path, job_path, flag, grace = sys.argv[1:5]
with open(pod_path, encoding="utf-8") as handle:
    pods = json.load(handle).get("items") or []
with open(job_path, encoding="utf-8") as handle:
    jobs = json.load(handle).get("items") or []
job_specs = {j.get("metadata", {}).get("name"): (j.get("spec") or {}).get("activeDeadlineSeconds") for j in jobs}
running = [p for p in pods if (p.get("status") or {}).get("phase") == "Running"]
if not running:
    print("empty")
    sys.exit(0)
now = datetime.datetime.now(datetime.timezone.utc)
stale, healthy = [], []
for p in running:
    name = p.get("metadata", {}).get("name", "?")
    owners = p.get("metadata", {}).get("ownerReferences") or []
    job = owners[0].get("name") if owners else ""
    deadline = job_specs.get(job)
    start = (p.get("status") or {}).get("startTime")
    if not deadline or not start:
        healthy.append((name, "no-deadline-or-owner"))
        continue
    try:
        started = datetime.datetime.fromisoformat(start.replace("Z", "+00:00"))
    except ValueError:
        healthy.append((name, "startTime-unparsable"))
        continue
    overdue = int((now - started).total_seconds()) - int(deadline)
    if overdue > int(grace):
        stale.append((name, overdue))
    else:
        healthy.append((name, "within-deadline"))
if healthy or flag != "1":
    print("refuse")
    for name, why in healthy:
        print(f"healthy {name} {why}")
    if not healthy:
        print(f"flag-missing {len(stale)} stale")
elif stale:
    print("allow")
    for name, overdue in stale:
        print(f"stale {name} {overdue}")
else:
    print("refuse")
PYEOF
)"
                case "$(printf '%s\n' "${verdict}" | head -1)" in
                    empty)
                        say "recycle ${ns}：ns 内无运行中 pod（防护通过）"
                        ;;
                    refuse)
                        say "recycle ${ns}：不应删（目标 ns 含运行中 pod，拒收回）"
                        printf '%s\n' "${verdict}" | sed '1d' | sed 's/^/  /' >&2
                        rm -f "${guard_err}" "${pod_f}" "${job_f}"
                        return 0 ;;
                    allow)
                        say "recycle ${ns}：stale 判定通过（--reclaim-stale）"
                        printf '%s\n' "${verdict}" | sed '1d' | sed 's/^/  /' >&2
                        ;;
                    *)
                        hard_stop="判据不可得：F-36 防护分类输出不可解析（${verdict}）——零删除全停" ;;
                esac
            fi
            rm -f "${pod_f}" "${job_f}"
        fi
        rm -f "${guard_err}"
    fi

    # ---- §3.2 之 1：目标来源 = 运行态（被回收 ns 的 Running Pod 实际引用；删 ns 前读；空集合法） ----
    # 运行态 = status.phase=Running：Completed/Succeeded/Failed Pod 的容器已退出、不再发起镜像拉取，不入候选
    # （否则已完成 Job 的 Pod 会让共享基建镜像被误判为 ns 专属候选）。
    local ns_images="" rc_read=0
    if [ "${ns_state_v}" = "present" ]; then
        ns_images="$(kubectl get pods -n "${ns}" --field-selector=status.phase=Running -o jsonpath='{range .items[*]}{.spec.containers[*].image}{"\n"}{.spec.initContainers[*].image}{"\n"}{end}' 2>/dev/null)" || rc_read=$?
        [ "${rc_read}" -eq 0 ] || hard_stop="运行态读取失败：ns ${ns} 的 Pod 镜像引用读不到（无法建立目标事实，全停）"
    fi

    # ---- §3.2 之 2：引用快照（七类负载声明分三命令采集，逐类记因；排除目标 ns 在判据循环内做） ----
    # 候选为空集 ⇒ 判据无判定对象 ⇒ 免采快照（判据精化，非降级）；采集 / 解析失败 ⇒ 只锁镜像 tag
    # （记「不应删（判据不可得）」），[禁止] 据此阻断 ns 回收与域 GC——ns 不是该判据的输入。
    local snap_raw="" snap_ok=1 fail_type="" cand_unknown=0 collect_err=""
    if [ -z "${hard_stop}" ] && [ -n "${ns_images}" ]; then
        local snap_dir; snap_dir="$(mktemp -d)"
        if ! _recycle_collect_into deploy,sts,ds,rs,job '{range .items[*]}{.metadata.namespace}{"/"}{.metadata.name}{" "}{.spec.template.spec.containers[*].image}{" "}{.spec.template.spec.initContainers[*].image}{"\n"}{end}' "${snap_dir}/s1"; then
            fail_type="deploy,sts,ds,rs,job"; snap_ok=0; collect_err="引用快照采集失败（${fail_type}）${COLLECT_ERR:+；kubectl: ${COLLECT_ERR}}"
        elif ! _recycle_collect_into cronjob '{range .items[*]}{.metadata.namespace}{"/"}{.metadata.name}{" "}{.spec.jobTemplate.spec.template.spec.containers[*].image}{" "}{.spec.jobTemplate.spec.template.spec.initContainers[*].image}{"\n"}{end}' "${snap_dir}/s2"; then
            fail_type="cronjob"; snap_ok=0; collect_err="引用快照采集失败（${fail_type}）${COLLECT_ERR:+；kubectl: ${COLLECT_ERR}}"
        elif ! _recycle_collect_into pod '{range .items[*]}{.metadata.namespace}{"/"}{.metadata.name}{" "}{.spec.containers[*].image}{" "}{.spec.initContainers[*].image}{"\n"}{end}' "${snap_dir}/s3"; then
            fail_type="pod"; snap_ok=0; collect_err="引用快照采集失败（${fail_type}）${COLLECT_ERR:+；kubectl: ${COLLECT_ERR}}"
        else
            snap_raw="$(cat "${snap_dir}/s1" "${snap_dir}/s2" "${snap_dir}/s3" 2>/dev/null)"
        fi
        rm -rf "${snap_dir}"
    fi

    # ---- 快照引用 digest 化（digest=引用方 映射；判据的唯一依据；本仓快照引用均为本 registry 镜像） ----
    local snap_digests="" snap_refs="" line ref who digest rc_d
    if [ -z "${hard_stop}" ] && [ -n "${snap_raw}" ]; then
        while IFS= read -r line; do
            [ -n "${line//[[:space:]]/}" ] || continue
            case "${line}" in "${ns}/"*) continue ;; esac   # §3.2 之 2：排除被回收 ns 自身（目标自撑永不回收）
            who="${line%% *}"
            for ref in ${line#* }; do
                [ -n "${ref}" ] || continue
                case "${snap_refs}" in *"|${ref}|"*) continue ;; esac
                snap_refs+="|${ref}|"
                digest="$(_recycle_image_digest "${ref}")"; rc_d=$?
                [ "${rc_d}" -eq 9 ] && continue              # 非本 registry 引用：不进 digest 判据（候选原串比对兜底）
                [ "${rc_d}" -eq 8 ] && continue              # 死引用（registry 无此 manifest）：不可能再拉起、不贡献保留集，不阻断判据建立
                if [ "${rc_d}" -ne 0 ] || [ -z "${digest}" ]; then
                    cand_unknown=1
                    collect_err="快照引用 digest 解析失败：${ref}（判据不可得）"
                    break
                fi
                snap_digests+="|${digest}=${who}|"
            done
        done <<SNAP_EOF
${snap_raw}
SNAP_EOF
    elif [ -z "${hard_stop}" ] && [ -n "${ns_images}" ] && [ "${snap_ok}" = "0" ]; then
        cand_unknown=1
    fi

    # ---- §3.2 之 3 + 4：候选逐项 digest 判据 -> 删除 -> 四态 ----
    local seen="|" img refs del_rc repo tag
    if [ -z "${hard_stop}" ]; then
        for img in ${ns_images}; do
            [ -n "${img}" ] || continue
            case "${seen}" in *"|${img}|"*) continue ;; esac
            # 平台件保留集（机器域，不随项目回收；判据见 skills/aind-machine-provision/references/machine-standards.md §4.14）
            case "${img}" in
                *"/runner-"*) items+="retained|${img}|平台件保留（共享 runner 镜像，归机器域）"$'\n'; n_ref=$((n_ref+1)); continue ;;
            esac
            seen+="${img}|"
            if [ "${cand_unknown}" = "1" ]; then
                items+="retained|${img}|判据不可得（${collect_err}；保守不删，引用串入账保留回收索引）"$'\n'; n_ref=$((n_ref+1)); continue
            fi
            digest="$(_recycle_image_digest "${img}")"; rc_d=$?
            if [ "${rc_d}" -eq 9 ]; then digest="${img}"; fi   # 非本 registry：按原串保守比对
            if [ "${rc_d}" -eq 8 ]; then
                items+="absent|${img}|已不存在（registry 无此 manifest，幂等重入命中）"$'\n'; n_absent=$((n_absent+1)); continue
            fi
            if [ "${rc_d}" -eq 1 ]; then
                items+="retained|${img}|判据不可得（候选 digest 解析失败，保守不删；引用串入账保留回收索引）"$'\n'; n_ref=$((n_ref+1)); continue
            fi
            refs=""
            case "${snap_digests}" in
                *"|${digest}="*)
                    refs="$(printf '%s' "${snap_digests}" | tr '|' '\n' | grep -- "^${digest}=" | head -n 1 | cut -d= -f2-)"
                    ;;
            esac
            if [ -z "${refs}" ] && [ "${rc_d}" -eq 9 ]; then
                case "${snap_refs}" in *"|${img}|"*) refs="(非本 registry 快照原串命中)" ;; esac
            fi
            if [ -n "${refs}" ]; then
                items+="retained|${img}|仍被引用（引用方：${refs}）"$'\n'; n_ref=$((n_ref+1)); continue
            fi
            # 判据放行 -> 删除（digest 为单位；删除作用对象是 manifest，连带所有指向该 digest 的 tag）
            repo=""; tag=""
            case "${img}" in
                "${REGISTRY%/}"/*)
                    ref="${img#"${REGISTRY%/}"/}"; repo="${ref%%:*}"; tag="${ref##*:}" ;;
                *) repo="${img%%:*}"; tag="${img##*:}" ;;
            esac
            del_rc=0
            curl -fsS -m 5 -X DELETE "http://${REGISTRY%/}/v2/${repo}/manifests/${digest}" >/dev/null 2>&1 || del_rc=$?
            if [ "${del_rc}" -eq 22 ]; then
                items+="absent|${img}|幂等重入命中（registry 无此 digest）"$'\n'; n_absent=$((n_absent+1))
            elif [ "${del_rc}" -ne 0 ]; then
                items+="failed|${img}|删除请求失败（rc=${del_rc}）"$'\n'; n_fail=$((n_fail+1))
            elif curl -fsS -m 5 -o /dev/null "http://${REGISTRY%/}/v2/${repo}/manifests/${digest}" 2>/dev/null; then
                items+="failed|${img}|删除请求已接受但事后复核对象仍可见（不判回收）"$'\n'; n_fail=$((n_fail+1))
            else
                items+="reclaimed|${img}|删除并复核消失（${tag} -> ${digest}）"$'\n'; n_ok=$((n_ok+1))
            fi
        done

        # ns 回收（入口承诺：ns + 镜像 tag；幂等）。F-82：三态分类——present 删除并复核；
        # absent 幂等；unreachable = 判据不可得全停（零删除）；复核不可得 [禁止] 冒充回收完成（§3.2）。
        case "$(ns_state "${ns}")" in
            present)
                kubectl delete ns "${ns}" --ignore-not-found --wait=true >/dev/null 2>&1
                case "$(ns_state "${ns}")" in
                    absent)
                        items+="reclaimed|ns ${ns}|删除并复核消失"$'\n'; n_ok=$((n_ok+1))
                        gc_domain "${ns}"   # 一次性域连带 GC（design D6）：仅在本 ns 确认删除后调用；删除失败不进此分支，域原地保留
                        ;;
                    present)
                        items+="failed|ns ${ns}|删除后复核仍存在"$'\n'; n_fail=$((n_fail+1)) ;;
                    *)
                        items+="failed|ns ${ns}|删除后复核不可得（kubectl / 集群不可达；[禁止] 以请求已发出冒充回收完成）"$'\n'; n_fail=$((n_fail+1)) ;;
                esac
                ;;
            absent)
                items+="absent|ns ${ns}|幂等重入命中"$'\n'; n_absent=$((n_absent+1)) ;;
            *)
                hard_stop="判据不可得：ns 删除段执行侧 kubectl 不可用（零删除全停）" ;;
        esac
    fi

    # ---- 聚合退出码（D3）：删除失败 rc=1；采集失败全停 rc=2；其余 rc=0 ----
    local rc_agg=0
    if [ -n "${hard_stop}" ]; then rc_agg=2
    elif [ "${n_fail}" -gt 0 ]; then rc_agg=1
    fi

    if [ "${AM_JSON:-0}" = "1" ]; then
        printf '%s' "${items}" | RECYCLE_NS="${ns}" RECYCLE_RC="${rc_agg}" RECYCLE_STOP="${hard_stop}" PYTHONUTF8=1 python3 -c '
import json, os, sys
items = []
for line in sys.stdin.read().splitlines():
    if not line.strip():
        continue
    state, target, reason = (line.split("|", 2) + [""])[:3]
    items.append({"state": state, "target": target, "reason": reason})
summary = {"reclaimed": 0, "absent": 0, "retained": 0, "failed": 0}
for it in items:
    summary[it["state"]] += 1
out = {"ns": os.environ["RECYCLE_NS"], "rc": int(os.environ["RECYCLE_RC"]),
       "items": items, "summary": summary}
stop = os.environ.get("RECYCLE_STOP", "")
if stop:
    out["reason"] = stop
print(json.dumps(out, ensure_ascii=False))
'
    else
        printf 'recycle %s：已回收=%d 已不存在=%d 不应删=%d 删除失败=%d\n' \
            "${ns}" "${n_ok}" "${n_absent}" "${n_ref}" "${n_fail}"
        if [ -n "${hard_stop}" ]; then
            printf '全停：%s\n' "${hard_stop}"
        fi
        [ -n "${items}" ] && printf '%s' "${items}" \
            | sed 's/^reclaimed|/已回收  /; s/^absent|/已不存在  /; s/^retained|/不应删  /; s/^failed|/删除失败  /; s/|/  /g'
    fi
    return "${rc_agg}"
}

# ---------- 参数解析 ----------
# LIB 早退模式（AM_LIB_ONLY=1）：契约测试 (8) 组以 `AM_LIB_ONLY=1 source` 直测底座函数
# （job_submit / job_poll 等，测试规格——design D8/D9）：函数与全局默认值已加载即返回，
# 不触发参数解析与 VERB 分发。source 语境 return；直执行语境（不应出现）exit 0 兜底。
if [ "${AM_LIB_ONLY:-0}" = "1" ]; then
    return 0 2>/dev/null || exit 0
fi
AM_JSON=0
VERB="${1:-}"; [ -n "${VERB}" ] || { usage; exit 2; }
case "${VERB}" in -h|--help) usage; exit 0 ;; esac   # 裸 --help / -h：帮助面成功退出（与动词契约的 usage 面一致）
shift
BRANCH=""
ITERATION=""   # 显式迭代目录名（--iteration；F-02）——只钉证据根，不派生 ns
while [ $# -gt 0 ]; do
    case "$1" in
        --branch) BRANCH="$2"; shift 2 ;;
        --json) AM_JSON=1; shift ;;
        build|up|check|test|smoke|recycle|wait) VERB="$1"; shift ;;
        --layer|--env|--app|--ns) break ;;
        -h|--help) usage; exit 0 ;;
        *) break ;;
    esac
done
[ -n "${BRANCH}" ] || BRANCH="$(git -C "${REPO_ROOT}" branch --show-current)"
[ -n "${BRANCH}" ] || BRANCH="detached-$(git -C "${REPO_ROOT}" rev-parse --short HEAD)"

case "${VERB}" in
    build)   verb_build ;;
    up)      verb_up "$@" ;;
    check)   verb_check "$@" ;;
    smoke)   verb_smoke "$@" ;;
    test)    verb_test "$@" ;;
    wait)    verb_wait "$@" ;;
    recycle) verb_recycle "$@" ;;
    prune)   verb_prune "$@" ;;
    *)       usage; exit 2 ;;
esac
