#!/usr/bin/env python3
"""worktree_merge_check —— 合并门禁检查（G3 测试完整性判定，单一权威，纯标准库）

对「合并 feature→master」施加门禁判定：在 feature worktree 侧按分支解析迭代目录
（`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`，身份权威 = 迭代 `README.md` 页脚
`**分支**`），读迭代 `test-plan.md` 声明的激活立场，并在迭代内 `test-reports/latest/**`
内按 `code_fingerprint` 定位测试证据（根 `dev-notes/test-reports/` 回落收容面已退役，
不进门禁寻址——retire-fallback-evidence-face），
按「计划承诺 → 证据兑现」逐层判定（G3 测试完整性）。

证据寻址（模型 B）：目录名只是组织标签，判定只认 `summary.json` 的
`code_fingerprint` 是否等于当前代码树指纹；逐「层 × 被测单位」解析，
同指纹多命中按完整路径排序取第一，采信来源记入输出的 `evidence_source`。

证据形状（与 `./norms/flow/AGENTS-test-flow.md` §1.2 一致）：
    latest/<层>/<被测单位>/summary.json  单元 / 系统内（每个被测单位一份）
    latest/e2e/summary.json             端到端（整个项目一份）

义务来源（与 `AGENTS-test.md` §1.1 / `AGENTS-deploy.md` §10.1 一致）：
    deploy/project.yaml 的 `test_units` 声明被测单位、层标志与执行载体 carrier
    （受限解析，形状不符即 fail-closed）；未声明按退化单位（整项目 = 一个单位
    `_project`）。

静态检查（与 `./norms/flow/AGENTS-test-flow.md` §2.4 / `AGENTS-deploy.md` §10.1 一致）：
    同一声明文件的 `static_checks` 声明检查清单（`name` / `cmd` / `unit`；受限解析、
    形状不符 fail-closed）；证据形状 `latest/checks/<name>.json`（`rc` +
    `code_fingerprint`），独立于层证据，不进 `summary.json` 的 counts。
    声明驱动：键**缺失**只进 `notes` 不阻断；`[]` = 显式无检查；声明之后证据缺失
    -> `not_executed`、`rc≠0` -> `fail`、指纹不符 -> `stale`，三者均阻断。

激活来源（与 `./norms/core/AGENTS-test.md` §1.3 一致）：
    测试计划 README 的 ```test-stances 机器读表态段（受限解析，畸形 fail-closed）；
    三态：needed 激活 / not_needed 显式豁免（reason 非空）/ 段或层缺失视同 needed
    （未表态 = 未豁免）。计划散文不参与激活判定（机器读面权威）。

判定口径（与 `aind-feature-admit/references/integration-standards.md` §三 G3 一致）：
  - change 任务完整性（`task_completeness`）：**只报数，不据此阻断**（未完成任务交人判）
  - change 任务完整性**三态**（`completeness_verdict`，供 `aind-feature-qualify` 前置门禁）：
    `total == 0`（tasks.md 缺失/为空）-> `undecidable`（[禁止] 表达为 complete）；
    `incomplete > 0` -> `incomplete`；否则 `complete`。
  - 计划是唯一通道（无档位）：无计划 -> 阻断（未表态 = 未豁免）；
    表态段畸形 -> fail-closed 全层阻断；
    纯文档豁免成立时整体例外 -> G3 判 `not_applicable`（一等结局，非 missing）
  - 纯文档豁免（声明制 + 机械复核，AGENTS-docs.md §1.8「纯文档迭代豁免」）：
    迭代 README 页脚声明 `**形态**：纯文档` 且本轮 diff（merge-base..HEAD ∪
    未提交）⊆ 白名单（`docs/` `articles/` `dev-notes/`）-> 豁免三件套与测试计划；
    未声明从严（三件套照旧）；声明与实际不符 / 取值未知 / git 不可复核 -> 阻断
    （豁免撤销，fail-closed）
  - stance=needed 的层：该层每个负义务被测单位的证据 [必须] 齐备
    （缺一份即 fail，fail-closed 份数对账；证据多于义务清单放行），
    且全部证据 `status=pass`、carrier 与声明一致、代码指纹一致 -> 通过；
    证据缺失 / 记 `not_executed` / carrier 不符（过期）/ `status=fail` -> 阻断
  - stance=not_needed 的层：显式豁免，证据缺失 / `not_executed` / `fail` 均放行；
    无 carrier 声明的证据放行（存量兼容）
  - 三层全 not_needed（各带非空理由）-> 放行（原档位 1 的等价出口）
  - 迭代三件套结构（`docs_triad`，AGENTS-docs.md §1.8 机械判据）：
    `dev-notes/feature/<迭代>/` 内三固定文件 `requirements.md` / `design.md` /
    `test-plan.md` 存在、结构 ⊇ 执行引擎旁模板骨架（每节去 `<占位>` 后非空）、
    互引可检（requirements 带 `R-<n>` 标识、test-plan 以该标识引用需求项）；
    任一 missing / unfilled / structure / template-broken -> 门禁 fail
    （fail-closed，无过渡期；reasons 直连补课路径）；纯文档豁免成立 -> 整体判
    `exempt`。语义对齐（R 项 → 技术决策 → needed 层链覆盖）不在此判，由门禁
    AI 判定并留痕。
  - 迭代 ↔ change 双向一致（`iteration_binding`，AGENTS-workbench.md §六「迭代与
    change 的关系」的机械面）：携带集（三点 diff ∪ 工作树未提交 / 未跟踪，经
    `worktree_branch_changes.py` 单一权威）与「被触碰迭代的 change 清单」双向核对；
    孤儿 change / 声明了没做 -> 违规 fail-closed；旧格式（无清单）记
    「清单缺失（旧格式）」不阻断。一条分支可合法承载多个 change（无基数限制）。

本模块只做**确定性判定**（文件存在性 + JSON 字段 + 代码指纹）；
语义性检查（技术方案内容完整、文档豁免有效性、OCR）由 `aind-feature-admit` AI 门禁层补充（D7）。

用法:
    python worktree_merge_check.py --dir <feature worktree> [--branch <全 ref>] [--change <name>]
                                   [--review-base <合并目标分支，缺省 master>]

输入:
    --dir <dir>        feature worktree 根目录（读迭代目录、test-reports）
    --branch <ref>     分支全 ref（缺省取 --dir 的当前 git 分支）；迭代目录由它解析
    --iteration <dir>  显式迭代目录名（`<YYYY.MM.DD>-<feat_dir>`）；调试 / 测试用，正常由 --branch 解析
    --change <name>    可选 change 名（只在给定时附带任务完整性报数；不参与证据寻址）
    --review-base <ref>  纯文档豁免复核的合并目标分支（merge-base 侧，缺省 master）

输出: JSON（stdout）——
    { allowed, reasons[], notes[], per_layer, per_check, task_completeness, docs_triad,
      iteration_binding, evidence_source, plan_source, pure_doc, reverify, machine_pinning }
    allowed=false 表示门禁未过，调用方 [必须] 停下报告 reasons，不执行合并。
    notes[] 为非阻断提示（如全层豁免路径上损坏的声明面、未声明 static_checks、
    机器指针缺失降级），不影响 allowed 判定，调用方 [必须] 随报告透出（声明面损坏须可见）。
    per_check 为静态检查的逐项判定（name -> pass / fail / not_executed / stale），
    未声明 `static_checks` 时为空对象。
    pure_doc 为纯文档豁免留痕（供准出 / 准入报告转录）：
    { declared, review, violations }——declared = 页脚 `**形态**` 声明值（未声明 null）；
    review ∈ not_declared / passed / failed / unknown_value；violations = 越界路径清单。
    reverify 为重验指引块（design D1-D7）：机械契约唯一权威即本段，双消费 skill
    （aind-feature-qualify / aind-feature-admit）指针消费，[禁止] 复述字段清单——
    仅 allowed=false 时填充，allowed=true 恒为 null。字段：
      {
        expected_fingerprint,   判定时刻的代码树指纹（`code_fingerprint(dirpath)` 现算，
                                测试注入时与判定同源）——重验产出的 pass 证据 [必须] 对齐
                                的目标值
        needed_layers,          激活层 -> 义务单位清单投影（与 G3 判定循环共用 `_expected_units_for`
                                推导，不重算）：unit / systest 为单位清单（声明面缺失 -> 退化
                                单位 `_project`；声明面畸形 / 计划激活但无单位负义务 -> 空清单），
                                e2e 为 null（恒项目一份）；表态段畸形或迭代解析失败（早退）->
                                全层视同 needed；纯文档豁免 -> 全空 dict；未表态层视同 needed
                                （沉默从严），显式 not_needed / not_applicable 层不入块
        machine_pointer,        装配面 `<宿主目录>/machines/active` 单行声明值；缺失 / 畸形 ->
                                null + notes 降级提示（fail-open：仅指引面降级，判定面零影响）
        master_ahead_commits,   `git rev-list --count HEAD..master`（本地 ref，与 iteration_binding
                                的 base 同源）；取不到 -> null（informational）
      }
    块语义 = 判定时刻快照：重验前树再变即过期——重验轮合入 master 后以新树重跑 G3
    重取（与「pass 证据指纹须与待合并树一致」判据同构，过期自愈）。
    [禁止] 把块当豁免依据：不参与判定、不是豁免通道——阻断判定唯一权威仍是
    allowed / reasons；非测试拦点（如分支绑定违规）单独存在时块照常填充但**不是
    修复指引**（修复动作唯一权威仍是 reasons）。
    machine_pinning 为机器取值声明面化信号（advisory，change add-machine-pinning-guard /
    extend-machine-pin-scope）：机械只出**原始信号**——扫描携带 change 的工件
    （proposal / design / tasks，按 change 目录枚举）与 `openspec/specs/**` 持久条目
    （`source` 标 `change` / `spec`）逐行命中「机器式数字（词边界的三位 1xx / 2xx）∧
    机器关键词（目标机 / 部署机 / 机器 / host）」记条目 {change, file, source, line,
    text, dated}；行内含日期锚（YYYY-MM-DD）则 dated=true（历史事实形态，语义层从宽）。
    豁免顺序：①`.openspec.yaml` 的 `machine_scope: pointer` 声明（`exempted_via` 记
    `declaration`）②change 名含 machine / rebind / repoint（记 `name`，兜底可复核）；
    豁免名单见 `exempted_changes` / `exempted_via`。**条目不等于违规**：「将来时指令 vs
    过去时事实」的合规判定交 aind-feature-assess（gate-rubric；判据权威
    `./norms/flow/AGENTS-deploy.md` §九 三态口径）。本字段 fail-open：独立 advisory
    字段，不进 reasons / notes、不影响 allowed，调用方 [必须] 随报告透出。
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import declaration_root  # noqa: E402  （共享模块：声明面根探测，规则唯一权威）
import repo_root  # noqa: E402  （共享模块：仓库根解析唯一原语，判据来源 F-173）
import dev_notes_layout as layout  # noqa: E402  （共享模块：模板解析 + 迭代目录命名）
import worktree_branch_changes as wbc  # noqa: E402  （共享模块：worktree 携带 change 口径单一权威）


LAYERS = ("unit", "systest", "e2e")

# 迭代三件套：迭代目录内固定文件名（结构与判据以执行引擎旁模板为唯一权威）
TRIAD_FILES = (
    ("requirements", "requirements.md"),
    ("design", "design.md"),
    ("test-plan", "test-plan.md"),
)

# 需求项标识与互引锚（§1.8：requirements 条目带 R-<n>，test-plan 以该标识引用）
RE_R_ITEM = re.compile(r"R-\d+")

# 三件套补课方式（F-77）：生产者 = `aind-iteration-draft`（只读起草 + 人确认分层表态）。
# 缺件时随 reasons 追加一条，执行者据此可直接起草，而非手写补齐。
TRIAD_REMEDY_HINT = (
    "三件套起草方式：`/aind-iteration-draft`（输入 change 工件 + 本轮 diff）起草 → "
    "人确认分层表态 → 重跑门禁；手写仅在无 change / 无法派生时经人判"
)

# 迭代 README.md 页脚身份锚（§1.8：目录名只是投影，页脚才是权威）
RE_FOOTER_BRANCH = re.compile(r"\*\*分支\*\*\s*[：:]\s*(\S+)")
RE_FOOTER_BATCH = re.compile(r"\*\*批次\*\*\s*[：:]\s*(\d{4}\.\d{2}\.\d{2})")
# 迭代声明（A1）：change 清单；旧页脚的 `**分支**` 行读入忽略，不参与判定
RE_FOOTER_CHANGES = re.compile(r"\*\*change 清单\*\*\s*[：:]\s*(.+)")


def read_iter_declaration(iter_dir):
    """读迭代 `README.md` 页脚的**声明**：返回 (batch, changes, has_changes, error)。

    `changes` 为分隔符闭集（`,` / `，` / `、`）切出的 change 名清单；`error` 非空表示
    清单含非法分隔符（`/` / `|`，由 `dev_notes_layout.split_change_list` 统一拒绝）。
    `has_changes=False` 表示旧格式缺清单（调用方按降级推断处理并记因）。
    `**分支**` 行读入但不返回（A1 已删该锚）。
    """
    readme = Path(iter_dir) / "README.md"
    if not readme.is_file():
        return None, [], False, None
    try:
        text = readme.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None, [], False, None
    m_batch = RE_FOOTER_BATCH.search(text)
    m_changes = RE_FOOTER_CHANGES.search(text)
    batch = m_batch.group(1) if m_batch else None
    if not m_changes:
        return batch, [], False, None
    raw = m_changes.group(1).splitlines()[0]
    items, err = layout.split_change_list(raw)
    return batch, items, True, err


def _read_at(dirpath, rel, ref="HEAD"):
    """读 `rel` 在 ref 处的内容：ref 为工作树 HEAD 时读文件系统，否则 `git show <ref>:<rel>`。"""
    if ref not in (None, "", "HEAD"):
        out = _git_ok(dirpath, ["show", f"{ref}:{rel}"])
        return out
    path = Path(dirpath) / rel
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None


def read_iter_declaration_at(dirpath, iteration, ref="HEAD"):
    """按 ref 读取迭代 README 页脚声明，返回 (batch, changes, has_changes, error)。"""
    text = _read_at(dirpath, f"dev-notes/feature/{iteration}/README.md", ref)
    if not text:
        return None, [], False, None
    m_batch = RE_FOOTER_BATCH.search(text)
    m_changes = RE_FOOTER_CHANGES.search(text)
    batch = m_batch.group(1) if m_batch else None
    if not m_changes:
        return batch, [], False, None
    raw = m_changes.group(1).splitlines()[0]
    items, err = layout.split_change_list(raw)
    return batch, items, True, err


LEGACY_ITER_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-")


def split_legacy_iterations(names):
    """迭代目录名集 -> (活跃层 kept, 历史层 excluded)（change exempt-legacy-iterations-from-triad-gate）。

    历史层形态 = merge 日期格式 `YYYY-MM-DD-*`（考古还原目录，判据
    `norms/core/AGENTS-docs.md` §1.8「不进门禁解析」；活跃格式为 `YYYY.MM.DD-*` 点分，
    本仓两代格式严格分型）。排除留痕不静默：excluded 逐条 {dir, reason}。
    """
    kept, excluded = [], []
    for n in sorted(names):
        if LEGACY_ITER_RE.match(n):
            excluded.append({"dir": n, "reason": "legacy-archaeology"})
        else:
            kept.append(n)
    return kept, excluded


def touched_iterations(dirpath, base="master", ref="HEAD"):
    """被本分支触碰的迭代目录（历史层过滤后），返回 `{"kept": [...], "excluded": [...]}`。

    **历史层过滤**（change exempt-legacy-iterations-from-triad-gate；判据
    `norms/core/AGENTS-docs.md` §1.8「历史迭代目录（考古还原产物）……不进门禁解析」）：
    考古还原目录不产出任何门禁判定项，排除留痕见 `split_legacy_iterations`。

    ref 为工作树 HEAD 时要求目录实有；评估其它 ref（admit 在 master 上看 feature
    分支）时目录尚不存在于当前工作树，故只按路径发现、声明从 `git show` 读。
    """
    base_dir = Path(dirpath) / "dev-notes" / "feature"
    kept, excluded = split_legacy_iterations(
        wbc.iterations_from_paths(wbc.changed_paths(dirpath, base, ref))
    )
    if ref in (None, "", "HEAD"):
        kept = [n for n in kept if (base_dir / n).is_dir()]
    return {"kept": kept, "excluded": excluded}


def iteration_binding(dirpath, base="master", profile="delivery", ref="HEAD", iteration=None):
    """迭代 ↔ change 双向核对（norms/flow/AGENTS-workbench.md §六，替代分支基数判定）。

    返回 dict：`{status, profile, carried, iterations, declared, orphans, undeclared,
    legacy, notes, reasons}`。
      - A1 每个携带 change 必须被**本迭代**清单声明 -> 否则「孤儿 change」；
      - A2 每个清单成员必须 ∈ 携带集 -> 否则「声明了没做」；
      - 旧格式（迭代缺 `**change 清单**`）-> 记 notes 不阻断（`legacy` 列出）。

    **判定面 = 当前迭代**（`iteration` 给定即只判它）：分支 ↔ 迭代是一对一身份链；
    「顺手改到的其他迭代目录」（如历史 `lifecycle.json` 修复）[禁止] 拖入判定面——
    历史债由台账 / 审计面统一记录与修复，不阻塞后续迭代（change scope-iteration-gates D1）。
    `iteration` 缺省时回退「本分支触碰的迭代」（兼容非 judge 调用）。
    `removal` 档同样跑本判定（移除交付也要清单），只是不做四关系与三件套。
    """
    paths = wbc.changed_paths(dirpath, base, ref)
    carried = sorted(wbc.carried_from_paths(paths))
    if iteration:
        iters = [iteration]
        excluded_iterations = []
    else:
        touched = touched_iterations(dirpath, base, ref)
        iters = touched["kept"]
        excluded_iterations = touched["excluded"]
    declared = {}
    legacy = []
    batches = {}
    decl_errors = []
    for name in iters:
        batch, changes, has_changes, decl_err = read_iter_declaration_at(dirpath, name, ref)
        batches[name] = batch
        declared[name] = changes
        if not has_changes:
            legacy.append(name)
        if decl_err:
            decl_errors.append(f"迭代 {name}：{decl_err}")
    declared_all = {c for names in declared.values() for c in names}
    orphans = sorted(set(carried) - declared_all)
    undeclared = sorted(declared_all - set(carried))
    notes = []
    reasons = list(decl_errors)
    if legacy:
        notes.append(
            "清单缺失（旧格式）：" + ", ".join(legacy) + "（未声明 change 清单，A1/A2 按记账处理）"
        )
    if not legacy:
        if orphans:
            reasons.append(
                "孤儿 change（携带但未被任何迭代清单声明）：" + ", ".join(orphans) + "——fail-closed"
            )
        if undeclared:
            reasons.append(
                "声明了没做（迭代清单声明但分支未携带）：" + ", ".join(undeclared) + "——fail-closed"
            )
    status = "violated" if reasons else "ok"
    return {
        "status": status,
        "profile": profile,
        "carried": carried,
        "iterations": iters,
        "excluded_iterations": excluded_iterations,
        "declared": declared,
        "batches": batches,
        "orphans": orphans,
        "undeclared": undeclared,
        "legacy": legacy,
        "notes": notes,
        "reasons": reasons,
    }

# 退化被测单位（AGENTS-test.md §1.1）：项目未声明 test_units 时，整项目视为一个单位
DEGRADED_UNIT = "_project"

# test_units 层标志合法取值（norms/flow/AGENTS-deploy.md §10.1；e2e 恒项目一份，不进清单）
UNIT_LAYERS = ("unit", "systest")

# test_units 执行载体合法取值（norms/flow/AGENTS-deploy.md §10.1）：执行环境原型，
# 只管执行环境，被测形态归 AGENTS-test-flow.md §2.3
CARRIER_VALUES = ("local", "in-image", "shared-runner")

# 计划机器读表态段（norms/core/AGENTS-test.md §1.3）：自定义 fence 标记，防误匹配普通 yaml 块
STANCE_FENCE_OPEN = "```test-stances"

# 表态 stance 合法取值（norms/core/AGENTS-test.md §1.3）；段或层缺失视同 needed（未表态 = 未豁免）
STANCE_VALUES = ("needed", "not_needed")

# 证据状态严重度：用于同层多应用时取最坏结果
_SEVERITY = {"pass": 0, "not_executed": 1, "stale": 2, "fail": 3}

# 证据目录中不计入代码指纹的部分（证据自身入库不得使证据失效）；
# 治理报告记录指纹本身，留在树内会使 master 侧证据自指过期（AGENTS-docs.md §1.8，
# 治理报告不是被测代码）；三件套文档（requirements / design / test-plan）留在树内——
# 它们是被验证对象的一部分，证据指纹必须覆盖含计划的树。
# `docs` / `articles`（F-27）：规划层文档与文章产物是交付内容、非被验证对象（G3 判定面
# 与全部测试不消费它们），admit 轮内改动（如收口提交回填 charter）不得使 T2 证据指纹过期。
# `tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md`（F-93 / F-79，记账面出树）：
# 进度勾选（completeness 判定消费它）、C 表运行时清单（check_lifecycle_object_list.py 守卫）、
# 治理台账（ledger 引擎 + checker 守卫）——三者各有自己的守卫面，指纹只守被测与一致性面；
# 实现侧扩面政策「无实测失败不扩，出现即扩」于 2026-11-23 触发（F-93 勾任务必过期实测、
# F-79 C 表对齐自指循环实测）。
# 按**路径段**匹配：任一段名出现即排除（迭代内证据面同规则，AGENTS-test-flow.md §1.2）。
# `archive` 按路径段排除：`openspec/changes/archive/`（归档 change）同性质——时间点快照
# 不是被测代码；本仓原史前存档目录已拆除（2026-11-08 考古还原为 feature/ 历史迭代），
# 排除项保留作路径段级防御（同类目录复活即退出指纹树，语义不随目录存在性变化）。
# 单一权威（design D2，change converge-fingerprint-exclude-face）：排除段闭集只在
# `norms/agents-defaults.yaml` 的 `fingerprint.excludes` 手写一份，本常量是其实现投影
# （模块根读取；缺文件 / 缺段 / 解析失败走内置兜底同值——`ledger.py` priority 段先例）；
# parity 由 `test_worktree_merge_check.py` 的 parity 用例守卫，分叉即红。
_FINGERPRINT_EXCLUDES_FALLBACK = (
    "test-reports", "governance", "archive", "docs", "articles",
    "tasks.md", "lifecycle.json", "issues.md", "backlog.md", "milestones.md",
)
_DEFAULTS_REL = Path("norms") / "agents-defaults.yaml"


def load_fingerprint_excludes(root):
    """读仓库根 `norms/agents-defaults.yaml` 的 `fingerprint.excludes`（design D2）。

    极简解析（`volume_report.load_budget` 先例）：只认 `fingerprint:` 段下
    `excludes:` 列表的 `- 段名` 行；文件 / 段 / 列表缺失或解析异常返回 None
    （调用方走 `_FINGERPRINT_EXCLUDES_FALLBACK` 内置兜底）。
    """
    path = Path(root) / _DEFAULTS_REL
    if not path.is_file():
        return None
    try:
        in_fingerprint = False
        in_excludes = False
        items: list[str] = []
        for raw in path.read_text(encoding="utf-8").splitlines():
            if in_fingerprint and raw.strip() and not raw[:1].isspace():
                break  # 离开 fingerprint 段（下一个顶层键）
            if not raw.startswith("fingerprint:"):
                if not in_fingerprint:
                    continue
            else:
                in_fingerprint = True
                continue
            stripped = raw.strip()
            if stripped.startswith("excludes:"):
                in_excludes = True
                continue
            if in_excludes:
                if stripped.startswith("- "):
                    item = stripped[2:].split("#", 1)[0].strip().strip("'\"").strip()
                    if item:
                        items.append(item)
                    continue
                if stripped and not stripped.startswith("#"):
                    break  # excludes 列表结束（段内下一个键）
        return tuple(items) or None
    except (OSError, UnicodeDecodeError):
        return None


# 仅**最后兜底**：正常路径由 `repo_root.resolve` 给出——分发副本位于 `<repo>/.dsh/skills/_shared/`，
# `parents[2]` 会解析到 `<repo>/.dsh/`、读不到 `norms/agents-defaults.yaml`（F-173 缺陷）。
_MODULE_ROOT = Path(__file__).resolve().parents[2]


def _defaults_root():
    """默认值文件的读取根：仓库根优先，解析失败回模块位置兜底。"""
    return repo_root.resolve(Path(__file__)) or _MODULE_ROOT


FINGERPRINT_EXCLUDES = load_fingerprint_excludes(_defaults_root()) or _FINGERPRINT_EXCLUDES_FALLBACK

_UNSET = object()


def code_fingerprint(dirpath, excludes=_UNSET, ref="HEAD"):
    """被测代码的树指纹：`git ls-tree -r HEAD` 剔除证据目录后取 sha256。

    绑代码树而非 commit：证据本身要入库，绑 commit 会因「提交证据产生新 commit
    而使证据失效」形成自指死锁。剔除证据与治理报告目录后，改任一字即变、
    只提交证据或治理报告不变。

    排除面缺省按**被测目录**仓库根的默认值读取（design D2；读不到走
    `FINGERPRINT_EXCLUDES` 兜底），显式传参可覆盖（测试注入）。

    返回 64 位十六进制串；目录不是 git 仓库或 HEAD 不存在时返回 None（由判定层阻断）。
    """
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), "ls-tree", "-r", "--full-tree", ref],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    if excludes is _UNSET:
        excludes = load_fingerprint_excludes(dirpath) or FINGERPRINT_EXCLUDES
    excludes = tuple(excludes or ())
    lines = []
    for line in proc.stdout.splitlines():
        path = line.split("\t", 1)[1] if "\t" in line else ""
        # 按路径段匹配：排除段（FINGERPRINT_EXCLUDES）作为任一段出现即排除
        if any(e in path.split("/") for e in excludes):
            continue
        lines.append(line)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def fingerprint_scheme(excludes=None, algo="sha256-ls-tree-v1"):
    """指纹口径标识：算法 id + 规范化排除面 -> 12 位哈希（design D1）。

    口径变化（改排除段或改算法）自动产生新 scheme，不依赖人工版本常量；
    入口证据写入与门禁判定 [必须] 共用本函数（漂移会使全部存量证据不可比）。
    """
    excludes = tuple(excludes if excludes is not None else FINGERPRINT_EXCLUDES)
    canonical = json.dumps(
        {"algo": algo, "excludes": sorted(excludes)},
        ensure_ascii=False, separators=(",", ":"), sort_keys=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def compare_evidence_fingerprint(data, expected_fingerprint, expected_scheme):
    """证据指纹三态比较（design D2）：返回 (state, reason)。

    state ∈ comparable / incomparable / missing / stale（第三态是诊断增量，
    不改变 pass/fail 语义）：
      comparable   -- 口径与指纹都一致；
      incomparable -- 口径不同（reason 必含双方口径与指纹前缀）；[禁止] 记「未执行」；
      missing      -- 证据未记录口径或未记录指纹（旧件，无法证明可比）；
      stale        -- 口径一致但指纹不同（证据过期）。
    reason 仅在非 comparable 时非空。
    """
    if expected_fingerprint is None:
        return "stale", "无法计算被测代码指纹（目录不是 git 仓库），无法判定证据是否对应当前代码"
    if not isinstance(data, dict):
        return "missing", "证据格式无效（顶层不是对象）"
    evidence_fp = str(data.get("code_fingerprint") or "")
    evidence_scheme = str(data.get("fingerprint_scheme") or "")
    if not evidence_fp:
        return "missing", "证据未记录代码指纹，视同未执行"
    if not evidence_scheme:
        return "missing", "证据未记录口径（fingerprint_scheme），无法证明可比——视同未取证（重跑即愈）"
    if expected_scheme and evidence_scheme != expected_scheme:
        return "incomparable", (
            f"证据口径不可比：证据 scheme={evidence_scheme}（fp 前 7 位 {evidence_fp[:7]}）"
            f" / 当前 scheme={expected_scheme}（fp 前 7 位 {expected_fingerprint[:7]}）"
            "——[必须] 用当前口径重取证据"
        )
    if evidence_fp != expected_fingerprint:
        return "stale", "代码指纹与当前代码不一致（证据已过期，视同未执行）"
    return "comparable", None


def engine_self_check(dirpath=None, engine_path=None, ref="HEAD"):
    """判定器自身是否与 ref 一致（design D4）：返回 (ok, reason)。

    只校判定器**自身文件**，不校全仓（开发期动其它文件不应致红）。仅当被判定目录与
    判定器同处一个 git 仓库时校验；被判定目录非 git（tmp 测试面 / 未安装环境）或
    跨仓库 -> fail-open 不阻断。比较前统一换行，避免 CRLF 噪声制造假红。
    """
    path = Path(engine_path) if engine_path else Path(__file__)
    path = path.resolve()
    target = Path(dirpath).resolve() if dirpath is not None else path.parent

    def _toplevel(where):
        proc = subprocess.run(
            ["git", "-C", str(where), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if proc.returncode != 0:
            return None
        out = proc.stdout.strip()
        return Path(out).resolve() if out else None

    target_root = _toplevel(target)
    if target_root is None:
        return True, None
    engine_root = _toplevel(path.parent)
    if engine_root is None or engine_root != target_root:
        return True, None
    try:
        rel = path.relative_to(target_root).as_posix()
    except ValueError:
        return True, None
    proc = subprocess.run(
        ["git", "-C", str(target_root), "show", f"{ref}:{rel}"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        return False, f"判定器不在 {ref} 中（{rel}），无法审计判定身份"
    try:
        current = path.read_bytes().decode("utf-8")
    except OSError as exc:
        return False, f"读不到判定器自身文件（{exc}）"

    def norm(text):
        return text.replace("\r\n", "\n").replace("\r", "\n")

    if norm(proc.stdout) != norm(current):
        return False, (
            "判定器与 HEAD 不一致（工作区内容 ≠ HEAD blob）——"
            "[必须] 先提交判定器改动再判定，或复核该未提交改动的判决影响"
        )
    return True, None


def bootstrap_state(dirpath, review_base="master"):
    """gate-changing change 的 bootstrap 触发判定（design D3）。

    本轮 diff（merge-base(review_base, HEAD)..HEAD ∪ 未提交 / 未跟踪）是否触碰
    门禁规则文件集。返回 `{"required", "touched", "reason"}`：
    `required=True` 表示本 change 改动门禁规则本身，需按分支口径判一次 +
    双指纹留痕 + 合并后 master 侧复核；git 不可用 / diff 失败 -> `required=False`
    并给 `reason`（不阻断，由调用方记 note；fail-open 以避免非 git 环境误阻断）。
    """
    dirpath = Path(dirpath)
    mb = _git_ok(dirpath, ["merge-base", review_base, "HEAD"])
    if mb is None:
        return {"required": False, "touched": [],
                "reason": f"git merge-base {review_base} 不可用：bootstrap 触发面未判（不阻断）"}
    diff = _git_ok(dirpath, ["diff", "--name-only", "--no-renames", f"{mb.strip()}..HEAD"])
    if diff is None:
        return {"required": False, "touched": [],
                "reason": "git diff 失败：bootstrap 触发面未判（不阻断）"}
    files = diff.splitlines()
    status = _status_paths(dirpath)
    if status:
        files.extend(status)
    norm = {f.replace("\\", "/").strip() for f in files if f and f.strip()}
    touched = sorted(path for path in norm if path in BOOTSTRAP_RULE_FILES)
    return {"required": bool(touched), "touched": touched, "reason": None}


def feat_dir_of(branch):
    """分支 → 迭代目录后缀（`<feat_dir>`）：剥 `feature/` 前缀、余斜杠转连字符。

    纯组织标签（`feature/a/b` 与 `feature/a-b` 会撞同一个派生名），故 [必须] 用
    迭代 `README.md` 页脚的全 ref 确认身份（AGENTS-docs.md §1.8）。
    """
    ref = (branch or "").strip()
    prefix = "feature/"
    if ref.startswith(prefix):
        ref = ref[len(prefix):]
    return ref.replace("/", "-")


def read_iter_footer(iter_dir):
    """读迭代 `README.md` 页脚身份锚；返回 (branch, batch)，缺失项为 None。"""
    readme = Path(iter_dir) / "README.md"
    if not readme.is_file():
        return None, None
    try:
        text = readme.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None, None
    m_ref = RE_FOOTER_BRANCH.search(text)
    m_batch = RE_FOOTER_BATCH.search(text)
    return (m_ref.group(1) if m_ref else None,
            m_batch.group(1) if m_batch else None)


def read_iter_form_at(dirpath, iteration, ref="HEAD"):
    """按 ref 读迭代 README 页脚 `**形态**` 声明（design D5）。

    与工作树直读同口径：`ref` 非 HEAD 时从该 ref 的树读（`_read_at`），避免
    「同一分支两种读法结论不同」。
    """
    text = _read_at(dirpath, f"dev-notes/feature/{iteration}/README.md", ref)
    if not text:
        return None
    return layout.parse_form_declaration(text)


def read_iter_form(dirpath, iteration):
    """读迭代 README 页脚 `**形态**` 声明；返回声明值，未声明 / 文件缺失为 None。

    兼容包装：等价 `read_iter_form_at(..., ref="HEAD")`。
    """
    return read_iter_form_at(dirpath, iteration, ref="HEAD")


# ---- 程序面路径集（门禁：改动性质判定 / 纯文档豁免；单一权威 = norms/agents-defaults.yaml 的 gate.paths）----
# `_GATE_PATHS_FALLBACK` 是声明面缺文件 / 缺段 / 解析失败时的内置兜底**同值**（分叉即单测红）。
# 口径：两集合 [必须] 无交集；未登记路径一律视为程序面（fail-closed，最坏多跑一轮而非漏测）。
_GATE_PATHS_FALLBACK = {
    "program": ("skills/", "norms/", "cli/", "deploy/", "scripts/", "AGENTS.md"),
    "non_program": ("docs/", "articles/", "dev-notes/", "openspec/"),
}

# 行为载体：程序面目录内的 markdown 改动由 AI 复核语义影响（纯措辞级 / 行为变更），
# 引擎不自行判断，只标 `ambiguous`（缺省照旧全跑）。
BEHAVIOR_SURFACE_SUFFIX = ".md"


def load_gate_paths(root):
    """读 `<root>/norms/agents-defaults.yaml` 的 `gate.paths`（极简解析，`load_fingerprint_excludes` 先例）。

    返回 `{"program": tuple, "non_program": tuple}`；文件 / 段 / 两列表任一缺失或解析异常返回 None
    （调用方走 `_GATE_PATHS_FALLBACK` 内置兜底）。
    """
    path = Path(root) / _DEFAULTS_REL
    if not path.is_file():
        return None
    try:
        in_gate = False
        in_paths = False
        current = None
        program: list[str] = []
        non_program: list[str] = []
        for raw in path.read_text(encoding="utf-8").splitlines():
            stripped = raw.strip()
            if in_paths and stripped and not raw[:1].isspace():
                break  # 离开 gate.paths 段（下一个顶层键）
            if not in_gate:
                if raw.startswith("gate:"):
                    in_gate = True
                continue
            if not in_paths:
                if stripped == "paths:":
                    in_paths = True
                continue
            head = stripped.split("#", 1)[0].strip()
            if head in ("program:", "non_program:"):
                current = "program" if head == "program:" else "non_program"
                continue
            if stripped.startswith("- ") and current is not None:
                item = stripped[2:].split("#", 1)[0].strip().strip("'\"").strip()
                if item:
                    (program if current == "program" else non_program).append(item)
                continue
            if stripped and not stripped.startswith("#"):
                break  # 列表结束
        return {"program": tuple(program), "non_program": tuple(non_program)}
    except (OSError, UnicodeDecodeError):
        return None


def _resolve_repo_root(anchor):
    """按**仓库根**解析默认值文件位置（薄委托 `repo_root.resolve`，单份实现）。

    [禁止] 按模块位置推根（`parents[2]`）：分发副本位于 `<repo>/.dsh/skills/_shared/`，
    会解析到 `.dsh/`、读不到 `norms/agents-defaults.yaml`（F-173 同族缺陷）。
    次序：`git rev-parse --show-toplevel` -> 沿父链找含 `norms/agents-defaults.yaml` 的目录；
    两途皆不可得返回 None（调用方走内置兜底）。
    """
    return repo_root.resolve(anchor)


def gate_paths_for(dirpath, root=None):
    """取本次判定用的 `(program, non_program, judged_by, problem)`。

    `problem` 非空 = 声明面不可用（两集合交集非空 / 缺一列表），调用方按 `undetermined` 处置。
    """
    base = Path(root) if root is not None else _resolve_repo_root(dirpath)
    data = load_gate_paths(base) if base is not None else None
    if data is None:
        return (
            _GATE_PATHS_FALLBACK["program"],
            _GATE_PATHS_FALLBACK["non_program"],
            "fallback",
            "",
        )
    program, non_program = data["program"], data["non_program"]
    if not program or not non_program:
        return program, non_program, "declaration", "gate.paths 缺 program 或 non_program 列表"
    overlap = set(program) & set(non_program)
    if overlap:
        return program, non_program, "declaration", (
            "gate.paths 两集合交集非空：" + ", ".join(sorted(overlap))
        )
    return program, non_program, "declaration", ""


def _classify_path(path, program, non_program):
    """单路径归类：`non_program` / `behavior_surface`（程序面内 markdown）/ `program`（含未登记，fail-closed）。"""
    p = str(path).replace("\\", "/")
    if any(p.startswith(prefix) for prefix in non_program):
        return "non_program"
    if any(p.startswith(prefix) for prefix in program):
        return "behavior_surface" if p.endswith(BEHAVIOR_SURFACE_SUFFIX) else "program"
    return "program"


def _stray_collector():
    """取散落件判据的**唯一实现**（`skills/_shared/tests/check_stray_files.py`）。

    延迟导入：判据正文（`EXCLUDED_PREFIXES` / 只判 `??`）只在彼处维护，
    本模块只消费 `collect_stray_files`，[禁止] 复制判据。
    """
    tests_dir = Path(__file__).resolve().parent / "tests"
    if str(tests_dir) not in sys.path:
        sys.path.insert(0, str(tests_dir))
    import check_stray_files  # noqa: E402  （判据唯一实现）
    return check_stray_files.collect_stray_files


def stray_files_state(dirpath):
    """散落未跟踪件判定（§5.2 事前义务；见 `norms/core/AGENTS-project.md` §5.2）。

    三态：`ok` / `violation` / `undetermined`。`undetermined`（非 git 目录 / 判据模块不可导入）
    只记 `notes`、不改 `allowed`——「检查不了」不等于「已污染」，与 git 读取失败的降级口径同族。
    执行腿分档：本判定**不删除任何件**（删除须经 `safety-redlines.md` §三 授权通道）。
    """
    out = {"state": "ok", "paths": [], "judged_by": "check_stray_files", "reason": ""}
    try:
        stray = _stray_collector()(Path(dirpath))
    except Exception as error:  # noqa: BLE001  （判据不可得即降级，不吞掉其它面）
        out["state"] = "undetermined"
        out["reason"] = f"散落件判定不可得：{error}"
        return out
    if stray:
        out["state"] = "violation"
        out["paths"] = sorted(stray)
        out["reason"] = f"未跟踪散落件 {len(stray)} 件（不在 temp/ 或受管面）"
    return out


# 入口资格判定（design D1-D4）：三结局全是一等结局（非豁免），fail-closed 默认走原闭环
ELIGIBILITY_STATES = ("eligible", "evidence-refresh", "no-closeout-object")
# 可减面：台账单写者件与归档移动不算实质增量（design D2）
_ELIGIBILITY_BOOKKEEPING = (
    "dev-notes/issues.md", "dev-notes/backlog.md", "dev-notes/milestones.md",
)
_ELIGIBILITY_BOOKKEEPING_PREFIX = ("openspec/changes/",)


def _remote_has_branch(dirpath, branch):
    """远端分支存在性：True / False / None（探测不可得：无 origin / 不可达）。"""
    if not branch:
        return None
    proc = subprocess.run(
        ["git", "-C", str(dirpath), "ls-remote", "--heads", "origin", f"refs/heads/{branch}"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        return None
    return bool(proc.stdout.strip())


def closeout_eligibility(dirpath, carried=(), review_base="master", branch=None, root=None):
    """收口入口资格判定（design D1-D4）。

    - `eligible`：携带 ≥1 活跃 change，或存在实质 diff（去非程序面 / 台账 / 归档移动后非空；
      判定面复用声明面 `gate.paths`，[禁止] 另存前缀清单）
    - `evidence-refresh`：diff 非空但全落证据 / 文书面（轻路径：同树重取证，不重走全层、T2 不重跑）
    - `no-closeout-object`：无提交、无未提交、远端无该分支（停在原地，载体交 tidy）

    **fail-closed 默认**：任一条件不可判（声明面矛盾 / git 不可读 / 远端探测不可得）
    -> `eligible`，[禁止] 判成不达标。
    """
    out = {"state": "eligible", "paths": [], "substantive": [], "carried": list(carried),
           "judged_by": "engine", "reason": ""}
    program, non_program, judged_by, problem = gate_paths_for(dirpath, root)
    out["judged_by"] = judged_by
    if problem:
        out["reason"] = problem + "——按 fail-closed 走原闭环"
        return out
    paths: list[str] = []
    mb = _git_ok(dirpath, ["merge-base", review_base, "HEAD"])
    if mb is None:
        out["reason"] = f"git merge-base {review_base} 不可得——按 fail-closed 走原闭环"
        return out
    diff = _git_ok(dirpath, ["diff", "--name-only", "--no-renames", f"{mb.strip()}..HEAD"])
    if diff is None:
        out["reason"] = "git diff 不可得——按 fail-closed 走原闭环"
        return out
    paths.extend(diff.splitlines())
    status = _status_paths(dirpath)
    if status is None:
        out["reason"] = "git status 不可得——按 fail-closed 走原闭环"
        return out
    paths.extend(status)
    out["paths"] = sorted({p.replace("\\", "/") for p in paths if p.strip()})
    substantive: list[str] = []
    for p in out["paths"]:
        if p in _ELIGIBILITY_BOOKKEEPING or any(
            p.startswith(x) for x in _ELIGIBILITY_BOOKKEEPING_PREFIX
        ):
            continue
        if _classify_path(p, program, non_program) != "non_program":
            substantive.append(p)
    out["substantive"] = substantive
    # 台账写产物 [禁止] 经 feature 分支承载（design D5）：出现即冲突，由 judge 记阻断
    conflicts = [p for p in out["paths"] if p in _ELIGIBILITY_BOOKKEEPING]
    out["ledger_conflict"] = conflicts
    if conflicts:
        out["reason"] = (
            "台账写产物经 feature 分支承载（应在 master 侧独立提交）：" + ", ".join(conflicts)
        )
        return out
    if carried:
        out["reason"] = f"携带 {len(carried)} 个活跃 change"
        return out
    if substantive:
        out["reason"] = "存在实质 diff：" + ", ".join(substantive[:5])
        return out
    if out["paths"]:
        out["state"] = "evidence-refresh"
        out["reason"] = "diff 全落证据 / 文书面（轻路径：同树重取证，不重走全层）"
        return out
    remote = _remote_has_branch(dirpath, branch)
    if remote is None:
        out["reason"] = "远端分支探测不可得（无 origin / 不可达）——按 fail-closed 走原闭环"
        return out
    if not remote:
        out["state"] = "no-closeout-object"
        out["reason"] = "空载体：无提交、无未提交、远端无该分支（载体交 tidy）"
        return out
    out["reason"] = "远端存在该分支（有已推送内容）"
    return out


def program_surface_state(dirpath, review_base="master", root=None):
    """改动性质判定四态（判据 `skills/_shared/references/gate-rubric.md` §三 `program_surface`）。

    路径集 = `merge-base(review_base, HEAD)..HEAD` ∪ 未提交（含未跟踪，文件级展开）。

    - `program`      命中程序面（含未登记路径）-> 照旧全跑
    - `non_program`  全部落非程序面 -> 可短路（`not_applicable`）
    - `ambiguous`    仅行为载体（程序面内 `.md`）改动 -> 交 AI 复核语义影响，缺省照旧全跑
    - `undetermined` 声明面矛盾 / git 不可复核 -> 照旧全跑（fail-closed）

    返回 dict：`{state, paths, behavior_surfaces, judged_by, reason}`；`judged_by` ∈ `declaration` / `fallback`。
    """
    dirpath = Path(dirpath)
    program, non_program, judged_by, problem = gate_paths_for(dirpath, root)
    out = {"state": "undetermined", "paths": [], "behavior_surfaces": [],
           "judged_by": judged_by, "reason": ""}
    if problem:
        out["reason"] = problem
        return out
    mb = _git_ok(dirpath, ["merge-base", review_base, "HEAD"])
    if mb is None:
        out["reason"] = (
            f"git merge-base {review_base} 不可用（base 分支不存在或目录不是 git 仓库）——从严全跑"
        )
        return out
    diff = _git_ok(dirpath, ["diff", "--name-only", "--no-renames", f"{mb.strip()}..HEAD"])
    if diff is None:
        out["reason"] = "git diff 失败——从严全跑"
        return out
    files = list(diff.splitlines())
    status = _status_paths(dirpath)
    if status is None:
        out["reason"] = "git status 失败——从严全跑"
        return out
    files.extend(status)
    paths = sorted({f.replace("\\", "/") for f in files if f.strip()})
    out["paths"] = paths
    if not paths:
        out["state"] = "non_program"
        out["reason"] = "本轮无改动路径"
        return out
    kinds = {_classify_path(p, program, non_program) for p in paths}
    if "program" in kinds:
        out["state"] = "program"
        out["reason"] = "命中程序面（含未登记路径，fail-closed）"
    elif "behavior_surface" in kinds:
        out["state"] = "ambiguous"
        out["behavior_surfaces"] = sorted(
            p for p in paths if _classify_path(p, program, non_program) == "behavior_surface"
        )
        out["reason"] = "仅行为载体（程序面内 .md）改动：需 AI 复核语义影响，缺省照旧全跑"
    else:
        out["state"] = "non_program"
    return out

# 门禁规则文件集（design D3）：改动这些文件即 gate-changing change，需 bootstrap 通道
BOOTSTRAP_RULE_FILES = (
    "skills/_shared/worktree_merge_check.py",
    "skills/_shared/references/evidence-contract.md",
    "skills/_shared/references/gate-rubric.md",
    "skills/aind-feature-qualify/references/verify-standards.md",
)


def _git_ok(dirpath, args):
    """跑只读 git 命令；成功返回 stdout，失败（非 0 / 不可执行）返回 None。"""
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except OSError:
        return None
    return proc.stdout if proc.returncode == 0 else None


def _status_paths(dirpath):
    """未提交变更（含未跟踪）的路径清单；git 失败返回 None。

    porcelain v1 逐行解析：重命名行取箭头两侧路径（删旧增新都算本轮改动）；
    `--untracked-files=all` 展开未跟踪目录到文件级（默认会把整个未跟踪目录折叠成一行）。
    """
    out = _git_ok(dirpath, ["status", "--porcelain", "--untracked-files=all"])
    if out is None:
        return None
    paths = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        entry = line[3:].strip()
        if " -> " in entry:
            old, _, new = entry.partition(" -> ")
            paths.extend([_unquote(old), _unquote(new)])
        else:
            paths.append(_unquote(entry))
    return [p for p in paths if p]


def _unquote(path):
    """剥 git 输出的引号包裹（含转义的非常规路径按原样保留主体）。"""
    p = path.strip()
    if len(p) >= 2 and p[0] == '"' and p[-1] == '"':
        return p[1:-1]
    return p


def _in_non_program(path, non_program):
    """路径是否落在非程序面名单内（前缀匹配；git 输出恒为正斜杠）。"""
    p = str(path).replace("\\", "/")
    return any(p.startswith(prefix) for prefix in non_program)


def pure_doc_review(dirpath, review_base="master"):
    """纯文档豁免机械复核：本轮 diff ⊆ 声明面的非程序面名单（AGENTS-docs.md §1.8）。

    本轮 diff = merge-base(review_base, HEAD)..HEAD 变更文件（含重命名两侧）∪
    未提交变更（含未跟踪）。git 不可用 / review_base 不存在 / merge-base 失败 ->
    复核失败（fail-closed：声明了豁免但复核不了，从严阻断）。

    返回 (violations, reason)：violations 为空且 reason 为空 = 复核通过；
    否则 violations = 白名单外路径全量清单（排序去重），
    reason 为不可复核原因（两者不同时出现）。
    """
    dirpath = Path(dirpath)
    files = []
    mb = _git_ok(dirpath, ["merge-base", review_base, "HEAD"])
    if mb is None:
        return [], (
            f"无法复核纯文档声明：git merge-base {review_base} 失败"
            "（base 分支不存在或目录不是 git 仓库）——从严阻断"
        )
    base_sha = mb.strip()
    diff = _git_ok(dirpath, ["diff", "--name-only", "--no-renames", f"{base_sha}..HEAD"])
    if diff is None:
        return [], "无法复核纯文档声明：git diff 失败——从严阻断"
    files.extend(diff.splitlines())
    status = _status_paths(dirpath)
    if status is None:
        return [], "无法复核纯文档声明：git status 失败——从严阻断"
    files.extend(status)
    _program, non_program, _judged_by, problem = gate_paths_for(dirpath)
    if problem:
        return [], f"无法复核纯文档声明：{problem}——从严阻断"
    bad = sorted({
        f.replace("\\", "/") for f in files
        if f.strip() and not _in_non_program(f, non_program)
    })
    return bad, ""


def resolve_iteration(dirpath, branch):
    """按分支解析迭代目录（AGENTS-docs.md §1.8 身份规则）。

    次序：目录名后缀 `<YYYY.MM.DD>-<feat_dir>` 快路径 -> 身份确认（页脚权威，目录名只是投影）：
    先按页脚 `**分支**`（全 ref）比对；页脚无该行（声明制形态，A1 已删该锚）时，
    唯一候选且含 `**change 清单**` 声明即放行（口径同入口 `deploy.sh` 的 `iter_dir`）。

    身份链只认 `feature/<迭代>` 全 ref：裸 `<迭代>`（无前缀）→ `missing`
    （AGENTS-workbench.md §六 分支兜底；DSH 建树后必须补 `git switch -c feature/<change>`）。

    四态（fail-closed 由调用方处理）：
      ok        -- 唯一命中（页脚与分支一致）；`dir` 为目录路径
      missing   -- 没有任何后缀匹配的迭代目录
      ambiguous -- 多个候选且页脚无法消歧（同名跨批次 / 多份都声明同一分支）
      mismatch  -- 唯一候选但页脚缺失或声明的分支不同（`feature/a/b` 不混 `feature/a-b`）

    返回 dict：{status, dir, branch, reason}。
    """
    dirpath = Path(dirpath)
    if not (branch or "").strip().startswith("feature/"):
        return {"status": "missing", "dir": None, "branch": branch,
                "reason": f"分支 {branch} 缺少 feature/ 前缀（身份链只认 feature/<迭代>）"}
    feat = feat_dir_of(branch)
    if not feat:
        return {"status": "missing", "dir": None, "branch": branch,
                "reason": "分支为空，无法解析迭代目录"}
    base = layout.iter_base_dir(dirpath)
    if not base.is_dir():
        return {"status": "missing", "dir": None, "branch": branch,
                "reason": f"dev-notes/feature/ 不存在（分支 {branch}）"}
    cands = []
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        parts = layout.split_iter_dir(d.name)
        if parts and parts[1] == feat:
            cands.append(d)
    if not cands:
        return {"status": "missing", "dir": None, "branch": branch,
                "reason": f"未找到 dev-notes/feature/<YYYY.MM.DD>-{feat}/（分支 {branch}）"}
    footers = {d: read_iter_footer(d) for d in cands}
    matched = [d for d, (ref, _) in footers.items() if ref == branch]
    if len(matched) == 1:
        return {"status": "ok", "dir": str(matched[0]), "branch": branch,
                "reason": f"迭代目录 {matched[0].name} 页脚确认分支 {branch}"}
    if len(matched) > 1:
        names = " / ".join(d.name for d in matched)
        return {"status": "ambiguous", "dir": None, "branch": branch,
                "reason": f"多个迭代目录页脚都声明分支 {branch}：{names}（请删重后重试）"}
    if len(cands) == 1:
        d = cands[0]
        ref, _ = footers[d]
        if ref is None:
            # 声明制形态：页脚无 `**分支**` 行（A1 已删该锚）时，目录名唯一命中即放行
            # （与入口 `deploy.sh` 的 `iter_dir` 同口径；身份由 `**批次**` + `**change 清单**` 承载）
            batch, changes, has_changes, _err = read_iter_declaration(d)
            if has_changes:
                return {"status": "ok", "dir": str(d), "branch": branch,
                        "reason": (f"迭代目录 {d.name} 声明制形态确认（页脚无 **分支**；"
                                   f"**批次** {batch}，change 清单 {len(changes)} 条）")}
            return {"status": "mismatch", "dir": str(d), "branch": branch,
                    "reason": (f"迭代目录 {d.name} 的 README.md 既缺页脚 **分支**（全 ref），"
                               "也无 **change 清单** 声明，无法确认身份")}
        return {"status": "mismatch", "dir": str(d), "branch": branch,
                "reason": f"迭代目录 {d.name} 页脚分支（{ref}）与当前分支（{branch}）不符"}
    names = " / ".join(d.name for d in cands)
    return {"status": "ambiguous", "dir": None, "branch": branch,
            "reason": f"多个候选迭代目录（{names}）且页脚均未声明分支 {branch}，无法消歧"}


def _current_branch(dirpath):
    """取目录的当前 git 分支全 ref；非 git / detached 返回空串（由判定层阻断）。"""
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except OSError:
        return ""
    if proc.returncode != 0:
        return ""
    ref = proc.stdout.strip()
    return "" if ref in ("", "HEAD") else ref


def plan_text_of(dirpath: Path, iteration=None) -> str:
    """读取迭代测试计划文本（`dev-notes/<迭代>/test-plan.md`）。

    只读该迭代目录内的固定文件——全仓收集会让任一迭代的计划改写其他迭代的判定。
    """
    if not iteration:
        return ""
    plan = Path(dirpath) / "dev-notes" / "feature" / iteration / "test-plan.md"
    if not plan.is_file():
        return ""
    try:
        return plan.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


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

    返回 (stances, reasons, error)：
      stances=dict、error=None -> {layer: "needed" | "not_needed"}（仅显式表态的层；
                                  not_needed 且 reason 为空已在解析时归一为 needed）
      reasons=dict            -> {layer: 该层 not_needed 的理由原文}（供声明面交叉判定，F-149）
      stances=None、error=str -> 表态段畸形（调用方 [必须] fail-closed）
    空文本 / 无表态段 -> ({}, {}, None)：全层视同 needed，由调用方装配。
    """
    stances = {}
    reasons = {}
    if not plan_text:
        return stances, reasons, None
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
                return None, None, f"测试计划表态段第 {i} 行：列表项仅支持 layer 键起头"
            layer = body[len("layer:"):].strip()
            if layer not in LAYERS:
                return None, None, f"测试计划表态段第 {i} 行：layer 取值非法（{layer!r}，仅 unit / systest / e2e）"
            if layer in raw:
                return None, None, f"测试计划表态段第 {i} 行：层 {layer} 重复表态"
            cur_layer = layer
            raw[layer] = {"stance": None, "reason": None}
            continue
        k, _, v = s.partition(":")
        k, v = k.strip(), v.strip()
        if k == "stance" and cur_layer is not None:
            if v not in STANCE_VALUES:
                return None, None, f"测试计划表态段第 {i} 行：stance 取值非法（{v!r}，仅 needed / not_needed）"
            raw[cur_layer]["stance"] = v
        elif k == "reason" and cur_layer is not None:
            raw[cur_layer]["reason"] = v
        else:
            return None, None, (
                f"测试计划表态段第 {i} 行：无法识别的行（仅 layer_stances / - layer: / stance: / reason:）"
            )
    if in_fence:
        return None, None, "测试计划表态段 fence 未闭合（```test-stances 缺收尾 ```）"
    if saw_fence:
        for layer, item in raw.items():
            if item["stance"] is None:
                return None, None, f"测试计划表态段：层 {layer} 缺 stance 取值（needed / not_needed）"
            # 空原因豁免无效（§1.3）：not_needed 的 reason [必须] 非空，空 / 缺失视同 needed
            if item["stance"] == "not_needed" and not (item["reason"] or "").strip():
                item["stance"] = "needed"
            stances[layer] = item["stance"]
            if item["stance"] == "not_needed":
                reasons[layer] = (item["reason"] or "").strip()
    return stances, reasons, None


