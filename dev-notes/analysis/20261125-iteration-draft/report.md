# 迭代三件套起草报告（norm-tier-and-authority）

- 时间：2026-11-25
- 执行入口：`D:\code\andops\.agents\worktrees\norm-tier-and-authority`
- entry_fingerprint：branch=`feature/norm-tier-and-authority`；worktree=`D:\code\andops\.agents\worktrees\norm-tier-and-authority`；host=`dsh`；session=`session-f0da43df-3106-481b-a5c6-9e1b7e1516bf`
- 作用范围：全量（本迭代 6 条 change）

## 一、输入解析

| 输入 | 结果 |
|---|---|
| 迭代身份 | `dev-notes/feature/2026.11.25-norm-tier-and-authority/`（由台账承接 `2026.11.25-norm-tier-and-authority/...` 与分支 `feature/norm-tier-and-authority` 对齐；目录原本不存在，本轮按页脚声明制创建） |
| 迭代页脚 | `**批次**`=2026.11.25；`**change 清单**`=6 条；`**内容面**`=code（本批含 `cli/src/opencode.ts`、`deploy/deploy.sh`、`skills/_shared/tests/` 改动） |
| change 工件 | 6 条 change 的 proposal / design（仅 `align-norm-tiers` 有）/ tasks 全部可读；任务进度：5 条 all_done、`align-norm-tiers` 24/26（余 6.3 / 6.4 为跨阶段交接） |
| diff 范围 | `git diff master...HEAD` 为空（分支 HEAD = master，改动尚未提交）；实际改动面按工作区 `git status` + 6 change 的 `## 触碰路径` 取样 |

## 二、草案清单（本轮新建）

| 文件 | 来源 | 说明 |
|---|---|---|
| `dev-notes/feature/2026.11.25-norm-tier-and-authority/README.md` | 台账承接 + change 清单 | 页脚声明（批次 / change 清单 / 内容面），供门禁 `iteration_binding` 读取 |
| `requirements.md` | 6 change 的 What Changes + tasks 分组 | R-1…R-11，全迭代唯一编号；判据摘要逐条给可观察命令 / 阈值 |
| `design.md` | `align-norm-tiers` design D1–D13 + 其余 5 change 的 proposal | D1–D9 决策摘要 + 关键取舍 + 下游承接项 |
| `test-plan.md` | change tasks 的验收面 + diff 面 | 覆盖取舍 + 分层表态槽位（**留空待确认**）+ 通过标准 |

## 三、冲突与建议增补

- 迭代目录与三件套原本都不存在：本轮为**新建**，无覆盖、无冲突。
- 建议增补（不改本轮草案，交准出阶段裁决）：
  1. 报告残余风险 1（跨机时流程层无快照降级）建议登记为台账项，并在 `test-plan.md` 的 e2e 取舍中复核。
  2. 报告残余风险 2（`--force-norms` 同时覆盖 business 与 defaults）建议在目标项目安装说明中补一句，避免首轮 `update` 误判。

## 四、待确认的三行（唯一确认点）

| 层 | 待确认 stance | 建议理由（未写入正式 reason） |
|---|---|---|
| unit | 待确认 | 四套 checker + 快照生成 + CLI 默认值分发均可在 pytest / node --test 内机械断言；`cli` 已有 118 项用例回归 |
| systest | 待确认 | 全仓引用可达与快照对拍需命令级 rc；入口契约测试覆盖 `deploy.sh` 文案改动 |
| e2e | 待确认 | 部署域运行时行为未变；若不跑需写明豁免理由 |

> 按标准：`needed` / `not_needed` 与正式 reason [禁止] 预填；人确认后由本 skill 或人写入 `test-plan.md` 的 `test-stances` 段。

## 五、未覆盖项与原因

- **未提交改动**：本轮实现与三件套均在工作树内（未提交），准出阶段统一固化并跑 `local_copy_sync` / `check_skill_copy_sync`。
- **镜像副本未同步**：`.dsh/skills/` 仍为旧版副本（由准出阶段同步）；`.dsh/andops.yaml` / `.dsh/machines/*.env` 的声明面改动已就位。
- **D-33 关闭**：属准入阶段 `and-feature-admit` 动作，本轮不执行。
- **测试证据**：本轮不跑测试、不写 `test-reports/`（标准 §六 边界）。

**最后更新**：2026-11-25
**版本**：0.1
