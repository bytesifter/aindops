# 迭代三件套起草报告：admission-trigger-signals

- 起草能力：`aind-iteration-draft`（能力 mode `draft`，只读源码与 diff，不改代码 / skills / norms / change 工件）
- 起草时点：2026-12-09
- 迭代标识（身份自证）：`feat_dir` = `admission-trigger-signals`；指针 = `dev-notes/feature/2026.12.09-admission-trigger-signals/README.md` 页脚（**批次** 2026.12.09；**change 清单** 三 change）
- entry_fingerprint：`branch` = feature/admission-trigger-signals ｜ `worktree` = `D:\code\andops\.agents\worktrees\admission-trigger-signals` ｜ `host` = LAPTOP-54A5IK37 ｜ `session` = N/A（宿主不支持会话映射）

## 一、输入解析

| 输入 | 状态 |
|---|---|
| 迭代 README 页脚 | 起草前**缺失**（批次派第 6 步欠账：迭代目录未建）；本报告随附补建骨架，页脚已声明三 change |
| change 工件 | 三 change 的 proposal / design / tasks 全部可读，tasks 34/34 done |
| diff | `git diff master...HEAD` = 台账派发 25 条 + 三 change 工件 + 三次实现提交（`4d15da06` / `10696c9c` / `b1b4d0c1`） |
| 既有三件套 | 不存在（首次起草，无覆盖风险） |

## 二、草案清单

| 文件 | 内容 |
|---|---|
| `requirements.md` | 7 条需求 `R-1`..`R-7` + 优先级（全 P1，逐条给定维依据）+ 判据摘要（每条至少一条可观察判据）+ 下游承接项 |
| `design.md` | 背景与约束 5 条 + 决策 `D1`..`D8`（含备选与否决原因）+ 关键取舍 3 条 + 下游承接项 |
| `test-plan.md` | 覆盖取舍 4 条 + **分层表态段（留空待确认）** + 通过标准 3 条 |

## 三、待确认的三行（人的唯一确认点）

> 本能力 [禁止] 代选 `test-stances`；以下为建议，**未写入** `test-plan.md` 的表态段。

| 层 | 建议 stance | 建议理由 | 待确认 |
|---|---|---|---|
| unit | `needed` | 两个新 checker 共 17 个 pytest 用例，纯标准库、成本低，直接命中新增行为面（glob 匹配 / trailer 提取 / 白名单与阈值判定 / 三类边界错误） | ☐ |
| systest | 待人判 | 两个 checker 消费 `norms/agents-defaults.yaml` 取值 + git 提交事实，与仓内既有 checker 套件同构；若按「验证成本 x 风险」不单列，可记 `not_needed` 并写非空理由（需引用声明面或写「人判」+ 依据） | ☐ |
| e2e | `not_needed`（建议） | 不涉部署 / 目标机 / 运行实例，无端到端面；若采纳需写非空理由 | ☐ |

## 四、冲突 / 建议增补

- 无（首次起草，无既有文件可 diff）。

## 五、未覆盖项与原因

| 项 | 原因 | 归口 |
|---|---|---|
| 测试证据（`test-reports/`） | 本能力不生成证据 | `aind-feature-qualify` |
| 台账关闭（D-34 / D-35 / F-164）与 T-36 复议触发点解除 | 台账写动作在 master 侧、单写者 | `aind-feature-admit` 归档阶段 |
| `§六.2` 版本格式分派细则迁移 | 跨批承接，由批次 ⑤ 的 `F-112` 落地后接续 | 批次 ⑤ `checker-consistency` |
| 既有红（2 处 `roadmap` 词根命中） | 非本迭代引入，与 master 基线同值 | 建议登记 F 项（master 侧台账写者） |
