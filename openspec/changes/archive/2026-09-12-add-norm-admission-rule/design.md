## Context

动机见 `proposal.md` - Why。来源：探讨「什么进 / 不进规范」时发现准入规则只有碎片。承接方向乙的结论：规范文件是文档，规范改动走 `skip_specs`，权威在 `AGENTS.md`（团队公共规范），内部 spec 只作记账。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 立一条统一的「规范准入」总则，回答内容去向
- 补齐「项目特定信息」「代码 / 脚本 / 测试 / 密钥」两类
- 落进团队公共规范（`AGENTS.md` §六）

**Non-Goals:**
- 不改任何 spec（本条 `skip_specs`）
- 不处理「norm-layer-model 等记账 spec 的退役 / 改名」（另议）
- 不改其他规范文件

## Decisions

### 决策1：落点是 AGENTS.md §六（团队公共规范）

**选择**：新增第 8 条写入 `AGENTS.md` §六。

**理由**：§六 是「适用于所有 `AGENTS-*.md` 的元规则」的家；规范是团队产品，`AGENTS.md` 是权威。逐层——`norm-layer-model` 是 openspec 内部记账（gitignore、不随规范部署），不承载团队公共规则。

### 决策2：写成指针式总则，不重复 §六.5/§六.6

**选择**：第 8 条只做「总则 + 指针」：引用 §六.5（默认值分离）、§六.6（事实纪律）、§五（项目根 AGENTS.md 指针式），再补齐两类。

**理由**：§六.7「主题单一权威」——总则与分则不得就同主题重复正文；指针化避免漂移。

### 决策3：本条 skip_specs

**选择**：`.openspec.yaml` 设 `skip_specs: true`，不产 spec delta。

**理由**：规范文件是文档，规范改动属文档改动；OpenSpec 指引明确「docs 类改动用 skip_specs」。这也避免继续把文档内容硬做成行为 spec（方向乙）。

### 决策4：内容去向表（总则正文）

**选择**：

| 内容 | 去向 |
|------|------|
| 约定性规则（跨项目稳定） | 用户级 `AGENTS-*.md` |
| 已核实的事实（必要时附出处） | 用户级 `AGENTS-*.md` |
| 可迭代默认值（版本 / 结构） | `agents-defaults.yaml` |
| 项目特定信息（目录 / 约定 / 放置规则） | 项目 `openspec/config.yaml` 的 `context` |
| 未核实的事实断言 | 不进（或标「未验证」的示例） |
| 代码 / 脚本 / 测试 / 密钥 / 数据 | 不进规范 |
| 项目根 `AGENTS.md` | 指针式，不承载上面任何内容 |

## Risks / Trade-offs

- [总则与 §六.5/6 措辞不一致] → 总则只指针、不抄细则；细则仍在 §六.5/6
- [「代码等不进规范」是否过强] → 指"不作为规范条文"；示例代码仍可出现在规范中（作示例）
- [与其他规范文件潜在冲突] → 本条只管"准入"，**不追溯**既有规范内容是否合规（追溯由 audit-norms）

## Migration Plan

- apply：`AGENTS.md` §六 增第 8 条 → 校验
- 回滚：`AGENTS.md` 可 git 还原
- 归档：无 spec 变更（`skip_specs`）

## Open Questions

- `norm-layer-model` 等 4 个「规范内容类」 spec 的退役 / 改名——另开 change
