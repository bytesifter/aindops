# Tasks

> 载体：Windows PowerShell 5.1；测试为 `skills/and-host-govern/tests/*.test.ps1`，统一以
> `powershell -NoProfile -ExecutionPolicy Bypass -File <测试文件>` 逐个执行。
> 基线：本次变更前全量 387 条断言全绿、8 条守卫 0 违规；下列各组新增断言后总数只增不减，
> 「全绿」指该组涉及的套件与守卫全部通过。
>
> 顺序依赖：1（判据扩展）是 3（执行）的输入；2（重叠去重）依赖 1 的排除集注入点；
> 3 的 `partial` 是 4（报告 / 账本）的输入；5（声明面）可并行但须在 6（切表）前落 `file_cap`；
> 6 必须建立在 1–5 全绿之上，且每一步先 `report-only` 再 `apply`。

## 1. 判据扩展与有界遍历

- [x] 1.1 `scan.ps1` 的 `Get-HostCleanSubtreeStat` 增加可选参数 `AgeDays` / `Now` / `ExcludePaths`，在同一次广度遍历内累加 `stale_files` / `stale_bytes` / `fresh_files` / `excluded_bytes`，不驻留文件清单。验证：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/and-host-govern/tests/scan.test.ps1` 既有断言全绿，且新增用例断言「未传新参数时四个字段为 0 或 $null」。
- [x] 1.2 新增声明键 `file_cap`（内置兜底 200000），对 `file-sweep` 条目生效；触及上限置 `undetermined` 并把上限类型写进跳过原因（`file_cap` / `subtree_cap` / 墙钟），不传入 `age-sweep` 条目。验证：`scan.test.ps1` 新增断言「文件数超 `file_cap` 时 `undetermined` 且原因含 `file_cap`」「`age-sweep` 条目不受 `file_cap` 影响」。
- [x] 1.3 扫描候选判据改为按机制分流：`file-sweep` 以 `stale_files > 0` 进候选，`stale_files = 0` 记「无可删文件」跳过，`undetermined` 优先于两者；`age-sweep` 维持子树最大值判据。验证：`scan.test.ps1` 新增三态断言（可删 / 无可删 / 未判定）且跳过原因文案互不相同。
- [x] 1.4 在 `references/cleanup-standards.md` 的判据节补「文件粒度判据」：单文件 `LastWriteTime`、年龄解析链（条目参数 > 全局 `age_days`）、与整树判据的适用边界，并递增版本号。验证：`Select-String -Path skills/and-host-govern/references/cleanup-standards.md -Pattern 'file-sweep|单文件'` 命中，且 `powershell -NoProfile -ExecutionPolicy Bypass -File skills/and-host-govern/tests/docs-consistency.test.ps1` 通过。

## 2. 条目路径重叠去重

- [x] 2.1 在 `scan.ps1` 实现声明目标间的包含关系计算，产出每个父条目的排除集（父剔除子、子保留完整范围），并在两处共用同一份排除集：扫描统计与删除执行。验证：`scan.test.ps1` 新增「父含子 / 兄弟不重叠 / 子含孙」三组固定形状断言，断言父条目 `excluded_bytes` 等于子条目统计字节。
- [x] 2.2 重叠关系进入报告：父条目行注明排除了哪个子路径。验证：`artifacts.test.ps1` 新增断言「存在排除集时报告含子路径文本」。
- [x] 2.3 在 `cleanup-standards.md` 补「条目路径重叠去重」小节（子条目优先理由、为何不做体积取大）。验证：`docs-consistency.test.ps1` 通过且 grep 命中「重叠」「子条目优先」。

## 3. 清理执行：`file-sweep` 与 `partial`

- [x] 3.1 `catalog.ps1` 清理机制闭集由四值扩为五值（新增 `file-sweep`），系统域条目声明 `file-sweep` 一律拒收并记录原因。验证：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/and-host-govern/tests/catalog.test.ps1` 与 `risk-gate.test.ps1` 新增断言全绿（含「系统域声明 `file-sweep` 被拒」）。
- [x] 3.2 `clean.ps1` 新增 `file-sweep` 分支：只枚举文件、只删除文件，不删除任何目录，遇 Junction / SymbolicLink 目录不进入；删除时刻对每个文件复验年龄门，并再次校验 deny-list 与边界。验证：`clean.test.ps1` 新增断言「空目录与子目录结构保留」「重解析点未被穿越」「删前被写入的文件保留」。
- [x] 3.3 删除原语按路径长度分流：规范化长度 ≥ 260 用 `\\?\` 前缀 + `[IO.File]::Delete`，否则用 `Remove-Item -LiteralPath -Force`；单文件 `try/catch` 失败计入 `files_failed` 后继续。验证：`clean.test.ps1` 新增断言「单文件删除失败不影响同目录其余文件删除」「仅当 0 成功且有失败时整条记 `failed`」。
- [x] 3.4 状态机扩为五态并落状态判定表：删除成功 > 0 记 `partial`，0 成功且有失败记 `failed`，0 成功 0 失败记 `retained`，全部可删目标删成功记 `deleted`；条目携带 `files_deleted` / `files_retained` / `files_failed`，`reclaimed_bytes` 只累加实删字节。验证：`clean.test.ps1` 四条状态断言 + 「回收字节不含保留与失败字节」断言全绿。
- [x] 3.5 在 `cleanup-standards.md` 的状态纪律节补 `partial` 与三计数，写明「`deleted` 仅表示声明目标全部删成功」；清理机制节补 `file-sweep` 的适用范围与失败面。验证：`docs-consistency.test.ps1` 通过，且标准文件的机制名与 `openspec/changes/add-host-clean-file-sweep/specs/and-host-govern/spec.md` 逐字一致。

## 4. 报告与账本

- [x] 4.1 `report.ps1` 新增「部分删除」分节；条目行带 `files_deleted` / `files_retained` / `files_failed`；无可删文件与未判定在跳过清单中分别成行。验证：`artifacts.test.ps1` 新增「存在 `partial` 时该分节列出条目与三计数」断言。
- [x] 4.2 账本 `totals` 增加 `partial` 与三个文件计数合计，`schema` 仍为 `and-host-govern/ledger/1`；读取侧缺键按 0 处理，历史行不回改。验证：`artifacts.test.ps1` 新增断言「新行含四个字段且 schema 未变」「喂入一条无新增字段的历史行不报错」。
- [x] 4.3 在 `cleanup-standards.md` 的产物节登记新增报告分节与账本字段（可选字段、兼容策略）。验证：`docs-consistency.test.ps1` 通过。
- [x] 4.4 `integration.test.ps1` 增加 `file-sweep` 端到端链路（`report-only` → `apply` → 复核报告 / 账本 / 建议箱），断言 `report-only` 零删除、`apply` 后字节与文件计数自洽。验证：该套件全绿。

## 5. 声明面与副本

- [x] 5.1 `.opencode/andops.yaml` 的 `skills.and-host-govern` 下新增 `file_cap`（缺项走内置兜底）；`SKILL.md` 声明表新增该行并说明只对 `file-sweep` 生效。验证：`config.test.ps1` 新增「声明值生效」「缺项取兜底 200000」两条断言全绿。
- [x] 5.2 运行 `python skills/_shared/local_copy_sync.py` 再生运行期副本，再运行 `python skills/_shared/tests/check_skill_copy_sync.py`。验证：守卫输出 0 处不一致。
- [x] 5.3 运行全部 8 条守卫（含 `python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_norms.py . --format text`）。验证：守卫 0 违规，且所有 `.ps1` 仍为 UTF-8 带 BOM、`locations/*.tsv` 仍无 BOM。

## 6. catalog 灰度切表（只改机制列）

- [x] 6.1 先切小条目：`Code\logs`、`INetCache`、`Explorer` 的机制列由 `age-sweep` 改为 `file-sweep`，`param` 语义不变。验证：`catalog.test.ps1` 全绿；真机 `-ReportOnly` 一轮，报告显示三条进入候选且文件计数非零。
- [x] 6.2 再切 Chrome / Edge / VS Code 的 `Cache` 与 `CachedData` 条目。验证：同一轮 `-ReportOnly` 中这些条目候选化，且未出现 `undetermined`；`catalog.test.ps1` 全绿。
- [x] 6.3 最后切 `%TEMP%` 条目（体量最大）。验证：`-ReportOnly` 中 `%TEMP%` 不再记「未判定」，`stale_files` 与预估字节落报告；若仍触 `file_cap`，记录触顶原因并按未判定保留。
- [x] 6.4 在本 change 的 `tasks.md` 之外不改 catalog 其他列；核对整树可弃条目（CrashDumps / WER / 旧 pip 缓存）仍为 `age-sweep`。验证：`git diff --stat skills/and-host-govern/locations/win.clean.tsv` 仅该列变化，且 `catalog.test.ps1` 的「整树可弃条目未变」断言全绿。

## 7. 真机验证与证据

- [x] 7.1 全量回归：逐个执行 10 套测试 + 8 条守卫。验证：所有套件退出码为 0，断言总数 ≥ 387 且全绿，守卫 0 违规。
- [x] 7.2 真机 `-ReportOnly` 复核：候选清单、未判定清单、可删文件数、预估回收字节、重叠排除项。验证：报告四类信息齐全，预估回收量与实际 `%TEMP%` 过门字节同量级（本机约 10 GB）。→ 本轮 catalog 内无路径包含关系，`excluded_bytes` 全为 0，重叠去重改由 `scan.test.ps1` S16（父含子 / 兄弟 / 子含孙）与 `clean.test.ps1` K13 固定。
- [x] 7.3 真机 `apply`：记录单条目耗时、实删字节、`partial` 条目与三计数、失败文件数与原因。验证：`result.json` 中 `reclaimed_bytes` 与报告 / 账本一致；`partial` 条目的三计数之和等于该条目扫描期文件数。→ 6 条小条目三计数之和与扫描期条目数逐一相等（129/33/2007/186/551/231），实删字节与扫描期 `stale_bytes` 逐一相等；`%TEMP%` 因触达 60s 墙钟上限只遍历 14,651/81,847 个条目，三计数之和小于扫描期条目数，属如实记账，已写入 `review-20261101-file-sweep.md` 第四节。
- [x] 7.4 证据落盘 `dev-notes/host/<hostname>/`：本轮报告与账本行 + `review-<date>.md` 复核结论（含「哪些没清掉、为什么」）。验证：文件存在且 `review-<date>.md` 引用本轮 `run_id`。
- [x] 7.5 `openspec validate add-host-clean-file-sweep --strict`。验证：输出 `valid`。

## Workflow follow-up

- 归档本 change 前确认 `dev-notes/host/<hostname>/` 证据已落盘并被 `review-<date>.md` 引用。
- 分支 `feature/add-host-clean-skill` 与 change 名不一致，且当前工作区改动未提交；收口时按项目流程统一处理（不属于本 change 的实现范围）。
