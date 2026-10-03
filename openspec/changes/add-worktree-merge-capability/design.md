# Design

## Context

动机见 proposal.md（把 feature→master 合并并入治理，消除「complete → 合并 → 归档」断点）。现状约束：

- 治理 skill 行为标准唯一权威 = `skills/and-worktree-governance/references/governance-standards.md`（spec 只保留采用声明与指针）。
- 共享判定引擎 `skills/_shared/`：inventory / gate / classify 三模块（只读判定），classify 产出 `pending_merge` 标注但无「未合并原因」字段；inventory 无 pushed 信号（也不需要——固化 B4 已无条件推送）。
- 归档 5 项前置检查（`norms/AGENTS-openspec.md` §三）当前在 master Step 5a 执行；其中 4 项是质量判据、1 项是位置约束（master 分支）。
- 测试规范（`norms/AGENTS-test.md`）：计划=事前方案（`dev-notes/test-plans/<feature>/`）、报告=事后证据（`dev-notes/test-reports/<feature>/`，unit/integration/e2e 三层）；§3.2「未执行阶段（如 e2e 按需未跑）不阻塞其他阶段」是**文档产物层**规则，非合并豁免。
- **宿主项目现实**：andops 自身无 `tests/`、`test-plans/`、`test-reports/`（规范+skill 仓库，历史 change 多为文档/配置迁移）。门禁一视同仁会锁死宿主自身。

## Goals / Non-Goals

**Goals:**
- 治理对 `pending_merge` 对象门禁通过后自动执行 feature→master 合并，单次治理走完 合并 → 归档 → 清理。
- 合并门禁 = 归档质量判据前移 + 新增测试完整性判据，在 feature worktree 侧执行（读 feature 产物）。
- 报告区分「自动已合并」与「未合并 + 为什么」，未合并原因只列门禁拦下的质量类原因。
- e2e 豁免由 change 测试计划声明决定，门禁不硬编码。

**Non-Goals:**
- 不新建独立合并/审核 skill（载体已定：并入治理）。
- 不改测试规范正文 §3.2（保持为文档产物层规则），合并门禁口径经 governance-standards 引用测试规范的目录与报告定义。
- 不拦截 `opsx-continue` / `opsx-explore` / `verify` / `sync`（延续 master-worktree-ops-gate 的 Non-Goals）。
- 不做 `verify-change` 强制纳入首版门禁（需求完整性以 change=complete + 归档质量判据表达，verify 作为后续增强档候选）。

## Decisions

### D1 合并门禁分档：按 change 是否有代码实现任务，程序改动强制测试完整性、文档/配置类豁免

**问题**：测试完整性判据若对所有 change 强制，宿主项目（无 tests/ 的规范+skill 仓库）自身 change 全部卡死。

**决策**：门禁两档，判定依据 = change 的 tasks 是否含「代码实现」类任务（三类任务归类，见 `AGENTS-test.md` §四.1）：
- **档位 1（基础质量）**：归档质量判据前移（三类任务勾选 / 文档差异 / config 一致性）。适用于无代码实现任务的 change（纯文档 / 配置 / 规范迁移）。
- **档位 2（+ 测试完整性）**：档位 1 + G3（计划承诺→报告兑现）。适用于含代码实现任务的 change。

**理由**：测试是"代码行为的验证"（`AGENTS-test.md` 属程序项目层）；无代码任务的 change 无行为可验证，强制测试报告是形式主义且锁死宿主。含代码任务的 change 必须证明行为正确才能进主干。
**备选**：a) 全量强制——被否决（宿主锁死，与和 opsx 门禁同强度的"规范+skill 仓库自身不达标"现实冲突）；b) 按项目是否声明 tests/ 目录——否决（项目能力漂移时门禁语义漂移，且 change 类型比项目能力更贴近"该验证什么"）。

### D2 测试完整性判据锚点：计划承诺 → 报告兑现（非报告存在性）

**决策**：G3 判定读 `dev-notes/test-plans/<feature>/` 声明需要哪些测试层，对照 `dev-notes/test-reports/<feature>/` 逐层校验「声明需要的层有报告且 0 失败」：

```
                    计划声明「需要该层」        计划声明「不需要该层」
报告存在 + 0 失败     通过                      通过（超承诺，不拦）
报告存在 + 有失败     阻断：有失败              通过（层未承诺）
报告缺失/记未执行     阻断：承诺未兑现           通过（按需豁免）
```

