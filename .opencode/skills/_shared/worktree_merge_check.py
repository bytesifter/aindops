#!/usr/bin/env python3
"""worktree_merge_check —— 合并门禁检查（G3 测试完整性判定，单一权威，纯标准库）

对「合并 feature→master」施加门禁判定：在 feature worktree 侧读取 change 的
测试计划（`dev-notes/test-plans/<change>/`）声明的激活立场，并在
`dev-notes/test-reports/*/latest/**` 内按 `code_fingerprint` 定位测试证据，
按「计划承诺 → 证据兑现」逐层判定（G3 测试完整性）。

证据寻址（模型 B）：目录名只是组织标签，判定只认 `summary.json` 的
`code_fingerprint` 是否等于当前代码树指纹；逐「层 × 被测单位」解析，
同指纹多命中按完整路径排序取第一，采信来源记入输出的 `evidence_source`。

证据形状（与 `AGENTS-test.md` §3.2 一致）：
    latest/<层>/<被测单位>/summary.json  单元 / 系统内（每个被测单位一份）
    latest/e2e/summary.json             端到端（整个项目一份）

义务来源（与 `AGENTS-test.md` §1.1 / `AGENTS-deploy.md` §10.1 一致）：
    deploy/project.yaml 的 `test_units` 声明被测单位、层标志与执行载体 carrier
    （受限解析，形状不符即 fail-closed）；未声明按退化单位（整项目 = 一个单位
    `_project`）。

静态检查（与 `AGENTS-test.md` §4.4 / `AGENTS-deploy.md` §10.1 一致）：
    同一声明文件的 `static_checks` 声明检查清单（`name` / `cmd` / `unit`；受限解析、
    形状不符 fail-closed）；证据形状 `latest/checks/<name>.json`（`rc` +
    `code_fingerprint`），独立于层证据，不进 `summary.json` 的 counts。
    声明驱动：键**缺失**只进 `notes` 不阻断；`[]` = 显式无检查；声明之后证据缺失
    -> `not_executed`、`rc≠0` -> `fail`、指纹不符 -> `stale`，三者均阻断。

激活来源（与 `AGENTS-test.md` §1.3 一致）：
    测试计划 README 的 ```test-stances 机器读表态段（受限解析，畸形 fail-closed）；
    三态：needed 激活 / not_needed 显式豁免（reason 非空）/ 段或层缺失视同 needed
    （未表态 = 未豁免）。计划散文不参与激活判定（机器读面权威）。

判定口径（与 `and-feature-admit/references/integration-standards.md` §三 G3 一致）：
  - change 任务完整性（`task_completeness`）：**只报数，不据此阻断**（未完成任务交人判）
  - change 任务完整性**三态**（`completeness_verdict`，供 `and-feature-qualify` 前置门禁）：
    `total == 0`（tasks.md 缺失/为空）-> `undecidable`（[禁止] 表达为 complete）；
    `incomplete > 0` -> `incomplete`；否则 `complete`。
  - 计划是唯一通道（无档位）：无计划 -> 阻断（未表态 = 未豁免）；
    表态段畸形 -> fail-closed 全层阻断
  - stance=needed 的层：该层每个负义务被测单位的证据 [必须] 齐备
    （缺一份即 fail，fail-closed 份数对账；证据多于义务清单放行），
    且全部证据 `status=pass`、carrier 与声明一致、代码指纹一致 -> 通过；
    证据缺失 / 记 `not_executed` / carrier 不符（过期）/ `status=fail` -> 阻断
  - stance=not_needed 的层：显式豁免，证据缺失 / `not_executed` / `fail` 均放行；
    无 carrier 声明的证据放行（存量兼容）
  - 三层全 not_needed（各带非空理由）-> 放行（原档位 1 的等价出口）
  - 迭代三方案存在性（`docs_triad`，AGENTS-docs.md §1.8 机械判据）：
    `dev-notes/{requirements,proposals,test-plans}/<change>/README.md` 三目录同名、
    存在且非空壳（至少一个二级标题 + 一个引用锚），互引可检（requirements 带
    `R-<n>` 标识、test-plans 以该标识引用需求项、proposals 正文含 change 名）；
    任一 missing / hollow / broken -> 门禁 fail（fail-closed，无过渡期；
    reasons 直连补课路径）。语义对齐（R 项 → 技术决策 → needed 层链覆盖）
    不在此判，由门禁 AI 判定并留痕。

本模块只做**确定性判定**（文件存在性 + JSON 字段 + 代码指纹）；
语义性检查（技术方案内容完整、文档豁免有效性、OCR）由 `and-feature-admit` AI 门禁层补充（D7）。

用法:
    python worktree_merge_check.py --dir <feature worktree> --change <name>

输入:
    --dir <dir>        feature worktree 根目录（读 dev-notes/test-plans 与 test-reports）
    --change <name>    change 名（定位测试计划与 change 目录；不参与证据寻址）

输出: JSON（stdout）——
    { allowed, reasons[], notes[], per_layer, per_check, task_completeness, docs_triad,
      evidence_source, plan_source }
    allowed=false 表示门禁未过，调用方 [必须] 停下报告 reasons，不执行合并。
    notes[] 为非阻断提示（如全层豁免路径上损坏的声明面、未声明 static_checks），
    不影响 allowed 判定，调用方 [必须] 随报告透出（声明面损坏须可见）。
    per_check 为静态检查的逐项判定（name -> pass / fail / not_executed / stale），
    未声明 `static_checks` 时为空对象。
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


LAYERS = ("unit", "systest", "e2e")

# 迭代三方案目录（norms/AGENTS-docs.md §1.8「迭代三方案齐备与对齐」，机械判据）
TRIAD_DIRS = ("requirements", "proposals", "test-plans")

# 需求项标识与互引锚（§1.8：requirements 条目带 R-<n>，test-plans 以该标识引用）
RE_R_ITEM = re.compile(r"R-\d+")
RE_MD_LINK = re.compile(r"\]\([^)]+\)")
RE_HEADING2 = re.compile(r"^##\s+\S")

# 退化被测单位（AGENTS-test.md §1.1）：项目未声明 test_units 时，整项目视为一个单位
DEGRADED_UNIT = "_project"

# test_units 层标志合法取值（norms/AGENTS-deploy.md §10.1；e2e 恒项目一份，不进清单）
UNIT_LAYERS = ("unit", "systest")

# test_units 执行载体合法取值（norms/AGENTS-deploy.md §10.1）：执行环境原型，
# 只管执行环境，被测形态归 AGENTS-test.md §4.3
CARRIER_VALUES = ("local", "in-image", "shared-runner")

# 计划机器读表态段（norms/AGENTS-test.md §1.3）：自定义 fence 标记，防误匹配普通 yaml 块
STANCE_FENCE_OPEN = "```test-stances"

# 表态 stance 合法取值（norms/AGENTS-test.md §1.3）；段或层缺失视同 needed（未表态 = 未豁免）
STANCE_VALUES = ("needed", "not_needed")

# 证据状态严重度：用于同层多应用时取最坏结果
_SEVERITY = {"pass": 0, "not_executed": 1, "stale": 2, "fail": 3}

# 证据目录中不计入代码指纹的部分（证据自身入库不得使证据失效）；
# 治理报告记录指纹本身，留在树内会使 master 侧证据自指过期（AGENTS-docs.md §1.8，
# 治理报告不是被测代码）；三方案文档（requirements / proposals / test-plans）留在树内——
# 它们是被验证对象的一部分，证据指纹必须覆盖含计划的树
FINGERPRINT_EXCLUDES = ("dev-notes/test-reports/", "dev-notes/governance/")

_UNSET = object()


def code_fingerprint(dirpath, excludes=FINGERPRINT_EXCLUDES):
    """被测代码的树指纹：`git ls-tree -r HEAD` 剔除证据目录后取 sha256。

    绑代码树而非 commit：证据本身要入库，绑 commit 会因「提交证据产生新 commit
    而使证据失效」形成自指死锁。剔除证据与治理报告目录后，改任一字即变、
    只提交证据或治理报告不变。

    返回 64 位十六进制串；目录不是 git 仓库或 HEAD 不存在时返回 None（由判定层阻断）。
    """
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), "ls-tree", "-r", "--full-tree", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    excludes = tuple(excludes or ())
    lines = []
    for line in proc.stdout.splitlines():
        path = line.split("\t", 1)[1] if "\t" in line else ""
        if any(path == e.rstrip("/") or path.startswith(e) for e in excludes):
            continue
        lines.append(line)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def plan_text_of(dirpath: Path, feature=None) -> str:
    """读取测试计划文本。

    给定 `feature` 时只读 `<dir>/dev-notes/test-plans/<feature>/`——计划属于单个
    feature，全仓收集会让任一 feature 的计划改写其他 feature 的判定。
    """
    plan_dir = Path(dirpath) / "dev-notes" / "test-plans"
    if feature:
        plan_dir = plan_dir / feature
    if not plan_dir.is_dir():
        return ""
    parts = []
    for p in sorted(plan_dir.rglob("*.md")):
        try:
            parts.append(p.read_text(encoding="utf-8-sig", errors="replace"))
        except OSError:
            continue
    return "\n".join(parts)


def extract_declared_stances(plan_text: str):
    """从测试计划文本提取 `test-stances` 机器读表态段（三态，AGENTS-test.md §1.3）。

    逐行扫描定位 ```test-stances 围栏（自定义标记，防误匹配普通 yaml 块），
    围栏内按受限规则读取（`layer_stances:` 顶段 + `- layer:` 列表项 +
    `stance:` / `reason:` 键值 + `#` 注释）；畸形（未闭合 / 非法 stance /
    非法 layer / 重复层 / 流式）fail-closed 报全局行号。

    三态语义：needed -> 激活对账；not_needed -> 显式豁免（reason [必须]
    非空，空 reason 视同 needed）；段或层缺失 -> 视同 needed（未表态 =
    未豁免，计划缺失从严 D3 的同向延伸）。计划散文不再参与激活判定
    （机器读面权威，散文矛盾交 AI 门禁 / 人判）。

    返回 (stances, error)：
      stances=dict、error=None -> {layer: "needed" | "not_needed"}（仅显式表态的层；
                                  not_needed 且 reason 为空已在解析时归一为 needed）
      stances=None、error=str  -> 表态段畸形（调用方 [必须] fail-closed）
    空文本 / 无表态段 -> ({}, None)：全层视同 needed，由调用方装配。
    """
    stances = {}
    if not plan_text:
        return stances, None
    lines = plan_text.splitlines()
    in_fence = False
    cur_layer = None
    saw_fence = False
    raw = {}  # layer -> {"stance": str|None, "reason": str|None}（stance / reason 顺序无关）
    for i, raw_line in enumerate(lines, 1):
        line = raw_line.split("#", 1)[0].rstrip() if in_fence else raw_line.rstrip()
        s = line.strip()
        if not in_fence:
            if s == STANCE_FENCE_OPEN:
                in_fence = True
                saw_fence = True
                cur_layer = None
            continue
        if s == "```":
            in_fence = False
            cur_layer = None
            continue
        if not s:
            continue
        if s == "layer_stances:":
            continue
        if s.startswith("- "):
            body = s[2:].strip()
            if not body.startswith("layer:"):
                return None, f"测试计划表态段第 {i} 行：列表项仅支持 layer 键起头"
            layer = body[len("layer:"):].strip()
            if layer not in LAYERS:
                return None, f"测试计划表态段第 {i} 行：layer 取值非法（{layer!r}，仅 unit / systest / e2e）"
            if layer in raw:
                return None, f"测试计划表态段第 {i} 行：层 {layer} 重复表态"
            cur_layer = layer
            raw[layer] = {"stance": None, "reason": None}
            continue
        k, _, v = s.partition(":")
        k, v = k.strip(), v.strip()
        if k == "stance" and cur_layer is not None:
            if v not in STANCE_VALUES:
                return None, f"测试计划表态段第 {i} 行：stance 取值非法（{v!r}，仅 needed / not_needed）"
            raw[cur_layer]["stance"] = v
        elif k == "reason" and cur_layer is not None:
            raw[cur_layer]["reason"] = v
        else:
            return None, (
                f"测试计划表态段第 {i} 行：无法识别的行（仅 layer_stances / - layer: / stance: / reason:）"
            )
    if in_fence:
        return None, "测试计划表态段 fence 未闭合（```test-stances 缺收尾 ```）"
    if saw_fence:
        for layer, item in raw.items():
            if item["stance"] is None:
                return None, f"测试计划表态段：层 {layer} 缺 stance 取值（needed / not_needed）"
            # 空原因豁免无效（§1.3）：not_needed 的 reason [必须] 非空，空 / 缺失视同 needed
            if item["stance"] == "not_needed" and not (item["reason"] or "").strip():
                item["stance"] = "needed"
            stances[layer] = item["stance"]
    return stances, None


def test_units_of(dirpath):
    """读 `deploy/project.yaml` 的 `test_units` 被测单位声明（受限解析）。

    schema 与形状禁令见 `AGENTS-deploy.md` §10.1；义务口径见 `AGENTS-test.md` §1.1。
    合法输入域 = 两空格缩进的平铺列表 / 键值对 + `#` 注释；锚点 / 流式 / 多行折叠
    一律不可解析（§10.1 形状禁令——解析失败 fail-closed，报文件与行号）。
    纯标准库（skill 体系零第三方依赖），与入口 `deploy.sh` 的 `test_units_for` 同规则。

    返回 (units, error)：
      units=list、error=None   -> 声明清单（[{"name": str, "layers": [str], "carrier": str}]，形状已校验）
      units=None、error=None   -> 项目未声明 test_units（调用方按退化单位对账）
      units=None、error=str    -> 声明不可解析 / 形状不符（调用方 [必须] fail-closed）
    """
    path = Path(dirpath) / "deploy" / "project.yaml"
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None, None  # 无声明文件 = 未声明（退化路径）
    units, cur, in_layers, section, err = [], None, False, False, None
    declared = False
    section_line = 0
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):  # 顶层：仅认 `test_units:` 开段
            stripped = line.strip()
            if stripped == "test_units:":
                section = True
                declared = True
                section_line = i
            elif stripped.startswith("test_units:"):
                return None, f"第 {i} 行：test_units 含流式 / 内联语法（§10.1 [禁止]）"
            else:
                section = False
            cur, in_layers = None, False
            continue
        if not section:
            continue
        indent = len(line) - len(line.lstrip(" "))
        s = line.strip()
        if indent % 2 != 0 or indent not in (2, 4, 6):
            err = f"第 {i} 行：缩进不符形状（两空格倍数）"
            break
        body = s[2:].strip() if s.startswith("- ") else s
        # 值位语法检查（§10.1 [禁止]）：& 锚点 / * 引用 / > | 多行折叠指示符
        # （含 >-、|2 等修饰形态；合法值位不可能以这四字符开头）。与入口 deploy.sh
        # `test_units_for` 同构同规则，两侧修改 [必须] 同轮同步。
        if body.split(":", 1)[-1].strip().startswith(("&", "*", ">", "|")):
            err = f"第 {i} 行：test_units 段含锚点 / 引用 / 多行折叠语法（§10.1 [禁止]）"
            break
        if s.startswith("- "):
            if indent == 2:
                cur = {"name": None, "layers": [], "carrier": None, "_line": i}
                units.append(cur)
                in_layers = False
                kv = s[2:].strip()
                if kv.startswith("name:"):
                    cur["name"] = kv[5:].strip()
                elif kv:
                    err = f"第 {i} 行：列表项仅支持 name 键起头"
                    break
            elif indent == 6 and in_layers and cur is not None:
                cur["layers"].append(s[2:].strip())
            else:
                err = f"第 {i} 行：列表项缩进不符形状"
                break
        else:
            k, _, v = s.partition(":")
            k, v = k.strip(), v.strip()
            if indent != 4 or cur is None:
                err = f"第 {i} 行：键缩进不符形状"
                break
            if k == "name":
                cur["name"] = v
            elif k == "carrier":
                cur["carrier"] = v
            elif k == "layers":
                if v:  # 值位置内联列表 = 流式（§10.1 [禁止]）
                    err = f"第 {i} 行：layers 含流式语法"
                    break
                in_layers = True
            else:
                err = f"第 {i} 行：未知键 {k}（仅 name / layers / carrier）"
                break
    if err:
        return None, f"{path} 的 test_units 声明不可解析：{err}"
    if not declared:
        return None, None
    if not units:
        return None, f"{path} 第 {section_line} 行：test_units 声明为空（至少声明一个被测单位，或整段移除走退化）"
    for u in units:
        if not u["name"]:
            return None, f"{path} 的 test_units 形状不符：第 {u['_line']} 行起的项 [必须] 含 name"
        if not set(u["layers"]) <= set(UNIT_LAYERS):
            return None, (
                f"{path} 的 test_units 形状不符：第 {u['_line']} 行项 {u['name']} 的 "
                "layers 取值仅 unit / systest（§10.1）"
            )
        if u.get("carrier") not in CARRIER_VALUES:
            return None, (
                f"{path} 的 test_units 形状不符：第 {u['_line']} 行项 {u['name']} 的 "
                f"carrier [必须] 为 {(' / '.join(CARRIER_VALUES))} 之一（§10.1，补 carrier 或整段移除走退化）"
            )
    for u in units:
        u.pop("_line")
    return units, None


def static_checks_of(dirpath):
    """读 `deploy/project.yaml` 的 `static_checks` 静态检查声明（受限解析）。

    schema 与形状禁令见 `AGENTS-deploy.md` §10.1；判定口径见 `AGENTS-test.md` §4.4。
    合法输入域与 `test_units` 同规则 = 两空格缩进的平铺列表 / 键值对 + `#` 注释；
    锚点 / 流式 / 多行折叠一律不可解析（fail-closed，报文件与行号）。

    返回 (checks, error)：
      checks=list、error=None   -> 声明清单（[{"name": str, "cmd": str, "unit": str}]，形状已校验）
      checks=[]、error=None     -> `static_checks: []`（显式声明无检查，放行）
      checks=None、error=None   -> 项目未声明该键（调用方记 notes，不阻断）
      checks=None、error=str    -> 声明不可解析 / 形状不符（调用方 [必须] fail-closed）

    `unit` 只决定**用哪个载体跑**（复用该被测单位的 `carrier`），不决定检查哪个目录；
    `cmd` 的工作目录恒为整棵源码树。unit 是否存在于 `test_units` 由 `judge()` 校验
    （本函数只解析本段，不跨段对账）。
    """
    path = Path(dirpath) / "deploy" / "project.yaml"
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None, None  # 无声明文件 = 未声明
    checks, cur, section, declared = [], None, False, False
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):  # 顶层：仅认 `static_checks:` 开段 / 显式空列表
            stripped = line.strip()
            if stripped == "static_checks:":
                section, declared = True, True
            elif stripped == "static_checks: []":
                section, declared = False, True  # 显式无检查（唯一放行的流式形态）
            elif stripped.startswith("static_checks:"):
                return None, f"第 {i} 行：static_checks 含流式 / 内联语法（§10.1 [禁止]）"
            else:
                section = False
            cur = None
            continue
        if not section:
            continue
        indent = len(line) - len(line.lstrip(" "))
        s = line.strip()
        if indent % 2 != 0 or indent not in (2, 4):
            return None, f"第 {i} 行：缩进不符形状（列表项两空格、键四空格）"
        body = s[2:].strip() if s.startswith("- ") else s
        # 值位语法检查（§10.1 [禁止]）：& 锚点 / * 引用 / > | 多行折叠指示符
        if body.split(":", 1)[-1].strip().startswith(("&", "*", ">", "|")):
            return None, f"第 {i} 行：static_checks 段含锚点 / 引用 / 多行折叠语法（§10.1 [禁止]）"
        if s.startswith("- "):
            if indent != 2:
                return None, f"第 {i} 行：列表项缩进不符形状"
            cur = {"name": None, "cmd": None, "unit": None, "_line": i}
            checks.append(cur)
            kv = s[2:].strip()
            if kv.startswith("name:"):
                cur["name"] = kv[5:].strip()
            elif kv:
                return None, f"第 {i} 行：列表项仅支持 name 键起头"
        else:
            if indent != 4 or cur is None:
                return None, f"第 {i} 行：键缩进不符形状"
            k, _, v = s.partition(":")
            k, v = k.strip(), v.strip()
            if k == "name":
                cur["name"] = v
            elif k == "cmd":
                cur["cmd"] = v   # 值内可含 `:`（如 bash -c 'a:b'），只按首个冒号切分
            elif k == "unit":
                cur["unit"] = v
            else:
                return None, f"第 {i} 行：未知键 {k}（仅 name / cmd / unit）"
    if not declared:
        return None, None
    for c in checks:
        for key in ("name", "cmd", "unit"):
            if not c[key]:
                return None, (
                    f"{path} 的 static_checks 形状不符：第 {c['_line']} 行起的项 [必须] 含 "
                    f"{' / '.join(('name', 'cmd', 'unit'))}（缺 {key}）"
                )
    names = [c["name"] for c in checks]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        lines = " / ".join(str(c["_line"]) for c in checks if c["name"] in dup)
        return None, (
            f"{path} 第 {lines} 行：static_checks 检查名重复 {dup}——证据按 name 寻址，[禁止] 重名"
        )
    for c in checks:
        c.pop("_line")
    return checks, None


def _check_evidence_paths(dirpath, name):
    """`dev-notes/test-reports/*/latest/checks/<name>.json` 的全部候选（含扫描目录数）。

    与层证据同一寻址约定：目录名只是组织标签，判定只认文件内容（指纹 + rc）。
    """
    base = Path(dirpath) / "dev-notes" / "test-reports"
    if not base.is_dir():
        return [], 0
    dirs = sorted(p for p in base.iterdir() if p.is_dir())
    paths = [d / "latest" / "checks" / f"{name}.json" for d in dirs]
    return [p for p in paths if p.is_file()], len(dirs)


def checks_status(dirpath, checks, expected_fingerprint):
    """静态检查证据判定：返回 (per_check, reasons)。

    三态 + 新鲜度与层证据同构：rc=0 -> pass；rc≠0 -> fail；无证据 -> not_executed；
    指纹与当前代码树不符 -> stale（视同未执行）。四种非 pass 均进 `reasons`（阻断）。
    """
    per_check, reasons = {}, []
    for c in checks:
        name = c["name"]
        paths, scanned = _check_evidence_paths(dirpath, name)
        if not paths:
            per_check[name] = "not_executed"
            reasons.append(
                f"checks/{name}：已声明静态检查但无证据（视同未执行）——[必须] 在绑定的载体上"
                f"执行并落 dev-notes/test-reports/<feature>/latest/checks/{name}.json"
            )
            continue
        hit = None
        for p in paths:
            try:
                data = json.loads(p.read_text(encoding="utf-8-sig", errors="replace"))
            except (OSError, ValueError):
                continue
            if isinstance(data, dict) and data.get("code_fingerprint") == expected_fingerprint:
                hit = data
                break
        if expected_fingerprint is None:
            per_check[name] = "stale"
            reasons.append(f"checks/{name}：无法计算被测代码指纹（目录不是 git 仓库），无法判定")
            continue
        if hit is None:
            per_check[name] = "stale"
            reasons.append(
                f"checks/{name}：证据代码指纹与当前代码不一致（已扫描 {scanned} 个 feature 目录），"
                "视同未执行（重跑即愈）"
            )
            continue
        rc = hit.get("rc")
        if not isinstance(rc, int):
            per_check[name] = "fail"
            reasons.append(f"checks/{name}：证据 rc 非法（{rc!r}），无法判定")
        elif rc != 0:
            per_check[name] = "fail"
            reasons.append(f"checks/{name}：检查未通过（rc={rc}）")
        else:
            per_check[name] = "pass"
    return per_check, reasons


def _feature_label(path: Path):
    """证据文件所属的 feature 目录名（`dev-notes/test-reports/<feature>/latest/...`）。

    目录名只是组织标签，不参与判定；仅用于输出 `evidence_source` 的可追溯性。
    """
    parts = Path(path).parts
    for i in range(len(parts) - 1, -1, -1):
        if parts[i] == "test-reports":
            return parts[i + 1] if i + 1 < len(parts) else None
    return None


def _scan_dirs(dirpath: Path):
    """`dev-notes/test-reports/` 下的 feature 目录清单（用于「已扫描 N 个」定位）。"""
    base = Path(dirpath) / "dev-notes" / "test-reports"
    return [p for p in base.glob("*") if p.is_dir()]


def resolve_evidence(dirpath, layer, unit, expected_fingerprint):
    """在 `dev-notes/test-reports/*/latest/**` 内按代码指纹定位一份证据（模型 B）。

    只扫 `latest/`（当前面），不扫 `runs/`（历史留档）；e2e 恒项目一份，路径形态
    `*/latest/e2e/summary.json`，其余为 `*/latest/<层>/<单位>/summary.json`。
    命中集合按完整路径字符串排序取第一，使同一棵树的多命中结果确定。

    返回 (path, diag)：
      path -- 命中的证据路径；无命中为 None
      diag -- {"scanned": 扫过的 feature 目录数, "candidates": 候选份数,
               "unparseable": 无法解析的候选数, "mismatched": 指纹不符的候选数}
    """
    dirpath = Path(dirpath)
    base = dirpath / "dev-notes" / "test-reports"
    pattern = ("*/latest/e2e/summary.json" if layer == "e2e"
               else f"*/latest/{layer}/{unit}/summary.json")
    candidates = sorted(base.glob(pattern), key=lambda p: str(p).replace("\\", "/"))
    diag = {
        "scanned": len(_scan_dirs(dirpath)),
        "candidates": len(candidates),
        "unparseable": 0,
        "mismatched": 0,
    }
    if expected_fingerprint is None:
        return None, diag
    for path in candidates:
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
        except (OSError, ValueError):
            diag["unparseable"] += 1
            continue
        if isinstance(data, dict) and data.get("code_fingerprint") == expected_fingerprint:
            return path, diag
        diag["mismatched"] += 1
    return None, diag


def _evidence_result(path: Path, expected_fingerprint, expected_carrier=None):
    """单份证据判定：返回 (status, reason)；status ∈ pass/fail/not_executed/stale。

    `expected_carrier` 为声明面 `test_units` 的执行载体（§10.1）：证据记录了
    `carrier` 且与声明不符 -> stale（跑的载体与声明不一致，证据过期范式，
    重跑即愈）；证据无 `carrier` 字段 -> 放行（存量兼容）；声明无 carrier
    （e2e / 退化单位）不对账。
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
    except (OSError, ValueError):
        return "fail", "证据无法解析（summary.json 缺失或不是合法 JSON）"
    if not isinstance(data, dict):
        return "fail", "证据格式无效（顶层不是对象）"

    status = data.get("status")
    if status not in ("pass", "fail", "not_executed"):
        return "fail", f"证据 status 非法（{status!r}）"

    counts = data.get("counts")
    counts = counts if isinstance(counts, dict) else {}

    def n(key):
        try:
            return int(counts.get(key) or 0)
        except (TypeError, ValueError):
            return 0

    if n("invalid_skips") > 0:
        return "fail", f"跳过未写理由（{n('invalid_skips')} 条），视同失败"

    if status == "fail":
        return "fail", f"证据状态 fail（失败 {n('failures')} / 错误 {n('errors')}）"

    if status == "not_executed":
        why = data.get("reason") or "未给出原因"
        return "not_executed", f"证据状态 not_executed（{why}）"

    # status == pass：计数与结论矛盾时不放行
    if n("failures") > 0 or n("errors") > 0:
        return "fail", f"证据自称 pass 但计数矛盾（失败 {n('failures')} / 错误 {n('errors')}）"

    if expected_carrier:
        evidence_carrier = data.get("carrier")
        if evidence_carrier and evidence_carrier != expected_carrier:
            return "stale", (
                f"证据 carrier（{evidence_carrier}）与声明（{expected_carrier}）不一致，"
                "视同未执行（重跑即愈）"
            )

    if expected_fingerprint is None:
        return "stale", "无法计算被测代码指纹（目录不是 git 仓库），无法判定证据是否对应当前代码"
    fp = data.get("code_fingerprint")
    if not fp:
        return "stale", "证据未记录代码指纹，视同未执行"
    if fp != expected_fingerprint:
        return "stale", "代码指纹与当前代码不一致（证据已过期，视同未执行）"
    return "pass", None


