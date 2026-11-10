# change↔代码一致性核对报告：tune-host-govern-thresholds（含 add-host-govern-skill / add-host-clean-file-sweep）

- **结论字段**：可复核 CRITICAL 数：**0**
- **档位（profile）**：delivery
- **核对时间**：2026-11-01
- **核对方式**：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；逐 change 由宿主喂入，[禁止] 内部交互式选择
- **核对入参**：本步**重取**的前置门禁口径 change 列表（`_shared/worktree_branch_changes.py`，source=`diff`）：

  | change | 任务 | 判定 |
  |--------|------|------|
  | `add-host-govern-skill` | 34/34 | complete |
  | `add-host-clean-file-sweep` | 28/28 | complete |
  | `tune-host-govern-thresholds` | 20/20 | complete |

- **口径说明（幽灵条目）**：列表同时返回 `add-host-clean-skill`（`source=branch`，无 `tasks.md`，`total=0`）→ 三态 `undecidable`。该名来自分支名 `feature/add-host-clean-skill`，`openspec/changes/` 与 `archive/` 均无此 change；经人判定「有 change、只是没对应上」，映射到真实 change `add-host-govern-skill`（skill 改名前的旧名）。已放行，**不计入**本核对对象。
- **边界声明**：本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入；G3 只消费分层证据的 `summary.json`。

## Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | 3 个 change 共 82/82 任务完成；需求 26 条（ADDED） |
| Correctness | 26/26 需求实现；场景 42 个，除下述 2 条建议外均有实现或测试覆盖 |
| Coherence | 三份 design 的决策全部遵循；代码模式与既有 skill 一致；2 条 SUGGESTION |

## CRITICAL

无（0 条带 `<file>:<lines>` 证据的 CRITICAL）。

## WARNING

无。

## SUGGESTION

1. **`SKILL.md` 的「默认」列把内置兜底写成生效值，易误读**
   - 依据：`skills/and-host-govern/SKILL.md:33`（`age_days` 默认填 `14`）、`skills/and-host-govern/SKILL.md:43`（`subtree_seconds` 默认填 `60`）；而本机声明面实际为 `7` / `360`（`.opencode/andops.yaml:24`、`:32`）。
   - 判定：不是实现缺陷——解析链「本次输入 > 声明面 > 内置兜底」在 `config.ps1:193` 起的 `Resolve-HostCleanConfig` 中如实实现，且 `G10.1` / `G10.2` 明确断言兜底值与来源标记。属表格语义标注问题。
   - 建议：把列头改为「内置兜底」或加脚注「生效值以声明面为准」，避免读者把 14/60 当作本轮实际年龄门与预算。

2. **「积压一轮清完」目前只有换算证据，没有 apply 实测回填**
   - 依据：`openspec/changes/tune-host-govern-thresholds/specs/and-host-govern/spec.md`（Scenario「积压一轮清完」）依赖 `references/cleanup-standards.md:198` 记录的 181 文件/秒基线与 53,708 文件 ≈ 297 秒的换算；本轮真机只跑了 `report-only`（`dev-notes/host/LAPTOP-54A5IK37/result.json`、`ledger.jsonl`），未产生完整删除耗时。
   - 判定：场景的实现（双阶段各自计时、触达即 `partial`）已由 `clean.ps1:247`、`clean.ps1:346-354` 与 K15 覆盖；缺的是**该场景的实测锚点**，不构成实现缺失。
   - 建议：首轮 `apply` 后把实测单目标耗时回填 `references/cleanup-standards.md` §5.2 的基线段落，使「余量 21%」可被复核。

## 一、add-host-govern-skill

### Summary

| 维度 | 状态 |
|------|------|
| Completeness | 34/34 任务完成；17 条需求 |
| Correctness | 17/17 需求实现；28 个场景有实现或测试 |
| Coherence | design 决策全部遵循；目录 / 命名 / 注释风格与既有 skill 一致 |

### 判定依据明细

