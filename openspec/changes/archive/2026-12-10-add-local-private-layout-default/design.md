# Design

## Context

`layout` 是 `agents-defaults.yaml` 的项目目录默认值面，按项目类型分键；新增键必须满足「可迭代默认值」定位（§六.5），且不能与 `openspec/config.yaml` context（管入库文档目录）冲突。`.local/` 是**不入库**的私有面，属项目私有约定，正规路径未声明；myllm-example 已形成「`.local/learning-plan.md` 唯一源」的实践，且实证一次孤儿计划文件事故。

## Goals / Non-Goals

**Goals:**

- `.local/` 面在默认值层可查：键名、树形、唯一计划源规则、缺省 / 覆盖语义。
- 树形按实测写（`cache/ cards/ notes/` + `learning-plan.md`），不写草案里的 `learning/`。
- 不强制任何项目建计划；找不到 = 无计划，消费方不报错。

**Non-Goals:**

- 不改各项目现有 `.local/` 内容；不迁移、不删除。
- 不新增 checker（Q2 裁决：不配套检测项）。
- 不动根 `AGENTS.md` 路由表（§六.1 单源）与 `openspec/config.yaml` context（管入库目录，`.local/` 是私有面）。

## Decisions

### D1 键名 `local_private`，放在 layout 尾部

`local_private` 明示「不入库的私有面」，与 `dev_notes` / `notebook` 并列；放在 layout 段末尾（`monorepo` 前）避免打乱既有键序。**备选**：塞进 `dev_notes` 树——会把私有面混进入库目录树，误导读者。

### D2 树形取实测，不取草案

D-49 证据里草案树含 `learning/` 子目录，myllm-example 实测只有 `cache/ cards/ notes/` 三目录 + 两 md（2026-12-06 含 -Force 复核）。本条目按实测写，避免把不存在的目录固化成默认值。

### D3 Q2 只做低代价档：条目 + 路由指向

「入库路径出现独立学习计划文件」检测项需要新增 checker、定义「独立计划文件」命名判据、处理既有项目豁免；成本中档且误报风险高。本 change 只做条目 + 指针（`AGENTS.md` §六.5 默认值分离的常规路径），检测项留待另案（若孤儿事故复发再登记）。

### D4 缺省 / 覆盖语义

项目未声明时兜底生效；已声明项目可覆盖树形或声明「无此面」（如 `local_private: none` 或空树）。消费方按「找不到即无计划」处理，[禁止] 以缺计划判项目不合规。

## Risks / Trade-offs

- **默认值固化私有约定**：`.local/learning-plan.md` 是团队实践而非产品强制；用「兜底默认 + 可覆盖」降低刚性。
- **无 checker 兜底**：Q2 选择低代价档后，孤儿计划文件仍只能靠评审发现；这是明确的取舍，记在 D3。
- **树形随项目漂移**：`notes/` 下的命名是示例（`scheduling-survey-<日期>.md`），不是强制。
