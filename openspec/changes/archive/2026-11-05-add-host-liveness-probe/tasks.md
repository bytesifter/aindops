# Tasks

## 1. 声明面与参数接线

- [x] 1.1 `scripts/lib/config.ps1` 的 `Get-HostCleanConfigDefaults` 新增三项默认值：`ProbeRoots`（四容器：`%USERPROFILE%` / `%LOCALAPPDATA%` / `%APPDATA%` / `%PROGRAMDATA%`）、`ProbeDepth`（1）、`ProbeBudgetSeconds`（孤儿体积结算全局预算，20）；验证：`tests/config.test.ps1` 新增断言取到三个默认值且类型正确（`ProbeRoots` 为数组、另两项为正整数）。
- [x] 1.2 `config.ps1` 的 `$declNames` / `$intKeys` / `$listKeys` 登记 `probe_roots` / `probe_depth` / `probe_budget_seconds`；验证：`tests/config.test.ps1` 断言三键经声明面覆盖生效、非法值（`0` / 负数 / 非数字）回退兜底并写入 warning。
- [x] 1.3 `scripts/host-govern.ps1` 新增 `-ProbeRoots` / `-ProbeDepth` / `-ProbeBudgetSeconds` 三个参数并接入 `$explicit`；验证：`-ProbeDepth 2` 时 `$result.config.values.ProbeDepth` 为 2，`-ProbeDepth 1` 的默认轮为 1（由 `tests/integration.test.ps1` 在后继组断言，本组用 `-Quiet` 直跑读 `result.json` 验证）。
- [x] 1.4 `SKILL.md` 入参表新增 `probe_roots` / `probe_depth` / `probe_budget_seconds` 三行（默认值 + 语义），并把 `version` 由 0.5.0 递增为 0.6.0；验证：`tests/docs-consistency.test.ps1` 新增断言「SKILL.md 入参表含三键」通过。

## 2. 八路信号采集（probe.ps1 信号层）

- [x] 2.1 新建 `scripts/lib/probe.ps1`，定义采集器契约 `Get-HostCleanLivenessSignals`：返回有序结构，每路含 `route` / `ok` / `hits` / `error`，`ok=false` 时 `error` 必填；验证：`tests/probe.test.ps1` 断言返回结构含且仅含八路，且每路三个字段齐全。
- [x] 2.2 实现八路：进程表（`Get-Process` 归一化进程名）、PATH 可执行、npm 全局包（`npm ls -g --depth=0`）、注册表 Uninstall（`HKLM`/`HKCU` × 32/64 位视图）、用户级安装目录（`%LOCALAPPDATA%\Programs`）、`UserAssist`（ROT13 解码）、`MuiCache`、`AppSwitched`；验证：`tests/probe.test.ps1` 以注入的假采集器逐路断言命中归一化为小写 token、且八路结果可被合并为单一 token 集合。
- [x] 2.3 采集在**单轮内只执行一次**并缓存，供全部被扫目录复用（npm 单项实测 966 ms，占八路 73%）；验证：`tests/probe.test.ps1` 用计数器断言判定 N 个目录只触发 1 次采集调用。
- [x] 2.4 失败与无命中分账：某一路抛错时该路 `ok=false` 且不计入「无命中」；验证：`tests/probe.test.ps1` 注入一路抛错的采集器，断言该路 `ok=false`、`hits` 为空、错误原因非空，且其余七路结果不受影响。
- [x] 2.5 `references/cleanup-standards.md` 新增「存活探针」章的**信号表**小节：八路的路由、取数来源、命中语义、成本量级、单路反例（`~/.copilot` 仅进程、`~/.arkcli` 仅 PATH+npm、`~/.SwitchHosts` 仅注册表）；验证：`tests/docs-consistency.test.ps1` 新增断言标准正文含八路路由名，且 docs 的 `test` 套件全绿。

## 3. 三态判定与 A 档精确签名

