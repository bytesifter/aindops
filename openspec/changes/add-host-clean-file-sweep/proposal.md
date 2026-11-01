# Proposal

## Why

首轮真机执行（2026-11-01，LAPTOP-54A5IK37）证明能力可用但**产出近乎为零**：`clean` 只回收 239,776,361 字节（239.8 MB），占 C 盘已用 145.7 GB 的 0.16%。

根因不是 catalog 覆盖不足，而是**判据粒度错配**：`age-sweep` 取「目标子树的**最大**最后写入时间」判定整棵树是否活跃。缓存与临时目录的天性是持续写入，子树内永远存在新鲜文件，于是整棵树被判「活跃」而一个文件都不删：

- `%TEMP%` 实测 11.5 GB / 80,120 文件，其中 **10.07 GB 已过 14 天年龄门**，却因总条目数 80,120 > 上限 50,000 被判「未判定」，连画像都不进；
- Chrome `Cache` 377 MB、VS Code `Cache` 124 MB + `CachedData` 166 MB、`Explorer` 47.7 MB 均被「活跃」挡下，而它们内部绝大多数文件早已过期。

把同一份磁盘数据按「是否整块可弃」分成两类，就能看清缺口：

| 类型 | 例子 | 现有机制 |
|------|------|----------|
| 整树可弃 | CrashDumps、旧 pip 缓存、WER | `age-sweep` 正确覆盖（本轮 239.8 MB 即来自此类） |
| 混合活力（需逐文件判） | `%TEMP%`、浏览器缓存、IDE 缓存、日志目录 | **机制闭集内没有一项能表达** |

后一类才是磁盘占用的主要来源。护栏本身没有错（「活跃即保留」防误删），错的是把整树判据施加到了逐文件可弃的对象上——**判定对象与判据粒度不匹配**。

## What Changes

- **新增清理机制 `file-sweep`**（第五机制，清理族）：对目标目录逐文件判定年龄门，`LastWriteTime` 过门的文件删除，未过门的原地保留；不改变 `age-sweep` 语义（整树可弃场景零回归）。
- **新增结果状态 `partial`**：一轮中部分文件删除成功、部分保留 / 失败时记 `partial`，并携带 `files_deleted` / `files_retained` / `files_failed` 三个计数；`deleted` 仅表示该条目声明的可删目标已全部删除。
- **容量上限与遍历有界**：为逐文件遍历引入独立上限 `file_cap`（与 `subtree_cap` 分离，默认 200,000）；遍历采用流式方式不驻留文件列表；超限仍记「未判定」并保留，**不放松诚实纪律**。
- **三条正确性约束（真机数据暴露）**：
  1. **条目路径重叠去重**——`%TEMP%` 位于 `%USERPROFILE%\Downloads` 之下，父子条目同时命中时父条目必须剔除子条目子树，否则同一批字节被重复记账；
  2. **只删文件、不删目录**——部分工具依赖临时目录本身存在，`file-sweep` 不回收空目录；
  3. **占用句柄不中止**——正在被进程写入的文件删除失败时逐文件记账并继续，不使整条目标转 `failed`。
- **catalog 机制迁移**：`%TEMP%` 与用户域混合活力缓存条目由 `age-sweep` 改为 `file-sweep`；整树可弃条目（CrashDumps / WER / 旧 pip 缓存）保持 `age-sweep` 不变。
- **报告与账本**：`clean` 分节新增「部分删除」，条目行带文件计数；账本 `totals` 增加 `partial` 与文件计数字段（读取侧须容忍缺键，历史行不回改）。

非目标（本轮不做，另行立 change）：交易区（`hiberfil` / 系统还原点）与 `lever` 抽象、报告四分区、无类别全盘画像、建议箱回流机器声明、`migrate apply` 真机验证。

## Capabilities

### New Capabilities

（无——本 change 扩展既有能力的行为。）

### Modified Capabilities

- `and-host-govern`: 清理机制闭集由四机制扩为五机制（新增 `file-sweep`）；年龄门新增文件粒度判据；结果状态新增 `partial`；新增「条目路径重叠去重」「只删文件不删目录」「文件级失败不中止」三条约束；清理报告与账本新增文件计数。

## Impact

- **实现**：`skills/and-host-govern/scripts/lib/clean.ps1`（新增 `file-sweep` 分支与 `partial` 汇总）、`scan.ps1`（逐文件判定与 `file_cap`、重叠去重所需的父子关系计算）、`report.ps1`（分节与账本字段）、`catalog.ps1`（机制闭集与校验）。
- **标准**：`references/cleanup-standards.md` 新增文件粒度判据、`partial` 状态纪律、三条约约束（版本递增）。
- **catalog**：`locations/win.clean.tsv` 用户域混合活力条目改挂 `file-sweep`。
- **声明面**：`.opencode/andops.yaml` 的 `skills.and-host-govern.file_cap`（可选，缺项走兜底）。
- **测试**：新增文件粒度、`partial`、重叠去重、只删文件、占用继续、`file_cap` 超限六组断言；既有 387 条断言须保持全绿。
- **兼容性**：`age-sweep` / `official-cmd` / `admin-gated` / `special` 语义不变；账本 `schema` 仍为 `and-host-govern/ledger/1`，仅新增可选字段，历史行可读。
- **风险**：逐文件删除把「一次删除失败」的粒度从目录降到文件，误删面积反而更小，但**证据面变复杂**（单条目可能同时有删除与保留）；风险由「文件级年龄门 + 删前复验 + 只删文件不删目录 + deny-list 地板 + 报告文件计数」共同兜底。