def _absent_reason(layer, unit, diag, expected_fingerprint):
    """无可用证据时的可定位理由（含指纹前缀与扫描范围）。"""
    where = f"{layer}/{unit}" if unit else layer
    if expected_fingerprint is None:
        return (
            f"{where} 证据无法定位：无法计算被测代码指纹（目录不是 git 仓库），"
            "无法判定证据是否对应当前代码"
        )
    return (
        f"{where} 证据缺失（计划承诺未兑现）：未在 dev-notes/test-reports/*/latest/ 找到"
        f"代码指纹前 7 位为 {expected_fingerprint[:7]} 的证据"
        f"（已扫描 {diag.get('scanned', 0)} 个 feature 目录）"
    )


def layer_status(dirpath, layer, expected_fingerprint, expected_units=None,
                 unit_carriers=None):
    """单层判定：返回 (status, reasons, sources)。

    证据按 `code_fingerprint` 逐「层 × 被测单位」在 `*/latest/**` 内寻址
    （`resolve_evidence`）。计划激活的层：unit / systest 逐**负义务被测单位**
    对账——该单位找不到可用证据而整层还有其他证据 -> fail（份数对账，
    fail-closed）；整层无任何可用证据 -> missing（不采信）。e2e 恒项目一份
    （expected_units / unit_carriers 不参与，e2e 无 carrier 声明不对账）。
    `unit_carriers` = {被测单位: carrier 声明}（§10.1），供证据 carrier
    一致性对账。`sources` = {层/单位: feature 目录名}（e2e 键为 `e2e`）。
    """
    dirpath = Path(dirpath)
    if layer == "e2e":
        path, diag = resolve_evidence(dirpath, layer, None, expected_fingerprint)
        if path is None:
            return "missing", [_absent_reason(layer, None, diag, expected_fingerprint)], {}
        status, reason = _evidence_result(path, expected_fingerprint)
        reasons = [] if status == "pass" else [f"e2e：{reason}"]
        return status, reasons, {"e2e": _feature_label(path)}

    sources = {}
    statuses = {}
    reasons = []
    pending = []  # [(unit, diag)]：该单位无可用证据
    for unit in expected_units or []:
        path, diag = resolve_evidence(dirpath, layer, unit, expected_fingerprint)
        if path is None:
            pending.append((unit, diag))
            continue
        sources[f"{layer}/{unit}"] = _feature_label(path)
        status, reason = _evidence_result(path, expected_fingerprint,
                                          (unit_carriers or {}).get(unit))
        statuses[unit] = status
        if status != "pass":
            reasons.append(f"{layer}/{unit}：{reason}")

    if not sources:
        # 整层无可用证据：候选不可解析优先报 fail（坏证据比缺证据更需修），
        # 其余（无候选 / 指纹不符）一律 missing（不采信）
        if any(d["unparseable"] for _, d in pending):
            return "fail", [f"{layer}：证据无法解析（summary.json 缺失或不是合法 JSON）"], {}
        unit, diag = (pending[0] if pending else (None, {"scanned": 0}))
        return "missing", [_absent_reason(layer, unit, diag, expected_fingerprint)], {}

    for unit, diag in pending:
        statuses[unit] = "fail"
        if diag["unparseable"]:
            reasons.append(f"{layer}/{unit}：证据无法解析（summary.json 缺失或不是合法 JSON）")
        elif diag["candidates"]:
            reasons.append(
                f"{layer}/{unit}：证据指纹与当前代码不一致（{diag['candidates']} 份候选均不采信）"
            )
        else:
            reasons.append(f"{layer}/{unit}：证据缺失（义务单位未兑现，份数对账 fail-closed）")

    worst = "pass"
    for status in statuses.values():
        if _SEVERITY[status] > _SEVERITY[worst]:
            worst = status
    return worst, reasons, sources


