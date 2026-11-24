# Design

## Context

动机与证据见 proposal.md（F-93 / F-79；承接 `2026.11.23-converge-fingerprint-exclude-face`）。实现现状与约束：

- `skills/_shared/worktree_merge_check.py:340`：`FINGERPRINT_EXCLUDES = ("test-reports", "governance", "archive", "docs", "articles")`，按**路径段**匹配（任一段名出现即排除，`:371`）；`:334-335` 注释块已声明扩面政策「`openspec/changes/` 活跃目录与台账单文件同性质，无实测失败不扩，出现即扩」。
- F-139 已交付：`fingerprint_scheme(excludes, algo)` 口径标识（排除面变更自动换 scheme）、`compare_evidence_fingerprint` 三态比较（`incomparable` 带双方口径留痕）、bootstrap 双指纹通道（`bootstrap_state`，design D3）——本 change 是第一个消费该通道的 gate-changing change。
- 误伤面已核（`git ls-files` 全量）：全仓 `tasks.md` 仅存在于 `openspec/changes/`（活跃 + archive，archive 已被 `archive` 段覆盖）；`lifecycle.json` 仅存在于 `dev-notes/feature/<迭代>/`（其中一处位于 `test-reports/` 下、已被覆盖）；`issues.md` / `backlog.md` 是台账唯一路径，无同名他处。
- 单源先例：`ledger.py` 的 priority 数值取 `norms/agents-defaults.yaml` + 脚本内置兜底同值（`AGENTS.md` §六.5 默认值分离的既定实现形态）。

## Goals / Non-Goals

**Goals:**

- 记账面出树：进度勾选（`tasks.md`）、运行时清单（`lifecycle.json`）、治理台账（`issues.md` / `backlog.md`）的变更不再使证据指纹过期。
- 规范-实现排除面单一权威：只剩一处手写清单（默认值文件），实现常量与规范正文都从它派生或指针引用；机械对拍守卫分叉。
- 追认 F-27（`docs` / `articles` 排除）为规范明文，消除「规范说计入、实现已排除」的分叉。
- 三件套计入面**不动**（faf43de 教训维持）。

**Non-Goals:**

- 不改指纹算法与 scheme 结构（`sha256-ls-tree-v1` 维持）。
- 不改 bootstrap 通道与三态比较语义（F-139 产物只被消费）。
- 不处理「并行批合入 master 改被测面 → admit 面指纹变」的移动靶语义（属 D-32 / F-132 问题域，本 change 只保证台账单文件不再参与该互踩）。
- 不扩活跃 change 目录中 `proposal.md` / `design.md` / specs delta 的排除（无实测失败不扩，按既定政策留观察窗）。

## Decisions

### D1 排除段清单：`tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md` 四段

- **备选**：① 整目录排除 `openspec/changes`——否：会把活跃 change 的 proposal / design / specs delta 一并出树，它们是 upstream 审计与 G3 的消费对象，且违背「无实测失败不扩」；② 更细的路径组合匹配（如仅 `openspec/changes/*/tasks.md`）——否：现匹配语义是路径段任一出现即排除，引入前缀匹配是机制变更，超出本批 scope；实测全仓无同名误伤，段匹配够用。
- 段语义注记随常量更新：`tasks.md` = 进度勾选（completeness 判定消费它，不靠指纹）；`lifecycle.json` = C 表运行时清单（一致性由 `check_lifecycle_object_list.py` 守卫）；两本台账 = 治理线单写者产物（由 ledger 引擎与 checker 守卫）——三者各有自己的守卫面，指纹只守被测与一致性面。

### D2 单一权威落点：`agents-defaults.yaml` 新段 `fingerprint.excludes`（方案 B）

