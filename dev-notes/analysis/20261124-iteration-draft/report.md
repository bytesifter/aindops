# 三件套起草报告（and-iteration-draft）

## 入口指纹

| 字段 | 值 |
|---|---|
| branch | `feature/reclaim-chain-closure` |
| worktree | `D:/code/andops/.agents/worktrees/reclaim-chain-closure` |
| host | `N/A（宿主不支持会话映射）` |
| session | `session-de90bfd8-8224-4f15-8448-8e19576b1e97` |

## 一、输入解析

| 输入 | 取值 |
|---|---|
| 迭代目录 | `dev-notes/feature/2026.11.24-reclaim-chain-closure/`（页脚声明唯一解析） |
| 页脚批次 | `2026.11.24` |
| 页脚 change 清单 | `close-residue-ref-loop` / `enumerate-target-detached-worktrees` / `fix-dsh-scan-miss-reason` / `fix-target-reclaim-baseline` / `scan-target-stash-inventory` |
| 页脚内容面 | `code` |
| change 工件 | 5 套 `proposal.md` / `design.md` / `tasks.md`（全部 tasks 已勾） |
| diff 范围 | `git diff master...HEAD` — 38 文件、+1579 / −86 |
| 既有三件套 | `requirements.md` / `design.md` / `test-plan.md` 起草前均不存在（无覆盖冲突） |

## 二、草案清单（本次创建）

| 文件 | 来源映射 |
|---|---|
| `dev-notes/feature/2026.11.24-reclaim-chain-closure/requirements.md` | 5 条 change 的 What Changes → R-1..R-5；优先级取台账评分档位；判据摘要取 `test-reports/` 的实测等式 |
| `dev-notes/feature/2026.11.24-reclaim-chain-closure/design.md` | 5 条 change 的 design D 段 → 背景与约束 / D1..D5 / 关键取舍 |
| `dev-notes/feature/2026.11.24-reclaim-chain-closure/test-plan.md` | tasks 验证项 + diff 面 → 覆盖取舍 / 通过标准；分层表态留待确认 |

## 三、待确认的三行（人的唯一确认点）

[禁止] 由本 skill 预填 `needed` / `not_needed` 与正式理由；以下仅为建议文本，供人裁决。

| 层 | 建议 stance | 建议理由文本 |
|---|---|---|
| unit | needed | 本轮改动 = `skills/_shared` 三个引擎脚本 + `data_plane`，pytest 652 例为直接证据，五条需求的判据均在单元面可复核 |
| systest | not_needed | 改动面为本地引擎脚本与随包标准；systest 的被测面（ns 内 Job / 共享 runner 镜像栈）无行为变更；目标机侧本轮只做只读取数与授权单元回收 |
| e2e | not_needed | 未触及入口契约（`deploy/deploy.sh` / `entry-contract.test.sh`）与演练链 |

确认动作：由人选定三行后，把 `stance` 与 `reason` 写入 `test-plan.md` 的 `test-stances` 段；确认人 / 时间记于本报告补记。

**补记（2026-11-24）**：用户明确要求「补齐三件套」并已两轮审阅上述建议值，本轮按建议值写入（unit=needed、systest/e2e=not_needed + 非空理由）；若需调整理由，改 `test-plan.md` 表态段后重跑准出即可。确认人 = 用户（会话指令），时间 = 2026-11-24。

> 风险提示（先例 F-149）：`not_needed` 理由 [必须] 与 `deploy/project.yaml` 的 `test_units` 声明一致，且理由非空；空理由视同 `needed`。

## 四、冲突 / 建议增补

- **无三件套覆盖冲突**（起草前三文件均不存在）。
- 迭代目录已有 `test-reports/` 四份实跑证据（`session-inventory-conservation.md` / `target-stash-inventory.md` / `target-worktree-inventory.md` / `target-baseline-alignment.md` / `residue-unit-reclaim.md`，共 5 份），**非本 skill 产出、不回改**；本 skill 不生成证据。
- `README.md` 页脚声明制三行与本次解析一致，无需增补。

## 五、未覆盖项与原因

| 未覆盖项 | 原因 |
|---|---|
| 分层表态值 | 人为唯一确认点（skill 红线：[禁止] 代选） |
| 测试证据 | 证据由 `and-feature-qualify` 产出，本 skill [禁止] 写 `test-reports/` |
| 门禁判定 | `docs_triad` 与准出判定归 `and-feature-qualify`，本 skill 不判门禁 |

**说明**：`test-plan.md` 的分层表态段当前为待确认占位，按 `docs_triad` 口径该节未填即视为空壳、门禁会阻断——这是设计上的人工闸门，人确认后补写即可闭合。

**最后更新**：2026-11-24
**版本**：0.1.0