# 表态理由的否定声明词（F-149）：只有理由声称「该层未被声明」时才与声明面比对；
# 「无对象 / 本轮无改动」等正当豁免理由不含这些词，不受影响。
RE_STANCE_ABSENCE_CLAIM = re.compile(r"未声明|未在声明面声明|not\s+declared", re.I)


def stance_declaration_conflict(layer, reason, units):
    """表态理由与声明面的机械矛盾判定（F-149）：返回冲突文案，None 表示不构成矛盾。

    三条同时成立才算矛盾：[必须] ①理由含否定声明词；②理由点到该层名（层名 ASCII，
    大小写不敏感）；③声明面确有单位负该层义务。只挡「可机械判的假事实」，
    不挡主观豁免理由（那由语义面 `waiver` 判）。
    """
    if layer == "e2e" or not reason or not units:
        return None
    text = str(reason)
    if not RE_STANCE_ABSENCE_CLAIM.search(text):
        return None
    if layer.lower() not in text.lower():
        return None
    obliged = _expected_units_for(layer, units)
    if not obliged:
        return None
    return (
        f"{layer}：表态理由与声明面矛盾——理由称「{text}」，而声明面 "
        f"{' / '.join(obliged)} 负该层义务（deploy/project.yaml）；"
        "改理由（引声明面结论或「人判」+ 依据）或删该表态"
    )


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

    schema 与形状禁令见 `AGENTS-deploy.md` §10.1；判定口径见 `./norms/flow/AGENTS-test-flow.md` §2.4。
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


