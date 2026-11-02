# Tasks

> 载体：Windows PowerShell 5.1；测试为 `skills/and-host-govern/tests/*.test.ps1`，统一以
> `powershell -NoProfile -ExecutionPolicy Bypass -File <测试文件>` 逐个执行。
> 基线：本次变更前全量 549 条断言全绿、守卫 0 违规；变更后 574 条全绿、10 条守卫 0 违规。
> 顺序依赖：1（声明面）与 2（catalog）互不依赖；3（状态判定）独立于前两者；
> 4（标准）须在 1–3 落定后按最终取值与语义描述；5 是收口，须在 1–4 全绿后执行。

## 1. 声明面阈值

- [x] 1.1 `.opencode/andops.yaml` 的 `skills.and-host-govern.age_days` 由 `14` 改为 `7`。验证：`config.test.ps1` 新增断言「声明值为 7 时有效年龄门为 7」（G10.3 / G10.4）全绿。
- [x] 1.2 同文件 `subtree_seconds` 由 `60` 改为 `360`。验证：`config.test.ps1` 新增断言「声明值为 360 时 `file-sweep` 收到 360」（G10.5–G10.8），并断言缺项仍取兜底 60（G10.1 / G10.2）。
- [x] 1.3 核对 `SKILL.md` 声明表中的兜底值（`age_days` 14 / `subtree_seconds` 60）**保持不动**——本次改的是机器声明，不是出厂兜底。验证：`git diff skills/and-host-govern/SKILL.md` 仅改 `age_days` 与 `subtree_seconds` 两行的语义说明，兜底值 `14` / `60` 未变。

## 2. catalog 条目与文案

- [x] 2.1 `locations/win.clean.tsv` 的 `WER` 行 `param` 由 `-` 改为 `30`。验证：`catalog.test.ps1` 新增 C8 断言「诊断材料类条目的 `param` 为正整数」全绿。
- [x] 2.2 同文件 `CrashDumps` 行 `param` 由 `-` 改为 `30`。验证：C8 断言覆盖两行；`config.test.ps1` G10.9 / G10.10 断言「条目 `param` 为 30 不受全局 7 影响」「`param` 为 `-` 取全局 7」。
- [x] 2.3 `%TEMP%` 行备注改为 `file-sweep` 逐文件语义，并补「被占用的文件按失败记账后继续」。验证：`catalog.test.ps1` C8 断言该行含「逐文件」且不含「子树最大写入时间」。
- [x] 2.4 用户域分段注释由「`age-sweep` 裸删」改为覆盖 `age-sweep` / `file-sweep` 两种机制。验证：C8 断言注释行匹配「用户域：age-sweep / file-sweep」，`docs-consistency.test.ps1` 通过。
- [x] 2.5 明确不动：`gradle` 30 / `maven` 90 / `cargo` 60 / `vscode-cpptools` 30 / `VS Packages` 90 保持原值。验证：`git diff skills/and-host-govern/locations/win.clean.tsv` 仅涉及 `%TEMP%`、`WER`、`CrashDumps` 三行与分段注释。

## 3. 触达上限的状态判定

- [x] 3.1 `scripts/lib/clean.ps1` 的 `file-sweep` 收尾判定把 `$stopped -ne ''` 并入 `partial` 条件：有删除且触达上限时记 `partial`，原因保留「触达墙钟上限」。验证：真机复现用例（60 子目录 × 20 过期文件、`subtree_seconds = 2`）由「剩 540 个却记 `deleted`」变为 `partial`。
- [x] 3.2 `tests/clean.test.ps1` 新增 K15 固定该行为：触顶且仍有未处理文件时记 `partial`，已删除数如实计数，未处理文件不计入已删除。验证：`clean.test.ps1` 通过 90 / 失败 0（含 K15.1–K15.4）。

## 4. 标准与文档

- [x] 4.1 `references/cleanup-standards.md` §4.1 补「全局与条目的分工纪律」：全局是机器级默认，条目 `param` 表达对象固有保留价值；诊断材料须显式声明，不得继承全局。验证：`docs-consistency.test.ps1` 通过 28 / 失败 0，标准含该节文本。
- [x] 4.2 同文件 §4.5 补「触达上限即未完成」：`deleted` 仅当声明范围内可删文件全部删成功；触达墙钟 / 目录数 / 文件数上限时记 `partial`。验证：`Select-String -Path skills/and-host-govern/references/cleanup-standards.md -Pattern '触达上限即未完成'` 命中，且与 K15 语义一致。
- [x] 4.3 同文件 §5.2 补预算双阶段语义与取值依据：两阶段各自计时、名义最坏两倍；实测 181 文件/秒、7 天门 53,708 文件 ≈ 297 秒故取 360；预算检查在目录边界。验证：该节含「两阶段」「181 文件/秒」「360」，标准版本由 `0.13` 递增为 `0.14`。
- [x] 4.4 `SKILL.md` 声明表 `subtree_seconds` 行补「计数与删除两阶段各自计时」，`age_days` 行补「机器级默认；条目 `param` 优先」；兜底值仍为 60 / 14。验证：该两行文本含「两阶段」「机器级默认」，且 `docs-consistency.test.ps1` 全绿。

## 5. 副本同步与全量验证

- [x] 5.1 运行 `python skills/_shared/local_copy_sync.py` 再生 `.opencode/skills/` 副本，再运行 `python skills/_shared/tests/check_skill_copy_sync.py`。验证：守卫输出「副本同步：0 处不一致」。
- [x] 5.2 运行全部 10 条守卫（含 `check_skill_contracts.py`、`check_norms.py . --format text`）。验证：10 条守卫 exit=0；所有 `.ps1` 仍为 UTF-8 带 BOM，`locations/*.tsv` 与 `.md` 仍无 BOM（C5.1 断言覆盖）。
- [x] 5.3 逐个执行 `skills/and-host-govern/tests/*.test.ps1` 全部 8 套件。验证：全部 exit=0，合计通过 574 / 失败 0（基线 549，新增 25 条）。
- [x] 5.4 真机 `-ReportOnly` 一轮（88.2 秒），复核声明生效。验证：`ledger.jsonl` 末行 `age_days = 7`、`profile = report-only`；`result.json` 中 `%TEMP%` 的 `stale_bytes = 5,841,023,093`（5.44 GB，落在 5.0–5.8 GB）且 `stale_files = 54,645`；跳过清单中无「触达墙钟」未判定（仅 Yarn/WinSxS 触 `subtree_cap`，属既有行为）。
- [x] 5.5 `openspec validate tune-host-govern-thresholds --strict`。验证：输出 `valid`。

## 6. 测试基建

- [x] 6.1 `tests/docs-consistency.test.ps1` 的 D5.1 由跨行正则 `(?ms)^skills:\s*(?:\n\s+.*)*?\n\s{2}and-host-govern:` 改为逐行解析：`(?ms)` 下 `.*` 会跨行匹配，叠加惰性组在声明面注释变多后退化为灾难性回溯（实测卡死超 300 秒）。验证：`docs-consistency.test.ps1` 由卡死变为 28 条全绿、秒级完成。

## Workflow follow-up

- 实施后如需确认「一轮清完」的实际效果，另跑一轮 `-Apply` 并记录耗时与回收量（不属于本 change 的验收条件，属真机观测）。
- 归档本 change 前确认 5.4 的账本行与报告已落盘。