| 需求 | 结论 | 依据 |
|------|------|------|
| 主机治理的执行入口与触发边界 | 实现 | `SKILL.md:1-12`（description + 反触发）、`.opencode/commands/and-host-govern.md`；入口脚本 `host-govern.ps1:10-32` 无自动触发路径 |
| 动作轴与单次单一动作 | 实现 | `host-govern.ps1:68`、`:98`/`:138` 二选一分派；`config.ps1:236` `$validAction = @('clean','migrate')`，无 `all`；`G5` 覆盖 |
| 清理机制闭集 | 实现 | `catalog.ps1:13` 五机制闭集；`catalog.ps1:116-120` 非闭集即 `Reject`；`G6` 覆盖 |
| 迁移机制闭集 | 实现 | `catalog.ps1:14` 三机制闭集；`catalog.ps1:117-119` 按 kind 分派；`G6` 跨族拒收覆盖 |
| 声明边界 | 实现 | `host-govern.ps1:92-96`（catalog ∪ `extra_paths` 构成 boundary）、`clean.ps1:52-60`、`:468-469` 边界外记跳过；`S6`/`S7` 覆盖 |
| catalog 条目属性与缺项 | 实现 | `catalog.ps1:90-170`（域 / 机制 / 风险 / 提权三轴独立校验）、`:137-146` 缺项 no-op 约束；`C2`/`C3`/`C4` 覆盖 |
| 年龄门与子树时间判据 | 实现 | `scan.ps1:159-163` 取子树**最大** `LastWriteTime`、`:193-203` 年龄门；删前复验 `clean.ps1:524` 起重算；`S2`/`K2` 覆盖 |
| 系统域禁裸删 / 提权降级 / 高风险默认 | 实现 | `catalog.ps1:134-136` 与 `clean.ps1:472-477` 双重拒绝；`clean.ps1:474-477` `high` 与 `no-elevation` 门；`R1`/`R3`/`R5`/`R8` 覆盖 |
| deny-list 地板与单目标失败容错 | 实现 | `clean.ps1:42-51`、`:470`、`:324-326`；`clean.ps1:520-527` 失败记账后继续；`K4`/`K10` 覆盖 |
| 迁移三段式 | 实现 | `migrate.ps1:243-270` 预检、`:339-355` 预检门、`:378-394` 执行、`:413`/`:445` 对账失败回滚；`M1`/`M2`/`M3` 覆盖 |
| 迁移回滚与系统目录禁区 | 实现 | `migrate.ps1:176-210` 回滚；`:277-283` 系统目录拒绝；`M3`/`M4` 覆盖 |
| 证据化运行 | 实现 | `report.ps1:353-442`（`result.json` / Markdown / `ledger.jsonl` / `suggestions.json`）；`A1`-`A3` 覆盖 |
| 自进化建议回路 | 实现 | `report.ps1:120-215` 五类信号；`A4`/`A5`/`A6`/`A9` 覆盖；`A7` 验证建议箱不参与执行 |
| 参数解析链与档位 | 实现 | `config.ps1:193-282`（显式 > 声明 > 兜底，含越界降级）；`config.ps1:235` 两档；`G1`/`G2`/`G9` 覆盖 |
| agent 独跑准则 | 实现 | 入口与库无 `Read-Host` / `Confirm` / GUI 调用（全库检索仅命中 `Read-HostClean*` 函数名）；`I3`/`I6` 幂等重入覆盖 |
| 平台适配契约 | 实现 | `platform.ps1:10-22`；`host-govern.ps1:70-84` 非 Windows 记原因并空 catalog；`catalog.ps1:219-233` 按 OS 选表；`S4`/`S12` 覆盖 |
| 动作轴 × 机制族正交（含跨族） | 实现 | `catalog.ps1:117-120`、`config.ps1` `G6`；`K5`/`K6` 验证动作门隔离 |

## 二、add-host-clean-file-sweep

### Summary

| 维度 | 状态 |
|------|------|
| Completeness | 28/28 任务完成；7 条需求 |
| Correctness | 7/7 需求实现；14 个场景有实现或测试 |
| Coherence | design D1-D11 全部遵循（逐条对上，见下） |

### 判定依据明细