def _evidence_roots(dirpath, iteration=None):
    """证据根清单（迭代内单路径），返回 [(base, prefix)]，prefix 恒为空串。

    迭代内布局：`dev-notes/feature/<迭代>/test-reports/latest/...`，证据直接挂在
    迭代目录的 `test-reports/` 下（AGENTS-test-flow.md §1.2）。根回落收容面
    （`dev-notes/test-reports/<收容批次>/`）已退役，不进门禁寻址；master 集成验证
    证据随 admit 档案袋落 `dev-notes/governance/<ts>/evidence/`，同样不进门禁扫描面。
    """
    dirpath = Path(dirpath)
    if not iteration:
        return []
    base = dirpath / "dev-notes" / "feature" / iteration / "test-reports"
    return [(base, "")] if base.is_dir() else []


def _scan_count(dirpath, iteration=None):
    """扫描的组织单元数：迭代内单证据根，计 1（无证据根为 0）。"""
    return len(_evidence_roots(dirpath, iteration))


def _check_evidence_paths(dirpath, name, iteration=None):
    """`latest/checks/<name>.json` 的全部候选（含扫描单元数），迭代内单证据根。

    与层证据同一寻址约定：目录名只是组织标签，判定只认文件内容（指纹 + rc）。
    """
    paths, scanned = [], 0
    for base, _prefix in _evidence_roots(dirpath, iteration):
        scanned += 1
        paths.append(base / "latest" / "checks" / f"{name}.json")
    return [p for p in paths if p.is_file()], scanned


