# change↔代码一致性核对报告：feature/add-localenv-app-reclaim

- 核对时刻：2026-11-03（CST）
- 核对人 / 器：AI（openspec-verify-change 能力，宿主逐个喂入 change）
- 核对对象：当前 worktree 携带的 2 个 change（口径 = 命名匹配 ∪ 分支相对 master 的 diff 命中 ∪ 工作树未提交；由 `skills/_shared/worktree_branch_changes.py` 于本步重取）
- 核对方式：只读。未修改任何代码或 change 产物。
- **结论字段：可复核 CRITICAL 数：0**
- 档位（profile）：**delivery**

## 一、change 列表与前置门禁

本步在固化（步骤 1）之后重取，未复用前置门禁时刻的快照：

```json
{"verdict":"complete","reason":"全部 change 已完成","changes":[
  {"change":"add-localenv-app-reclaim","status":"complete","total":34,"done":34,"incomplete":0,"source":"branch"},
  {"change":"rename-host-govern-to-localenv","status":"complete","total":20,"done":20,"incomplete":0,"source":"diff"}
]}
```

两个 change 均为 `complete`（34/34、20/20），均声明 `skip_specs: true`（无 specs 增量，能力契约随包维护在 `skills/and-localenv-govern/`，按 `AGENTS.md` §六.9）。

## 二、总判定

| change | 完成度 | 一致性判定 | 可复核 CRITICAL |
|--------|--------|-----------|-----------------|
| rename-host-govern-to-localenv | 20/20 | 一致（D1–D6 全部落地，逐条见 §三） | 0 |
| add-localenv-app-reclaim | 34/34 | 一致（D1–D10 全部落地，逐条见 §四） | 0 |

## 三、rename-host-govern-to-localenv（D1–D6）

| 决策 | 判定依据（可复核位置） | 结论 |
|------|----------------------|------|
| D1 对象词取 `localenv` | `skills/and-localenv-govern/SKILL.md:1-8`（`name: and-localenv-govern`、标题带「仅本仓 · agent 开发环境」）、`.opencode/andops.yaml:21`（声明段 `and-localenv-govern:`） | ✓ |
| D2 四面一致（目录 / name / 命令 / 副本） | skill 目录改名后旧目录消失；`skills/and-localenv-govern` 与 `.opencode/skills/and-localenv-govern` 各 31 文件；`skills/` 下 `and-host-govern` 命中 **0** | ✓ |
| D3 产物 schema 写入新标识、读取兼容旧标识 | `scripts/lib/report.ps1:14-15`（ledger / suggestions 新 schema）、`scripts/host-govern.ps1:171`（result 新 schema）；读取侧 `scripts/lib/report.ps1:16-17,58-59`（`HostCleanLegacySchemas` 片段拼装 + `legacy` 标注） | ✓ |
| D4 声明面显式迁移，退役键不静默忽略 | `.opencode/andops.yaml:21`（新键）；`scripts/lib/config.ps1:11`（退役键路径片段拼装，活跃面无旧名字面量）、`config.ps1:223-225`（命中即 warning，不解析、不双写） | ✓ |
| D5 复合对象判据入规范 | `norms/AGENTS-skill.md:21`（「限定词 + 对象」稳定术语、无连字符两段连写、禁止三段以上） | ✓ |
| D6 误建 spec 目录退役 | `openspec/specs/` 不存在；`openspec list --specs` → `No specs found.`；`openspec validate rename-host-govern-to-localenv --strict` → valid | ✓ |

**旧名台账**：`norms/retired-names.yaml:83` 登记 `old: and-host-govern`。

**文档四处同步**（`and-localenv-govern` 命中 / `and-host-govern` 命中）：`README.md` 1/0、`docs/architecture/business.md` 1/0、`docs/technical/skill-system/entry-matrix.md` 1/0、`docs/user-guide/ops-skills-manual.md` 2/0。

**历史归档保留**：`openspec/changes/archive/` 下 3 处 `and-host-govern` 路径为归档产物，按 proposal「历史证据保持原址」刻意保留，不计为残留。

## 四、add-localenv-app-reclaim（D1–D10）

