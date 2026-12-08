# Proposal: converge-audit-value-board

## Why

`aind-worktree-audit` 在 2.x 扩面后同时背了两个产品面：一层是「在途价值看板」（什么还在途、值不值得、下一步），另一层是 E1-E4 / ns / 镜像的环境残留对账。两者共享一次采集，却混在同一张结论页：5 秒扫读面被残留清单与残留动作词占据，主题句「什么还在途」被对账计数稀释（`skills/aind-worktree-audit/SKILL.md:33-39`、`references/audit-standards.md:169-189`、`skills/_shared/templates/worktree-audit-report.md:18-31`）。同时看板把「在途」与「值得」并置，而四象限明确包含「不值得」与「弃坑候选」，文档未交代「价值」是判定动作还是集合断言，读者会把「价值看板」误读为「都有价值」（`audit-standards.md:73-93`）。本 change 把产品面收敛为一个：结论页只答三个问题，残留只作证据附录的交接面；并冻结措辞与模板口径，避免下一轮实现继续沿用双产品结构。

## What Changes

- **产品面单一定义**：`aind-worktree-audit` 的人读产品 = 「在途价值看板」结论页，只答「什么还在途 / 值不值得 / 下一步」；证据附录 = 覆核与交接面，不构成第二产品。
- **结论页去对账**：删除结论页「残留清单」表与残留动作词；头条不再带「残留 x 条」。E1-E4 / ns / 镜像与候选清单只进附录「对账清单（E1-E4 / ns / 镜像）」，逐条保留对象、它是什么、处置、交谁、复核命令，供 `aind-env-tidy` / `aind-feature-discard` 复用。
- **措辞裁决**：看板的「价值」= 对每个在途对象判「值不值得」的动作，不是「都有价值」的集合断言；保留「不值得 / 裁决 / 弃坑候选」象限，正面侧统一用「值得 / 推进」，[禁止] 使用「有价值对象 / 无价值对象」等集合表述。四象限的「否」是答案，不是在看板之外的例外。
- **报告模板同步**：结构唯一权威 `worktree-audit-report.md` 同步改——结论页由四块收为三块（头条 / 只读声明 / 动词要点），附录新增对账清单段；填写规则与版本记录同步；`skills/` 源与 `.dsh` 镜像一致。
- **单源与下游**：保留附录对账清单，使 `aind-env-tidy` 的「复用优先、缺失自跑并记因」盘点读取条款（`skills/aind-env-tidy/SKILL.md:66`）继续可复用；本 change 不改 tidy / discard 的行为与文本，不恢复已删除的旧架构条文。
- **指标消费后置（写明）**：本 change **不消费** D-46（`derive-loop-ops-metrics`）与 D-44（`derive-context-cost-ledger`）的派生指标。看板仍只以盘点引擎字段（`last_activity` / `stale_days` / 勾选比分等）为准，不新增取数面、不自行派生。待两条口径落定后，另以独立 change 决定是否在附录或看板加列；本 change 不预留伪字段。

## Capabilities

无 spec 变更（`skip_specs: true`；本仓 `openspec/` 不设 specs，见 `AGENTS.md` §六.9）。行为落点：

- `skills/aind-worktree-audit/SKILL.md`：产品面、义务、执行流程与报告口径的编排层。
- `skills/aind-worktree-audit/references/audit-standards.md`：结论页 / 附录切分、象限与动作词、排版禁令的判据层。
- `skills/_shared/templates/worktree-audit-report.md`：报告结构唯一权威（结论页三块 + 附录对账清单）。
- `.dsh/skills/` 下同名三份副本：分发镜像，行为口径与源一致。

## Impact

- 改动：`skills/aind-worktree-audit/SKILL.md`、`skills/aind-worktree-audit/references/audit-standards.md`、`skills/_shared/templates/worktree-audit-report.md` 及 `.dsh/skills/` 同名镜像。
- 只读下游：`aind-env-tidy`（附录对账清单复用）、`aind-feature-discard`（候选清单消费）、`aind-feature-qualify` / `aind-feature-admit`（在途去向词表）；均不改文本。
- 证据指针失效：台账 D-10 引用的 `docs/architecture/lines/environment.md:27-37` 已在 3.x 文档骨架重构（commit `6b537f36`）整文件删除；其「盘点读取单源 / tidy 禁止自行盘点」条文不再存在于 HEAD。现行载体 = `skills/aind-env-tidy/SKILL.md:66`（复用优先、缺失自跑并记因）与 `docs/reference/skill-map.md:114` / `docs/reference/objects.md:60`（盘点 owner）。本 change 不改 `docs/`，也不恢复旧条文；台账证据列由 master 侧维护，feature 侧不改。
- 不做：盘点引擎（`skills/_shared/worktree_inventory.py` 等）零改动；不新增 / 删除 E 编号；不引入严重度 / 优先级；不追改历史报告；不消费 D-46 / D-44 指标；不新增报告 schema 类型。

## 触碰路径

```text
skills/aind-worktree-audit/SKILL.md
skills/aind-worktree-audit/references/audit-standards.md
skills/_shared/templates/worktree-audit-report.md
.dsh/skills/aind-worktree-audit/SKILL.md
.dsh/skills/aind-worktree-audit/references/audit-standards.md
.dsh/skills/_shared/templates/worktree-audit-report.md
```