**理由**：报告是事后证据，无计划承诺对照时"缺报告"无法区分「该有的没有」vs「本就不需要」。e2e 的"按需"由此自然解决——豁免与否由 change 测试计划声明，门禁不硬编码。与测试规范「计划=事前方案、报告=事后证据」的结构对齐。
**备选**：报告存在性一刀切——否决（回到粗粒度，无法回答"为什么不能合并"的具体层；用户已明确质疑 e2e 一刀切豁免）。

### D3 测试计划缺失分支：按「默认需全部层」从严阻断

**问题**：`test-plans/<feature>/` 目录不存在（无声明）时如何判定？这是 D1 档位 2 下的边界。

**决策**：测试计划缺失 → 视为「该 change 声明了全部三层需要」，逐层要求报告存在且 0 失败；缺失即阻断，未合并原因记「测试计划缺失，无法确认验证范围」。
**理由**：计划=事前方案，缺计划=验证范围未声明=不能默认"不需要验证"（否则漏验证进主干）。从严方向与用户「测试报告不存在这些原因不能合并」一致。
**备选**：a) 默认全部豁免——否决（漏验证风险，与合并门禁目的相悖）；b) 回退仅 unit 必需——否决（口径隐式、不可解释）。

### D4 检查前移：归档 4 项质量判据进合并门禁（feature 侧），归档动作留在 master 合并后

**决策**：
- 归档 5 项前置检查拆解——4 项质量判据（三类任务勾选 / 文档差异或豁免 / config 目录结构一致 / config 协议技术栈一致）前移为合并门禁 G1-G2，在 **feature worktree** 执行（读取 change 目录与 feature 工作区产物）；第 5 项「master 分支」是归档动作位置约束，不前移（合并门禁天然在 master 治理会话执行，由治理门禁 G0 覆盖）。
- 归档**动作**（`openspec archive`）仍在 master、合并之后执行；openspec 工具原生 validate 作为第二道防线（检查前移不减少工具强制校验）。

**理由**：检查是"要不要放行"的判据、动作是"放行后收尾"——两者本质分离（用户在探索中确认）。质量判据在 feature 侧读产物更准确（specs/design/tests/报告都在 feature），且提前到"合并入口"把关，避免「合并进 master 才发现质量不过」的脏状态。
**备选**：检查留在 master 归档时——否决（正是现状断点；质量不过时 change 已在主干）。

### D5 未合并原因只列阻断性质量原因，git 状态类由固化自愈

**决策**：报告「未合并原因」区只列门禁拦下的质量类原因（测试计划/报告缺失、任务未勾完、文档豁免失效、config 不一致）。「未推送 / 未提交工作 / 游离」等 git 状态类**不列为原因**——固化链（B1 提交 / B2 落分支 / B3 同步 / B4 推送）无条件自愈，治理时序保证合并门禁执行前这些状态已被固化（Step 5a 固化 → Step 5b 合并门禁）。
**理由**：报告只回答"为什么还没合并"里**需要人/后续迭代处理**的部分；skill 能自愈的不算阻塞（用户明确："推送远端这类型应该自动处理，这是 skill 的能力"）。
**代价**：inventory/classify 需要给 `pending_merge` 增加 `reasons` 字段并透传合并门禁判定结果（见 D6）。

### D6 共享模块：新增合并门禁判定模块，classify 增加 reasons 字段

**决策**：
- `skills/_shared/` 新增 `worktree_merge_check.py`（纯标准库，只读判定）：输入 `--dir <feature worktree>` + `--change <name>`，读 test-plans/test-reports/config.yaml/change 状态，输出 JSON `{allowed, reasons[], tier, per_layer: {...}}`，供治理 Step 5b 调用。判定口径单一权威，复用 classify/inventory 的既有模式（`git -C` 显式锁定、路径归一化、JSON 输出）。
- `worktree_classify.py` 的 `pending_merge` 标注增加 `reasons: []` 字段（默认空 = 待合并门禁判定）；合并门禁判定结果回填后进报告。
- 不修改 `worktree_gate.py`（治理门禁 G1 职责不变）。

**理由**：门禁判定是确定性检查（文件存在性 + 0 失败解析），脚本可判，与治理"双信号 + 确定性脚本"哲学一致；语义性检查（技术方案内容完整、OCR 阻断级判定）留作治理 AI 门禁检查（见 D7），不进脚本。
**备选**：全部由 AI 语义判定——否决（不可复现、报告无确定性依据）；全部脚本化——否决（技术方案/OCR 内容达标性非文件存在可判）。

### D7 门禁执行主体分层：脚本判确定性项，AI 判语义项

