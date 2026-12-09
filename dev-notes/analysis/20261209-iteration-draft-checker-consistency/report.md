# 迭代三件套起草报告：checker-consistency

- 时间：2026-12-09
- 执行入口：当前项目（feature worktree）；`entry_fingerprint`：`branch=feature/checker-consistency` / `worktree=.agents/worktrees/checker-consistency` / `host=LAPTOP-54A5IK37` / `session=N/A（宿主未提供自会话 id 自读通道）`
- 迭代身份：`feat_dir=checker-consistency`，权威 = `dev-notes/feature/2026.12.09-checker-consistency/README.md` 页脚（`**批次**：2026.12.09` / `**change 清单**：guard-norm-fact-claims, align-governance-report-shape, define-audit-face-applicability, extend-machine-pin-scope`）
- 输入范围：上述 4 个 change 的 proposal / design / tasks + `git diff master...HEAD`（51 文件）

## 输入解析结果

| 输入 | 结果 |
|---|---|
| 迭代页脚 | 批次 2026.12.09；change 清单 4 项；内容面 `mixed`；分支 `feature/checker-consistency` |
| change 工件 | 4 个目录，`proposal.md` / `design.md` / `tasks.md` 齐备（`skip_specs: true`，无 specs） |
| diff 面 | 51 文件：规范 4 + docs 2 + checker/模板/guard 10 + skill 口径 5 + `.dsh` 副本 14 + openspec 16（含 tasks） |
| 既有三件套 | **不存在**（迭代目录原只有 `README.md` 与 `test-reports/design-audit-applicability.md`） |

## 草案清单

| 文件 | 内容 | 来源 |
|---|---|---|
| `requirements.md` | R-1..R-6（版本单一锚 / 计数断言 / 规范事实守卫 / 报告结构契约 / 审计适用性三态 / 机器取值口径）+ 优先级 + 判据摘要 + 下游承接项 + 非目标 | 4 个 change 的 What Changes + tasks 验收面；优先级依据取 Why / 影响面 |
| `design.md` | 背景与约束 + D1..D10 决策摘要（含备选否决）+ 关键取舍 + 下游承接项 + 非目标 | 4 个 change 的 Context / Decisions / Risks；剔除重复的 proposal 叙述 |
| `test-plan.md` | 覆盖取舍 + 分层表态 + 通过标准 | diff 面 + tasks 验证项；分层范围按「验证成本 x 风险」 |

## 冲突 / 建议增补

- 三件套 **全部为新建**，无覆盖、无冲突。
- 既有 `test-reports/design-audit-applicability.md` 是 R-5 的判据自检样例，与三件套无冲突；不并入 `test-plan.md` 正文（证据由 `aind-feature-qualify` 产出时再引用）。
- `README.md` 页脚已声明 4 个 change，与本次 change 集一致；无需增补。

## 人的确认点（已确认）

| 层 | 表态 | 理由 |
|---|---|---|
| unit | `needed` | 三个 checker 与两份模板都有行为变更，须单测锁零回归（新增 9 + 3 用例） |
| systest | `needed` | 改动面是规范体系与随包守卫本身，需真实 norms 根上的守卫 + `openspec validate` 集成锁 |
| e2e | `not_needed` | diff 面不含 `deploy/` 与应用镜像清单（零工作负载项目）；部署面由准入侧 master 集成验证承载 |

- 确认人：用户（本会话）
- 确认时刻：2026-12-09
- 处置：三条表态与建议理由已按确认写入 `test-plan.md` 的 `test-stances` 段

## 未覆盖项与原因

- **不跑测试、不生成证据**：`test-reports/` 由 `aind-feature-qualify` 产出（本 skill 边界）。
- **`F-106` 不入本迭代**：实测已修完（`AGENTS-skill.md:22` 示例已是 `provision`、`mode-matrix.md:5` 已是 29 个 `aind-*`、计数断言已存在），关闭动作归 master 侧 `aind-workitem-close`。
- **不改 change 工件 / 代码 / norms**：本轮只新增三件套与本草稿报告。
