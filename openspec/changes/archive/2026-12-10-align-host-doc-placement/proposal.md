# Proposal

## Why

`dev-notes/host/` 层的落点规则只写到了 `<hostname>/` 这一层就停了，内部形态没有任何约束，实测已经混放四类对象：23 份时间戳运行记录、3 份 `review-*.md` 主题分析、4 份台账副产物（`ledger.jsonl` / `result.json` / `suggestions.json`）、2 份迁移回滚脚本（`.sql`），全部平铺于 `dev-notes/host/LAPTOP-54A5IK37/`。于是一篇操作手册被上一轮迁移（从 `docs/user-guide/windows-nginx-frontdoor.md` 迁出）落在 `dev-notes/host/windows-frontdoor/`——按 `norms/core/AGENTS-docs.md:149`「`dev-notes/host/<hostname>/`（主机治理运行证据，按主机一目录）」判不合规；但改成主机名目录又会把手册埋进已混放四类的证据流水里，问题从「不合规」变成「更难找」。台账 F-155 只登记了「目录名不合规」这个表面症状。

## What Changes

- **正本清源**：`norms/core/AGENTS-docs.md` §1.8 的 `dev-notes/host/` 条补**内部结构判据**——规定 `<hostname>/` 之下哪些对象、以什么形态落、哪些[禁止]平铺（设计方案在 design 留裁决：子目录分层 vs 命名约定分层）。
- `norms/agents-defaults.yaml` `layout.dev_notes` 的 `host/` 子树同步该结构（取值面单源，`AGENTS.md` §六.5）。
- **存量迁移**：`dev-notes/host/windows-frontdoor/frontdoor-nginx.md` 按新结构归位；`windows-frontdoor/` 目录随之消除（若其存在仅因该文件）。
- 迁移时**不回改**运行记录与台账副产物的内容（只动位置；`.sql` 回滚脚本与 `ledger.jsonl` 属证据面，位置变更须留指认）。

## Capabilities

（无——落点规则与文件归位，不改系统行为；`skip_specs: true`，依据 `AGENTS.md` §六.9）

## Impact

- **规范**：`norms/core/AGENTS-docs.md` §1.8（host 条补内部结构）；`norms/agents-defaults.yaml` `layout.dev_notes` 的 `host/` 子树。
- **存量文件**：`dev-notes/host/windows-frontdoor/`、`dev-notes/host/LAPTOP-54A5IK37/` 内 32 份对象（迁位，内容不动）。
- **引用方**：`dev-notes/README.md`（各类唯一生产者总账）若列出 host 内部形态则同步。
- **判据消费者**：`aind-design-audit`（位置关）、`aind-localenv-clean` / `aind-localenv-migrate`（`layout.host` 消费面）。

## 触碰路径

```
norms/core/AGENTS-docs.md
norms/agents-defaults.yaml
dev-notes/host/
dev-notes/README.md
```
