# Design

## Context

见 `proposal.md` - Why。设计侧三个事实：

1. DSH 按目录生成命令：目录在 = 命令在，文档怎么写都挡不住（本轮已实证）。
2. `check_skill_contracts.py:47` 有 `PLACEHOLDER = "and-version-release"` 专项，说明这道占位桩被 checker 当作「合法例外」显式豁免；删目录必须同时删该专项，否则 checker 的 I7 断言会留下死规则。
3. 发布环的能力描述分散在 `system-model.md` §3、`loops.md` §5、`mode-matrix.md` 与 `skill-map.md` 占位区；删除 skill 只影响「skill 存在性」，不影响环的描述。

## Goals / Non-Goals

**Goals：**

- 去掉不可用的 `/and-version-release` 命令，同时保留「发布能力未实现」这一规划事实；
- 清掉 checker 里为该占位桩开的白名单分支；
- 文档引用统一指向 `skill-map.md` 占位区。

**Non-Goals：**

- 不实现发布能力；
- 不改 `deploy/deploy.sh`（它是参考 adapter，不属发布 skill）；
- 不改发布环的门 / 终态定义。

## Decisions

### D1 删目录，不保留「不可见 skill」

- 理由：命令面由目录生成，没有「装了但不可见」的中间态；占位是规划概念，应活在文档。
- 备选与否决：保留目录 + 文档标注（现状）——命令仍在，与「发布环暂不做」冲突。

### D2 checker 专项一并删除

- 删 `PLACEHOLDER` 常量与所有引用分支；`check_skill_contracts.py` 的 I7（frontmatter 许可集）对普通 skill 仍生效。
- 理由：白名单规则只在占位桩存在时有意义；留着就是死代码，且会掩盖未来的同类问题。

### D3 文档改成「能力」而不是「skill」

- `system-model.md` §3、`loops.md` §5 的负责列把 `and-version-release` 改为「发布能力（未实现，见 `docs/reference/skill-map.md` 占位）」；
- `mode-matrix.md` 删 `release` 行（该表只列可调用 skill）；
- 发布环的目的 / 门 / 终态 / 现状描述一字不改。

### D4 与拆分的顺序

- 必须先 `split-skills-single-mode`（28）→ 本 change（27）→ `add-iteration-draft`（28）；三条 change 的 tasks 已按此顺序标注依赖。
- 旧名不登记：删除不是改名；`retired-names.yaml` 只收旧名 → 新名映射。

## Risks / Trade-offs

- **外部记忆**：有人记得 `/and-version-release` 存在，会在调用时得到「不存在」；README 与 skill-map 的占位行解释这一点。
- **发布环描述失锚**：去掉 skill 名后，环描述仍需可引——统一指向 skill-map 占位区，不在两处各写一遍。
- **顺序错位**：若先删再拆，skill 数中间态会与 `mode-matrix` 行数对不上；以 tasks 依赖顺序为准。
