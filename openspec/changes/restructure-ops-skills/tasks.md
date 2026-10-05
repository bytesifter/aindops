# Tasks

> 本 change 的交付物：三个 skill 的实现（`and-verify` / `and-integrate` / `and-local-governance`）+ 一份迭代需求文档（`dev-notes/requirements/restructure-ops-skills/`）。proposal / specs / design / tasks 是过程契约，不是交付物本身。
> 执行（`/opsx-apply`）顺序按依赖：先产出迭代需求文档（需求基线），再拆行为标准与共享引擎落点，再建/改三个 skill，再同步规范引用，再做命名对齐落地 + CLI 重生成，最后在 `myagent` 实战集成验证（组 10 为**手动验证**，需 `myagent` + 101 环境）。
> 注：组 1-6 的实现此前的物理落地以旧名 `and-worktree-governance` 完成，组 7「命名对齐落地」将其重命名为 `and-local-governance`（与 spec 能力名一致）。

## 1. 产出迭代需求文档（交付物）

- [x] 1.1 产出 `dev-notes/requirements/restructure-ops-skills/README.md`（迭代需求体例见 `norms/AGENTS-docs.md` §1.8：需求清单 + 优先级 + 判据摘要），覆盖三个 skill 的职责需求（`and-verify` 验证闭环 / `and-integrate` 集成收口 / `and-local-governance` 环境看管）、执行上下文门禁镜像、冲突解决判定、固化归属、部署驱动；验证文件存在且需求清单与 proposal / specs 一致
- [x] 1.2 在 `proposal.md` 与 `design.md` 引用该需求文档（§1.8「落地层引用迭代层文档而非替代」）；验证引用路径有效

## 2. 拆分治理行为标准与共享引擎落点

- [x] 2.1 拆分 `skills/and-local-governance/references/governance-standards.md`：环境看管规则（双信号模型、清理/回收、游离态固化、报告）留在 `and-local-governance`，feature→master 合并门禁规则（G3 测试完整性等）与 master 收口提交（M 链）、变更归档移出到 `and-integrate`；验证三份 references 无重复行为正文、公共判定改为指针引用 `_shared/references/`
- [x] 2.2 确定公共判定（双信号模型等）的落点（`_shared/references/` 或共享 `references/`，见 design Open Questions），并验证三份 skill 的 references 均以指针引用该落点、无正文复制
- [x] 2.3 核对 `skills/_shared/` 契约：`worktree_merge_check.py` 归 `and-integrate` 消费，`inventory`/`gate`/`classify` 归 `and-local-governance` 消费，验证无模块被两 skill 以不一致参数调用

## 3. 新建 and-verify skill（feature 侧）

- [x] 3.1 创建 `skills/and-verify/SKILL.md`：定义执行上下文门禁（非 master）、验证闭环（固化 → 同步主干 → 冲突解决 → 部署 → 测试 → 报告 → 推送）、固化归属，验证 frontmatter 合法且可被 `listSourceSkills` 识别
- [x] 3.2 创建 `skills/and-verify/references/`（验证流程标准、冲突判定标准、报告体例），验证报告体例对齐 `norms/AGENTS-test.md` §3.2 分层落点、可被 `and-integrate` 门禁消费
- [x] 3.3 实现并验证执行上下文门禁：在 master worktree 调用 SHALL 拒绝并报告，在 feature worktree SHALL 放行（用 `skills/_shared/worktree_ops_gate.py` 判定）

## 4. 新建 and-integrate skill（master 侧）

- [x] 4.1 创建 `skills/and-integrate/SKILL.md`：定义执行上下文门禁（master）、收口闭环（合并门禁 → feature→master 合并 → 变更归档 → 固化 master（M 链）），验证 frontmatter 合法
- [x] 4.2 创建 `skills/and-integrate/references/`（合并门禁判据、执行细则）并接入 `skills/_shared/worktree_merge_check.py`，验证门禁读 `dev-notes/test-plans|test-reports/<feature>/` 判定「计划承诺 → 报告兑现」
- [x] 4.3 验证门禁未过时不合并且记录原因、合并后才归档（`openspec archive`）；验证非 master worktree 调用被拒绝

## 5. 收窄 and-local-governance（master 侧环境看管）

