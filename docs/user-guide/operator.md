# 操作者指南

## 1. 定位与读者

- **本文**：面向**运行者**的流程 / mode 操作指南——准出、判定、准入、看管、废弃。
- **读者**：团队开发者、AI agent。
- **不覆盖**：行为标准见各 `SKILL.md`；接入见 `project-owner.md`。

## 2. 模式选择

| skill | mode | 用途 |
|---|---|---|
| `and-feature-qualify` | `qualify` | 固化 / 测试 / 证据 / 推送 |
| `and-feature-assess` | `assess` | 只读判定，出 findings + 建议 |
| `and-feature-admit` | `admit` | 门禁 / 合并 / 归档 / 集成 |
| `and-env-tidy` | `report-only` / `apply` | 只读盘点 / 看管处置 |
| `and-feature-discard` | `report-only` / `apply` | 候选归纳 / 受控删除 |
| `and-worktree-audit` | `inventory` | 环境盘点（在途 + 残留 + ns/镜像） |
| `and-workitem-ledger` | `register` / `grade` / `close` | 台账登记 / 定级 / 关闭 |

## 3. 一轮闭环

```text
开发 -> qualify -> assess -> admit -> master
                         |
                         +--> tidy / discard / release（旁路）
```

- 证据落迭代 `test-reports/latest/**`；门禁只读 `summary.json`。
- 判定器只出建议；qualify / admit 自行计算 allowed。
- 报告随产物提交；T1 骨架 → T2 追加。
- **T1 / T2 分栏**：T1（合并 + 归档 + 收口提交）在 master worktree；T2（master 集成验证）在每轮独立的 `master-t2-<时间戳>` detached worktree，T2 证据入库前复跑 `check_issue_ledger.py` / `check_norms.py`。
- **豁免别混用**：计划表态的 `not_needed` 只免 T1 的证据义务；T2 跳层要单独人工确认并落收口报告「T2 豁免」行。
- **回收三通道**：已合并载体的删除按 `skills/_shared/references/safety-redlines.md` §三 判通道——干净直删 / 白名单清理 / 甲档逐对象；「有未跟踪件」不再等于「不可删」。
- **主链与旁路**：`qualify → admit` 为主链；`tidy`（历史盘点）/ `discard`（授权删除孤儿）/ `release`（发布 durable）均为 admit 后旁路。admit 成功后全部 `ephemeral` 对象必须终态（删除 / 归档 / blocked）；`tidy` / `discard` 不接管当轮对象。生命周期清单（C 表）落迭代 `lifecycle.json`；权威 = `skills/_shared/references/lifecycle-object-contract.md`。

## 4. 停止与交人

- 入口不符 / 语义冲突 / 一致性 CRITICAL / 推送失败 → 停。
- 台账登记 / 定级 → 委托 `and-workitem-ledger`。
- 环境 dry-run 受宿主限制时记 `not_executed`，不静默当空集。

## 5. 规划与需求采集

- 需求采集走 `and-requirement-harvest`：只读产出 D/F 候选 + 变更覆盖矩阵；登记 / 定级交 `and-workitem-ledger`。

**最后更新**：2026-11-15
**版本**：2.2
**相关文件**：[project-owner.md](project-owner.md)、[maintainer.md](maintainer.md)
