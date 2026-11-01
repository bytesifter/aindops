# Proposal

## Why

and-norm-audit（2026-10-26，master @486a00f）八维度审计在 **③ 边界与重复**、**④ 内部一致性** 判不通过：5 条确证 finding（F1–F5）、1 条指针错位（F9）、1 条信息项（G2）。git 考古（`git log -S` + 旧版 diff）定位根因为**回声层沉积**：历次规范迁移（`AGENTS-project.md` §6.1/§6.2 → `AGENTS-test.md` §四 → `AGENTS-openspec.md` §二）把规则正文搬到了新权威位置，但门禁表行、钩子表行、★行等「回声层」仍复述旧正文或指向已不含该规则的章节。确定性检查器（`skills/_shared/tests/check_norms.py`）对此全部免疫——锚点真实存在，只是内容错位，只有语义审计能触达。

其中 F5 是现行矛盾：钩子表「三类任务各至少一项」与同文件 §一「文档/规范演进皆属之 + skip_specs」正面相撞——纯文档 change（如 `add-testing-lead-article-series`）按 §一 合法、按钩子永不合规。该矛盾已在真实 change 上造成门禁口径不一。

## What Changes

- `norms/AGENTS-test.md` §4.2 门禁表两行指针化（F1 查重 → `AGENTS-code.md` §1.6；F2 提交信息 → `AGENTS-project.md` §5.1）；:111 执行时机锚修正 §1.2 → §4.3（F9）
- `norms/AGENTS-openspec.md` §二 ★行指针化 → `AGENTS-test.md` §四.2（F3）；§二「任务内容边界」新增「测试下限」正文（含实现必有测试；无实现任务的 change 不适用、无需豁免声明），propose/apply 三条钩子行改写并使「依据」列指向真实承载处（F5，**BREAKING**——规则语义裁定，非纯指针修正）
- `norms/AGENTS-deploy.md` §十 两处复述指针化 → `AGENTS-code.md` §1.7（:254 变更源必重锁为 F4；:240 包依赖镜像源策略为 apply 排查发现的同型残留，经人确认纳入）；依赖管理规则权威定于 `AGENTS-code.md` §1.7
- `norms/AGENTS-docs.md` §1.8 枚举补 `developer-guide/`、`assets/`（G2，与 §1.2 及 `agents-defaults.yaml` `layout.docs` 对齐）
- 上述四文件末尾元数据按根 `AGENTS.md` §六.2 更新（最后更新 / 版本）
- `.openspec.yaml` 声明 `skip_specs: true`：规范内容变更走修宪程序，不建 spec delta（`AGENTS-openspec.md` §一）

## Capabilities

### New Capabilities

- 无——本变更不引入系统能力

### Modified Capabilities

- 无——纯规范文本修订（宪法 §六.7「主题单一权威」的回声层清扫），无 spec 级行为变化；按 `AGENTS-openspec.md` §一 以 `skip_specs: true` 走修宪程序

## Impact

- **改动面**：仅 `norms/` 四个文件文本 + `openspec/changes/sweep-norm-topic-authority-residue/` 本 change 产物；不触及 `skills/`、`cli/`、`deploy/`、`.opencode/`
- **消费方行为变化（F5）**：openspec propose/apply 钩子口径收敛——纯文档 / 纯规范 change 从「钩子不可能满足」变为「天然不适用」；含实现的 change 从「三类各至少一项」收敛为「含实现必有测试」（文档维度仍由既有「文档影响分析 → 生成文档任务或豁免声明」钩子单独承担）
- **不受影响**：门禁与守卫脚本（`worktree_merge_check.py`、`worktree_classify.py`、`check_skill_contracts.py` 等）消费证据契约与 skill 面，不读取被修订的规范表行正文；apply 阶段全量复跑验证该预期
- **可见性权衡（F4）**：deploy §十 改指针后，「变更源必重锁」在该节由正文降为指针行；规范效力不变（指针指向的权威正文同等有效），design.md 记录此取舍
