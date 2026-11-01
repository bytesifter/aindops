# 本机 Windows 补充测试证据 —— and-host-govern 套件

本文件是**补充证据**，不是契约分层证据：本 change 的主体是 `and-host-govern`（**仅支持 Windows**）的 PowerShell 实现，而项目契约的 `unit` 层在目标机（Linux）以 python / node runner 承载，**无法**执行该套件。故按「不适用（平台不可达）」记账，并在实现所在平台补跑，结果如下。

- **执行位置**：本地执行主机 `LAPTOP-54A5IK37`（Windows，Windows PowerShell 5.1.26100.9711）
- **执行时间**：2026-11-01
- **代码基线**：`feature/add-host-clean-skill` HEAD（工作区仅本证据目录未跟踪，实现文件无未提交修改）
- **[禁止] 用途**：本文件 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入；G3 只消费 `latest/<层>/<应用>/summary.json`

## 一、and-host-govern 测试套件

命令：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/and-host-govern/tests/<名称>.test.ps1`

| 套件 | 通过 | 失败 | 退出码 |
|------|------|------|--------|
| catalog | 79 | 0 | 0 |
| config | 59 | 0 | 0 |
| scan | 82 | 0 | 0 |
| clean | 90 | 0 | 0 |
| migrate | 42 | 0 | 0 |
| risk-gate | 32 | 0 | 0 |
| artifacts | 74 | 0 | 0 |
| integration | 75 | 0 | 0 |
| process-discipline | 13 | 0 | 0 |
| docs-consistency | 28 | 0 | 0 |
| **合计** | **574** | **0** | 全 0 |

## 二、共享守卫（与本次 change 相关的规范 / 契约面）

命令：`python skills/_shared/tests/<守卫>.py [参数]`

| 守卫 | 结果 |
|------|------|
| `check_base_definition.py` | 0 处违规 |
| `check_declaration_keys.py` | 0 处缺失 |
| `check_norms.py . --format text` | errors=0 warnings=0 |
| `check_no_action_verbs.py` | 0 处命中 |
| `check_no_loose_defaults.py` | 0 处命中（扫 39 文件） |
| `check_ns_normalization.py` | 0 处不符（86 分支 × 2 前缀） |
| `check_skill_contracts.py` | 0 处命中（四面 / 旧名 / 模态 / 章结构 / frontmatter 全 0） |
| `check_skill_copy_sync.py` | 0 处不一致 |
| `check_skill_residue.py` | 0 处命中 |
| `check_skill_self_ref.py` | 0 处命中 |
| `check_verification_pipeline.py` | 0 处违规 |

## 三、局限声明

- 上述套件为 **PowerShell 契约测试**，覆盖机制分派、年龄门、删前复验、deny-list、风险 / 提权门、file-sweep 计数与 `partial`、迁移三段式与回滚、证据产物与建议箱；不覆盖真实积压的删除吞吐（见一致性核对报告 SUGGESTION 2）。
- 本机真机只执行过 `report-only`；`%TEMP%` 的 54,645 个过期文件（5.44 GB）尚未实删，生产 `apply` 待后续轮次。

**最后更新**：2026-11-01
**版本**：1.0