- [x] 3.1 实现 `Get-HostCleanLivenessVerdict`：任一路命中 → `alive`；存在失败路 → `undetermined`（附失败路由清单）；八路全空且命中 marker → `orphan`（附 marker 出处）；八路全空无 marker → `undetermined`；验证：`tests/probe.test.ps1` 判定矩阵断言四类输入各得预期态，且失败态优先于「无 marker」态。
- [x] 3.2 marker 白名单常量化为可枚举清单，首批为实测确认的四个出处：`.arkcli-managed-skills.json`（arkcli 托管清单）、`settings.json` 中的 `[teamai] Hook dispatch` 描述、`skills/teamai/` 目录、`~/.teamai/state.json`；验证：`tests/probe.test.ps1` 对每个 marker 构造 fixture 断言命中并回填出处字符串，非白名单文件（如 `config.json`）不命中。
- [x] 3.3 marker 探测只做固定相对位置的 `Test-Path` 与单文件定向读取，不递归读取目录内容；验证：`tests/probe.test.ps1` 在目录内放入大量无关文件后断言探测未列出子目录内容（以调用计数桩替代递归）。
- [x] 3.4 `scripts/lib/scan.ps1` 接线：`Invoke-HostCleanScan` 在执行完 unknown 扫描后调用探针，产出 `orphans` 集合与 `probe` 采集摘要，且**不**写入 `candidates` / `skipped` / `unknown`；验证：`tests/scan.test.ps1` 断言 `scan.orphans` 存在、`scan.candidates` 不含任何 orphan 路径。
- [x] 3.5 `references/cleanup-standards.md` 补三态语义、失败降级纪律（探针失败 [禁止] 判 `orphan`）、marker 白名单；验证：`tests/docs-consistency.test.ps1` 新增断言标准含 `alive` / `orphan` / `undetermined` 三态名与「marker」白名单表述。

## 4. 扫描面、深度与体积懒加载

- [x] 4.1 目录级遍历实现：只枚举 `-Directory`，depth 1 常开，`ProbeDepth=2` 时下探一层，[禁止] 在主路径上递归文件；验证：`tests/scan.test.ps1` 断言 depth 1 只产出容器直接子目录、depth 2 产出两层，且构造含 5,000 个文件的目录不改变判定结果耗时量级（断言入口计数而非墙钟）。
- [x] 4.2 遍历超限与不可读目录记 `undetermined`（复用 `Get-HostCleanSubtreeStat` 的 `undetermined` 语义），与 unknown「超限即丢弃」相反；验证：`tests/scan.test.ps1` 以极小的遍历上限断言该目录保留为 `undetermined` 且出现在报告数据中。
- [x] 4.3 体积懒加载：仅对 `orphan` 结算，用 `robocopy /L` 采样；受 `ProbeBudgetSeconds` **全局**预算约束，预算耗尽记「未在预算内结算」并继续整轮；验证：`tests/scan.test.ps1` 断言 `alive` / `undetermined` 条目 `bytes` 为未结算态、预算设为 1 秒时超额项带未结算标记且整轮不中止。
- [x] 4.4 报告数据标注声明状态：对每个 orphan 标出「已在 catalog / 机器声明内」或「边界外」，避免与既有清理候选重复建议；验证：`tests/scan.test.ps1` 构造一个 catalog 内目标下的分发器空壳，断言其 `declared=true` 且仍保留 orphan 结论。
- [x] 4.5 `references/cleanup-standards.md` 补扫描面与深度小节、体积懒加载与预算小节（含 `robocopy /L` 依据与 3.3–10.1x 实测）；验证：`tests/docs-consistency.test.ps1` 新增断言标准含 `probe_budget_seconds` 与「全局预算」表述。

## 5. 报告、账本与建议箱承载

