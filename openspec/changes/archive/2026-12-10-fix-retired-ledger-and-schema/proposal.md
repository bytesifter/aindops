# Proposal

## Why

三处存量规范面缺陷（F-197），其中第一处会让「旧名守卫」长期读错数据：

1. `norms/core/retired-names.yaml` 的 `and-tidy` 项有**重复 `new` 键**：同一 mapping 内出现 `and-env-tidy` / `and-env-ready` / `and-version-release` 三个 `new`。`yaml.safe_load` 静默取末值，`and-tidy` 被错读成 `→ and-version-release`，正确的 `and-tidy → and-env-tidy` 映射丢失。
2. `norms/core/mode-schema.md` §一 `contracts` 闭集含 `readiness`，§四规则 8 的校验闭集却漏列 `readiness`——按 §四 校验会把合法声明判红。
3. `norms/core/AGENTS-skill.md:12` 官方最佳实践链接写成 `platform.claude.com/docs/en/agents-aind-tools/...`（应为 `agents-and-tools`），链接不可达。

旧名台账是 `check_skill_contracts.py` 的唯一数据源；一次静默错读会让退役名扫描在错误方向上通过。结构损伤必须由检查器先于语义消费发现。

## What Changes

- `norms/core/retired-names.yaml`：删除 `and-tidy` 项内两条无 `old` 的孤儿 `new` 键，恢复单值 `and-tidy → and-env-tidy`；`and-env-ready` 已由 2026-11-19 的拆分条目单独覆盖，`and-version-release` 是未建发布能力的拟定新名、不属旧名，不再保留孤儿键。
- `check_skill_contracts.py`：新增 I2b「旧名台账结构」守卫——用 `yaml.compose` 走原始节点树，检出重复键与 retired 项缺 `new` / `since`，并入「旧名」类输出；`yaml.safe_load` 仍是语义消费面。
- `test_check_skill_contracts.py`：新增重复键 / 缺键两用例，`test_clean` 增结构零问题断言。
- `norms/core/mode-schema.md` §四规则 8：闭集补 `readiness`，与 §一 对齐。
- `norms/core/AGENTS-skill.md:12`：链接改 `https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices`。
- 核心层快照再生（`sync_core_snapshot.py`）+ `.dsh` 镜像同步（`local_copy_sync.py`）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；规范文本与检查器修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上。）

## Impact

- `norms/core/retired-names.yaml`、`norms/core/mode-schema.md`、`norms/core/AGENTS-skill.md`（权威正文）。
- `skills/_shared/tests/check_skill_contracts.py`、`test_check_skill_contracts.py`、`skills/_shared/references/mode-schema.md`（生成快照）、`.dsh/` 镜像。
- 无代码运行行为变化；`check_skill_contracts.py` 新增结构守卫把既有静默损伤变为可判红。

## 触碰路径

```text
norms/core/retired-names.yaml
norms/core/mode-schema.md
norms/core/AGENTS-skill.md
skills/_shared/tests/check_skill_contracts.py
skills/_shared/tests/test_check_skill_contracts.py
skills/_shared/references/mode-schema.md
```