def task_completeness(change_dir):
    """change 任务完整性：读 change 目录下 `tasks.md`，统计 done/total。

    计数全部任务行（`- [x]` / `- [ ]`）。返回 `{total, done, incomplete}`。
    供 and-feature-qualify 前置门禁与 and-feature-admit 判定**读取**（只报数，不阻断；是否阻断由 SKILL 层人判）。
    """
    tasks_file = Path(change_dir) / "tasks.md"
    if not tasks_file.is_file():
        return {"total": 0, "done": 0, "incomplete": 0}
    try:
        text = tasks_file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return {"total": 0, "done": 0, "incomplete": 0}
    total = done = 0
    for line in text.splitlines():
        head = line.strip()[:5].lower()
        if head in ("- [x]", "- [ ]"):
            total += 1
            if head == "- [x]":
                done += 1
    return {"total": total, "done": done, "incomplete": total - done}


def completeness_verdict(change_dir):
    """change 完整性三态判定（供 `and-feature-qualify` 前置门禁消费）。

    在 `task_completeness` 的报数之上补 `verdict` / `reason`（**增量字段**，报数不变）：
      - `total == 0`（tasks.md 缺失或为空）-> `undecidable`：任务数不可信，
        [禁止] 表达为 complete（否则「零集恒真」会静默绕过门禁）；
      - `incomplete > 0` -> `incomplete`（列出未完成，交人判）；
      - 否则 -> `complete`。
    """
    tc = task_completeness(change_dir)
    if tc["total"] <= 0:
        return {
            **tc,
            "verdict": "undecidable",
            "reason": "tasks.md 缺失或为空，任务数不可信（total 0）",
        }
    if tc["incomplete"] > 0:
        return {
            **tc,
            "verdict": "incomplete",
            "reason": f"存在未完成任务（{tc['incomplete']}/{tc['total']}）",
        }
    return {**tc, "verdict": "complete", "reason": "全部任务完成"}


