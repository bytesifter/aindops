# Proposal

## Why

`SKILL.md` frontmatter `version` 是行为契约的**唯一版本锚**（`norms/core/AGENTS-skill.md` §五），而它现在大面积不可解析：2026-11-29 本树实测 56 份 `SKILL.md`（`skills/` 28 份 + `.dsh/skills/` 28 份副本）中，**50 份**带前导点畸变（`.0.4.1`、`.0.6.5`…），仅 6 份合法（`0.14.0`、`0.4.0`、`0.2.0`，两树各三份）。

成因是编号脚本把合法值当成了需要补前缀的字段，于是 `0.4.0` 被写成 `.0.4.1`——数值上算「提升」，形态上不是任何可解析的文件修订号。台账 F-123 原记「28 份 / 56 处」，实测口径更严：**畸变 25 份 / 50 处**（28 份里 3 份合法，两树同构）。

代价：

- 任何「行为正文变更是否提升 version」与分发副本对账都失去基线——版本锚读不出来，这条义务就只是纸面。
- 畸变经双根扩散且**无守卫**：`check_skill_contracts.py` 的 `frontmatter_issues()` 只校字段许可集（`name` / `version` / `description` / `metadata`），不校取值形态；`check_skill_copy_sync.py` 只校两树一致（一致地错也能过）。

## What Changes

- **复位取值**：50 处去前导点，恢复为 `x.y.z`（如 `.0.4.1` → `0.4.1`）。[禁止] 借本 change 提版本号——形态修复不构成行为变更，数字一律不动。
- **补机械断言**：`skills/_shared/tests/check_skill_contracts.py` 的 `frontmatter_issues()` 增版本形态断言 `^[0-9]+\.[0-9]+\.[0-9]+$`（前导点、段数不足 / 过多、缺字段均报红），错误消息写明「须 x.y.z」。
- **补用例**：`test_check_skill_contracts.py` 增四态用例（合法 / 前导点 / 两段 / 四段）双向可证伪。
- **镜像同步**：`local_copy_sync.py` 刷 `.dsh/skills/`，使副本同形合法。
- **承接项（显式登记，不在本 change 解决）**：根 `AGENTS.md` §六.2 现文「规范 / 标准 / skill 文件为文件修订号（x.y）」与本 change 落定的 `x.y.z` 存在**分派措辞张力**。裁决归台账 F-112（`clarify-skill-file-version-format`）；本 change 只落机械断言与取值复位，不改 §六.2，也不改 `AGENTS-skill.md` 正文——若 F-112 最终裁为 `x.y`，本 change 的断言与取值按其结论回调（记在 `design.md` 风险节）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-*/SKILL.md`（25 份 `version` 取值）
- `.dsh/skills/and-*/SKILL.md`（25 份镜像副本）
- `skills/_shared/tests/check_skill_contracts.py`（版本形态断言）
- `skills/_shared/tests/test_check_skill_contracts.py`（四态用例）
- 台账承接：F-123（措辞裁决承接 F-112）

## 上游引用

- 版本锚义务（`version` = 行为契约唯一版本锚、行为正文变更必须提升）：`norms/core/AGENTS-skill.md` §五
- 文件元数据标准与版本格式分派（张力所在，本 change 不改）：根 `AGENTS.md` §六.2
- skill 契约守卫面（四面一致性 + frontmatter 许可集）：`skills/_shared/tests/check_skill_contracts.py` 模块 docstring
- 分发副本一致性：`skills/_shared/tests/check_skill_copy_sync.py` 模块 docstring（`local_copy_sync.py` 为修复入口）
- 台账：F-123；措辞裁决承接：F-112

## 触碰路径

```text
skills/
.dsh/skills/
```
