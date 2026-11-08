# 测试计划 tune-host-govern-thresholds

- 时间：2026-11-01
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/add-host-clean-skill（本 change 与该分支共存）
- 档位（profile）：delivery

## 决策摘要

本 change 调整 `and-host-govern` 的两个阈值并修一处状态判定：`subtree_seconds` 60 → 360（7 天待删 53,708 文件 ÷ 实测 181 文件/秒 ≈ 297 秒，留 20% 余量）、`age_days` 14 → 7（本机机器级声明，字节分布 >30 天占 55%，收紧收益明确）、`WER` / `CrashDumps` 两行 catalog `param` 显式声明 30（防止全局收紧连带把诊断材料从 14 压到 7），并修 `file-sweep` 状态机忽略 `$stopped` 的缺陷（触达墙钟仍剩 540 个未处理文件却记 `deleted`）。

改动面横跨**声明面**（`.opencode/andops.yaml` 两行取值）、**catalog**（`locations/win.clean.tsv` 两行 `param` 与两处文案）、**标准**（`cleanup-standards.md` 两条新纪律）与**执行层**（`clean.ps1` 单处状态判定）。三层义务全部激活：unit 直测「条目 `param` 优先于全局」「声明传导到 `file-sweep`」「触达上限即 `partial`」三个判据，systest 做共享引擎与守卫回归 + 镜像一致性，e2e 验证新阈值在真实主机形态下生效且状态如实。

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
| 单元 × andops | needed | `skills/and-host-govern/tests/*.test.ps1` 全套 rc=0，且覆盖三组新断言（① catalog 诊断材料条目 `param` 非空且 ≥ 30；② `age_days=7` / `subtree_seconds=360` 从声明面解析生效并传导到 `file-sweep`；③ 删除遍历触达墙钟且仍有未处理文件时状态记 `partial` 并保留触达原因）；既有断言零回归；共享引擎 `pytest skills/_shared/tests -q` 全过 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | `pytest skills/_shared/tests` 全量（共享引擎 + 守卫）rc=0；`check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` 均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | needed | 经标准入口实跑一轮 `clean`（`report-only`）：报告体现 `age_days=7` 生效（待删集按 7 天口径统计）、`WER` / `CrashDumps` 行按 30 天判定不受全局影响；e2e 证据落 `dev-notes/test-reports/*/latest/e2e/summary.json`，`code_fingerprint` 与当前树一致 |

## 覆盖取舍

- **「条目 `param` 优先于全局」必须有双向断言**：显式声明 `param` 的条目（`gradle` 30 / `maven` 90 / `cargo` 60 等）不受全局收紧影响，未声明 `param` 的条目随全局值走——缺任一方向都会把「保护诊断材料」变成碰运气。
- **触顶状态断言按机器速度分档**：触达墙钟剩未处理文件 → `partial`；本机快到 1 秒内删完 → `deleted`。断言必须容纳后者，否则用例在快机器上假红。
- **不改删除实现**：`[IO.File]::Delete` 比 `Remove-Item` 快 6 倍但端到端只快 2.8 倍，不值得为此引入只读属性与长路径处理——已列为非目标，测试不为其留接口。
- **e2e 取 `report-only`**：本 change 改的是阈值与判据纪律，`apply` 的删除行为由 unit 层 fixture 覆盖；真机 `apply` 不可逆，不作为常规验证手段。
- **静态检查不计入测试计数**：`andops.yaml` 取值核对、catalog 文案核对、四条守卫脚本、`openspec validate` 记入 `report.md` 附加检查。

**最后更新**：2026-11-01 ｜ **版本**：1.0
