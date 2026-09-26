## Context

动机见 `proposal.md` - Why。约束承接 B1：`norm-layer-model` 已确立「层归属单一权威」，本 change 把同一思路推广到「主题单一权威」与「引用单向可达」。当前 `openspec/` 无活动 change；相关文件内容已在 B1 后重读确认。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 落地「主题单一权威」：每主题一处权威文本，其余仅指针
- 落地「引用单向且可达」：消除死引用与循环引用
- 一次性清掉六类残留：openspec↔project 重复、language 死引用、循环引用、四处双写、死指针/无锚点、过时 skill 表

**Non-Goals:**
- 不改父子规范边界与 `articles/` 三方结构（B3）
- 不修语言栈规范内容硬错（B4）
- 不做全量空格/模态替换（B5）
- 不改任何规范的实际规则语义（只搬运归属与引用方式）

## Decisions

### 决策1：主题 → 权威源归属表

**选择**：

| 主题 | 权威源 |
|------|--------|
| 语言政策（对话/文档/注释/提交信息/产物） | `AGENTS-language.md` |
| 注释原则与通用格式 | `AGENTS-comments.md` |
| 文档格式与目录结构 | `AGENTS-docs.md` |
| 提交信息格式 | `AGENTS-project.md §5.1` |
| 临时文件存放 | `AGENTS-project.md §5.2` |
| 文档项目清理时机 | `AGENTS-notebook.md §三` |
| TDD / 质量门禁 / 归档一致性 / 上游确认 | `AGENTS-project.md §6` |
| openspec skill 阶段钩子 | `AGENTS-openspec.md` |
| 项目内目录结构 | 各项目 `openspec/config.yaml` 的 `context` |

**理由**：权威 = 该主题最基础的落点（横切 > 项目层；流程 > 复述）。其余文件只留指针。

**替代方案**：把 `openspec.md` 整个并入 `project.md`——否决，`openspec.md` 是触发层，仅在 openspec 操作时加载，其「skill 阶段钩子」属触发层独有。

### 决策2：openspec.md 薄钩子化

**选择**：`openspec.md §一/§二` 的规则正文删除，改为「阶段 / 触发时机 / 检查 / 依据」薄表，依据列指向 `./AGENTS-project.md §6.1/§6.2/§6.3` 或 `./AGENTS-docs.md §三`；§三 config.yaml 模板保留（本文件独有）。

**理由**：钩子价值在「何时查什么」，规则正文已有权威。逐字重复是漂移根因。

### 决策3：language.md 不外派，引用单向

**选择**：删 `language.md:54/:58` 指向 `docs.md`/`comments.md` 的指针；`docs.md`/`comments.md` 保留 → `language.md` 的单向指针。

**理由**：`language.md` 是横切层语言权威，向程序层文件外派核心规则会造成死引用（配置/文档项目不加载 docs/comments）与循环。

### 决策4：双写按「格式 vs 语言 / 流程 vs 落点」拆

**选择**：
- `docs.md §1.5`：语言部分删，仅指针 `language.md`（消除与 §八 的强度冲突）
- `docs.md §1.7`：细化链/升级类必须 → 指针 `project.md §6.3`；保留文件落点
- `project.md §5.1`：语言部分（描述用中文/开源例外/产物中文）→ 指针 `language.md`；保留格式
- `notebook §三`：存放规则 → 指针 `project.md §5.2`；保留文档项目清理时机

**理由**：同一主题按「谁更基础」切分，各留其本分，互不复述。

### 决策5：过时 skill 表并入本批

**选择**：`openspec.md §四` 的 skill 表按 `.opencode/skills/openspec-*` 实装更正（删 `new-change/continue-change/verify-change`，补 `sync-specs/update-change`）。

**理由**：属「残留过时」，与去重同批处理成本最低；不涉及行为契约，仅文件清单更正。

## Risks / Trade-offs

- [改 `language.md`/`docs.md` 影响所有项目的加载内容] → 逐条核对权威源已含同等或更强细节，再删复述
- [openspec.md 薄化丢失钩子信息] → 保留「阶段/触发时机/检查/失败处理」，仅删规则正文
- [删除复述后细节实际只存在于被删处] → 迁移前确认权威源覆盖，缺则先补权威源
- [规范文件多、易漏] → tasks 逐文件列点，末项统一跑一致性脚本 + validate

## Migration Plan

- apply：按 tasks 修改 7 个文件；运行 `.githooks/check-spec-consistency.sh` 与 `openspec validate`
- 回滚：规范文件可 git 还原；主 spec 删除 `norm-layer-model` 增量
- 归档：sync `norm-layer-model`（新增 1、修改 1）到主 spec

## Open Questions

（无）
