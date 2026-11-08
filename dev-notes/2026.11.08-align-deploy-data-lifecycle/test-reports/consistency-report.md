# change↔代码一致性核对报告：align-deploy-data-lifecycle

- **核对对象**：`align-deploy-data-lifecycle`（经 `_shared/worktree_branch_changes.py` 于本步重取，source=branch，7/7 complete）
- **核对能力**：openspec 自带 `openspec-verify-change`（只读；本仓 `.openspec.yaml` 声明 `skip_specs: true`，spec 依赖检查全部 Not applicable）
- **核对基线**：`git diff master...HEAD`（9 files, +237/-4；master=198b0b3 为 HEAD=e98093c 祖先）
- **档位（profile）**：`delivery`（用户未显式指定，取默认）——按判定规则：带 `<file>:<lines>` 证据的 CRITICAL 才停下，其余记账继续
- **判定日期**：2026-11-08

## 结论

**可复核 CRITICAL 数：0**（无带位置证据的 CRITICAL finding；1 条 WARNING 记账继续）

## 三维判定

| 维度 | 判定 | 说明 |
|------|------|------|
| Task Completion | ✓ 7/7 | tasks.md 全部勾选；逐项与 diff 对应（1.1→§3.4 新增、1.2→`up` 条目指针、1.3→§一 取舍句、1.4→§八 区分段、2.1→glossary 两行、3.1→元数据 4.4/2026-11-08、3.2→检查器留痕） |
| Spec Coverage | Not applicable | `skip_specs: true`（AGENTS.md §六.9 工作台不设 specs） |
| Requirement Mapping | Not applicable | 同上 |
| Scenario Coverage | Not applicable | 同上 |
| Design Adherence | ✓ 通过 | D1–D6 逐项对照通过（见下） |
| Code Pattern Consistency | ✓ 通过 | 纯 markdown 规范产物，无代码；模式一致性由 check_norms 机器面覆盖（errors=0, warnings=0，2026-11-08 留痕）+ 人工复核（模态标记 `[必须]/[禁止]` 统一、`§x.y` 锚格式、glossary 表格四列格式、元数据无重复行） |

## Design Adherence 明细（D1–D6 ↔ 实际 diff）

| 决策 | diff 证据 | 判定 |
|------|-----------|------|
| D1 条款落点（§三 新增 3.4 + `up` 指针 + 连带对齐不另设顶层节） | `norms/AGENTS-deploy.md` §3.4 位于 §3.3 非目标段之后 §四 之前；`up` 条目含「语义与判据见 §3.4」；§一 取舍句、§八 区分段各一处扩展，未新开顶层章 | ✓ |
| D2 两术语定义 + glossary 同步 | §3.4 首段定义「部署周期」「数据态」并区分声明物；`norms/AGENTS-glossary.md` 新增两行、锚 `§3.4`、格式对齐既有部署域术语行 | ✓ |
| D3 结果语义机制中立（切割 + 承重互为边界） | 条款 1 边界归零 + 事后可观测；条款 2 周期内持久化（含 pod 重建恢复）；非目标段明确实现机制与可观测点清单不在约束内；未出现删 PVC / 宿主目录等机制词 | ✓ |
| D4 门禁定位（回收提前兑现、不引入 `--yes`） | §一 取舍句措辞「部署边界数据态归零（§3.4）」与 D4 一致且未复述 §3.4 正文；§3.4 门禁定位句指向 §一 与 §七 | ✓ |
| D5 早失败与可观测 | 重置先于部署动作、失败非零退出（独立成句，未复述 §3.3 正文）；「禁止以清理指令已发出或命令退出 0 作为重置完成」 | ✓ |
| D6 空真适用 + 碰撞备注 | 适用性句覆盖零工作负载入口；碰撞备注指回 §3.1 已命名缺口、未复述其正文 | ✓ |

proposal 承诺而任务清单未列的条款已核对在位：「测试所需的初始数据态[必须]显式供给」落于 §3.4（proposal「What Changes」与 design Non-Goals 均承诺该义务落部署域条文）——非 scope 扩张。

## Findings

### CRITICAL

（无）

### WARNING

1. **openspec 产物任务描述用语与规范体系模态词表不一致**（`openspec/changes/align-deploy-data-lifecycle/tasks.md:5`——任务 1.1 描述写「两条核心 SHALL」）——无独立位置证据指向被实施代码：规范正文实际使用 `[必须]/[禁止]`，合规；「禁止 SHALL/MUST」（AGENTS.md §六.3）管辖 `AGENTS-*.md` 规范文件正文，openspec 工作台产物不受该条约束，且核对为只读不改 change 产物。**记账继续。**

### SUGGESTION

（无）

## 判定依据说明

- 本轮全部 finding 中仅上述 1 条 WARNING，无位置证据级别的 CRITICAL——按 delivery 档位与 §三 判定规则不停下，继续验证闭环（步骤 5 推送）。
- 本报告不作为 `and-feature-admit` 合并门禁（G3）输入（G3 只消费分层证据 `summary.json`）。