- [x] 5.1 `host-govern.ps1` 的 `$result.scan` 增 `orphans` 与 `probe`（成功路数 / 失败路数 / 失败路由）；验证：直跑一轮 `report-only` 后读 `result.json`，断言两字段存在且 `probe` 的路数之和为 8（实测 8 / 8 / 0，`scan.totals.probe_orphans` 同在；探针整轮 2,475 ms ≤ 3 秒）。
- [x] 5.2 `scripts/lib/report.ps1` 的账本行增 orphan 可选字段（`path` / `verdict` / `markers` / `bytes` / `bytes_settled`），既有行结构不变；验证：`tests/artifacts.test.ps1` 断言新行含五字段、历史行仍可读、`schema` 仍为 `and-localenv-govern/ledger/1`（A14.1–A14.10）。
- [x] 5.3 `New-HostCleanMarkdown` 新增「孤儿候选」独立小节：逐条给三态、八路逐路结果、marker 出处、体积（或未结算）、声明状态，并对「该目录是 N 个分发器的检测点」显式告警；验证：`tests/artifacts.test.ps1` 断言小节存在、表头含八路列、删除检测点目录的副作用文案存在（A14.11–A14.20）。
- [x] 5.4 `Get-HostCleanSuggestions` 新增第六类信号 `orphan-app`：只供人复核、[禁止] 参与执行、条数上限与 `unknown-large` 各自独立计数；验证：`tests/artifacts.test.ps1` 断言该信号类出现在建议箱、其 `status` 不会因 `MaxSuggestions` 挤占 `unknown-large` 的开放名额（A15.1–A15.7）。
- [x] 5.5 `SKILL.md` 义务条目把建议五类改为六类并新增两条义务：「孤儿候选只建议、[禁止] 删除」「探针失败必须落 `undetermined`」，安全红线一节不改；验证：`tests/docs-consistency.test.ps1` 断言 SKILL.md 含 `orphan-app` 且安全红线段落款未出现机制闭集变化（D6c.1–D6c.7）。
- [x] 5.6 `docs/user-guide/ops-skills-manual.md` 的 and-localenv-govern 小节补孤儿候选说明（只建议、不进边界、探针失败降级）与三个新入参；验证：`tests/docs-consistency.test.ps1` 新增断言手册含「孤儿候选」与 `probe_budget_seconds`（D6d.1–D6d.7）。

## 6. 集成与回归

- [x] 6.1 `tests/integration.test.ps1` 新增端到端场景：以 `report-only` 跑一轮，断言产物四件齐全、「孤儿候选」节存在、清理动作列表为空、`suggestions.json` 未被读取作为动作输入；验证：该套件全绿（I11.1–I11.15）。
- [x] 6.2 单轮耗时回归：在集成场景内记录探针阶段耗时，断言 ≤ 3 秒且不随被扫目录内文件数增长（构造含大量文件的容器子目录，比较两次耗时差 < 50%）；验证：该断言通过（I12.1–I12.4，实测 1,036 → 1,114 ms，差 7.5%；npm-global 路改为全局包目录枚举后消除了子进程方差）。
- [x] 6.3 全量套件回归：运行 `skills/and-localenv-govern/tests/` 下全部 `*.test.ps1`，断言既有断言零失败、新增套件全绿；验证：各套件 `Complete-Tests` 退出码为 0（12 套件全绿：app 85 / artifacts 127 / catalog 93 / clean 90 / config 78 / docs-consistency 71 / integration 114 / migrate 61 / probe 42 / process-discipline 13 / risk-gate 32 / scan 152；期间修复 scan.ps1 缺 probe.ps1 条件点源导致 app 套件断裂的问题）。
- [x] 6.4 本机实跑核对：对当前主机跑一轮 `report-only`，人工核对 `~/.codebuddy`（teamai + arkcli 双分发器检测点，八路全空）落在 `orphan` 且带两个 marker 出处，`~/.copilot` / `~/.arkcli` / `~/.SwitchHosts` 全部为 `alive`；验证：报告逐条与该预期一致，并把实测耗时记入 change 说明（实测 `~/.codebuddy` = orphan 带 3 个 marker：`skills\.arkcli-managed-skills.json (arkcli)`、`skills\teamai (teamai)`、`settings.json [teamai] Hook dispatch (teamai)`；`~/.copilot` / `~/.arkcli` path 命中 alive，`~/.SwitchHosts` registry-uninstall / user-assist / mui-cache / app-switched 四路命中 alive；探针整轮 1,762 ms，基线 316 目录 / alive 140 / orphan 1 / undetermined 175；附带修复：旧 `npm ls -g --parseable` 解析在本机实际 0 命中，改全局包目录枚举后 8 命中）。

## Workflow follow-up

- 归档前按项目评审要求复核 `references/cleanup-standards.md` 与 `SKILL.md` 的版本递增是否同步。
- 可选：在 `.opencode/andops.yaml` 的 `skills.and-localenv-govern` 下显式声明 `probe_depth` / `probe_budget_seconds`，再跑一轮 `report-only` 复核声明面生效。
- 归档该 change 并校验归档结果。
