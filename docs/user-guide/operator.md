# 操作者指南

## 1. 定位与读者

- **本文**：面向**运行者**的五环操作指南——定义、实现、环境、发布、运营各自怎么进入、怎么收口。
- **读者**：团队开发者、AI agent。
- **不覆盖**：行为标准见各 `SKILL.md`；接入见 `project-owner.md`。

## 2. 模式选择

| skill | mode | 环 | 用途 |
|---|---|---|---|
| `aind-feature-qualify` | `qualify` | 实现 | 固化 / 测试 / 证据 / 推送 |
| `aind-feature-assess` | `assess` | 实现 | 只读判定，出 findings + 建议 |
| `aind-feature-admit` | `admit` | 实现 | 门禁 / 合并 / 归档 / 集成 |
| `aind-env-tidy` | `report-only` / `apply` | 环境 | 只读盘点 / 看管处置 |
| `aind-feature-discard` | `report-only` / `apply` | 环境 | 候选归纳 / 受控删除 |
| `aind-worktree-audit` | `inventory` | 环境 | 环境盘点（在途 + 残留 + ns/镜像） |
| `aind-workitem-register` | `register` | 全环 | 台账登记 |
| `aind-requirement-harvest` | `harvest` | 定义 | 需求采集（只读） |

## 3. 实现环内部主链

```text
开发 -> qualify -> assess -> admit -> master
                         |
                         +--> tidy / discard（环境环旁路）
```

- 证据落迭代 `test-reports/latest/**`；门禁只读 `summary.json`。
- 判定器只出建议；qualify / admit 自行计算 allowed。
- 报告随产物提交；T1 骨架 → T2 追加。
- **T1 / T2 分栏**：T1（合并 + 归档 + 收口提交）在 master worktree；T2（master 集成验证）在每轮独立的 `master-t2-<时间戳>` detached worktree，T2 证据入库前复跑 `check_issue_ledger.py` / `check_norms.py`。
- **豁免别混用**：计划表态的 `not_needed` 只免 T1 的证据义务；T2 跳层要单独人工确认并落收口报告「T2 豁免」行。
- **回收三通道**：已合并载体的删除按 `skills/_shared/references/safety-redlines.md` §三 判通道——干净直删 / 白名单清理 / 甲档逐对象；「有未跟踪件」不再等于「不可删」。
- **主链与旁路**：`qualify → admit` 是实现环内部主链；`tidy` / `discard` 是环境环旁路；`release` 属发布环，不是实现环旁路。admit 成功后全部 `ephemeral` 对象必须终态（删除 / 归档 / blocked）；`tidy` / `discard` 不接管当轮对象。生命周期清单（C 表）落迭代 `lifecycle.json`；权威 = `skills/_shared/references/lifecycle-object-contract.md`。

## 4. 环境环

- 基础设施：`aind-machine-provision` 供给 / 修复 / 观测 / 执行 / 退役；仅 aindops，用户输入驱动。
- 项目环境：`aind-env-diagnose` 做五面诊断与配置修复；`aind-worktree-audit` 盘点；`aind-env-tidy` 看管；`aind-feature-discard` 受控废弃。
- 未就绪 → 记 `blocked`，不自愈；授权删除按甲 / 乙 / 丙档，逐对象复验。

## 5. 定义环

- 需求采集走 `aind-requirement-harvest`：只读产出 D/F 候选 + 变更覆盖矩阵；登记交 `aind-workitem-register`、定级交 `aind-workitem-grade`。
- 需求 / 方案 / 能力升级由人拍板；项目审计（`aind-project-audit`）作为传感器，只出 findings。
- 实现环收口时发现的实施问题，经 `aind-feature-qualify` / `aind-feature-admit` 回写需求 / 问题；定义环本身暂无独立生产者 skill。

## 6. 发布环 / 运营环

- 发布环：发布能力未实现（占位见 `../reference/skill-map.md`）；AINDops 版本 / tag / 发布流水线、发布审批、发布部署、回滚未建。当前只做到开发 / 测试环境部署，不等于发布。
- 运营环：使用运营未建——观测 AINDops 在所有安装处的使用行为（安装实例 / 使用行为 / 使用成本 / 使用事故 / 使用反馈）；使用事故 / 反馈先进台账，再进定义环。宿主产品自身的线上运营不在范围。

## 7. 停止与交人

- 入口不符 / 语义冲突 / 一致性 CRITICAL / 推送失败 → 停。
- 台账登记 / 定级 → 委托 `aind-workitem-register`。
- 环境 dry-run 受宿主限制时记 `not_executed`，不静默当空集。
- 发布 / 生产变更 → 人拍板；AI 不替人放行。

**最后更新**：2026-11-20
**版本**：1.3.0
**相关文件**：[project-owner.md](project-owner.md)、[maintainer.md](maintainer.md)、[../reference/loops.md](../reference/loops.md)
