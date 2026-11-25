# 规范迁移映射（迁移期临时件）

> 用途：`align-norm-tiers` 阶段 3 的文件 / 章节 / 锚迁移对照。收尾后随迭代归档；不作为长期规范。

## 一、文件迁移（路径级）

| 旧路径 | 新路径 | 归属层 |
|---|---|---|
| `norms/AGENTS-writing.md` | `norms/core/AGENTS-writing.md` | 核心层 |
| `norms/AGENTS-project.md` | `norms/core/AGENTS-project.md` | 核心层 |
| `norms/AGENTS-skill.md` | `norms/core/AGENTS-skill.md` | 核心层 |
| `norms/AGENTS-glossary.md` | `norms/core/AGENTS-glossary.md` | 核心层 |
| `norms/AGENTS-article.md` | `norms/core/AGENTS-article.md` | 核心层 |
| `norms/AGENTS-notebook.md` | `norms/core/AGENTS-notebook.md` | 核心层 |
| `norms/AGENTS-feishu.md` | `norms/core/AGENTS-feishu.md` | 核心层 |
| `norms/AGENTS-code.md` | `norms/core/AGENTS-code.md`（§三 拆出默认） | 核心层 |
| `norms/AGENTS-test.md` | `norms/core/AGENTS-test.md`（§三 / §四 拆出流程） | 核心层 |
| `norms/AGENTS-docs.md` | `norms/core/AGENTS-docs.md`（§二 / §三 拆出流程） | 核心层 |
| `norms/AGENTS-openspec.md` | `norms/flow/AGENTS-openspec.md` | 流程层 |
| `norms/AGENTS-deploy.md` | `norms/flow/AGENTS-deploy.md` | 流程层 |
| `norms/AGENTS-priority.md` | `norms/flow/AGENTS-priority.md` | 流程层 |
| `norms/agents-defaults.yaml` | `norms/defaults/agents-defaults.yaml` | 默认值层 |
| `norms/retired-names.yaml` | `norms/core/retired-names.yaml` | 核心层 |
| `skills/_shared/references/<19 件契约>` | `norms/core/<同名>`（skill 侧保留同名生成快照） | 核心层 |

## 二、拆分后的章节映射

| 旧锚 | 新位置 |
|---|---|
| `AGENTS-code.md §3.1`（TS） | `norms/defaults/code-ts.md`（无章节锚） |
| `AGENTS-code.md §3.2`（Vue） | `norms/defaults/code-vue.md` |
| `AGENTS-code.md §3.3`（Java） | `norms/defaults/code-java.md` |
| `AGENTS-code.md §3.4`（Spring Cloud） | `norms/defaults/code-spring-cloud.md` |
| `AGENTS-code.md §3.5`（Python） | `norms/defaults/code-python.md` |
| `AGENTS-code.md §3.6`（Go） | `norms/defaults/code-go.md` |
| `AGENTS-test.md §3.1` | `norms/flow/AGENTS-test-flow.md §1.1` |
| `AGENTS-test.md §3.2` | `norms/flow/AGENTS-test-flow.md §1.2` |
| `AGENTS-test.md §4.1`–`§4.5` | `norms/flow/AGENTS-test-flow.md §2.1`–`§2.5` |
| `AGENTS-test.md §五`（语言专项） | `norms/core/AGENTS-test.md §三` |
| `AGENTS-docs.md §2.1`–`§2.3` | `norms/flow/AGENTS-docs-flow.md §1.1`–`§1.3` |
| `AGENTS-docs.md §三`（变更-文档映射） | `norms/flow/AGENTS-docs-flow.md §二` |

## 三、未迁移（保持原位）

- `norms/business/*` 与 `cli/templates/norms/business/*`：默认值层的模板源与项目复制件（机制不变）。
- `skills/*/references/*-standards.md`：流程层执行标准，随 skill 分发；阶段 4 再做去重。
- `skills/_shared/references/*`：19 件为生成快照（`[禁止]` 手改，改 `norms/core/` 后跑 `sync_core_snapshot.py`）。
