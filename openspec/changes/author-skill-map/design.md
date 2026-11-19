# Design

## Context

见 `proposal.md` - Why。设计侧三个事实：

1. `docs/reference/skill-map.md` 已在固化轮写入（含 28 个可调用 skill、五环图、远期占位），但当前树还是 17 skill；
2. `docs/README.md` 的四处登记（类型表 / 阅读路径 / 目录树 / 文档清单）已完成，`check_docs.py` 当前 rc=0；
3. `system-model.md` 自述是「系统模型单一权威」，architecture 下不应出现第二份环 / skill 正文。

## Goals / Non-Goals

**Goals：**

- skill-map 与最终 28 个目录逐名一致（`skills/` = `.dsh/skills/` = manifest = 文档表）；
- 五环图与图下列表一致；发布 / 运营留白段保留；
- 占位区口径稳定：只写「能力」，不写 `and-` 目录名、不写命令形态。

**Non-Goals：**

- 不复制 `mode-matrix.md` 的 mode 明细（skill-map 只到「环 × 对象 × 能力 → skill」一层）；
- 不新增 `docs/architecture/` 下的环图正文；
- 不改 `loops.md` / `system-model.md` 的规则正文（只改 `move-version-placeholder-to-docs` 涉及的引用）。

## Decisions

### D1 reference 单一落点

- 环图、目标清单、占位、命名口径全部在 `docs/reference/skill-map.md`；architecture 保持单一权威。
- 理由：避免「两处架构正文」的同步债；reference 的定位就是查表。

### D2 图随表

- 五环图之后紧跟「目标态 28」表；图上站名与表内 skill 名使用同一套标签，改一处必须同步另一处（check_docs 只查链接，语义靠本 change 的人工对拍）。

### D3 占位规则

- 占位区只列能力（release / approve / deploy / rollback、monitor / incident / feedback、基础设施对象面）；
- [禁止] 出现 `and-` 前缀目录名或 `/` 命令形态；[禁止] 计入 `mode-matrix` 与 manifest。

### D4 依赖顺序

- 必须在 `split-skills-single-mode`（28）、`move-version-placeholder-to-docs`（27）、`add-iteration-draft`（28）之后做最终对齐；
- 若顺序反过来，skill-map 会短暂与目录不一致，准出时会被 `author-skill-map` 自己的验收项抓到。

## Risks / Trade-offs

- **图与实现漂移**：图是现状快照，skill 变则图变；本 change 是唯一收口点，后续 skill 变化必须同步。
- **与 mode-matrix 重复**：skill-map 只列到能力层，mode 明细留在 mode-matrix；两层边界写进 §1 定位。
- **check_docs 只保链接**：语义一致性（28 = 28）靠本 change 的验收命令，不靠 checker。