| 决策 | 判定依据（可复核位置） | 结论 |
|------|----------------------|------|
| D1 新增 `app` 域与 `app-reclaim` 机制 | `scripts/lib/catalog.ps1:14`（机制闭集 6 项含 `app-reclaim`）、`catalog.ps1:16`（域闭集 5 项含 `app`） | ✓ |
| D2 域 × 机制互斥绑定 | `scripts/lib/catalog.ps1:131-140`（app 域只允许 app-reclaim；app-reclaim 只允许 app 域，双向拒收） | ✓ |
| D3 去重键按域分叉 | `scripts/lib/catalog.ps1:208-215`（`Get-HostCleanDedupeKey`：app 用 `target|param`，其余用 `target`） | ✓ |
| D4 `project` 行只归档不删除 | `scripts/app/opencode.ps1:501-503` 唯一写入为 `UPDATE project SET time_archived = ? WHERE id = ? AND time_archived IS NULL`；全仓 `DELETE FROM project` 仅出现在同处注释（`opencode.ps1:500`），**无实际 SQL** | ✓ |
| D5 归档三条判据（活跃会话 / 活 worktree / 未归档） | `scripts/app/opencode.ps1:190-200`（候选集 `WHERE p.time_archived IS NULL` + `active_sessions` 子查询含 `time_busy IS NOT NULL OR time_updated >= ?`）；`opencode.ps1:202-210`（逐 worktree 判 `Test-OpenCodeLiveWorktreeDirectory`）；`opencode.ps1:216-217`（两条 retain 分支） | ✓ |
| D6 风险档按 catalog 第 5 列声明 | `locations/win.clean.tsv` 5 条 app 行：`dedupe-worktree-registry` = `medium`，其余四条 = `high`；适配器内不声明风险档 | ✓ |
| D7 目标下沉判据（内含运行中二进制禁整树） | `references/cleanup-standards.md:84`（已落正文）；catalog 对应行 `%USERPROFILE%\.cache\opencode\node_modules` / `packages` 下沉到子目录 | ✓ |
| D8 适配器三段式契约 | `scripts/lib/app.ps1:12`（`HostCleanAppContractFunctions` = Get-AppActions / Get-AppCandidates / Invoke-AppAction）；`scripts/app/opencode.ps1:306,331,592`（三函数定义各 1 处） | ✓ |
| D9 建议箱三态，人工裁决不回写 | `scripts/lib/report.ps1:134-160`（只读回灌 `promoted` / `dismissed`，注明「[禁止] 自动生成或改写这两种状态」）；`report.ps1:260-261`（`promoted` 带 pointer） | ✓ |
| D10 sqlite 访问器按序探测，全缺记 failed | `scripts/lib/app.ps1:239-259`（`Get-HostCleanSqliteAccessor`：sqlite3 → node:sqlite → bun:sqlite）；`app.ps1:229`（全缺返回 `无可用 sqlite 访问器…`）；`app.ps1:161`（sqlite3 路径带 `-readonly`） | ✓ |

**契约收敛（决策 D / 任务 8）**：`scripts/app/opencode.ps1` 与 `scripts/lib/app.ps1` 中 `reversible` / `requires_rollback` 命中 **0**；`Get-AppActions` 仅返回 `id` / `description`。

**catalog 落地**：`locations/win.clean.tsv` 共 47 条 / 0 拒收；app 行 5 条（见上）；新增路径行 6 条（`Downloads\Temp`、`.cache\torch`、`pnpm-cache`、`pypoetry`、`.cache\opencode\node_modules`、`.cache\opencode\packages`）；`Yarn\Cache` 与 `pnpm\store` 已降级为 `age-sweep`；`bun` / `poetry` 无 `official-cmd` 行。

**CLI 模板**：`cli/templates/command.md` 与全部 `.opencode/commands/*.md` 中「只处理当前 worktree / 不跨项目操作」命中 **0**。

## 五、finding 明细

### CRITICAL

无。

### WARNING

- **WARNING-1（有位置证据，但不构成目标塌）**：`deploy/deploy.sh:326-347` 的 unit / systest 容器脚本只装配 `skills/_shared/tests`（pytest）、`skills/and-article-validate/tests`（pytest）与 `skills/*/tests/*.test.sh`（bash）；`skills/and-localenv-govern/tests/*.test.ps1`（12 份 PowerShell 用例）**不在任何部署层载体中**。
  - 判定：这是**本轮改动所在的 skill 与部署层测试覆盖之间的结构性缺口**，不是本 change 声明与实现之间的偏差——该 skill `distribute: false`、只在本机 Windows 使用，其测试形态为 PS1，目标机 runner 为 Linux 容器，无法承载。
  - 处置：不改代码；本轮以**本机直接执行 12 份 `*.test.ps1`** 作为补充证据（结果记入本目录 `report.md` 的补充证据段），并按 verify-standards §七「记账 + 继续」处理。

### SUGGESTION

- **SUGGESTION-1（无位置证据）**：`dev-notes/host/<hostname>/suggestions.json` 由 ledger 历史派生，已消失的目标（`pypoetry`、`pnpm-cache`、`JetBrains`、`Quark` 等）仍以 `observing` 挂着，不随磁盘状态刷新。属建议箱的已知设计边界（proposal 只要求「裁决结果可写回」，未要求自动回收失效条目），建议另立 change 处理，不属本次核对范围。

## 六、判定依据与纪律

- 依 `references/verify-standards.md` §三：仅「引用了具体 `<file>:<lines>` 证据的 CRITICAL」触发停下；WARNING / SUGGESTION / 无位置证据的 finding 一律记账后继续。
- 本核对**可复核 CRITICAL 数为 0**，故不停下、不阻断闭环。
- 档位（profile）：delivery。