- **默认值文件是唯一手写清单**：`norms/agents-defaults.yaml` 增 `fingerprint:` 段（`excludes:` 九段全量列表）；`worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 从仓库根 `norms/agents-defaults.yaml` 读取，缺文件 / 缺段 / 解析失败时用**脚本内置兜底同值**（`ledger.py` priority 段先例；跨项目分发面无 norms/ 时兜底生效，行为不回归）。
- `AGENTS-test.md` §3.2「代码指纹」条改为：语义判据（记账面出树 / 被测与一致性面计入 / 三件套保持计入）+ 排除段闭集**指针**指向默认值段——规范不再手抄段清单，消灭第二事实源（这是本次分叉的根源：规范与实现各自手抄）。
- **备选**：① checker 用正则从规范正文抽取段清单对拍——否：中文叙述措辞变化即断言红，脆弱；② 维持现状双清单 + 人工同步——否：即 F-93 的分叉病灶。
- 守卫：`test_worktree_merge_check.py` 增 parity 用例——默认值段 ≡ `FINGERPRINT_EXCLUDES`（读取路径解析成功时）逐段相等；改动引擎必跑该单测，漂移在 T1 即红。

### D3 规范条目改写要点（`AGENTS-test.md` §3.2）

- 删除「`docs/` 保持计入」过时句；替换为三句式：① 排除段闭集权威 = `agents-defaults.yaml` `fingerprint.excludes`（指针）；② 语义判据 = 记账面（进度 / 运行时清单 / 治理台账）与交付内容（`docs/` / `articles/`，F-27 先例）出树，被测与一致性对象（`skills/` / `norms/` / `scripts/` / `deploy/` 等）计入；③ 三件套保持计入不变（faf43de 教训保留原文锚）。
- 页脚修订号递增；不动本文件其他条目。

### D4 gate-changing 自举序列（本 change 自身的准出路径）

1. 先落代码与默认值（scheme 自动变更）→ 单测绿 → 规范条目改写 → 全量回归；
2. 本 change 取证即用新口径；diff 触碰门禁规则文件集（`worktree_merge_check.py`）→ bootstrap 判「需」→ 双指纹留痕（分支口径 + master 口径）；
3. admit 合并后 master 侧按 master 口径复核（bootstrap 通道既有义务，`gate-rubric.md` §五 / `verify-standards.md`）。
- 顺序红线：bootstrap 通道已存在（F-139 交付），本 change 无「先落通道再自用」死锁；但仍按先代码后取证的顺序走，避免取证后改实现再重取。

### D5 scheme 切换的存量证据处置

- 存量证据无 scheme 迁移：一律按 `incomparable` 如实报红（双方口径留痕），**不做**批量重签——重取即愈（F-139 设计既定语义），[禁止] 写迁移脚本改写历史证据。
- 在途影响面：本树无其他活跃 change（`openspec list` 为空）；其他并行会话批次若已取旧口径证据，收口前按新口径重取（其 proposal 的风险段应已含此一次性成本）。

### D6 入口 `iter_dir()` 声明制兼容（准出中经人裁决补入，F-02 前置）

- **背景**：本轮 unit 取证实测被入口拒跑——`deploy/deploy.sh` 的 `iter_dir()` 仍以页脚 `**分支**` 行为确认依据（F-02，55 分 P1），而 §1.8 声明制已删除该行，新格式迭代必然 mismatch fail-closed。用户裁决（2026-11-23）：本轮修入口解析。
- **决策**：`iter_dir()` 兼容声明制——页脚无 `**分支**` 行 + 目录名唯一命中 → 放行；多候选均无行 → 歧义 fail-closed；页脚声明分支且不符 → 原 mismatch fail-closed 不变。旧格式迭代（有分支行）行为完全不变。
- **备选与否决**：本轮 README 补 `**分支**` 行——违反 §1.8 明文（F-153 点名的旧恒等式回潮形态），否决；本轮不修停在报告——阻塞本轮取证的结构性缺口，人裁决修。`--iteration` 入参化等剩余面归 F-02（`align-entry-iteration-parse`）收口。

## Risks / Trade-offs

- [排除 `tasks.md` 段被读作「勾任务不再受门禁约束」] → 规范条目写明：进度真实性由 completeness 判定（gate 第 3 项）与 TDD 配对检查守卫，指纹只守被测面；段语义注记随常量更新（D1）。
- [脚本新增默认值读取依赖，目标项目无 `norms/` 时行为分叉] → 内置兜底同值 + 缺省静默兜底不告警不阻断；跨项目分发面行为与现状完全一致（现状即硬编码兜底值）。
- [scheme 变更使在途证据集体 `incomparable`] → 一次性成本，如实证红不静默；在途批次按新口径重取；本 change 自身取证在新口径下进行，无自指。
- [`lifecycle.json` 在 `test-reports/` 下的实例已双重复盖（`test-reports` 段 + `lifecycle.json` 段）] → 无行为差异（排除集合语义），不特殊处理。

## Migration Plan

1. `norms/agents-defaults.yaml` 增 `fingerprint.excludes` 九段 → `worktree_merge_check.py` 读取 + 兜底 + 段语义注记更新 → parity 用例与排除行为用例红转绿（TDD 配对）。
2. `AGENTS-test.md` §3.2 改写（D3）→ `check_norms.py` 绿。
3. 全量回归：`test_worktree_merge_check.py` + `check_norms.py` / `check_contracts.py` / `check_skill_contracts.py`；以本树跑一次 `judge` 核对三态与 bootstrap 判定共存。
4. 回滚：常量兜底与默认值段同一提交序列，`git revert` 单提交即可回退；无数据迁移，无回滚障碍。

## Open Questions

- 无阻塞项。默认值段命名（`fingerprint.excludes`）与 parity 用例落点（`test_worktree_merge_check.py`）已在 D2 定案；实现期若发现 `agents-defaults.yaml` 有 YAML 加载既有工具函数则复用，属实现细节。