def checks_status(dirpath, checks, expected_fingerprint, iteration=None, expected_scheme=None):
    """静态检查证据判定：返回 (per_check, reasons)。

    三态 + 新鲜度与层证据同构：rc=0 -> pass；rc≠0 -> fail；无证据 -> not_executed；
    指纹/口径与当前代码不符 -> stale（视同未执行）。四种非 pass 均进 `reasons`（阻断）。
    """
    per_check, reasons = {}, []
    for c in checks:
        name = c["name"]
        paths, scanned = _check_evidence_paths(dirpath, name, iteration)
        if not paths:
            per_check[name] = "not_executed"
            reasons.append(
                f"checks/{name}：已声明静态检查但无证据（视同未执行）——[必须] 在绑定的载体上"
                f"执行并落 dev-notes/feature/<迭代>/test-reports/latest/checks/{name}.json"
            )
            continue
        hit = None
        for p in paths:
            try:
                data = json.loads(p.read_text(encoding="utf-8-sig", errors="replace"))
            except (OSError, ValueError):
                continue
            state, _reason = compare_evidence_fingerprint(
                data, expected_fingerprint, expected_scheme)
            if state == "comparable":
                hit = data
                break
        if expected_fingerprint is None:
            per_check[name] = "stale"
            reasons.append(f"checks/{name}：无法计算被测代码指纹（目录不是 git 仓库），无法判定")
            continue
        if hit is None:
            per_check[name] = "stale"
            reasons.append(
                f"checks/{name}：证据代码指纹或口径与当前不一致（已扫描 {scanned} 个证据根目录），"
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
    """证据文件的组织标签（`evidence_source` 的可追溯性；不参与判定）。

    仅迭代内布局：`test-reports` 后一段是 `latest` -> 取前一段（迭代目录名
    `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/test-reports/latest/...`）；
    其他形态（根回落布局已退役）返回 None。
    """
    parts = Path(path).parts
    for i, part in enumerate(parts):
        if part != "test-reports":
            continue
        if i + 1 < len(parts) and parts[i + 1] == "latest":
            return parts[i - 1] if i > 0 else None
        return None
    return None


def _scan_dirs(dirpath: Path, iteration=None):
    """证据根清单（迭代内单路径，用于「已扫描 N 个」定位）。"""
    return [base for base, _prefix in _evidence_roots(dirpath, iteration)]


def resolve_evidence(dirpath, layer, unit, expected_fingerprint, iteration=None,
                     expected_scheme=None):
    """在迭代内 `test-reports/latest/**` 内按代码指纹 + 口径定位一份证据（模型 B）。

    只扫 `latest/`（当前面），不扫 `runs/`（历史留档）；e2e 恒项目一份，路径形态
    `latest/e2e/summary.json`，其余为 `latest/<层>/<单位>/summary.json`。
    命中集合按完整路径字符串排序取第一，使同一棵树的多命中结果确定。

    返回 (path, diag)：
      path -- 命中的证据路径；无命中为 None
      diag -- {"scanned": 扫过的组织单元数, "candidates": 候选份数,
               "unparseable": 无法解析的候选数, "mismatched": 不采信的候选数,
               "incomparable": 首个口径不可比的 (证据 scheme, 证据 fp) 或 None,
               "no_scheme": 未记录口径的候选数}
    """
    dirpath = Path(dirpath)
    suffix = ("latest/e2e/summary.json" if layer == "e2e"
              else f"latest/{layer}/{unit}/summary.json")
    candidates = []
    for base, _prefix in _evidence_roots(dirpath, iteration):
        candidates.extend(base.glob(suffix))
    candidates = sorted(candidates, key=lambda p: str(p).replace("\\", "/"))
    diag = {
        "scanned": len(_scan_dirs(dirpath, iteration)),
        "candidates": len(candidates),
        "unparseable": 0,
        "mismatched": 0,
        "incomparable": None,
        "no_scheme": 0,
    }
    if expected_fingerprint is None:
        return None, diag
    for path in candidates:
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
        except (OSError, ValueError):
            diag["unparseable"] += 1
            continue
        state, _reason = compare_evidence_fingerprint(data, expected_fingerprint, expected_scheme)
        if state == "comparable":
            return path, diag
        if state == "incomparable" and diag["incomparable"] is None:
            diag["incomparable"] = (
                str(data.get("fingerprint_scheme") or ""),
                str(data.get("code_fingerprint") or ""),
            )
        if state == "missing":
            diag["no_scheme"] += 1
        diag["mismatched"] += 1
    return None, diag


def _evidence_result(path: Path, expected_fingerprint, expected_carrier=None,
                     expected_scheme=None):
    """单份证据判定：返回 (status, reason)；status ∈ pass/fail/not_executed/stale。

    `expected_carrier` 为声明面 `test_units` 的执行载体（§10.1）：证据记录了
    `carrier` 且与声明不符 -> stale（跑的载体与声明不一致，证据过期范式，
    重跑即愈）；证据无 `carrier` 字段 -> 放行（存量兼容）；声明无 carrier
    （e2e / 退化单位）不对账。
    `expected_scheme` 为当前指纹口径（design D2）：口径不同 / 旧证据无口径 ->
    stale（不可比按 stale 阻断，理由由 `compare_evidence_fingerprint` 给出）。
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
    state, reason = compare_evidence_fingerprint(data, expected_fingerprint, expected_scheme)
    if state != "comparable":
        return "stale", reason
    return "pass", None


def _absent_reason(layer, unit, diag, expected_fingerprint, expected_scheme=None):
    """无可用证据时的可定位理由（含指纹前缀与扫描范围；口径不可比 / 未记录口径优先报）。"""
    where = f"{layer}/{unit}" if unit else layer
    if expected_fingerprint is None:
        return (
            f"{where} 证据无法定位：无法计算被测代码指纹（目录不是 git 仓库），"
            "无法判定证据是否对应当前代码"
        )
    incomparable = diag.get("incomparable")
    if incomparable:
        evidence_scheme, evidence_fp = incomparable
        return (
            f"{where} 证据口径不可比：证据 scheme={evidence_scheme}"
            f"（fp 前 7 位 {(evidence_fp or '')[:7]}）"
            f" / 当前 scheme={expected_scheme or ''}"
            f"（fp 前 7 位 {expected_fingerprint[:7]}）——[必须] 用当前口径重取证据"
            f"（已扫描 {diag.get('scanned', 0)} 个证据根目录）"
        )
    if diag.get("no_scheme"):
        return (
            f"{where} 证据未记录口径（fingerprint_scheme），无法证明可比"
            f"（已扫描 {diag.get('scanned', 0)} 个证据根目录）——视同未取证（重跑即愈）"
        )
    return (
        f"{where} 证据缺失（计划承诺未兑现）：未在迭代 test-reports 的 latest/ 内找到"
        f"代码指纹前 7 位为 {expected_fingerprint[:7]} 的证据"
        f"（已扫描 {diag.get('scanned', 0)} 个证据根目录）"
    )


def layer_status(dirpath, layer, expected_fingerprint, expected_units=None,
                 unit_carriers=None, iteration=None, expected_scheme=None):
    """单层判定：返回 (status, reasons, sources)。

    证据按 `code_fingerprint` + `fingerprint_scheme` 逐「层 × 被测单位」在迭代内
    `test-reports/latest/**` 内寻址（`resolve_evidence`）。计划激活的层：unit / systest
    逐**负义务被测单位**对账——该单位找不到可用证据而整层还有其他证据 -> fail
    （份数对账，fail-closed）；整层无任何可用证据 -> missing（不采信）。e2e 恒项目一份
    （expected_units / unit_carriers 不参与，e2e 无 carrier 声明不对账）。
    `unit_carriers` = {被测单位: carrier 声明}（§10.1），供证据 carrier
    一致性对账。`sources` = {层/单位: 组织标签}（e2e 键为 `e2e`）。
    """
    dirpath = Path(dirpath)
    if layer == "e2e":
        path, diag = resolve_evidence(dirpath, layer, None, expected_fingerprint, iteration,
                                      expected_scheme)
        if path is None:
            return ("missing",
                    [_absent_reason(layer, None, diag, expected_fingerprint, expected_scheme)],
                    {})
        status, reason = _evidence_result(path, expected_fingerprint, None, expected_scheme)
        reasons = [] if status == "pass" else [f"e2e：{reason}"]
        return status, reasons, {"e2e": _feature_label(path)}

    sources = {}
    statuses = {}
    reasons = []
    pending = []  # [(unit, diag)]：该单位无可用证据
    for unit in expected_units or []:
        path, diag = resolve_evidence(dirpath, layer, unit, expected_fingerprint, iteration,
                                      expected_scheme)
        if path is None:
            pending.append((unit, diag))
            continue
        sources[f"{layer}/{unit}"] = _feature_label(path)
        status, reason = _evidence_result(path, expected_fingerprint,
                                          (unit_carriers or {}).get(unit), expected_scheme)
        statuses[unit] = status
        if status != "pass":
            reasons.append(f"{layer}/{unit}：{reason}")

    if not sources:
        # 整层无可用证据：候选不可解析优先报 fail（坏证据比缺证据更需修），
        # 其余（无候选 / 指纹不符 / 口径不可比）一律 missing（不采信）
        if any(d["unparseable"] for _, d in pending):
            return "fail", [f"{layer}：证据无法解析（summary.json 缺失或不是合法 JSON）"], {}
        unit, diag = (pending[0] if pending else (None, {"scanned": 0}))
        return ("missing",
                [_absent_reason(layer, unit, diag, expected_fingerprint, expected_scheme)],
                {})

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
    供 aind-feature-qualify 前置门禁与 aind-feature-admit 判定**读取**（只报数，不阻断；是否阻断由 SKILL 层人判）。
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


def task_categories(change_dir):
    """未完成任务的窗口 / 跨域分类（design D6）：显式标注优先，正文关键词兜底。

    返回 `{"window": [...], "cross_domain": [...]}`（均为未完成任务行原文）。
    显式标注 = 行尾 `<!-- window -->` / `<!-- cross-domain -->`；无标注时正文命中
    目标机 / 机器域关键词即判跨域。只分类未完成任务，已完成任务不参与。
    """
    tasks_file = Path(change_dir) / "tasks.md"
    window, cross = [], []
    if not tasks_file.is_file():
        return {"window": window, "cross_domain": cross}
    try:
        text = tasks_file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return {"window": window, "cross_domain": cross}
    for line in text.splitlines():
        head = line.strip()[:5].lower()
        if head not in ("- [ ]", "- [x]"):
            continue
        if head == "- [x]":
            continue
        desc = line.strip()
        if "<!-- window -->" in desc:
            window.append(desc)
        elif "<!-- cross-domain -->" in desc or any(
                key in desc for key in ("目标机", "101", "machines/", "provision")):
            cross.append(desc)
    return {"window": window, "cross_domain": cross}


def completeness_verdict(change_dir):
    """change 完整性判定（供 `aind-feature-qualify` 前置门禁消费）。

    在 `task_completeness` 的报数之上补 `verdict` / `reason`（**增量字段**，报数不变）：
      - `total == 0`（tasks.md 缺失或为空）-> `undecidable`：任务数不可信，
        [禁止] 表达为 complete（否则「零集恒真」会静默绕过门禁）；
      - 未完成项全为窗口内任务 -> `windowed`（放行，记「本轮窗口内闭环」，design D6）；
      - 存在跨域交接项 -> `cross-domain`（记 `not_executed` + 交接留痕，不阻断）；
      - 其余 `incomplete > 0` -> `incomplete`（列出未完成，交人判）；
      - 否则 -> `complete`。
    """
    tc = task_completeness(change_dir)
    cats = task_categories(change_dir)
    if tc["total"] <= 0:
        return {
            **tc,
            "verdict": "undecidable",
            "reason": "tasks.md 缺失或为空，任务数不可信（total 0）",
            "window": cats["window"],
            "cross_domain": cats["cross_domain"],
        }
    if tc["incomplete"] > 0:
        if cats["cross_domain"]:
            return {
                **tc,
                "verdict": "cross-domain",
                "reason": (
                    f"存在跨域交接任务（{len(cats['cross_domain'])} 条）——"
                    "记 not_executed + 交接留痕，不阻断"
                ),
                "window": cats["window"],
                "cross_domain": cats["cross_domain"],
            }
        if cats["window"] and len(cats["window"]) == tc["incomplete"]:
            return {
                **tc,
                "verdict": "windowed",
                "reason": "未完成项全为窗口内任务——放行，记「本轮窗口内闭环」",
                "window": cats["window"],
                "cross_domain": cats["cross_domain"],
            }
        return {
            **tc,
            "verdict": "incomplete",
            "reason": f"存在未完成任务（{tc['incomplete']}/{tc['total']}）",
            "window": cats["window"],
            "cross_domain": cats["cross_domain"],
        }
    return {
        **tc,
        "verdict": "complete",
        "reason": "全部任务完成",
        "window": cats["window"],
        "cross_domain": cats["cross_domain"],
    }




def _machine_pointer(dirpath):
    """读装配面机器指针（design D4）：工作树相对 `<宿主目录>/machines/active`，
    `#` 开头行整行忽略（注释行，指针含义自述），其余唯一非空行即机器名
    （文件格式权威 `./norms/flow/AGENTS-deploy.md` §九；change align-machine-active-format）。

    `<宿主目录>` 由 `declaration_root.detect()` 解析（`.opencode` / `.dsh` 中含
    `aindops.yaml`（旧名 andops.yaml 兼容）者；分裂 / 未安装 -> 机器指针降级为 null，不新增阻断）。
    指引字段 fail-open：缺失 / 畸形（空 / 全注释 / 多非空行）-> (None, note)——note
    并入 `notes`（非阻断提示，含格式修复指引），不参与判定、不新增任何阻断。
    机器指针唯一声明处即该文件（config 装配面声明）；目标项目未装配时重验执行者
    回落人工确认。
    """
    host_dir, _status = declaration_root.detect(dirpath)
    if host_dir is None:
        return None, "机器指针未声明（声明面根未解析：缺 aindops.yaml（旧名兼容）或声明面分裂）——reverify 指引降级为 null"
    path = Path(dirpath) / host_dir / "machines" / "active"
    try:
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None, f"机器指针未声明（{host_dir}/machines/active 缺失）——reverify 指引降级为 null"
    _fmt = "格式：`#` 开头行为注释行（整行忽略），其余 [必须] 唯一非空行即机器名"
    values = [ln.strip() for ln in raw.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not values:
        return None, f"机器指针畸形（{host_dir}/machines/active 为空或全注释）——{_fmt}——reverify 指引降级为 null"
    if len(values) > 1:
        return None, f"机器指针畸形（{host_dir}/machines/active 有 {len(values)} 个非空行）——{_fmt}——reverify 指引降级为 null"
    return values[0], None


# 机器取值声明面化信号（change add-machine-pinning-guard，design D2/D3）：机械只出
# 原始信号（条目 + dated 标注），「将来时指令 vs 过去时事实」的合规判定交
# aind-feature-assess（gate-rubric）；白名单豁免指针主题 change 与 dev-notes/ 路径；
# fail-open：独立字段，不进 reasons / notes、不改 allowed。
# 判据权威：./norms/flow/AGENTS-deploy.md §九「change 工件的机器取值口径（三态）」。
_RE_MACHINE_NUMBER = re.compile(r"\b[12]\d\d\b")
_RE_MACHINE_KEYWORD = re.compile(r"目标机|部署机|机器|host", re.IGNORECASE)
_RE_DATE_ANCHOR = re.compile(r"\d{4}-\d{2}-\d{2}")
_RE_POINTER_THEME = re.compile(r"machine|rebind|repoint", re.IGNORECASE)
_PIN_ARTIFACTS = ("proposal.md", "design.md", "tasks.md")
_RE_MACHINE_SCOPE = re.compile(r"^\s*machine_scope\s*:\s*([A-Za-z0-9_-]+)\s*$", re.M)
_SPECS_DIR = "openspec/specs"


def _list_at(dirpath, rel_dir, ref="HEAD"):
    """列出 `rel_dir` 下文件（仓库根相对路径）；ref 非工作树 HEAD 时用 ls-tree。"""
    if ref not in (None, "", "HEAD"):
        out = _git_ok(dirpath, ["ls-tree", "-r", "--name-only", str(ref), rel_dir]) or ""
        return [line.strip().replace("\\", "/") for line in out.splitlines() if line.strip()]
    root = Path(dirpath) / rel_dir
    if not root.is_dir():
        return []
    return [
        str(path.relative_to(dirpath)).replace("\\", "/")
        for path in sorted(root.rglob("*"))
        if path.is_file()
    ]


def _machine_scope_at(dirpath, change, ref="HEAD"):
    """读 change `.openspec.yaml` 的 `machine_scope` 声明值（缺省 None）。"""
    text = _read_at(dirpath, f"openspec/changes/{change}/.openspec.yaml", ref)
    if not text:
        return None
    match = _RE_MACHINE_SCOPE.search(text)
    return match.group(1).lower() if match else None


def _machine_pin_scan(text):
    """逐行扫机器取值信号：行内机器式数字 ∧ 机器关键词 -> 条目。"""
    hits = []
    for no, line in enumerate(text.splitlines(), start=1):
        if _RE_MACHINE_NUMBER.search(line) and _RE_MACHINE_KEYWORD.search(line):
            hits.append({
                "line": no,
                "text": line.strip(),
                "dated": bool(_RE_DATE_ANCHOR.search(line)),
            })
    return hits


def machine_pinning_findings(dirpath, carried, ref="HEAD"):
    """扫携带 change 工件与 `openspec/specs/**` 的机器取值疑似硬编码**信号**（advisory，非判定）。

    豁免顺序（change add-machine-pinning-guard / extend-machine-pin-scope）：
    ① `.openspec.yaml` 显式声明 `machine_scope: pointer`（`exempted_via` 记 `declaration`）
    ② change 名匹配指针主题正则（记 `name`，兜底、可复核）。
    工件清单由 change 目录枚举（限 proposal / design / tasks 命名）；specs 目录存在时
    扫描其 `*.md` 持久条目（`source: spec`）。行内机器式数字 ∧ 机器关键词 -> 条目，
    日期锚标注 `dated`（历史事实形态）。文件读不到 / 解析异常逐项跳过（fail-open）。
    返回 `{"items": [...], "exempted_changes": [...], "exempted_via": {...}}`。
    **条目不等于违规**——合规判定（将来时指令 / 过去时事实）由 aind-feature-assess 按规范口径语义判定。
    """
    items = []
    exempted = []
    exempted_via = {}
    for name in carried:
        scope = _machine_scope_at(dirpath, name, ref)
        if scope == "pointer":
            exempted.append(name)
            exempted_via[name] = "declaration"
            continue
        if _RE_POINTER_THEME.search(name):
            exempted.append(name)
            exempted_via[name] = "name"
            continue
        listed = [
            rel for rel in _list_at(dirpath, f"openspec/changes/{name}", ref)
            if Path(rel).name in _PIN_ARTIFACTS
        ]
        candidates = listed or [
            f"openspec/changes/{name}/{artifact}" for artifact in _PIN_ARTIFACTS
        ]
        for rel in candidates:
            try:
                text = _read_at(dirpath, rel, ref)
            except Exception:
                continue  # fail-open：单个工件读不出不拖垮信号面
            if not text:
                continue
            for hit in _machine_pin_scan(text):
                items.append({"change": name, "file": rel, "source": "change", **hit})
    for rel in _list_at(dirpath, _SPECS_DIR, ref):
        if not rel.endswith(".md"):
            continue
        try:
            text = _read_at(dirpath, rel, ref)
        except Exception:
            continue
        if not text:
            continue
        for hit in _machine_pin_scan(text):
            items.append({"change": "", "file": rel, "source": "spec", **hit})
    return {"items": items, "exempted_changes": exempted, "exempted_via": exempted_via}


def _master_ahead_commits(dirpath):
    """主干落后数（design D5）：`git rev-list --count HEAD..master`，经 `_git_ok`。

    informational——取不到（无 master ref / git 失败 / 输出非数字）为 None。
    用 HEAD 而非分支名：HEAD 即 `--dir` worktree 当前分支的提交尖（与 iteration_binding
    的 base 同源，本地 ref 避免网络耦合），分支名不可得 / 显式传入的假名不存在的
    场景仍能透出 behind 数——D5 意图正是消灭「主干落后」的手工转录漂移。
    """
    out = _git_ok(dirpath, ["rev-list", "--count", "HEAD..master"])
    if out is None:
        return None
    try:
        return int(out.strip())
    except ValueError:
        return None


def _expected_units_for(layer, units):
    """单层义务单位推导（design D3：reverify 投影与 G3 判定循环共用，杜绝两处推导矛盾）。

    e2e 恒项目一份（不依赖义务清单）-> None；声明面未声明 -> 退化单位；否则过滤负该层
    义务的单位（可能为空清单——计划激活但声明面无单位负义务，由判定循环报矛盾）。
    """
    if layer == "e2e":
        return None
    if units is None:
        return [DEGRADED_UNIT]
    return [u["name"] for u in units if layer in u["layers"]]


def _reverify_block(dirpath, branch, expected_fingerprint, needed_layers, notes):
    """组装 reverify 指引块（design D1/D2/D4/D5）：判定时刻的重验事实快照。

    只放「重跑所需事实」，不复制 reasons / per_layer（D6：拦点诊断唯一权威仍是
    reasons，避免双源）；机器指针降级 note 并入 notes（非阻断）。调用方 [必须] 仅在
    allowed=false 时挂入结果体（D2：pass 场景的重验指引是噪音且暗示误导）。
    """
    machine, mp_note = _machine_pointer(dirpath)
    if mp_note:
        notes.append(mp_note)
    return {
        "expected_fingerprint": expected_fingerprint,
        "needed_layers": needed_layers,
        "machine_pointer": machine,
        "master_ahead_commits": _master_ahead_commits(dirpath),
    }


def _engine_skeleton(doc_key):
    """读**执行引擎旁**的模板骨架（不读被判 worktree 内模板，AGENTS-docs.md §1.8）。

    返回 (skeleton, error)：error 非空即模板不可用作判据（fail-closed）。
    """
    try:
        text = layout.template_path(doc_key).read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        return None, f"读不到执行引擎旁模板 {layout.template_path(doc_key)}（{exc}）"
    return layout.parse_skeleton(text)


def docs_triad(dirpath, iteration, exempt=False, ref="HEAD"):
    """迭代三件套齐备检查（norms/core/AGENTS-docs.md §1.8，机械判据）。

    对迭代目录 `dev-notes/feature/<迭代>/` 逐一验证：
      - 三固定文件存在（`requirements.md` / `design.md` / `test-plan.md`）；
      - 结构 ⊇ **执行引擎旁**模板骨架的二级标题集合，且每个骨架小节去掉纯
        `<占位>` 行后非空（见 `dev_notes_layout.check_doc`）；
      - 互引可检：requirements 带 `R-<n>` 标识；test-plan 以该标识引用其覆盖的需求项
        （引用的标识 [必须] 存在于 requirements）。
    语义对齐（R 项 → 技术决策 → needed 层通过标准的链覆盖）不在此判——由门禁
    环节 AI 判定并留痕（§1.8）。

    `exempt=True`：纯文档豁免成立（页脚声明 + diff 复核通过，由调用方判定）->
    整体判 `exempt`（一等取值，非 ok 非 missing），三件套与测试计划义务整体豁免。

    返回 dict：
        requirements / design / test-plan -- ok | missing | unfilled | structure
                                            | unreadable | template-broken | exempt
        cross_refs                        -- ok | broken | exempt
        reasons[]                         -- 阻断明细（含补课路径），供门禁 reasons 直连
    任一非 ok / broken 即门禁 fail（fail-closed，无过渡期）。
    """
    if exempt:
        return {"requirements": "exempt", "design": "exempt", "test-plan": "exempt",
                "cross_refs": "exempt", "reasons": []}
    dirpath = Path(dirpath)
    result = {"requirements": "ok", "design": "ok", "test-plan": "ok",
              "cross_refs": "ok", "reasons": []}
    texts = {}
    for key, filename in TRIAD_FILES:
        rel = f"dev-notes/feature/{iteration}/{filename}"
        text = _read_at(dirpath, rel, ref)
        if text is None:
            result[key] = "missing"
            result["reasons"].append(
                f"三件套缺 {key}：{rel} 不存在"
                f"（补课落点 dev-notes/feature/<迭代名>/{filename}，判据见 AGENTS-docs.md §1.8）"
            )
            continue
        texts[key] = text
        skeleton, sk_err = _engine_skeleton(key)
        if sk_err:
            result[key] = "template-broken"
            result["reasons"].append(
                f"三件套 {key}：模板不可用作判据——{sk_err}（fail-closed）"
            )
            continue
        doc_reasons = layout.check_doc(text, skeleton, label=filename)
        if doc_reasons:
            structure_broken = any("缺少骨架小节" in r for r in doc_reasons)
            result[key] = "structure" if structure_broken else "unfilled"
            result["reasons"].extend(doc_reasons)
    missing_refs = []
    req_ids = sorted(set(RE_R_ITEM.findall(texts.get("requirements", ""))))
    tp_ids = sorted(set(RE_R_ITEM.findall(texts.get("test-plan", ""))))
    if texts.get("requirements") and not req_ids:
        missing_refs.append("requirements 需求清单缺 R-<n> 序号标识")
    if texts.get("test-plan"):
        if not tp_ids:
            missing_refs.append("test-plan 未以 R-<n> 标识引用其覆盖的需求项")
        else:
            unknown = [i for i in tp_ids if i not in req_ids]
            if unknown:
                missing_refs.append(f"test-plan 引用了 requirements 中不存在的需求项 {unknown}")
    if missing_refs:
        result["cross_refs"] = "broken"
        result["reasons"].append("三件套互引断裂：" + "；".join(missing_refs))
    if any(
        result[key] != "ok"
        for key in ("requirements", "design", "test-plan", "cross_refs")
    ):
        # 起草方式（F-77）：缺件时把「谁产出、怎么确认、何时重跑」写进同一条 reason，
        # 使执行者不必自己找生产者；三件齐备时不追加（避免「已齐备也提示缺件」）。
        result["reasons"].append(TRIAD_REMEDY_HINT)
    return result


def lifecycle_instance(dirpath, iterations):
    """C 实例表存在性与最小结构判定（契约 `lifecycle-object-contract.md` §四；F-161）。

    判据：本轮被触碰迭代的 `dev-notes/feature/<迭代>/lifecycle.json` [必须] 存在，
    且含 `iteration` / `branch` / `objects[]` 最小闭集。缺失 / 解析失败 / 结构非法
    均判 `violated` 并给可执行修复路径。

    分工（design D3）：本判定服务**门禁**（只看本轮迭代）；全仓审计面仍由
    `check_lifecycle_object_list.py` 承担（其「无实例 = 合法通过」语义不变，
    避免把 22+ 历史迭代误红）。历史迭代不在 `iterations` 内，不参与判定。
    """
    out = {"status": "ok", "iterations": {}, "reasons": []}
    for it in iterations or []:
        path = Path(dirpath) / "dev-notes" / "feature" / it / "lifecycle.json"
        if not path.is_file():
            out["iterations"][it] = "missing"
            out["reasons"].append(
                f"迭代 {it} 缺 C 实例表（dev-notes/feature/{it}/lifecycle.json；"
                "契约 §四 要求 qualify 创建）——[必须] 产出后重跑（F-161）"
            )
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            out["iterations"][it] = "broken"
            out["reasons"].append(f"迭代 {it} 的 lifecycle.json 解析失败：{exc}")
            continue
        missing = [k for k in ("iteration", "branch", "objects") if k not in data]
        if missing or not isinstance(data.get("objects"), list):
            out["iterations"][it] = "broken"
            out["reasons"].append(
                f"迭代 {it} 的 lifecycle.json 结构非法："
                f"{('缺键 ' + ' / '.join(missing)) if missing else 'objects 非数组'}"
            )
            continue
        out["iterations"][it] = "ok"
    if any(v != "ok" for v in out["iterations"].values()):
        out["status"] = "violated"
    return out


# T2 单分支轮可减面：非程序面之外，台账单写者件与归档移动同样不算被测面（design D4）。
_T2_ALLOWED_EXTRA = ("dev-notes/issues.md",)
_T2_ALLOWED_PREFIX = ("openspec/changes/",)


# 三件套内容指纹（design D5）：qualify 侧留痕、admit 侧对拍承继
TRIAD_FILE_NAMES = ("requirements.md", "design.md", "test-plan.md")


def triad_fingerprint(dirpath, iteration):
    """三件套三文件内容指纹（sha256，工作区版本）。

    返回 `{"files": {文件名: sha256}, "missing": [...], "state": "complete"|"incomplete"}`。
    """
    base = Path(dirpath) / "dev-notes" / "feature" / str(iteration)
    files: dict[str, str] = {}
    missing: list[str] = []
    for name in TRIAD_FILE_NAMES:
        try:
            files[name] = hashlib.sha256((base / name).read_bytes()).hexdigest()
        except OSError:
            missing.append(name)
    return {"files": files, "missing": missing,
            "state": "incomplete" if missing else "complete"}


def triad_inheritance(dirpath, iteration, expected=None):
    """三件套语义复判承继对拍（design D5）。

    `expected` = 准出报告 `triad_fingerprint` 节记录的 {文件名: sha256}。
    三文件全等 -> `inherited`（承继准出结论，仅复核机械面）；
    不等（删 / 改 / 换文件）-> `fresh`（全量复判，保留防「准出后删文档」窗口）。

    返回 `{state, computed, expected, reason}`；`state ∈ inherited | fresh | no-baseline | missing`。
    """
    computed = triad_fingerprint(dirpath, iteration)
    out = {"state": "no-baseline", "computed": computed["files"],
           "expected": dict(expected or {}), "reason": ""}
    if computed["state"] != "complete":
        out["state"] = "missing"
        out["reason"] = "三件套缺失：" + ", ".join(computed["missing"])
        return out
    exp = expected or {}
    if not all(k in exp for k in TRIAD_FILE_NAMES):
        out["reason"] = "准出报告未留痕完整指纹，无法承继"
        return out
    changed = [k for k in TRIAD_FILE_NAMES if exp[k] != computed["files"][k]]
    if changed:
        out["state"] = "fresh"
        out["reason"] = "三件套内容已变：" + ", ".join(changed) + "——全量复判"
        return out
    out["state"] = "inherited"
    out["reason"] = "三文件指纹相等（承继准出结论）"
    return out


def t2_short_circuit_state(dirpath, merged_objects=0, branch_ref=None,
                           expected_fingerprint=_UNSET, root=None):
    """T2 单分支轮同树短路判定（design D4；一等结局 `covered-by-qualify`，非 waiver）。

    三条件合取（任一不成立 -> `none`，照旧三层全跑）：
      1. 本轮合并对象数 == 1（多分支轮不短路）；
      2. `branch_ref..HEAD` 的 diff ⊆ 非程序面 ∪ `dev-notes/issues.md` ∪ `openspec/changes/`；
      3. 准出侧证据指纹与 master 侧重算指纹**相等**（两侧等式留痕）。

    返回 dict：`{state, branch_fp, master_fp, paths, reason}`；`state ∈ covered-by-qualify | none`。
    """
    out = {"state": "none", "branch_fp": None, "master_fp": None, "paths": [], "reason": ""}
    if merged_objects != 1:
        out["reason"] = f"本轮合并对象数 = {merged_objects}（仅单分支轮可短路）"
        return out
    if not branch_ref:
        out["reason"] = "未提供分支尖端 ref，无法判 diff 子集"
        return out
    if expected_fingerprint is _UNSET or expected_fingerprint is None:
        out["reason"] = "缺少准出侧证据指纹，无法留痕两侧等式"
        return out
    program, non_program, _judged_by, problem = gate_paths_for(dirpath, root)
    if problem:
        out["reason"] = problem
        return out
    diff = _git_ok(dirpath, ["diff", "--name-only", "--no-renames", f"{branch_ref}..HEAD"])
    if diff is None:
        out["reason"] = f"git diff {branch_ref}..HEAD 失败——从严全跑"
        return out
    paths = sorted({p.replace("\\", "/") for p in diff.splitlines() if p.strip()})
    out["paths"] = paths
    bad = []
    for p in paths:
        if p in _T2_ALLOWED_EXTRA or any(p.startswith(x) for x in _T2_ALLOWED_PREFIX):
            continue
        if _classify_path(p, program, non_program) != "non_program":
            bad.append(p)
    if bad:
        out["reason"] = "diff 含被测面路径：" + ", ".join(bad[:5])
        return out
    master_fp = code_fingerprint(dirpath)
    if not master_fp:
        out["reason"] = "master 侧代码指纹不可算（目录不是 git 仓库 / 排除面不可读）"
        return out
    out["master_fp"] = master_fp
    out["branch_fp"] = expected_fingerprint
    if master_fp != expected_fingerprint:
        out["reason"] = (
            f"两侧指纹不等（分支 {str(expected_fingerprint)[:7]} / master {master_fp[:7]}）——照旧全跑"
        )
        return out
    out["state"] = "covered-by-qualify"
    out["reason"] = "单分支轮 ∧ diff ⊆ 非被测面 ∧ 两侧指纹相等"
    return out


def judge(dirpath, iteration=None, branch=None, change_dir=None, expected_fingerprint=_UNSET,
          review_base="master", profile="delivery", ref="HEAD", expected_scheme=None,
          engine_check=True, t2_branch_ref=None, expected_triad_fingerprint=None):
    """门禁判定：迭代解析 -> 纯文档豁免判定 -> 计划表态 -> G3 测试完整性（计划是唯一通道）。

    `iteration` / `branch`：迭代目录由其解析（AGENTS-docs.md §1.8）——两者都不给时
    取 `dirpath` 的当前 git 分支；`branch` 缺省、`iteration` 显式给定时直接用
    `iteration`（测试 / 调试用，tmp 目录不是 git 仓库）。解析失败 -> fail-closed
    （reasons 记解析状态与原因，门禁阻断）。
    `change_dir` 给定时附带任务完整性**报数**（`task_completeness`；不据此阻断）。
    `expected_fingerprint` 给定时直接用于证据寻址与比对（测试注入）；默认按
    `code_fingerprint(dirpath)` 计算当前代码树指纹。`expected_scheme` 同理可注入
    指纹口径；缺省按 `fingerprint_scheme()` 现算（口径不可比即阻断，design D2）。
    `review_base` 仅用于纯文档豁免复核的 merge-base 侧（缺省 master）。

    `iteration` 用于定位迭代 `test-plan.md` 与三件套，并确定证据根（迭代内
    `test-reports/`，回落收容面已退役）；证据按代码指纹寻址。
    结果体含 `reverify` 重验指引块（design D1-D7）：仅 allowed=false 填充、
    allowed=true 为 null——四字段语义、判定时刻快照语义与「不参与判定、不是豁免
    通道」声明见模块 docstring「输出」段（机械契约唯一权威，双 skill 指针消费）。
    """
    dirpath = Path(dirpath)

    reasons = []
    notes = []  # 非阻断提示：不影响 allowed 判定（模块头输出契约）
    if engine_check:
        ok, engine_reason = engine_self_check(dirpath)
        if not ok:
            reasons.append(engine_reason)
    iteration_status = None
    iteration_reason = None
    if iteration is None:
        if branch is None:
            branch = _current_branch(dirpath)
        if branch:
            resolved = resolve_iteration(dirpath, branch)
        else:
            resolved = {"status": "missing", "dir": None, "branch": branch,
                        "reason": "无法取当前 git 分支（非 git 仓库 / detached HEAD）"}
        iteration_status = resolved["status"]
        if iteration_status == "ok":
            iteration = Path(resolved["dir"]).name
        else:
            iteration_reason = resolved["reason"]
            # 新模型（A1）：迭代身份由声明确定，不再要求分支反查成功；
            # 解析不到只记提示，结构违规由 iteration_binding（A1/A2）判定。
            notes.append(f"迭代未按分支解析（{iteration_status}）：{iteration_reason}——按声明判定")

    # change 任务完整性：只报数（`task_completeness`），不据此阻断——未完成任务交人判
    # （apply 没做完=停 / archive 阶段=放行；见 change compound-verdict-gates）
    task_comp = task_completeness(change_dir) if change_dir is not None else None

    # 分支绑定基数（AGENTS-workbench.md §六「幂等键与绑定判定」的机械面）：堆叠分支
    # fail-closed；纯文档豁免不覆盖本判定（豁免对象是三件套与测试义务，绑定属 git 结构面）。
    binding = iteration_binding(dirpath, review_base, profile, ref, iteration=iteration)
    reasons.extend(binding["reasons"])
    notes.extend(binding["notes"])

    # 纯文档豁免留痕（模块头输出契约）：解析失败路径未读到迭代 -> 未声明
    pure_doc = {"declared": None, "review": "not_declared", "violations": []}

    # 新模型（A1）：迭代由声明确定，可能**没有**迭代（多 change 分支 / 纯代码交付）。
    # 不再因“按分支解析不到迭代”早退——iteration 留空，由 docs_triad_multi 与
    # iteration_binding（A1/A2）各自记账或阻断。

    if expected_fingerprint is _UNSET:
        expected_fingerprint = code_fingerprint(dirpath, ref=ref)
    if expected_scheme is None:
        expected_scheme = fingerprint_scheme()

    # 纯文档豁免（声明制 + 机械复核，AGENTS-docs.md §1.8「纯文档迭代豁免」）：
    # 未声明 -> 从严（三件套与测试计划照旧）；声明「纯文档」-> 复核本轮 diff ⊆ 白名单；
    # 越界 / git 不可复核 / 取值未知 -> 阻断并按未豁免继续判定（豁免撤销，fail-closed）。
    declared = read_iter_form_at(dirpath, iteration, ref) if iteration else None
    pure_doc["declared"] = declared
    pure_doc_exempt = False
    if declared is not None:
        if declared != layout.FORM_PURE_DOC:
            pure_doc["review"] = "unknown_value"
            reasons.append(
                f"形态声明取值未知（**形态**：{declared}），不构成纯文档豁免——"
                "三件套与测试计划照旧从严"
            )
        else:
            violations, why = pure_doc_review(dirpath, review_base)
            if why:
                pure_doc["review"] = "failed"
                reasons.append(why)
            elif violations:
                pure_doc["review"] = "failed"
                pure_doc["violations"] = violations
                shown = ", ".join(violations[:10])
                more = f"（等 {len(violations)} 个）" if len(violations) > 10 else ""
                reasons.append(
                    "纯文档豁免复核未通过：本轮 diff 含白名单（docs/ articles/ dev-notes/）"
                    f"外路径 {shown}{more}——豁免撤销，三件套与测试计划照旧从严"
                )
            else:
                pure_doc["review"] = "passed"
                pure_doc_exempt = True
                notes.append(
                    "纯文档豁免成立：本轮 diff ⊆ docs/ articles/ dev-notes/，"
                    "三件套与测试计划豁免（G3 not_applicable）"
                )

    # 义务来源：声明面 `test_units`（AGENTS-test.md §1.1、AGENTS-deploy.md §10.1）。
    # 声明不可解析 -> fail-closed（激活层全 fail）；未声明 -> 退化单位（整项目一个）。
    units, tu_err = test_units_of(dirpath)
    unit_carriers = {u["name"]: u.get("carrier") for u in units} if units else {}
    tu_err_reported = False

    if pure_doc_exempt:
        # G3 整体不适用：无计划 / 表态 / 层证据判定，per_layer 记 not_applicable
        # （一等结局，非 missing）；静态检查照旧（声明驱动，独立于表态，§4.4）。
        per_layer = {layer: "not_applicable" for layer in LAYERS}
        evidence_source = {}
        needed_layers = {}  # 全层无测试义务（D3：纯文档豁免 -> needed_layers 全空）
        plan_text = ""
        triad = docs_triad(dirpath, iteration, exempt=True)
        lifecycle_inst = {"status": "exempt", "iterations": {}, "reasons": []}
    else:
        plan_text = plan_text_of(dirpath, iteration)
        # 计划机器读表态段三态解析（AGENTS-test.md §1.3）。表态段畸形 -> fail-closed
        # 全层 fail；无段 / 层缺失 / 无计划视同 needed（未表态 = 未豁免）。
        stances, stance_reasons, st_err = extract_declared_stances(plan_text)
        if st_err:
            stances = None
            reasons.append(st_err)
        plan_missing = not plan_text

        per_layer = {}
        evidence_source = {}
        needed_layers = {}  # 激活层 -> 义务单位（D3：复用判定循环现算 expected，不重算）
        for layer in LAYERS:
            if st_err:
                per_layer[layer] = "fail"
                continue
            if stances.get(layer, "needed") != "needed":
                per_layer[layer] = "skipped"
                # 表态理由与声明面交叉（F-149）：可机械判的矛盾即阻断；
                # 仅「声明面覆盖但计划豁免」时记 notes（不阻断，语义面留痕）。
                conflict = stance_declaration_conflict(
                    layer, stance_reasons.get(layer, ""), units
                )
                if conflict:
                    reasons.append(conflict)
                elif layer != "e2e" and not tu_err:
                    obliged = _expected_units_for(layer, units)
                    if obliged:
                        notes.append(
                            f"{layer}：声明面 {' / '.join(obliged)} 负该层义务，"
                            "计划标 not_needed——豁免需语义面留痕"
                            "（理由引声明面结论或「人判」+ 依据）"
                        )
                continue
            expected = _expected_units_for(layer, units)
            if tu_err and layer != "e2e":
                per_layer[layer] = "fail"
                needed_layers[layer] = []  # 激活但义务清单不可得（声明面畸形，修复见 reasons）
                reasons.append(f"{layer}：{tu_err}——fail-closed，份数对账无法进行")
                tu_err_reported = True
                continue
            if layer != "e2e" and not expected:
                needed_layers[layer] = expected  # 空清单：激活但声明面无单位负义务（如实投影）
                per_layer[layer] = "fail"
                reasons.append(
                    f"{layer}：计划激活该层，但 test_units 无单位负该层义务（声明面与计划矛盾）"
                )
                continue
            needed_layers[layer] = expected
            status, layer_reasons, layer_sources = layer_status(
                dirpath, layer, expected_fingerprint, expected, unit_carriers, iteration,
                expected_scheme
            )
            per_layer[layer] = status
            reasons.extend(layer_reasons)
            evidence_source.update(layer_sources)

        if st_err:
            # 表态段畸形（fail-closed 全层阻断）：指引面按全层视同 needed 投影（D3，
            # 与 fail-closed 同向），义务单位按声明面推导
            needed_layers = {layer: _expected_units_for(layer, units) for layer in LAYERS}

        if plan_missing:
            reasons.append("测试计划缺失（无机器读表态段），视同全部测试层需要（未表态 = 未豁免）")

        # 迭代三件套齐备（AGENTS-docs.md §1.8 机械判据）：任一缺/未填/结构不符/互引断裂
        # 即门禁 fail（fail-closed，无过渡期）；语义对齐由 AI 门禁层判定留痕。
        triad_iters = binding.get("iterations") or ([iteration] if iteration else [])
        triad = docs_triad_multi(dirpath, triad_iters, profile, review_base,
                                 exempt=_pure_doc_exempt_now(dirpath, iteration, review_base, ref),
                                 ref=ref)
        reasons.extend(triad["reasons"])
        lifecycle_inst = lifecycle_instance(dirpath, triad_iters)
        reasons.extend(lifecycle_inst["reasons"])

    # 静态检查（AGENTS-test-flow.md §2.4 / AGENTS-deploy.md §10.1）：声明驱动——键缺失只记
    # notes 不阻断（与 §1.1 的 test_units 退化同构）；声明之后证据缺失 / rc≠0 / 指纹不符
    # 均阻断。声明面损坏（畸形 / unit 引用不存在的单位）fail-closed。豁免不豁免静态
    # 检查——静态判定独立于测试表态（§4.4），纯文档迭代照常受声明约束。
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
            per_check, check_reasons = checks_status(dirpath, checks, expected_fingerprint,
                                                     iteration, expected_scheme)
            reasons.extend(check_reasons)

    if tu_err and not tu_err_reported:
        # 激活层未消费 tu_err（全层显式豁免 / 表态段畸形已另行 fail / 纯文档豁免）->
        # 声明面损坏仍须可见
        notes.append(
            f"声明面损坏（未阻断）：{tu_err}——unit / systest 无激活对账路径，"
            "e2e 不依赖义务清单；[建议] 修正 test_units 声明面"
        )

    # 机器取值声明面化信号（advisory，design D2/D3）：机械出原始信号，不进
    # reasons / notes、不改 allowed；合规判定交 aind-feature-assess（§九 三态口径）。
    machine_pinning = machine_pinning_findings(dirpath, binding["carried"], ref=ref)
    stray = stray_files_state(dirpath)
    if stray["state"] == "violation":
        notes.append(
            f"散落未跟踪件（§5.2）：{stray['reason']}——"
            + "、".join(stray["paths"][:5])
            + ("…" if len(stray["paths"]) > 5 else "")
            + "；处置 = git add 正式化 / 迁入 temp/ / 清理，[禁止] 检测面自行删除"
        )
    t2_short = t2_short_circuit_state(
        dirpath,
        merged_objects=len(binding["carried"]),
        branch_ref=t2_branch_ref,
        expected_fingerprint=(None if expected_fingerprint is _UNSET else expected_fingerprint),
    )
    triad_inherit = (
        triad_inheritance(dirpath, iteration, expected_triad_fingerprint)
        if iteration
        else {"state": "no-baseline", "computed": {}, "expected": {}, "reason": "迭代未解析"}
    )
    # 顺序不变量（design D6）：资格判定先于改动性质判定；资格非 eligible 时不计算后者
    eligibility = closeout_eligibility(
        dirpath, binding["carried"], review_base, branch=branch
    )
    if eligibility.get("ledger_conflict"):
        reasons.append(eligibility["reason"])
    if eligibility["state"] == "eligible":
        program_surface = program_surface_state(dirpath, review_base)
    else:
        program_surface = {
            "state": None, "paths": [], "behavior_surfaces": [], "judged_by": "skipped",
            "reason": f"资格判定为 {eligibility['state']}，不改动性质判定",
        }
    bootstrap = bootstrap_state(dirpath, review_base)

    allowed = len(reasons) == 0
    return {
        "allowed": allowed,
        "reasons": reasons,
        "notes": notes,
        "per_layer": per_layer,
        "per_check": per_check,
        "task_completeness": task_comp,
        "docs_triad": {k: v for k, v in triad.items() if k != "reasons"},
        "lifecycle_instance": lifecycle_inst,
        "iteration_binding": {k: v for k, v in binding.items() if k != "reasons"},
        "evidence_source": evidence_source,
        "plan_source": iteration if plan_text else None,
        "iteration": iteration,
        "iteration_status": iteration_status,
        "iteration_reason": iteration_reason,
        "pure_doc": pure_doc,
        # 改动性质判定四态（advisory 一阶：独立字段，[禁止] 直接改 allowed；
        # 短路消费点 = qualify / admit 标准，判据见 gate-rubric.md §三 program_surface）
        "program_surface": program_surface,
        # 入口资格判定（design D1-D4）：三结局均为一等结局；fail-closed 默认 eligible
        "eligibility": eligibility,
        # 散落未跟踪件判定（§5.2 事前义务）：判据唯一实现 = skills/_shared/tests/check_stray_files.py。
        # 一阶形态 = advisory（进 notes，不改 allowed）；阻断形态见 gate-rubric.md §一 的 stage 说明。
        "stray_files": stray,
        # 三件套内容指纹与承继对拍（design D5）：`inherited` = 指纹相等、仅复核机械面；
        # `fresh` / `missing` / `no-baseline` = 照旧全量语义复判
        "triad_fingerprint": triad_inherit,
        # T2 单分支轮同树短路（design D4）：covered-by-qualify 为一等结局，条件全机械可复核；
        # `none` = 照旧三层全跑（多分支轮 / diff 触被测面 / 指纹不等 / 不可判）
        "t2_short_circuit": t2_short,
        # 机器取值声明面化信号（advisory，design D2/D3）：独立字段，fail-open，
        # 不进 reasons / notes、不改 allowed；合规判定交 aind-feature-assess
        "machine_pinning": machine_pinning,
        # gate-changing change 的 bootstrap 触发面（design D3）：advisory 不阻断；
        # 需要 bootstrap 时由 qualify / admit 落「双指纹留痕 + 合并后 master 复核」
        "bootstrap": bootstrap,
        # reverify 指引块（D2）：仅 allowed=false 填充，放行为 null——重验事实基座，
        # 不参与判定、不是豁免通道（契约段见模块 docstring「输出」）
        "reverify": None if allowed else _reverify_block(
            dirpath, branch, expected_fingerprint, needed_layers, notes),
    }


_TRIAD_SEVERITY = {
    "exempt": 0,
    "ok": 0,
    "structure": 2,
    "unfilled": 2,
    "broken": 2,
    "template-broken": 3,
    "missing": 4,
    "unreadable": 4,
}


def docs_triad_multi(dirpath, iterations, profile="delivery", review_base="master", exempt=False, ref="HEAD"):
    """按被触碰的迭代逐个判三件套，取最严结果（多迭代共用同一判定口径）。"""
    if exempt or profile == "removal":
        return {"requirements": "exempt", "design": "exempt", "test-plan": "exempt",
                "cross_refs": "exempt", "reasons": []}
    iters = list(iterations or [])
    if not iters:
        return {"requirements": "missing", "design": "missing", "test-plan": "missing",
                "cross_refs": "missing",
                "reasons": ["无迭代声明（dev-notes/feature/<iter>/ 未被本分支触碰）"]}
    merged = {"requirements": "ok", "design": "ok", "test-plan": "ok", "cross_refs": "ok"}
    reasons = []
    for it in iters:
        triad = docs_triad(dirpath, it, exempt=False, ref=ref)
        for key in ("requirements", "design", "test-plan", "cross_refs"):
            value = triad.get(key, "missing")
            if _TRIAD_SEVERITY.get(value, 9) > _TRIAD_SEVERITY.get(merged[key], 9):
                merged[key] = value
        for reason in triad.get("reasons", []):
            reasons.append(f"[{it}] {reason}")
    merged["reasons"] = reasons
    return merged


def _pure_doc_exempt_now(dirpath, iteration, review_base="master", ref="HEAD"):
    """纯文档豁免是否成立（页脚形态声明 + 机械复核通过）；无迭代 -> False。

    形态声明按 `ref` 读（design D5），与三件套 / 迭代声明同口径。
    """
    if not iteration:
        return False
    if read_iter_form_at(dirpath, iteration, ref) != layout.FORM_PURE_DOC:
        return False
    violations, reason = pure_doc_review(dirpath, review_base)
    return not violations and not reason


def main():
    ap = argparse.ArgumentParser(description="合并门禁检查（G3 测试完整性判定）")
    ap.add_argument("--dir", required=True, help="feature worktree 根目录")
    ap.add_argument("--iteration", default=None,
                    help="迭代目录名（<YYYY.MM.DD>-<feat_dir>）；缺省按分支解析，调试 / 测试可直接给")
    ap.add_argument("--branch", default=None,
                    help="分支全 ref（缺省取 --dir 的当前 git 分支；迭代目录由它解析）")
    ap.add_argument("--change", default=None,
                    help="可选 change 名（只在给定时附带任务完整性报数；不参与证据寻址）")
    ap.add_argument("--review-base", default="master",
                    help="纯文档豁免复核的合并目标分支（merge-base 侧，缺省 master）")
    ap.add_argument("--changes-dir", default="openspec/changes",
                    help="openspec changes 目录相对路径（定位 change tasks.md，默认 openspec/changes）")
    ap.add_argument("--completeness-only", action="store_true",
                    help="只输出 change 任务完整性三态判定（complete/incomplete/undecidable，供 aind-feature-qualify 前置门禁消费）")
    ap.add_argument("--profile", default="delivery", choices=["delivery", "smoke", "removal"],
                    help="验收档：delivery（全量）/ smoke（证据强度放宽）/ removal（受控废弃：三件套与四关系豁免、只保移除清单）")
    ap.add_argument("--ref", default="HEAD",
                    help="门禁评估对象（ref/分支名；缺省 HEAD）。admit 在 master 上评估 feature 分支时传 feature/<迭代>")
    a = ap.parse_args()

    dirpath = Path(a.dir)
    change_dir = dirpath / a.changes_dir / a.change if a.change else None
    if a.completeness_only:
        if change_dir is None:
            ap.error("--completeness-only 需要 --change")
        print(json.dumps(completeness_verdict(change_dir), ensure_ascii=False, indent=2))
        return 0
    result = judge(a.dir, iteration=a.iteration, branch=a.branch, change_dir=change_dir,
                   review_base=a.review_base, profile=a.profile, ref=a.ref)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
