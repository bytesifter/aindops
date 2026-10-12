# Proposal

## Why

规范体系已确立**主题单一权威**（`AGENTS.md` §六.7：同一主题规则正文仅一处权威，其余只可指针引用）。但逐条核对后仍有 4 处「同一主题两处正文 / 两处权威」，且都是"改一处忘一处"的漂移根因：

- `norms/AGENTS-test.md` §二 第 35 行已经写了「结构默认见 `agents-defaults.yaml` 的 `layout.test`」指针，第 37–42 行**又原样内联了一遍同一棵 `tests/` 树**——默认目录结构重复，破坏 §六.5「默认值集中一处」。
- `norms/AGENTS-openspec.md` §一 第 9 行**复述**了 `AGENTS.md` §六.9 的规则正文（「规范内容变更走 skip_specs」），而 §一 开头又自称「边界表述的唯一权威源」，与 §六.9 形成权威重叠。
- `norms/AGENTS-deploy.md` 首部「归属」行**复述触发条件**，且与 `AGENTS.md` §二 第 54 行**不一致**（§二 含「废弃 skill」，deploy 只写「收口 / 看管」）；读者行同样漏「废弃」。
- `norms/AGENTS-language.md` §7.1 给出 `MUST→必须 / SHALL→应 / SHOULD→应该 / MUST NOT→不得` 一套规范词译法，与 `AGENTS.md` §六.3 的模态三档 `[必须] / [禁止] / [推荐]` 并存且用词不一，两套规范性词汇表边界未划。

这四处不涉及任何规则语义的改动（只收敛归属与引用方式），但需要一次性收敛，否则每轮审计都要重新识别一遍。

## What Changes

- **A1 `norms/AGENTS-test.md`**：删除 §二 内联的 `tests/` 树（第 37–42 行），保留第 35 行「结构默认见 `./norms/agents-defaults.yaml` 的 `layout.test`」指针。`agents-defaults.yaml` 的 `layout.test` **不动**（它是默认目录结构的集中落点，全体系 `layout.*` 皆如此）。
- **A2 `norms/AGENTS-openspec.md`**：§一 第 9 行由「复述 §六.9 正文」改为纯指针（权威为 `../AGENTS.md` §六.9）。
- **A3 `norms/AGENTS-deploy.md`**：首部「归属」行的触发条件改为指针（权威为 `../AGENTS.md` §二，按 §六.1 触发条件仅 §二 维护）；「读者」行补「废弃 skill」。
- **A4 `norms/AGENTS-language.md`**：§7.1 明确其定位为「散文译法参考」，并声明**规范文件内的模态标记**以 `AGENTS.md` §六.3 三档为准，划清 §7.1 与 §六.3 的边界。
- 更新涉改规范文件的「最后更新 / 版本」元数据（成对、无重复行）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更，无 spec 级行为契约变化；按 `AGENTS.md` §六.9 本 change 在 `.openspec.yaml` 声明 `skip_specs: true`）

## Impact

- **修改规范文件**：`norms/AGENTS-test.md`、`norms/AGENTS-openspec.md`、`norms/AGENTS-deploy.md`、`norms/AGENTS-language.md`
- **明确不改**：`norms/agents-defaults.yaml`（`layout.test` 保留）；任何 skill / CLI 代码
- **spec**：无 delta（`skip_specs: true`）
- **校验**：运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate converge-norm-topic-authority`
