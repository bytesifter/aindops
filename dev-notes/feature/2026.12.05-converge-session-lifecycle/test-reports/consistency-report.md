# change↔代码一致性核对报告 2026.12.05-converge-session-lifecycle

- 时间：2026-12-06T20:32:00+08:00
- 分支：`feature/converge-session-lifecycle`
- 档位（profile）：`delivery`
- 核对面：本迭代 change 清单 6 件（`model-child-session-lifecycle` / `add-stash-lifecycle-object` / `add-iteration-abandon-skill` / `tidy-child-session-channel` / `add-session-reclaim-trigger` / `align-localenv-declaration-key`）
- 工具留痕：`openspec validate <change>` 6/6 valid；`openspec doctor --json` 返回 `root.healthy=true`、`status=[]`（spec/change 关系面）。本仓 openspec CLI 无 change↔代码一致性子命令（`openspec --help` 无 verify/check 面），核对按「工件声明 ↔ 本轮 diff ↔ 契约 / 代码落点」逐 change 执行。
- 判定档位说明：按 finding 的证据强度——仅引用 `<file>:<lines>` 的 CRITICAL 停下；其余记账继续（`references/verify-standards.md` §四）。

## 结论

**可复核 CRITICAL 数：0**

## CRITICAL（带 `<file>:<lines>` 证据）

无。

## WARNING / SUGGESTION（记账继续）

| 编号 | 等级 | 内容 | 位置证据 | 处置 |
|---|---|---|---|---|
| W-1 | WARNING | F-151 把 `delete-session.consumes` 扩为 `session / child-session`，其守卫单测仍断言旧值 | `skills/_shared/tests/test_session_ops_wiring.py:78`（修复前） | 本轮已修（`2a73d02a`）；unit/aindops 由 fail → pass |
| W-2 | WARNING | localenv `docs-consistency` 其余 62 条断言为既有漂移（探针机制移除 / 文档路径变化 / `.opencode/commands` 本仓不存在） | `skills/_shared/localenv/tests/docs-consistency.test.ps1`（D1/D6/D6b/D6c/D6d/D7.3 组） | 记账 + 去向「拟立 `realign-localenv-docs-consistency`」；本 change 只保证 D5 组 |
| W-3 | SUGGESTION | 本批与 A 批在 `norms/core/inventory-contract.md` / `templates/governance-report.md` 有真实重叠；快照头哈希合并后必冲突 | `.dsh/skills/_shared/references/inventory-contract.md:1`（快照头） | 合并侧动作：`aind-feature-admit` 合并后重跑 `sync_core_snapshot.py` |

## 逐 change 核对

| change | 工件声明（摘要） | 代码 / 契约证据 | 结论 |
|---|---|---|---|
| `model-child-session-lifecycle` | A 表立 `child-session`、B 表立 `cascade`、C 表父锚 / `scope` / 一行一对象、治理轮 C 持久化 | `norms/core/lifecycle-object-contract.md:62`（A 行）、`:94`（cascade）、`:190`（§4.1 父行例外）；`norms/core/host-boundary.md:35`（对象行） | 一致 |
| `add-stash-lifecycle-object` | A 表 `stash`、B 表 `drop-stash`、C 投影、边界表补行 | `lifecycle-object-contract.md:46`（stash A 行）、`:97`（drop-stash B 行）；`host-boundary.md:36`（stash 对象行） | 一致 |
| `add-iteration-abandon-skill` | 新 skill `aind-feature-abandon`、phase `abandon`、A 表放弃边、计数 29 | `skills/aind-feature-abandon/SKILL.md`（存在）；契约 `:98`（abandon B 行）、`:234`（§五 行）、`:247`（不变量 9）；`safety-redlines.md:15`（入口锚点行）；`skill-map.md:107`、`mode-matrix.md:16` | 一致 |
| `tidy-child-session-channel` | 随父级联通道、父态投影三态、父行缺席例外 | `governance-standards.md:87`（子会话段）；`lifecycle-object-contract.md:190`（例外）；checker 分层单测通过 | 一致 |
| `add-session-reclaim-trigger` | 宿主定时触发、会话面增量轮、`reclaim_trigger` 声明 | `governance-standards.md:89`（触发面）、`:131`（报告记法）；`.dsh/aindops.yaml` 的 `skills.aind-env-tidy.reclaim_trigger` | 一致 |
| `align-localenv-declaration-key` | 唯一键 + 退役闭集 + D5 读 `.dsh` fail-closed | `skills/_shared/localenv/scripts/lib/config.ps1:11`（六值闭集）；`docs-consistency.test.ps1:77`（声明面根解析） | 一致 |

**核对方法学限制**：本仓 openspec 不自带 change↔代码核对命令，上表为「工件声明 → 落点证据」的人工/脚本混合核对（证据均可 `grep` 复核）；未发现「声明删除的需求其行为仍在代码中」类 CRITICAL。

**最后更新**：2026-12-06
**版本**：0.1