- [x] 5.1 收窄 `skills/and-local-governance/SKILL.md`：移除 **feature 态固化**与 feature→master 合并步骤，改为「盘点 → 门禁 → 判定 → **游离态固化（落分支保工作）** → 清理/回收（仅干净对象）→ 报告」，feature 态脏对象 SHALL 保留报告（归 `and-verify`）；验证无 feature 态固化/合并动作残留、游离态固化保留
- [x] 5.2 收窄 `skills/and-local-governance/references/`（环境看管域），验证与 `and-integrate` 的 references 无重复正文、公共判定指针引用
- [x] 5.3 验证：游离态脏 → 固化（落分支保工作）；feature 态脏 → 不碰、保留报告（归 `and-verify`）；非 master worktree 调用被拒绝

## 6. 同步规范引用

- [x] 6.1 更新 `AGENTS.md` 中治理 skill 的指针，验证指向新拆分后的 skill 与 `_shared` 落点
- [x] 6.2 更新 `norms/AGENTS-docs.md` §1.8 对治理报告规则的指针，验证路径有效
- [x] 6.3 更新 `norms/AGENTS-openspec.md` §三 归档钩子对治理的引用（归档归 `and-integrate`），验证引用一致
- [x] 6.4 更新 `norms/agents-defaults.yaml` 的 `dev_notes` 描述中对治理 skill 的引用，验证与规范一致
- [x] 6.5 全仓 grep 旧引用，验证无失效链接或指向已迁出职责

## 7. 命名对齐落地（and-worktree-governance → and-local-governance）

> 此前的物理实现以旧名 `and-worktree-governance` 落地；本组将其与 spec 能力名对齐。

- [x] 7.1 将 `skills/and-worktree-governance/` 目录重命名为 `skills/and-local-governance/`，并把 `SKILL.md` 的 `name` 字段与内部 `and-worktree-governance` 引用改为 `and-local-governance`；验证目录名与 frontmatter `name` 一致、内部无旧名残留
- [x] 7.2 更新外部引用中的 `and-worktree-governance` → `and-local-governance`（`AGENTS.md`、`norms/AGENTS-docs.md`、`norms/agents-defaults.yaml`、`openspec/specs/andops-cli/spec.md` 举例、`dev-notes/requirements/restructure-ops-skills/README.md`、本 change 的 proposal/design/tasks）；全仓 grep 验证无残留（历史治理报告 `dev-notes/governance/*.md` 除外）
- [x] 7.3 执行 `and update`（源仓库场景）重生成 `.opencode/commands/` 与 `.opencode/skills/`，验证生成 `and-local-governance.md`、旧 `and-worktree-governance.md` 被 prune；验证 `.opencode/skills/` 含 `and-local-governance/`、无旧目录

## 8. 修正执行入口门禁接线（回归修复）

> 发现：`and-integrate` Step 0 误接 `worktree_ops_gate.py`（该模块 master 拒绝），与 master 侧入口门禁反相；正身见 design D5。

- [x] 8.1 修正 `skills/and-integrate/SKILL.md`：Step 0 改为 `inventory → worktree_gate.py G1 → classify` 管线（判 `gate.allowed`，`--session` 取 `OPENCODE_SESSION_ID`），共享引擎条目由 `worktree_ops_gate.py` 改为 `worktree_gate.py`；验证文档不再出现「master 入口用 ops_gate」的接线
- [x] 8.2 清理 `skills/and-local-governance/SKILL.md` Step 0 对 `worktree_ops_gate.py` 的备选引用（master 侧统一走 G1）；`and-verify` 保留 `worktree_ops_gate.py`（feature 侧语义正确）
- [x] 8.3 重生成 `.opencode/skills/` 与 `.opencode/commands/`（`and update`），验证生成物与 `skills/` 源一致、全仓无 ops_gate 错接残留（`and-verify` 除外）

## 9. 收敛游离态归属（按会话切分，策略 A）

> 背景：原「游离态一刀切归 and-local-governance」会把 opencode 新建 worktree（有当前会话、开发中）误判为残留，导致开发者收尾无归属（实测：游离 worktree 跑 and-verify 被拒）。决策表唯一权威见 `dev-notes/requirements/restructure-ops-skills/README.md` R7。

