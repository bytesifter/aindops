# 一致性核对报告：record-known-issues + backfill-known-issues

- **核对日期**：2026-11-11
- **核对对象**：两个 change 的工件声明 ↔ 实现侧（`docs/roadmap.md` §7.1、两个收口 skill 的 `references/`、迭代三件套）
- **工作树**：`feature/record-known-issues`；判定时 HEAD = `ed0f2ed`（相对 master `f973215` 领先 12 提交）
- **档位留痕**：`delivery`；判定按证据强度——仅带 `<file>:<lines>` 的 CRITICAL 才阻断闭环，其余记账继续
- **结论字段**：**可复核 CRITICAL 数：0**

## Verification Report

### Summary

| 维度 | 结论 |
|---|---|
| Completeness | `record-known-issues` 12/12（`verdict=complete`）；`backfill-known-issues` 6/6（`verdict=complete`）——由 `worktree_merge_check.py --completeness-only` 输出 |
| Correctness | Spec Coverage **Not applicable**（两 change 均 `skip_specs: true`，`.openspec.yaml` 声明，`validate` INFO 留痕） |
| Coherence | Design Adherence **通过**（逐条对照见下） |

### Design Adherence（逐 change 对照证据）

**record-known-issues**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| D1 落点 = `docs/roadmap.md` §7.1 | `docs/roadmap.md:138`（`### 7.1 已知问题（状态快照）`）；§十 定位条 `docs/roadmap.md:181` | 一致 |
| D2 表数据（12 行，后扩至 16） | `openspec/changes/record-known-issues/design.md:44-62`（D2 表）↔ `docs/roadmap.md:141-161` | 一致（行数与逐行取值见 backfill 任务 2.2 自检） |
| D3 列语义与状态四态闭集 | `openspec/changes/record-known-issues/design.md:64-72`（D3 定义）↔ 表内实际取值全部落在闭集 | 一致 |
| D4 义务落两个 skill 标准 | `skills/and-feature-qualify/references/verify-standards.md:176`；`skills/and-feature-admit/references/integration-standards.md:124` | 一致 |
| D5 不引入机器读副本 | 全仓无 `F-xx` 的 JSON/YAML 副本（`grep` 未命中） | 一致 |
| 版本化 | `docs/roadmap.md:183-184`（`最后更新` 2026-11-11 / `版本` 1.2） | 一致 |

**backfill-known-issues**

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| 增 `F-14` / `F-15` / `F-16` 三行 | `docs/roadmap.md:159`（F-14）、`:160`（F-15）、`:161`（F-16） | 一致 |
| 状态：F-14/F-15 `待修`、F-16 `暂缓` + 复议触发点 | 同上三行第 5、6 列 | 一致 |
| D2 两处一致 | `openspec/changes/record-known-issues/design.md:60-62` ↔ `docs/roadmap.md:159-161`（编号/状态/去向逐行相同） | 一致 |
| 迭代声明追加本 change | `dev-notes/feature/2026.11.11-record-known-issues/README.md:20`（`**change 清单**：record-known-issues, backfill-known-issues`） | 一致 |

### Issues by Priority

- **CRITICAL**：（无）
- **WARNING**：1 条
  - `record-known-issues/tasks.md:7` 的验证语句仍写「按 `design.md` D2 的 **12 行**表」，而 D2 已被 `backfill-known-issues` 扩到 16 行（`openspec/changes/record-known-issues/design.md:60-62`）——工件内历史描述与现状不符；无行为影响，属文档陈旧。
- **SUGGESTION**：1 条
  - 验证报告模板无「内容面审计」小节（`skills/_shared/templates/qualify-report.md` 全文未出现），而 `skills/and-feature-qualify/SKILL.md:61` 要求写入——本次报告按 SKILL 要求补该节并标注为模板缺口（问题已登记为 `F-07`，`docs/roadmap.md:152`）。

### Final Assessment

设计声明与实现逐条对齐，无可复核 CRITICAL；一条 WARNING 为文档陈旧、一条 SUGGESTION 指向已登记的模板缺口。

**可复核 CRITICAL 数：0**