| 需求 / 决策 | 结论 | 依据 |
|------------|------|------|
| 文件粒度清理机制（file-sweep） | 实现 | `clean.ps1:187-360`；`catalog.ps1:13` 纳入闭集；`K7`/`K13`/`I9` 覆盖 |
| 文件粒度年龄判据与删前复验 | 实现 | `clean.ps1:314-333` 逐文件重读 `LastWriteTime`；`scan.ps1:327-329` 传 `AgeDays`/`Now`；`K2`/`K8`/`S14` 覆盖 |
| 部分删除状态与文件计数 | 实现 | `clean.ps1:348-354`；三计数 `files_deleted`/`files_retained`/`files_failed` 贯穿 `report.ps1:381-417`；`K8`/`A10` 覆盖 |
| 条目路径重叠去重 | 实现 | `scan.ps1:300-307` 父条目剔除子条目子树；`clean.ps1:284-300` 执行期排除集；`S16`/`K13` 覆盖 |
| 只删文件不删目录与文件级失败继续 | 实现 | `clean.ps1:287-296`（目录只入队不删、重解析点不进入）、`:331-334` 失败计数后继续；`K7`/`K9`/`K10` 覆盖 |
| 有界遍历与文件数上限 | 实现 | `scan.ps1:250-253`、`:327-329` `file_cap`；`clean.ps1:307-310` 触顶 `stopped`；`S15`/`K12`/`G8` 覆盖 |
| 报告与账本 | 实现 | `report.ps1:217-352` 分节、`:381-417` 账本新字段、`:406` `schema` 仍为 `1`；`A10`/`A11` 覆盖 |
| D1 第五机制而非给 `age-sweep` 加参数 | 遵循 | `catalog.ps1:13` 独立机制项；`age-sweep` 分支无粒度参数 |
| D3 `file_cap` 独立 | 遵循 | `scan.ps1:327-329` 仅 `file-sweep` 覆盖 `MaxEntries`/`CapName` |
| D4 新增 `partial` 状态 | 遵循 | `clean.ps1:348-350` |
| D7 长路径删除 | 遵循 | `clean.ps1:87-96` `\\?\` 前缀；`K11` 覆盖 |
| D9 账本 schema 保持 1、字段可选 | 遵循 | `report.ps1:406`；`A11` 历史行兼容覆盖 |
| D10 catalog 只改机制列 | 遵循 | `locations/win.clean.tsv:3-5` 等条目由 `age-sweep` 改 `file-sweep`，`param` 语义未变 |
| D11 候选判据改为「存在可删文件」 | 遵循 | `scan.ps1:378` `$stat.stale_files -le 0` 即不进候选；`S14` 覆盖 |

## 三、tune-host-govern-thresholds

### Summary

| 维度 | 状态 |
|------|------|
| Completeness | 20/20 任务完成；2 条需求 |
| Correctness | 2/2 需求实现；7 个场景有实现或测试（1 条仅换算证据，见 SUGGESTION 2） |
| Coherence | design D1-D7 全部遵循 |

### 判定依据明细

| 需求 / 场景 | 结论 | 依据 |
|------------|------|------|
| 全局值变更传导到默认条目 | 实现 | `.opencode/andops.yaml:24` `age_days: 7`；`scan.ps1:311` `$effectiveAge = $ageDays`；`G10.3`/`G10.10` 断言 |
| 显式声明不被全局值压缩 | 实现 | `scan.ps1:312-319` 条目 `param` 正整数覆盖；`G10.9` 断言（30 不受 7 影响）；catalog 侧 gradle 30 / maven 90 / cargo 60 / cpptools 30 / VS 90 保持 |
| 诊断材料不依赖全局默认 | 实现 | `locations/win.clean.tsv:6-7` WER / CrashDumps `param=30`；`C8` 断言「保留期不短于 30 天」 |
| 目录文案与实际机制一致 | 实现 | `locations/win.clean.tsv:3` `%TEMP%` 备注改为逐文件语义；`C8` 断言；`D6` 机制名一致 |
| 两阶段各自计时 | 实现 | 计数阶段 `scan.ps1:103` `Stopwatch`；删除阶段 `clean.ps1:247` 独立 `Stopwatch`；`G10.7`/`G10.8` 断言预算被 file-sweep 接收 |
| 积压一轮清完 | 实现（换算证据） | `.opencode/andops.yaml:32` `subtree_seconds: 360`；换算依据 `references/cleanup-standards.md:198`；实测回填见 SUGGESTION 2 |
| 触达预算不记为整体完成 | 实现 | `clean.ps1:346-350` `$incomplete` 并入 `partial` 条件；`K15` 实测（曾「剩 540 个却记 deleted」→ 现记 `partial`） |
| D2 诊断材料写死 30 | 遵循 | `locations/win.clean.tsv:6-7` |
| D5 不替换删除 API | 遵循 | `clean.ps1:87-96` 仍为 `Remove-Item` + 长路径 `[IO.File]::Delete` 例外 |
| D6 改写 `%TEMP%` 备注与分段注释 | 遵循 | `locations/win.clean.tsv:2-3` |
| D7 触达上限改状态而非只改原因 | 遵循 | `clean.ps1:346-354` |

## 核对限度声明

- 本核对为 **AI 语义核对**，非穷尽证明；「无 finding」表示在核对口径内未发现偏差，不构成对实现的正确性担保。
- 场景覆盖以「实现存在 + 有对应用例」为判据；用例执行结果见分层测试证据（`latest/<层>/summary.json`），不在本报告内。
- 本轮真机只执行 `report-only`，`%TEMP%` 的 54,645 个过期文件（5.44 GB）**尚未实删**；删除路径的端到端结果由单元 / 集成用例覆盖，生产 apply 待后续轮次。
- `add-host-clean-skill` 幽灵条目按人判放行，未做代码核对（无 change 产物可核）。

**最后更新**：2026-11-01
**版本**：1.0
