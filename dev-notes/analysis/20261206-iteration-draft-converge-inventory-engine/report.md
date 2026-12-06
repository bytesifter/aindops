# 迭代三件套起草报告：converge-inventory-engine

> 迭代身份：`feat_dir = converge-inventory-engine`；迭代目录 `dev-notes/feature/2026.12.05-converge-inventory-engine/`（页脚：批次 `2026.12.05`、change 清单 9 项、内容面 `mixed`、分支 `feature/converge-inventory-engine`）。目录名只是投影，身份以页脚与 change 清单为准。

## 入口指纹

- branch：`feature/converge-inventory-engine`
- worktree：`D:\code\andops\.agents\worktrees\converge-inventory-engine`（与 `git rev-parse --show-toplevel` 一致）
- host：`dsh`（Web GUI `127.0.0.1:39791`）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`，判据 `base-definition.md` §七

## 输入解析

- 迭代页脚：批次 `2026.12.05`；change 清单 9 项；内容面 `mixed`；分支 `feature/converge-inventory-engine`。
- change 工件：9 个 change 的 `proposal.md` / `design.md` / `tasks.md` 全部齐备，`openspec status` 均 `isPlanningComplete: true`，`openspec validate` 9/9 valid（`skip_specs: true`）。
- diff：起草时点 `git diff master...HEAD` = 37 文件 / 1681 行新增，全部为 `openspec/changes/**`（36）与 `dev-notes/feature/2026.12.05-converge-inventory-engine/README.md`（1）；**无代码 diff**（实施尚未开始），merge-base = `aeb6d38b`，master HEAD = `b46b8ec9`，本分支 HEAD = `a3168d9f`（三件套与报告入库前）。
- 既有三件套：迭代目录仅有 `README.md`；`requirements.md` / `design.md` / `test-plan.md` 均不存在，故本轮为新建草案，无覆盖冲突。

### change → 需求映射

| change | 台账 | R 编号 |
|---|---|---|
| `unify-andops-home-root` | D-47 | R-1 |
| `fix-target-face-probe-path` | F-187 | R-2 |
| `fix-worktree-session-attribution` | F-95 | R-3 |
| `summarize-engine-output` | F-185 | R-4 |
| `volume-runs-budget-trim` | F-137 | R-5 / R-6 / R-7 |
| `derive-context-cost-ledger` | D-44 | R-8 |
| `derive-loop-ops-metrics` | D-46 | R-9 |
| `converge-audit-value-board` | D-10 | R-10 |
| `stale-sample-machine-capability` | F-180 | R-11 |

## 草案清单

- `requirements.md`：11 条需求（R-1…R-11），优先级按台账评分映射（P0 × 1、P1 × 8、P2 × 2）；判据均取 change tasks 的可观察验证面。
- `design.md`：14 条决策（D1…D14），含跨 change 实施顺序、根收敛、点位探测、会话归属、引擎摘要、体积口径与瘦身、raw/runs 边界、读取器复用、运营指标、看板收敛、样本机、目标机迁移。
- `test-plan.md`：覆盖取舍按「验证成本 × 风险」；三层表态已确认（三层均 `needed`）；通过标准给出 unit / systest / e2e 的可判定命令与阈值。

## 冲突 / 建议增补

- **无既有三件套**：未发生覆盖或内容冲突；三份文件均为新建。
- **历史报告不追改**：master 侧派发报告 `dev-notes/analysis/20261205-dispatch-converge-inventory-engine/report.md` 写的顺序是「F-187 先、D-46 先于 D-44」，与迭代 README 及 D-47 design D5、D-44 design D6 的裁决相反；本报告记因，派发报告属历史产物不回改，实施以迭代 README 为准。
- **已知台账缺陷**：F-185 派发事件的 `触碰路径集` 把台账引擎记为 `skills/_shared/scripts/ledger.py`，实际是 `skills/_shared/scripts/ledger/ledger.py`；事件流只增不补，`summarize-engine-output` 工件已按实际路径写并在 design 留注。
- **无建议增补**：三件套新建内容已覆盖 9 个 change 的 Why / What / Decisions / Risks；未发现需补的独立需求。
- **待人裁决（不进草案正文）**：F-137 与 F-142 先后（默认本批先瘦身）；`norms/core/raw-evidence-contract.md` 是否扩入触碰集；D-47 目标机迁移与 F-180 样本窗口的机主授权。

## 分层表态（已确认）

确认记录：2026-12-06，用户裁决「三层均 needed」。三行已写入 `test-plan.md` 的 `test-stances` 段。

| 层 | stance | 理由 | 状态 |
|---|---|---|---|
| unit | `needed` | 5 个共享引擎 + 3 个新增脚本的判定逻辑、降级路径与事件重放均可在 pytest / 假 ssh / 假 kubectl 内机械断言，验证成本低、误判风险高 | 已确认 |
| systest | `needed` | 契约 / 快照镜像 / 报告模板 / skill 契约 / 入口脚本是跨文件一致性面，需命令级 rc 与 grep 判定；项目义务含 1 份 systest | 已确认 |
| e2e | `needed` | 项目义务恒含 1 份 e2e；R-1 根迁移、R-2 目标机三面重测、R-11 真机样本窗口只能在部署链上验；F-180 无样本机时按实际记 `not_executed` | 已确认 |

`not_needed` 理由 [必须] 非空且与声明面一致；本轮三层均为 `needed`，不涉及豁免理由。

## 未覆盖项与原因

- **实施 diff 为空**：本轮只有 openspec / dev-notes 规划产物，三件套按 change 工件派生；代码级验证（新增测试名、基线字节数）要等 apply 产出后再回填通过标准的实测数字。
- **目标机运行时输入不可得（当前时点）**：D-47 迁移需机主授权与备份窗口；F-187 合并后需 `aind-env-tidy` 重测三面；F-180 需专用样本机。本轮不产生 e2e 证据。
- **F-142 不在范围**：`relocate-runs-volume` 未立项；若人裁决 F-142 先行，R-6 的数据动作组与 R-7 的边界写法需按 design 的 B 分支调整。
- **契约扩范围未决**：R-7 落 `norms/core/raw-evidence-contract.md` §五需人批准扩触碰集；未批准则 R-7 只保留 design 边界说明，不落规范正文。
- **测试证据未生成**：本 skill 不跑测试、不写 `test-reports/`；证据由 `aind-feature-qualify` 产出。
- **纯文档豁免不适用**：本迭代触及 `skills/` / `norms/` / `deploy/` 等行为载体，不能声明 `**形态**：纯文档`，三件套义务照旧。

## 结构校验（起草时点）

- `dev_notes_layout.check_doc`：`requirements` / `design` / `test-plan` 三个骨架小节集合与占位判定均 **OK**（相对 `skills/_shared/templates/dev-notes/` 模板）。
- `worktree_merge_check.extract_declared_stances`：`test-plan.md` 的 `test-stances` 三行均为合法值（`unit` / `systest` / `e2e` = `needed`），解析通过。
- `worktree_merge_check.docs_triad`：`requirements` / `design` / `test-plan` 均 `ok`，`cross_refs` = `ok`。

## 报告落点

`dev-notes/analysis/20261206-iteration-draft-converge-inventory-engine/report.md`（本文件）。

**最后更新**：2026-12-06
**版本**：0.1
