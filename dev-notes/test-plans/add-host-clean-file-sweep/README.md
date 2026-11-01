# 测试计划 add-host-clean-file-sweep

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/add-host-clean-skill（本 change 与该分支共存）
- 档位（profile）：delivery

## 决策摘要

本 change 为 `and-host-govern` 新增第五个清理机制 `file-sweep`：对目标目录**逐文件**判年龄门（`LastWriteTime` 过门即删、未过门原地保留），并新增结果状态 `partial`（携带 `files_deleted` / `files_retained` / `files_failed` 三计数）。根因是判据粒度错配——`age-sweep` 取「子树最大写入时间」判整树，而 `%TEMP%`、浏览器缓存、IDE 缓存这类**混合活力**目录里永远有新鲜文件，于是整树被判活跃、一个不删（实测 `%TEMP%` 10.07 GB 已过期却零回收）。

改动面横跨**实现**（`scripts/lib/clean.ps1` 的 `file-sweep` 分支与 `partial` 汇总、`scan.ps1` 的逐文件判定与 `file_cap`、`report.ps1` 的分节与账本字段、`catalog.ps1` 的机制闭集校验）、**catalog**（用户域混合活力条目改挂 `file-sweep`）与**标准**（`cleanup-standards.md` 三条新约束）。三层义务全部激活：unit 直测文件粒度判据、`partial` 状态与三条正确性约束，systest 做共享引擎与守卫回归 + 镜像一致性，e2e 验证新机制在真实主机形态下产出带文件计数的报告。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | `skills/and-host-govern/tests/*.test.ps1` 全套 rc=0，且覆盖六组新断言（文件粒度年龄门 / `partial` 状态 / 条目路径重叠去重 / 只删文件不删目录 / 占用句柄继续 / `file_cap` 超限记未判定）；既有断言零回归；共享引擎 `pytest skills/_shared/tests -q` 全过 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | needed | 经标准入口实跑一轮 `clean`（`report-only`）：报告出现「部分删除」分节，`%TEMP%` 条目行带文件计数且状态为 `partial` 或 `deleted`；账本 `totals` 的 `partial` 与文件计数字段可读；e2e 证据落 `dev-notes/test-reports/*/latest/e2e/summary.json`，`code_fingerprint` 与当前树一致 |

## 覆盖取舍

- **三条正确性约束各配反向断言**：父子条目重叠时父条目必须剔除子条目子树（否则同一批字节重复记账）、`file-sweep` 不回收空目录、单个文件删除失败不得把整条目转 `failed`。这三条都来自真机数据，缺一条就会在实际磁盘上复现。
- **`age-sweep` 语义零回归是硬门槛**：整树可弃条目（CrashDumps / WER / 旧 pip 缓存）必须保持原判据，新增机制不得改写既有机制的行为——用「同一 fixture 分别跑两机制」的双向断言锁住。
- **账本只增不改**：`totals` 新增字段，读取侧必须容忍缺键（历史行不回改）。用「旧账本行 + 新读取器」的兼容断言覆盖。
- **e2e 取 `report-only`**：文件粒度删除的正确性由 unit 层 fixture 覆盖；真机 `apply` 的删除不可逆，不作为常规验证手段。
- **静态检查不计入测试计数**：catalog TSV 结构校验、四条守卫脚本、`openspec validate` 记入 `report.md` 附加检查。

**最后更新**：2026-11-01 ｜ **版本**：1.0