- [x] 9.1 修改 `skills/and-verify/SKILL.md`：入口放宽为「当前会话 worktree 非 master（feature 或游离）」；固化第一步「游离则 `git switch -c feature/<change>` 落分支」；Step 0 边界枚举指向 R7 决策表，不再一刀切拒绝游离态
- [x] 9.2 修改 `skills/and-local-governance/SKILL.md` 与 `skills/and-local-governance/references/governance-standards.md` §三：游离态固化范围收敛为「非当前会话的游离态」；当前会话游离态保留、报告并给「归 and-verify」指引
- [x] 9.3 重生成 `.opencode/skills/`（`and update`），验证生成物与 `skills/` 源一致

## 10. 集成验证（myagent 实战，手动验证——需 myagent + 101 环境）

- [x] 10.1 在 `myagent` 的 feature worktree 跑 `and-verify`：固化 → 同步主干 → 部署 101 → 测试 → 出报告 → 推送，验证报告落 `dev-notes/test-reports/<feature>/` 且分支已推送
- [x] 10.2 在 `myagent` master worktree 跑 `and-integrate`：门禁消费 10.1 的报告 → 合并 → 归档，验证门禁通过才合并、合并后 change 归档
- [x] 10.3 在 `myagent` master worktree 跑 `and-local-governance`：盘点 → 清理/回收（仅干净对象），验证遇脏对象停下报告、干净对象被清理、报告落 `dev-notes/governance/`

## 11. 逻辑接缝回归修复（restructure-ops-skills 自身残留）

> 背景：组 8-9 收敛后复核三个 skill 逻辑，发现 9 处接缝（游离态口径、master 侧接线、归档时序、报告入库、R7 落引擎、外部指针）。均为本次重构自身残留，随本 change 一并修复；实现走后续 `/opsx-apply`。

- [x] 11.1 对齐 `and-verify` 游离态口径：`references/verify-standards.md` §一/§二/§三/§五 与 `SKILL.md` 停止纪律改为「入口=当前会话 worktree 非 master（feature 或游离态），游离态第一步落 `feature/<change>`」；删「游离态固化归 and-local-governance」旧句；拒绝理由统一为「验证须在非 master worktree 执行」。验证：全文无「仅 feature worktree」与「游离态停下」残留
- [x] 11.2 统一 `and-local-governance` master 侧接线：Step 0 改为 `inventory → gate G1` 并落 `<gated.json>`，Step 3 消费该产物（`classify --inventory <gated.json>`）；删除手写 `symbolic-ref` 入口判断。验证：`gated.json` 有落盘来源、无重复门禁、与 D5 单一权威一致
- [x] 11.3 修正 `and-integrate` 归档时序：合并后在 Step 3 重新判定归档资格（complete + 关联分支当前已合并，含本轮刚合并），不沿用合并前 `classify.archives` 的旧 `archive_ready`；同步 `integration-standards.md` §五。验证：本轮合并的 complete change 当轮可归档
- [x] 11.4 补 `and-verify` 报告入库时序：推送前提交验证产物（冲突解决结果 + 分层测试报告），保证 `test-reports/` 随分支推送、证据留存；同步 `verify-standards.md` §三。验证：推送后远端 feature 分支含报告
- [x] 11.5 R7 游离态切分落引擎：`_shared/worktree_classify.py` 对 worktree 对象输出「是否当前会话」标记，`and-local-governance` 据此机械过滤 solidify（当前会话游离态归 `and-verify`）；补/改 `tests/test_worktree_classify.py`。验证：pytest 通过 + 当前会话游离态不被本 skill 固化
- [x] 11.6 收尾共享模块注释口径：`worktree_merge_check.py`（G3 指向 `integration-standards.md §三`）、`worktree_classify.py`（合并归 `and-integrate`；删已不存在的 `agents-defaults.yaml §worktree_governance`）、`worktree_gate.py`（`--idle-days` 来源）。验证：注释与现行权威源一致
- [x] 11.7 补 `andops-cli` spec delta：把主 spec 示例名 `and-worktree-governance` 经 MODIFIED 更新为 `and-local-governance`，归档时合并（修复组 7 未兑现项）。验证：change 内 `specs/andops-cli/spec.md` 存在且归档后主 spec 无旧名
- [x] 11.8 修正 `and-integrate` spec 采用声明顺序为「门禁 → 合并 → 推送 master → 归档 → M 链」。验证：与 SKILL/标准流程顺序一致
- [x] 11.9 重生成 `.opencode/skills` 与 `.opencode/commands`（`and update`），验证生成物与源一致、无旧接线残留