def _read_md_texts(base: Path):
    """目录内全部 .md 文本拼接（utf-8-sig，容错）；目录不存在返回空串。"""
    parts = []
    if base.is_dir():
        for p in sorted(base.rglob("*.md")):
            try:
                parts.append(p.read_text(encoding="utf-8-sig", errors="replace"))
            except OSError:
                continue
    return "\n".join(parts)


def _hollow(text: str) -> bool:
    """空壳判定（§1.8 非空阈值）：缺二级标题或缺引用锚（R-<n> 标识 / markdown 链接）。"""
    has_h2 = any(RE_HEADING2.match(line) for line in text.splitlines())
    has_anchor = bool(RE_R_ITEM.search(text) or RE_MD_LINK.search(text))
    return not (has_h2 and has_anchor)


def docs_triad(dirpath, feature):
    """迭代三方案存在性检查（norms/AGENTS-docs.md §1.8「迭代三方案齐备与对齐」，机械判据）。

    对 change（迭代）名 `<feature>` 逐一验证：三目录同名（`dev-notes/<方案>/<feature>/`，
    README.md 存在且非空壳）；互引可检（requirements 带 `R-<n>` 序号标识、
    test-plans 以该标识引用其覆盖的需求项、proposals 正文含迭代名；
    互引在全目录 .md 文本上判定）。语义对齐（R 项 → 技术决策 → needed 层
    通过标准的链覆盖）不在此判——由门禁环节 AI 判定并留痕（§1.8）。

    返回 dict：
        requirements / proposals / test-plans -- ok | missing（README 缺）| hollow（空壳）
        cross_refs                            -- ok | broken（互引断裂）
        reasons[]                             -- 阻断明细（含补课路径），供门禁 reasons 直连
    任一非 ok / broken 即门禁 fail（fail-closed，无过渡期）。
    """
    dirpath = Path(dirpath)
    result = {"requirements": "ok", "proposals": "ok", "test-plans": "ok",
              "cross_refs": "ok", "reasons": []}
    texts = {}
    for name in TRIAD_DIRS:
        base = dirpath / "dev-notes" / name / feature
        readme = base / "README.md"
        if not readme.is_file():
            result[name] = "missing"
            result["reasons"].append(
                f"三方案缺 {name}：dev-notes/{name}/{feature}/README.md 不存在"
                f"（补课落点 dev-notes/{name}/<迭代名>/README.md，判据见 AGENTS-docs.md §1.8）"
            )
            continue
        try:
            readme_text = readme.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            readme_text = ""
        texts[name] = _read_md_texts(base)
        if _hollow(readme_text):
            result[name] = "hollow"
            result["reasons"].append(
                f"三方案 {name} 空壳：dev-notes/{name}/{feature}/README.md 需至少"
                "一个二级标题与一个引用锚（R-<n> 标识或 markdown 链接）"
            )
    missing_refs = []
    if texts.get("requirements") and not RE_R_ITEM.search(texts["requirements"]):
        missing_refs.append("requirements 需求清单缺 R-<n> 序号标识")
    if texts.get("test-plans") and not RE_R_ITEM.search(texts["test-plans"]):
        missing_refs.append("test-plans 未以 R-<n> 标识引用其覆盖的需求项")
    if texts.get("proposals") and feature not in texts["proposals"]:
        missing_refs.append(f"proposals 正文未含迭代名 {feature}")
    if missing_refs:
        result["cross_refs"] = "broken"
        result["reasons"].append("三方案互引断裂：" + "；".join(missing_refs))
    return result


