## Context

架构文档落点 `docs/*-architecture.md`（平铺 glob）与 `technical/` 目录形态不对称，且无类型约束；myagent 的 interface-architecture.md（对外接口契约）混入架构族暴露问题。修正方向：架构落点目录化 + 类型枚举 + 未定义文档类型必选人工确认。动机与范围见 proposal.md。

现状约束：
- 架构落点 `docs/*-architecture.md` 出现在 7 处（AGENTS-docs §1.2/§2.3/§三、AGENTS-project §6.3、AGENTS-openspec §二、doc-lifecycle-flow、openspec-upstream-audit）
- 两套主 spec（doc-lifecycle-flow、openspec-upstream-audit）需 MODIFIED delta
- design-system-audit 为规范驱动，不硬编码架构落点，无需改 spec；references 需补枚举判归属说明

## Goals / Non-Goals

**Goals:**
- 架构落点目录化 `docs/architecture/`（7 处统一）
- 架构类型枚举：必备 业务/应用/部署/数据/技术；可选 安全/集成与开放；枚举外不属架构
- 未定义文档类型必选人工确认（通用规则）
- 对 myagent 生效：interface-architecture.md 不再属架构，走人工确认

**Non-Goals:**
- 不在规范中标注 interface 等未定义文档的归属（人工确认决定）
- 不迁移 myagent 文件（项目活，另开）
- 不改动 design-system-audit spec 行为（规范驱动自动跟随）

## Decisions

### D1：架构落点目录化

`docs/*-architecture.md` → `docs/architecture/`，7 处同步。与 `technical/` 目录形态对齐，架构文档按类型分篇置于目录内。

### D2：架构类型枚举

| 类别 | 必备/可选 | 覆盖内容 |
|------|----------|---------|
| 业务 | 必备 | 业务域、能力、流程 |
| 应用 | 必备 | 系统组件、模块、编排、组合根 |
| 部署 | 必备 | 部署拓扑、环境、运行时依赖 |
| 数据 | 必备 | 数据模型、存储、流转 |
| 技术 | 必备 | 技术选型、技术栈、基础设施 |
| 安全 | 可选 | 认证授权、威胁模型、数据安全 |
| 集成与开放 | 可选 | 系统集成、开放接口、生态接入 |

**枚举外类型不属架构**（如 `interface-architecture.md` 是对外接口契约，非架构）。前端架构归应用架构、领域架构归业务架构，不单列。

### D3：未定义文档类型必选人工确认

AGENTS-docs.md 新增通用规则：文档类型 SHALL 有规范落点/枚举归属；出现未定义类型时审计标注「需人工确认归属（归档/迁移/新增类型）」，理论不应存在。不指定未定义文档具体去处（归属由人定）。

### D4：skill 仅微调 references

design-system-audit references/audit-criteria.md 补：按枚举识别文档类型归属；枚举外/未定义类型 → 标注需人工确认。SKILL.md 主体不变（规范驱动）。

## Risks / Trade-offs

- [架构目录化触发存量项目（myagent）文件迁移] → 迁移是项目活，本 change 只改规范；规范改完项目按新落点迁移后即合规
- [枚举可能漏类型（未来出现新模式）] → 枚举外不属架构 + 未定义文档人工确认规则兜底：漏枚举的文档会被拦截，由人决定新增类型
- [技术架构设为必备可能对小项目过重] → 用户明确要求；可后续按需调

## Migration Plan

apply 修改 AGENTS-docs.md（§1.2 目录树 + 新增枚举与未定义规则 + §2.3 + §三 + 版本元信息）、AGENTS-project.md §6.3、AGENTS-openspec.md §二、skills/audit-design-system/references/audit-criteria.md；归档时两套主 spec MODIFIED delta 合入。myagent 迁移（4 篇架构 → docs/architecture/，interface 人工确认）由项目侧执行。

## Open Questions

- 无（讨论已收敛）
