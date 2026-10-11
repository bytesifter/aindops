# Design

## Context

动机见 `proposal.md - Why`。补充影响本设计的现状与约束：

- **落点权威**：`norms/AGENTS-project.md` §6.3（细化链 `愿景(docs/roadmap.md) → 架构(docs/architecture/) → 技术方案(docs/technical/) → change → 代码`，且「上游缺失 → 先补上游文档」）；`norms/AGENTS-docs.md` §1.2（架构枚举 业务/应用/部署/技术 必备）、§1.8（四层文档分层）、§1.4（格式要点）。
- **现状缺口**：`docs/` 仅 `process-vision.md`（团队级愿景，错位在 `docs/` 根）+ `ops-skills-manual.md`（不属定义类型）；`docs/roadmap.md`、`docs/architecture/`、`docs/technical/`、`getting-started/` 均缺。
- **事实漂移**：`process-vision.md` §五「能力现状」落后实现——漏记审计族（5 skill）、机器域（`and-machine`）、CLI（`andops-cli`）；`dev-notes/proposals/` 落点零填充。
- **单一权威约束**：`AGENTS.md` §六.7——文档不得复述规则正文，只可指针引用。
- **格式约束**：`AGENTS-docs.md` §1.4——禁 `---` 分隔线、标题不跳级、代码块标语言；团队既有实践偏好**纯 ASCII 图**（避免 Unicode 宽度漂移，见归档 `visualize-process-vision-loop`）。
- **本 change 无行为契约变化**（`skip_specs`），交付物为两份文档 + 引用同步。

## Goals / Non-Goals

**Goals:**

- 补齐细化链上游两槽（愿景 + 架构），使后续 change 的「上游确认」有据、`and-design-system-audit` 有合格落点。
- `docs/roadmap.md`：项目愿景 + **与实现对齐**的能力现状 + **未完成清单**（需求/方案环节、发布、生产部署、运维运营）。
- `docs/architecture/README.md`：系统全景（维护者视角 · 1-8 节）。
- `docs/process-vision.md` 退役，活跃下游引用同步改指 `docs/roadmap.md`。

**Non-Goals:**

- 不改 `skills/` / `cli/` / `norms/` 的**行为契约**，不建 spec。
- 不做架构枚举族细分（业务 / 应用 / 部署 / 技术 四篇拆篇）——本次仅 `architecture/README.md` 概览。
- 不处理 `docs/ops-skills-manual.md` 的落点、不建 `getting-started/`、不建 `docs/technical/`。
- **不实现**未完成清单中的能力（需求/方案 skill、`and-release`、生产部署、运维）——本次只登记。

## Decisions

### D1 落点：`docs/roadmap.md` + `docs/architecture/README.md`

细化链的愿景槽与架构槽的权威落点即此两处；`and-design-system-audit` 按 §1.2 枚举校验。

- 备选 `docs/overview.md`（`docs/` 根）：非定义类型，审计标「需人工确认归属」——否。
- 备选 `docs/technical/<topic>/`：职责为「全局技术方案/流程」，非愿景 / 系统全景——否。

### D2 `process-vision.md` 退役方式：**删除**（内容迁入 roadmap）

- 理由：保留薄壳指针会制造「第二权威」与死链维护负担；`AGENTS.md` §六.7 偏好唯一正文。
- 备选：保留薄壳 `> 已迁移至 docs/roadmap.md`——否（同上）。
- 连带：**活跃引用**改指 `docs/roadmap.md`（清单见 D7）；**历史快照**（归档 change、`dev-notes/analysis/*`）不动。

### D3 内容归属映射（process-vision → 两文档）

| process-vision 章节 | 去向 | 说明 |
|---------------------|------|------|
| §一 定位 / §二 两张地图 | roadmap | 保留「愿景 vs 产品路线图」区分 |
| §三 环路骨架（阶段/环节/回边 + 图 + 核心命题） | roadmap | 作「参照系」节 |
| §四 人机分工（当下档/目标档）+ 运行域/后备/交接 | roadmap | 成熟度演进 |
| §五 能力现状 | roadmap | **重写**：与实现对齐（补审计族/机器域/CLI） |
| §六 演进方向 / §七 角色 / §八 边界 / §九 治理 | roadmap | 保留 |
| （新增）未完成清单 | roadmap | 需求/方案/发布/生产部署/运维 |
| （新增）系统结构/三条时间线/机制/扩展点 | architecture/README.md | 愿景不承载「系统长什么样」 |

判据：**愿景回答「往哪走」，架构回答「系统长什么样」**；环路骨架是参照系（愿景侧），组件与流程是系统（架构侧）。

### D4 环节语义固化

roadmap 记录并固定：`交付 = 制品（build/镜像），已建`；`部署 = 开发/测试机部署，已建`；未建收敛为 `发布 / 生产部署 / 运维`。并补记「收口」在环路中的位置（现 7 环节词汇缺此词，而它是团队最重机制）。

### D5 单一权威处理

概览对规则一律「**摘要 + 指针**」：skill 只给一句辨识 + 指向 `SKILL.md`；ops 一族用法指向 `docs/ops-skills-manual.md`；部署契约指向 `norms/AGENTS-deploy.md`；机器域指向 `skills/and-machine/references/machine-standards.md`。

### D6 图格式

环路图**沿用既有纯 ASCII 版**（与团队历史一致、无宽度漂移）；architecture 的流程/结构图用 **Mermaid**（`AGENTS-docs.md` §1.4 推荐）。

### D7 活跃引用同步清单（改指 `docs/roadmap.md`）

- `norms/AGENTS-glossary.md`：§二 多条指针（阶段/环节/回边/人工测试/技能/承载者/深度/运行域/后备-交接/证据/角色）+ 尾「相关文件」。
- `docs/ops-skills-manual.md`：尾「相关文件」。
- `README.md`：`docs/` 条目描述。
- `openspec/config.yaml`：`context` 的 `docs/` 行（可选）。
- `dev-notes/analysis/iteration-efficiency/README.md`：**历史快照，不改**（如需可加一行注记）。

## Risks / Trade-offs

- [两文档体量大 → 维护成本] → 概览保持「摘要 + 指针」，细节留各权威源。
- [roadmap 与 architecture 内容重叠] → 明确分界（往哪走 vs 长什么样），重叠处互指。
- [复述规则 → 违反 §六.7] → 只描述实现形态、不复述规则；可用 `and-design-system-audit` 复核。
- [删除 process-vision → 历史引用死链] → 只改活跃引用；历史 change / 分析不动。
- [架构枚举不齐（仅 README）] → 显式记为已知缺口，后续 change 补四篇。

## Migration Plan

1. 写 `docs/roadmap.md`（迁 process-vision 内容 + 刷新能力现状 + 未完成清单）。
2. 写 `docs/architecture/README.md`。
3. 删 `docs/process-vision.md`。
4. 按 D7 改活跃引用。
5. 复核：`grep -r process-vision` 确认仅剩历史快照命中；可选 `and-design-system-audit` 复核。

**Rollback**：纯文档，无运行态；`git revert` 本 change 提交即可。

## Open Questions

- `docs/ops-skills-manual.md` 是否迁 `docs/user-guide/`（更贴「运行者手册」定位）——留后续 change。
- `getting-started/`（§1.2 无条件必建）缺失——留后续 change。
- 架构枚举四篇（业务/应用/部署/技术）的拆分时机——留后续 change。