def judge(dirpath, feature, change_dir=None, expected_fingerprint=_UNSET):
    """门禁判定：计划表态 -> G3 测试完整性（计划是唯一通道）。

    `change_dir` 给定时附带任务完整性**报数**（`task_completeness`；不据此阻断）。
    `expected_fingerprint` 给定时直接用于证据寻址与比对（测试注入）；默认按
    `code_fingerprint(dirpath)` 计算当前代码树指纹。

    `feature` 只用于定位测试计划（`dev-notes/test-plans/<feature>/`）；证据按
    代码指纹在全库 `dev-notes/test-reports/*/latest/**` 内寻址，不受其约束。
    """
    dirpath = Path(dirpath)

    reasons = []

    # change 任务完整性：只报数（`task_completeness`），不据此阻断——未完成任务交人判
    # （apply 没做完=停 / archive 阶段=放行；见 change compound-verdict-gates）
    task_comp = None
    if change_dir is not None:
        task_comp = task_completeness(change_dir)

    if expected_fingerprint is _UNSET:
        expected_fingerprint = code_fingerprint(dirpath)

    plan_text = plan_text_of(dirpath, feature)
    # 计划机器读表态段三态解析（AGENTS-test.md §1.3）。表态段畸形 -> fail-closed
    # 全层 fail；无段 / 层缺失 / 无计划视同 needed（未表态 = 未豁免）。
    stances, st_err = extract_declared_stances(plan_text)
    if st_err:
        stances = None
        reasons.append(st_err)
    plan_missing = not plan_text

    # 义务来源：声明面 `test_units`（AGENTS-test.md §1.1、AGENTS-deploy.md §10.1）。
    # 声明不可解析 -> fail-closed（激活层全 fail）；未声明 -> 退化单位（整项目一个）。
    units, tu_err = test_units_of(dirpath)
    unit_carriers = {u["name"]: u.get("carrier") for u in units} if units else {}

    per_layer = {}
    evidence_source = {}
    notes = []  # 非阻断提示：不影响 allowed 判定（模块头输出契约）
    tu_err_reported = False
    for layer in LAYERS:
        if st_err:
            per_layer[layer] = "fail"
            continue
        if stances.get(layer, "needed") != "needed":
            per_layer[layer] = "skipped"
            continue
        if tu_err and layer != "e2e":
            per_layer[layer] = "fail"
            reasons.append(f"{layer}：{tu_err}——fail-closed，份数对账无法进行")
            tu_err_reported = True
            continue
        if layer == "e2e":
            expected = None  # 恒项目一份，不依赖义务清单
        elif units is None:
            expected = [DEGRADED_UNIT]
        else:
            expected = [u["name"] for u in units if layer in u["layers"]]
            if not expected:
                per_layer[layer] = "fail"
                reasons.append(
                    f"{layer}：计划激活该层，但 test_units 无单位负该层义务（声明面与计划矛盾）"
                )
                continue
        status, layer_reasons, layer_sources = layer_status(
            dirpath, layer, expected_fingerprint, expected, unit_carriers
        )
        per_layer[layer] = status
        reasons.extend(layer_reasons)
        evidence_source.update(layer_sources)

    # 静态检查（AGENTS-test.md §4.4 / AGENTS-deploy.md §10.1）：声明驱动——键缺失只记
    # notes 不阻断（与 §1.1 的 test_units 退化同构）；声明之后证据缺失 / rc≠0 / 指纹不符
    # 均阻断。声明面损坏（畸形 / unit 引用不存在的单位）fail-closed。
    checks, sc_err = static_checks_of(dirpath)
    per_check = {}
    if sc_err:
        reasons.append(f"声明面损坏：{sc_err}——fail-closed，静态检查无法判定")
    elif checks is None:
        notes.append(
            "未声明静态检查（static_checks 键缺失，不阻断）——[建议] 显式声明，"
            "或写 `static_checks: []` 声明本项目无静态检查"
        )
    else:
        known = {u["name"] for u in units} if units else {DEGRADED_UNIT}
        bad = sorted({c["name"] for c in checks if c["unit"] not in known})
        if bad:
            reasons.append(
                f"声明面损坏：static_checks 项 {bad} 的 unit 不在 test_units 声明中"
                f"（已知 {' / '.join(sorted(known))}）——fail-closed"
            )
        else:
            per_check, check_reasons = checks_status(dirpath, checks, expected_fingerprint)
            reasons.extend(check_reasons)

    if plan_missing:
        reasons.append("测试计划缺失（无机器读表态段），视同全部测试层需要（未表态 = 未豁免）")

    # 迭代三方案存在性（AGENTS-docs.md §1.8 机械判据）：任一缺/空壳/互引断裂
    # 即门禁 fail（fail-closed，无过渡期）；语义对齐由 AI 门禁层判定留痕。
    triad = docs_triad(dirpath, feature)
    reasons.extend(triad["reasons"])

    if tu_err and not tu_err_reported:
        # 激活层未消费 tu_err（全层显式豁免 / 表态段畸形已另行 fail）-> 声明面损坏仍须可见
        notes.append(
            f"声明面损坏（未阻断）：{tu_err}——unit / systest 无激活对账路径，"
            "e2e 不依赖义务清单；[建议] 修正 test_units 声明面"
        )

    return {
        "allowed": len(reasons) == 0,
        "reasons": reasons,
        "notes": notes,
        "per_layer": per_layer,
        "per_check": per_check,
        "task_completeness": task_comp,
        "docs_triad": {k: v for k, v in triad.items() if k != "reasons"},
        "evidence_source": evidence_source,
        "plan_source": feature if plan_text else None,
    }


def main():
    ap = argparse.ArgumentParser(description="合并门禁检查（G3 测试完整性判定）")
    ap.add_argument("--dir", required=True, help="feature worktree 根目录")
    ap.add_argument("--change", required=True,
                    help="change 名（定位测试计划与 change 目录；不参与证据寻址）")
    ap.add_argument("--changes-dir", default="openspec/changes",
                    help="openspec changes 目录相对路径（定位 change tasks.md，默认 openspec/changes）")
    ap.add_argument("--completeness-only", action="store_true",
                    help="只输出 change 任务完整性三态判定（complete/incomplete/undecidable，供 and-feature-qualify 前置门禁消费）")
    a = ap.parse_args()

    dirpath = Path(a.dir)
    change_dir = dirpath / a.changes_dir / a.change
    if a.completeness_only:
        print(json.dumps(completeness_verdict(change_dir), ensure_ascii=False, indent=2))
        return 0
    result = judge(a.dir, a.change, change_dir=change_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
