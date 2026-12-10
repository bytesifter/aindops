# Design

## Context

`retired-names.yaml` 是 `check_skill_contracts.py` I2 的唯一数据面；其 `retired` 项语义为 `old → new` + `since`。当前文件在 `and-tidy` 项内混入两个无 `old` 的 `new` 键（历史合并残留），PyYAML 对重复键取末值，导致 `and-tidy` 被读成 `→ and-version-release`。`mode-schema.md` 的契约族闭集在 §一 与 §四 各写一份、`readiness` 只在 §一 出现。`AGENTS-skill.md` 的官方链接在 2026-11-30 全量更名时把 `agents-and-tools` 误替换为 `agents-aind-tools`。

## Goals / Non-Goals

**Goals:**

- 旧名台账结构可判：重复键 / 缺键在语义消费前报红。
- `and-tidy → and-env-tidy` 映射恢复，`retired` 全表现状可复算。
- mode-schema §一 / §四 闭集一致；官方链接恢复可达。
- 核心层快照与 `.dsh` 镜像同步，检查器全量绿。

**Non-Goals:**

- 不新增 / 删除任何退役名条目；不为「and-version-release」造旧名映射（它是未建能力的拟定新名）。
- 不改 `check_skill_contracts.py` 的其它检查项（四面 / 模态 / 章结构 / 引擎绑定 / 入口锚点 / frontmatter / 模板 / 模式 / 收口链）。
- 不做全仓链接可达性扫描（本条只修 F-197 点名的那一条）。

## Decisions

### D1 修 YAML：删孤儿 `new` 键，不补造 `old`

`and-tidy` 项保留 `new: and-env-tidy`；两条无 `old` 的 `new` 键删除。依据：`and-env-ready` 已在 2026-11-19「一 mode 一 skill 拆分」条目（`old: and-env-ready → diagnose / fix / warm`）单独覆盖；`and-version-release` 是 `docs/charter.md` §七 的未建发布能力名，不是旧名。**备选**：为两条孤儿键各补一个 `old`（如 `and-ready` / `and-version`）——无历史证据，属编造，拒绝。

### D2 结构守卫用 `yaml.compose`，并入「旧名」类

`load_ledger()` 仍用 `safe_load` 做语义消费；新增 `retired_ledger_structure_issues()` 走原始节点树，检出（a）任意 mapping 的重复键，（b）retired 项缺 `new` / `since`。在 `main()` 并入 `names` 列表，输出标签沿用「旧名」，不新增统计类目，避免报告口径扩张。**备选**：改 `safe_load` 为 `yaml.BaseLoader` + 自建解析——改动面更大且失去 YAML 类型语义。

### D3 mode-schema §四规则 8 补 `readiness`

§一 的 `contracts` 闭集是声明面定义，§四规则 8 是校验面；两者必须同集。补 `readiness` 使合法声明不再被判红，且与 `lifecycle-object-contract` 等既有契约族消费一致。

### D4 官方链接改回 `agents-and-tools`

官方文档现行地址为 `https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices`（2026-12-10 检索确认；旧路径 `agents-aind-tools` 为 2026-11-30 全量更名误替换）。只改这一条，不做全仓链接巡检。

## Risks / Trade-offs

- **结构守卫误报**：`yaml.compose` 对锚点 / 合并键（`<<`）也按节点树走，重复键判定可能命中合法 YAML merge key 场景；当前台账无锚点 / merge，风险为零，若未来引入需在守卫内豁免 `<<`。
- **快照再生成**：`mode-schema.md` 有同名核心快照，必须走 `sync_core_snapshot.py` 而非手改快照；已在任务中固化。
