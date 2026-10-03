# Design

## Context

现状（见 `proposal.md - Why`）：openspec 与 AGENTS-*.md 的边界散落多处，无总纲。探索阶段已确认方案甲：边界正文放 `AGENTS-openspec.md`（openspec 主题唯一权威源），`AGENTS.md` §六.9 只补指针。约束来自规范体系：§六.7 主题单一权威（openspec 主题正文仅在此维护）、§六.3 模态、§六.9 规范与 spec 边界、§六.2 元数据。

## Goals / Non-Goals

**Goals:**
- `AGENTS-openspec.md` 开头新增边界总纲（五条），成为 openspec 与规范体系关系的唯一权威表述
- `AGENTS.md` §六.9 补指针，保持 §六 精简
- 只改规范正文，不触碰任何 spec / skill / 代码

**Non-Goals:**
- 不动 `AGENTS-openspec.md` 既有规则正文（tasks 组织 / 钩子检查 / 配置 / worktree 分治）——只新增 §一 并顺延编号
- 不扩写 `AGENTS.md` §六.9 正文（保持指针式，§三 / §六.7）
- 不处理 openspec 工具原生强制部分（§六.10 已覆盖，不重复）

## Decisions

### D1：边界总纲放 AGENTS-openspec.md 新增 §一，原小节顺延

**选择**：在 `AGENTS-openspec.md` 开头插入「openspec 与规范体系的边界」作为新的 §一（原 §一 tasks 组织规则 → §二，§二 钩子 → §三，§三 配置 → §四，§四 工具用法 → §五，§五 worktree → §六）。

**理由**：§六.7 主题单一权威——openspec 主题正文只在 `AGENTS-openspec.md` 维护；文件开头放定位/总纲符合「先总后分」结构，读者先读到边界再读操作规则。备选方案乙（扩写 AGENTS.md §六）否决：AGENTS.md 是路由表（§三 指针式），塞总纲正文违反精简原则。

### D2：五条边界正文，模态对齐 §六.3

**选择**：五条内容分别为定位（引擎 vs 规则层）、成果物 vs 加工工具、skip_specs 边界、关系继承、自指闭环；用陈述 + 必要处 `[必须]` 模态（如「规范内容变更 [必须] 走 skip_specs」）。

**理由**：这五条是探索阶段确认的完整认知（引擎/规则、成果物/工具、修宪闭环、继承），缺一不可；用陈述句为主、关键约束处加模态，避免过度规则化（§六.6 事实纪律）。

### D3：AGENTS.md §六.9 补指针，不改正文

**选择**：§六.9 末尾追加一句「openspec 与规范体系的完整边界（引擎 vs 规则层 / 成果物 vs 加工工具 / 关系继承 / 自指闭环）见 ./norms/AGENTS-openspec.md §一」。

**理由**：§六.9 现为单条指针，补一句指向更完整的总纲，保持 §六 精简与主题单一权威（§三 / §六.7）。

## Risks / Trade-offs

- [§编号顺延导致既有交叉引用失效] → 本 change 内同步检查 `AGENTS-openspec.md` 自身引用（如 §二 钩子表内「§3.1」「§五」）与外部引用（AGENTS.md §二 触发层指向文件级，不受小节号影响；grep 确认无对 §一~§五 的精确小节引用），全部更新为新编号。
- [五条总纲与既有散落表述（AGENTS-docs §1.8、AGENTS-test §3.2）强度不一] → 本次只新增总纲并保留既有局部表述作为「应用实例」；统一收拢留待后续（非本 change 范围）。
- [「关系继承」涉及其他项目行为，规范层难以验证] → 表述为规范声明（陈述句），由审计 skill（and-norm-audit 交叉引用维度）兜底校验一致性。

## Migration Plan

纯规范正文修改，无代码部署。实施即 `AGENTS-openspec.md` 插入 §一 + 顺延编号 + 更新内部引用与元数据，`AGENTS.md` §六.9 补指针 + 更新版本号；不涉及回滚逻辑（git 可 revert）。

## Open Questions

无——探索阶段已确认方案甲与五条正文内容。
