# Design

## Context

动机见 `proposal.md` - Why。约束来自规范体系自身：`AGENTS.md` §六.7（主题单一权威）、§六.5（默认目录结构集中 `agents-defaults.yaml`）、§六.1（层成员与触发条件仅在 §二 维护）、§六.3（模态三档）为本 change 判据；§六.9 要求规范内容变更走 `skip_specs`。规范管要求、不改代码。改前已逐处重读四个规范文件确认现状。

## Goals / Non-Goals

**Goals:**

- 把四处「同一主题两处正文 / 两处权威」收敛为单一权威
- 保持规则语义不变（只搬归属与引用方式，不改要求）

**Non-Goals:**

- 不改 `norms/agents-defaults.yaml`（`layout.test` 保留）
- 不重排 defaults 文件措辞（其头部自称「兜底默认」与 `layout.docs` 注释含「强制落点」之间的紧张属另一主题）
- 不引入新规则、不改任何 skill / CLI

## Decisions

### 决策1：A1 只删 `AGENTS-test.md` 内联树，保留 `layout.test`

**选择**：删除 `AGENTS-test.md` §二 第 37–42 行内联的 `tests/` 树；保留第 35 行指针与 `agents-defaults.yaml` 的 `layout.test`。

**理由**：全体系每个 `layout.*`（java / go / python / typescript / docs / test / dev_notes / notebook / monorepo）都住在 `agents-defaults.yaml`、规范正文只留指针（§六.5）。`layout.test` 无特殊；重复的是 `test.md` 又贴了一遍树。分层本身是规则（住 `test.md` §一 的层表），目录**渲染**是默认值（住 defaults）——两码事。

**替代方案**：删 `layout.test`、保留 `test.md` 树——否决。那会让 `tests` 成为 `layout.*` 中唯一例外，且 `test.md` §二 已是指针写法，为删指针所指而先删指针，方向相反。

### 决策2：A2 `AGENTS-openspec.md` §一 去复述

**选择**：§一 第 9 行改为「规范内容变更走 `skip_specs`、`openspec/specs/` 只保留 skill 行为契约（见 `../AGENTS.md` §六.9）」。

**理由**：§六.7 禁止复述规则正文；且 §一 开头自称「边界表述唯一权威源」，与 §六.9（规范 vs spec 边界）形成权威重叠。去复述即同时消除违 §六.7 与权威重叠。

**替代方案**：保留复述、删 §六.9 条文——否决。§六.9 是体系元规则，权威高于触发层文件。

### 决策3：A3 `AGENTS-deploy.md` 触发条件回归 §二

**选择**：首部「归属」行改为「归属：触发层（触发条件见 `../AGENTS.md` §二）」；「读者」行补「废弃 skill」。

**理由**：§六.1 规定触发条件仅在 §二 维护；现 deploy 复述触发条件且漏「废弃」，与 §二 第 54 行不一致，属 §六.1 + §六.7 双违。

**替代方案**：只在 deploy 行补「废弃」使其与 §二 一致——否决。复述本身已违规，且 §二 将来再变仍会漂移。

### 决策4：A4 `AGENTS-language.md` §7.1 划边界而非强行统一用词

**选择**：在 §7.1 引言声明其为「**散文**译法参考」，并加一句「**规范文件内**的模态标记以 `../AGENTS.md` §六.3 三档为准」。

**理由**：§7.1 服务散文里 RFC 2119 词的中译（`不得 / 应该 / 可以` 是自然中文）；§六.3 服务 `AGENTS-*.md` 内的模态标记。两者对象不同，宜划边界。

**替代方案**：把 §7.1 用词改成与 §六.3 完全一致（一律 `必须 / 禁止 / 推荐`）——否决。会在散文里造出别扭中文，且 §7.1 明标「示例，非完整清单」，本就不是标记权威。

## Risks / Trade-offs

- [删复述时该处恰是唯一细节所在] → 逐处先核对权威源（§六.9 / §二 / §六.3 / `layout.test`）已含同等细节，再删
- [A3 改「读者」措辞影响 skill 加载判断] → 「读者」是说明性文字、非触发条件；触发判断仍由 §二 + skill 自身决定，补「废弃」只为与 §二 一致
- [四处分散易漏] → tasks 逐文件列点，末项统一跑 `check_norms.py` + `openspec validate`

## Migration Plan

- **apply**：按 tasks 修改 4 个规范文件并更新元数据；运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate converge-norm-topic-authority`
- **回滚**：`git revert` 四个规范文件，无数据迁移
- **归档**：无 spec 变更（`.openspec.yaml` `skip_specs: true`）

## Open Questions

（无）
