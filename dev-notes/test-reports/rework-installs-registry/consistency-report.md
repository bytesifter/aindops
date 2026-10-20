# change↔代码一致性核对 rework-installs-registry

- 档位（profile）：delivery
- 核对时间：2026-10-20 09:29
- 核对对象（本步重取，口径同前置门禁）：`rework-installs-registry`
- 核对方式：只读（openspec `validate --strict` + `openspec-verify-change` 口径：Completeness / Correctness / Coherence）
- **结论：可复核 CRITICAL 数：0**

## 摘要

| 维度 | 结果 |
|------|------|
| Completeness | 22/23 tasks（1 项经人判留到合并后执行）；13/13 requirements 有实现 |
| Correctness | 13/13 requirements 有实现锚点；delta 中无 REMOVED / RENAMED |
| Coherence | 12 项 design 决策与实现一致，无矛盾 |

## CRITICAL

1. **任务未完成：6.2 本机真实迁移核对**
   - 事实：22/23，`worktree_merge_check --completeness-only` 判 `incomplete`。
   - 判定依据：**无位置证据**（任务清单项，不引用任何 `<file>:<lines>`）。
   - 处置：已按 `verify-standards.md` §二 交人判；人判为「合并后执行的操作性步骤」，放行。该任务只读与 `--dry-run` 部分已通过（dry-run：5 项登记、0 项可写、1 项待清理），未执行的是改写真实 `~/.andops/installs.json` 的半步。

## WARNING

1. **场景「清理不动项目文件」缺少显式断言** — 无位置证据。
   - 实现上 `remove()` 只改登记表（`cli/src/installs.ts:458`），清理流程在 `cli/src/commands.ts:814` 调用它；但集成用例未断言被清理项目录内容保持不变。建议在 `cli/test/cli.test.mjs:334` 的清理用例中补一次目录快照断言。
2. **场景「主 checkout 正常写入」由间接 fixture 覆盖** — 无位置证据。
   - 用例用「无 `.git` 的假仓库」覆盖非 worktree 分支（`detectLinkedWorktree` 在无 `.git` 时返回 `linked:false`），未构造真实 `.git` 目录。行为等价，但非字面覆盖。建议补一个 `.git` 为目录的 fixture。

## SUGGESTION

1. **`and list` 在 v1 下显示"全局源"** — `cli/src/commands.ts:929` 的 v1 分支会把内存中推导出的迁移源作为「全局源」打印，而文件本身没有该字段。建议文案标注「迁移后将采用」，避免读者误以为 v1 已存全局源。
2. **计数粒度** — shell 套件按「套件 = 1」计入，与 pytest / `node --test` 的用例粒度不同；已在证据明细中注明，沿用上一轮口径。
3. **合并门禁档位判定可能漏判本次变更** — `worktree_merge_check.has_code_tasks` 以任务文本是否含「实现」判定是否为代码迭代；本 change 的 tasks 措辞（「改造序列化」「新增 API」「产出清理集合」等）不含该词，预检返回 `tier: 1`（跳过分层证据核对）。建议后续把判据改为「diff 是否触及代码目录」，或在 tasks 中统一使用「实现」措辞；本轮仅记录，不改门禁实现。

## 明细：requirement → 实现锚点

| requirement | delta | 实现锚点 | 覆盖用例 |
|---|---|---|---|
| 登记表不变式自愈 | ADDED | `cli/src/commands.ts:735`、`:814` | `cli.test.mjs:334`、`:381`、`:402`、`:476`、`:670` |
| 登记项可达性判定 | ADDED | `cli/src/paths.ts:49` | `paths.test.mjs`、`cli.test.mjs:773` |
| 全局源种子 | ADDED | `cli/src/commands.ts:253`、`cli/src/installs.ts:349` | `cli.test.mjs:71`、`:94`、`:115` |
| 全局源写入门禁 | ADDED | `cli/src/commands.ts:253`、`cli/src/project.ts`（detectLinkedWorktree） | `cli.test.mjs:731`、`:743`、`:757`；`installs.test.mjs:110` |
| 用户级安装登记表 | MODIFIED | `cli/src/installs.ts:15`、`:243` | `installs.test.mjs:48`、`:59`、`:80`、`:110`、`:139`、`:152` |
| 源解析优先级 | MODIFIED | `cli/src/commands.ts`（resolveUpdateSource / planSourceWrite） | `cli.test.mjs:271`、`:454`、`:466` |
| and update --all 批量遍历 | MODIFIED | `cli/src/commands.ts`（判定顺序与清理集合） | `cli.test.mjs:334`、`:444` |
| 批量计划与一次性确认 | MODIFIED | `cli/src/commands.ts`（计划文案与 confirm） | `cli.test.mjs:334`、`:655`、`:670` |
| 批量状态、失败隔离与退出码 | MODIFIED | `cli/src/commands.ts:912`（strictFailure）、summarize | `cli.test.mjs:334`、`:509`、`:536`、`:773` |
| 批量更新 JSON 输出 | MODIFIED | `cli/src/commands.ts`（jsonOut 的 pruned / pruneCandidates） | `cli.test.mjs:224`、`:334`、`:402` |
| and list | MODIFIED | `cli/src/commands.ts:929` | `cli.test.mjs:559`、`:591`、`:707` |
| --no-register 语义 | MODIFIED | `cli/src/commands.ts`（抑制清理 / 源写入） | `cli.test.mjs:94`、`:192`、`:381` |
| and update --dry-run | MODIFIED | `cli/src/commands.ts`（dryRun 早返回） | `cli.test.mjs:206`、`:402` |

## 结论

可复核 CRITICAL 数：0。1 条 CRITICAL 无位置证据且已人判放行；2 条 WARNING、2 条 SUGGESTION 记账。按 `verify-standards.md` §三，不构成停下条件，闭环继续。