**决策**：合并门禁分两层执行——**脚本层**（`worktree_merge_check.py`）判定 G3 测试完整性、G4/G5 config 与文档一致性的存在性部分；**AI 层**（治理编排时）判定文档差异豁免有效性、技术方案内容完整（若档位 2 纳入 G2）、后续增强档的 verify-change 与 OCR。两层结果合并进 `reasons`。
**理由**：存在性可确定性判定（脚本），达标性需语义判定（AI）；与治理现状（classify 脚本 + SKILL 编排）一致，不过度工程。
**风险**：AI 层判定不可复现 → 报告记录判定依据（读了哪些文件、豁免声明引用），保持可审计。

### D8 合并执行：merge --no-ff 到 master + push，冲突即停交人工

**决策**：合并门禁通过后，在 master worktree 执行 `git -C <master> merge feature/<branch> --no-ff --no-edit` → `push origin master`。合并冲突 → 停下报告冲突文件清单（沿用 §七 停止纪律第 2 条），[禁止] 自动决定冲突解法。
**理由**：`--no-ff` 保留 feature 分支提交历史与合并节点（审计可读）；与治理「git 拒绝即停」纪律一致，冲突是真正需要人工的边界，不自动解决。
**备选**：rebase 后再合并——否决（重写历史，与治理"不 --force、不重写"纪律冲突）。

### D9 时序重构：固化 → 合并门禁 → 合并 → 归档 → master 提交 → 清理

**决策**：治理 Step 时序从现状「5a 归档 → 5b 固化 → 5c master 提交」重构为：

```
Step 5a 固化 B 链（自愈：提交/落分支/同步/推送）——无条件，先于门禁
Step 5b 合并门禁（feature 侧检查：G1-G3，脚本+AI）
Step 5c 自动合并（pending_merge 且门禁过：merge --no-ff + push）
Step 5d 归档动作（master，合并后：openspec archive，A 链）
Step 5e master 提交 M 链（归档产物随 add -A 收口入库）
Step 6  清理（已合并分支进入终端态，可删 worktree/分支）
Step 7  报告
```

**理由**：合并需要分支已固化（已提交/已推送）；归档需要分支已合并；master 提交收口归档产物。依赖序决定时序。
**注意**：归档前置检查在合并门禁已做（A0 前移），Step 5d 归档动作执行时 openspec 原生 validate 仍触发，作为第二道防线；5 项钩子表中「master 分支」项由 Step 5d 在 master 执行天然满足。

## Risks / Trade-offs

- [**合并门禁被 AI 层语义判定放宽**] → 脚本层判定确定性输出 + 报告记录 AI 判定依据（读文件清单/豁免引用），保持可审计。
- [**测试计划缺失从严阻断误伤正常 change**] → 未合并原因明确记「测试计划缺失」，可修复（补计划后重跑治理），非永久卡死。
- [**`merge --no-ff` 冲突阻塞治理链**] → 冲突即停（§七 停止纪律），报告冲突文件，交人工解决后重跑；不自动决定冲突解法。
- [**归档动作 openspec validate 与合并门禁口径不一致**] → 合并门禁为第一道（质量判据前移），归档 validate 为第二道防线，双保险；validate 报错 → 停下报告（现状纪律不变）。
- [**宿主项目自身无 tests/ 的 change 落入档位 1（无测试完整性）**] → 符合 D1 分档口径（无代码任务不强制测试），不视为缺陷；含代码任务的 change 强制档位 2。

## Migration Plan

1. **Phase 0（master）**：无存量清理需求（本 change 不追溯存量 pending_merge；门禁只对新判定生效）。
2. **Phase 1（feature worktree）**：实现本 change——`worktree_merge_check.py` 新增 → classify 增加 `reasons` 字段 → governance-standards.md §七 合并边界重写 + 新增 G3 判据 → SKILL.md Step 5 时序重构 → report-template 更新 → AGENTS-openspec.md 钩子表修订 → spec 采用声明更新 → 单测（merge_check 判定逻辑，覆盖三层/计划缺失/0失败/有失败）。
3. **Phase 2（master）**：合并 feature→master → 归档本 change → 门禁生效。
4. **回滚**：规范与 SKILL 文本还原；脚本单独 revert；门禁未生效期间行为差异仅在新增判定（默认放行逻辑需显式：门禁模块缺失时治理按现状标注待合并，不臆断合并）。

## Open Questions

- 无：D1-D9 已覆盖会改变 approach 的决策；G2（技术方案完整性）与 OCR 是否纳入档位 2 作为增强，标记为后续增强档候选，不阻塞本 change 的合并闭环。
