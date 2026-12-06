# 迭代三件套起草报告：converge-session-lifecycle

## 入口指纹

- branch：`feature/converge-session-lifecycle`
- worktree：`D:\code\andops\.agents\worktrees\converge-session-lifecycle`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI `http://127.0.0.1:39791`）
- session：`N/A（dsh 不支持当前会话自身 id 映射——同 dir 多会话，无法唯一指认）`，判据 `skills/_shared/references/base-definition.md` §七

## 输入解析

| 输入 | 结果 |
|---|---|
| 迭代页脚 | **起始缺失**：`dev-notes/feature/2026.12.05-converge-session-lifecycle/` 在 master 与本分支均不存在（派发报告末段把「迭代页脚 `**change 清单**` 声明本批全部 change」交回 `/openspec-propose`，但该步只建了 `openspec/changes/`）。本 run 按派发报告 + 台账锁定的既有事实建立身份锚：`**批次**：2026.12.05`、`**change 清单**` 6 件、`**内容面**：norm`——非推断 |
| change 工件 | `openspec/changes/model-child-session-lifecycle/` 的 proposal / design / tasks 全部可读；tasks 20/20 完成；`openspec validate` = valid |
| diff | `git diff master...HEAD`：28 文件 / +954 −90；面分布 = `skills/` 10、`.dsh/skills/` 10、`norms/` 4、`openspec/` 4 |
| 既有三件套 | **不存在** → 创建（无覆盖、无冲突） |

## 草案清单（本次创建）

| 文件 | 内容来源 | 规模 |
|---|---|---|
| `README.md` | 派发报告（批次 / 6 change 清单 / 内容面）+ 台账锁定事实 | 身份锚 + 4 行页脚 |
| `requirements.md` | proposal「What Changes」+ tasks 分组 + design Risks | R-1 ~ R-7 |
| `design.md` | change design 的 Context / D1–D7 / Risks + 本轮实施纠正 | D1 ~ D9 |
| `test-plan.md` | tasks 验证项 + diff 面 + `deploy/project.yaml` `test_units` | 覆盖取舍 / 分层表态（**留白**）/ 通过标准 |

- 结构校验：用 `skills/_shared/dev_notes_layout.py` 的共享判据（`parse_skeleton` + `check_doc`）对拍三份模板骨架——三份均 `OK`（无缺小节、无纯占位小节）；页脚 `split_change_list` 解析 6 件、无非法分隔符。
- R 编号：R-1 ~ R-7 为本迭代首批（全迭代唯一）；后续 change 落地后从 R-8 起增量增补。

## 冲突 / 建议增补

- **冲突**：无（三件套与 README 均不存在，直接创建）。
- **建议增补**（其余 5 个 change 落地后）：
  - `add-stash-lifecycle-object`（F-70）→ A 表 `stash` 对象 + 报告「stash 残留」节；
  - `add-iteration-abandon-skill`（D-22）→ 新 skill 与 `skill-map.md` 槽位；
  - `tidy-child-session-channel`（F-138）→ 子会话通道口径、`cascade` 授权形态、孤儿子行裁决；
  - `add-session-reclaim-trigger`（D-19）→ 回收触发面；
  - `align-localenv-declaration-key`（F-103）→ 声明面键对齐。
  以上均为**尚未 propose**，无 proposal 可派生，故本稿不预写 R / D（[禁止] 猜需求）。
- **内容面声明**：本稿判 `norm`（改动主体为核心契约 / 流程层标准 / skill 声明面，零运行时行为）；若人认为应以 skill 行为面为主，可改 `mixed`，审计路由随之变（`closeout-orchestration.md` §三）。

## 分层表态（唯一人工确认点 · 已确认）

| 层 | stance | 理由 | 确认人 / 时间 |
|---|---|---|---|
| unit | `needed` | 程序面义务层：pytest（lifecycle 27 + boundary 3）+ 7 个结构检查器，成本低且恰好覆盖机械判据 | 用户 / 2026-12-06 |
| systest | `needed` | 程序面从严、与先例 `norm-gate-hygiene` 同档；本仓零工作负载，证据经标准部署入口在目标测试环境取证 | 用户 / 2026-12-06 |
| e2e | `needed` | 与 systest 同源从严保留；整项目一份 e2e 义务，接受该层证据成本 | 用户 / 2026-12-06 |

- 已按用户 2026-12-06 的确认写入 `test-plan.md` 的 `test-stances` 段（三层 `needed`，理由带「人判，确认人=用户，2026-12-06」）；`worktree_merge_check.extract_declared_stances` 解析结果 = `{unit, systest, e2e} → needed`、`error=None`。

## 未覆盖项与原因

1. 其余 5 个 change 的需求 / 决策：本批次已全部 propose 并 apply；三件套按增量增补，未在本稿展开（工件见各 `openspec/changes/<change>/`）。
2. 子会话真实归档 / 删除行为：宿主通道 `N/A`（F-138 已裁「随父级联 / 父态投影」），真实通道行为仍不可测，不做假证据。
3. 测试证据（`test-reports/`）：归 `aind-feature-qualify`，本 skill 不跑测试、不写证据。
4. 分层表态：**已确认**（三层 `needed`，用户 2026-12-06），不再待填。
5. 孤儿子行落盘口径（父已从宿主账消失）：已由 F-138 裁决并落地（父行缺席仅 `blocked-host` 合法），本稿不预设的结论已由 change 实现取代。

## 实施发现（交台账登记）

1. **迭代身份锚缺失**：派发 → propose 的交接缺口——派发报告要求 `**change 清单**` 声明全部 change，但 propose 只建 change 目录。本 run 已补建 README 身份锚；建议要么把该步写进 propose 的产出义务，要么在派发第 6 步显式落 README（否则每个批次迭代都会在准出时才发现缺页脚）。
2. **本批 A∥B 真实路径重叠**：契约权威在 `norms/core/`（`skills/_shared/references/` 为生成快照），派发时按「快照为正文」判定的「A∥B 零重叠」不成立——A 批 `fix-worktree-session-attribution` 声明改 `inventory-contract.md` / `governance-report.md`，与本批重叠 2 个文件；且快照头行哈希随权威内容变化，合并后 [必须] 重跑 `sync_core_snapshot.py`。建议本批先并入、A 批 rebase 后重生成。
3. **两条基线红（非本轮引入，验收口径 = 0 新增）**：① `check_lifecycle_object_list` 存量 1 条（历史 `k8s-ns` 行 `last_action=recycle`）；② `check_report_schema --type governance` 对模板 8 条（F-177）。
4. **权威 / 快照落点纠偏**：提案与 tasks 初稿误把快照当正文，已在 change 的 proposal / design / tasks 落痕（本批后续 change 的 propose 应直接按「改 `norms/core` + 重生成快照」写）。

**最后更新**：2026-12-06
**版本**：0.2
