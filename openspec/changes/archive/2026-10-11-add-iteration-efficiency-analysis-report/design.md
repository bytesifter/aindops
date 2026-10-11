# Design

## Context

动机见 `proposal.md`。与本次设计相关的现状约束：

- 文档分层四层的**唯一权威源**是 `norms/AGENTS-docs.md` §1.8；迭代层枚举为 `governance/ requirements/ proposals/ test-plans/ test-reports/`，其中没有"分析报告"类型。
- `norms/agents-defaults.yaml` 的 `layout.dev_notes` 是该枚举的目录布局镜像，二者须同步。
- 规范 §一.2「未定义文档类型规则」要求：出现未定义类型时须人工裁定归属（归档 / 迁移 / 新增类型）。
- 本轮分析（2026-09-25 至 2026-10-09）已在探索阶段完成口径设计与数据核验，结论是：该报告必须采用**双层口径 + rename-aware** 才不误导（依据见下 Decisions D4）。

## Goals / Non-Goals

**Goals:**

- 为"分析报告"在迭代层给出**有规范依据的落点**，消除"未定义类型"缺口。
- 让报告**可复现、无倾向**：口径、数据、命令随报告一并落地。
- 把度量中**被推翻的结论**同样登记，使报告可被独立复核。

**Non-Goals:**

- 不改任何 skill / CLI 的行为契约（无 spec 变化）。
- 不把分析报告放进 `articles/`（其定位为宣传文章，与"无倾向"冲突）。
- 不建自动度量流水线 / CI（超出本期）。

## Decisions

### D1 落点：迭代层新增 `dev-notes/analysis/`（非 articles/、非 docs/）

- 备选 `articles/`：被规范的"宣传文章"定位否掉——本报告要求无倾向。
- 备选 `docs/`：顶层规划层面向"稳定、对外可见的规划"，一份阶段性数据证据放此不伦不类。
- 采纳 B：迭代层定义即"过程产物、对内"，与 `test-reports/` 同族（数据证据）；子目录沿用 `<topic>/` 约定。

### D2 不新增 spec（`skip_specs: true`）

- 本仓的 spec 描述 skill / CLI 的**行为契约**；本变更只动文档与规范，无行为面变化。为过校验而硬造 requirement 是反模式。

### D3 报告结构：`dev-notes/analysis/iteration-efficiency/`

- `README.md` 承载报告主体（结论与曲线）。
- 复杂数据可下沉为按主题单篇（`data-*.md` / `appendix-*.md`），保持单一主题。
- 基调固定为**假设 -> 数据 -> 判决**；判决必须包含被证伪项与残留疑点。

### D4 度量口径（决定"报告长什么样"的关键技术选择）

- **双层**：铸造厂（andops，造能力）/ 工厂（应用仓，用能力）。理由：单层度量会把"造能力"错记为"开销"。
- **分母三口径并列**（不选一个）：自然日 / 活跃日 / 投入当量 EU。理由：三者回答不同问题（世界速率 / 纯吞吐 / 工程效率），单口径会误导。
- **rename-aware**：改名 / 合并与"能力丢失"在口径上必须分离，否则净保留率与身份存活率系统性失真。本轮已实证：所谓"身份存活率 48%"实为改名，能力并未丢失。

### D5 可复现脚本放 `skills/_shared/`（可选落地项）

- 目的：报告数字可一键复现，避免"手算不可核"。
- 边界：只读统计，不改任何 skill 行为；落地前需评估其是否属 `_shared` 公共资产（与 and-* 引用约定一致）。

## Risks / Trade-offs

- [新增文档类型可能被审计判为"未定义归属"] -> 在 `AGENTS-docs.md` §1.8 显式登记 `analysis/`，并核对 `and-norm-audit` 的文档类型判定面是否需同步。
- [报告被误读为宣传或倾向性结论] -> 固定"无倾向"基调，强制包含被推翻结论与残留疑点。
- [样本极短：11 个活跃日、单作者] -> 报告显式标注趋势可信度低、斜率不作结论；结论限定在"回路是否收紧"这类分母无关、可独立读的指标。
- [分母选择敏感导致读数被质疑] -> 采用 D4 三口径并列，任一单口径不单独承重。

## Migration Plan

1. 建 `dev-notes/analysis/iteration-efficiency/`。
2. 更新 `norms/AGENTS-docs.md` §1.8 与 `norms/agents-defaults.yaml` 的 `layout.dev_notes`，登记 `analysis/`。
3. 写报告（口径 + 曲线 + 判决 + 可复现命令）。
4. （可选）落 `skills/_shared/` 统计脚本。

回滚：还原规范两处 + 删除 `dev-notes/analysis/`；无外部依赖，无迁移风险。

## Open Questions

- 无。原"`_shared` 脚本是否本变更内落地"已裁定：纳入本变更，作为**可选**任务组（见 `tasks.md` 第 4 组），apply 前可删。
