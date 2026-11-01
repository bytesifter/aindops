# Tasks

> 载体：Windows PowerShell 5.1；测试为 `tests/*.test.ps1`，统一以
> `powershell -NoProfile -ExecutionPolicy Bypass -File <测试文件>` 执行（理由见 `design.md` D12）。
>
> 起点说明：清理侧已有一版实现落在旧名 `skills/and-host-clean/**`（未进 master），本 change 在其上做
> 改名 + 扩动作轴 + 补可靠性，不推倒重来。因此下列每个任务的「验证」多数会在首次运行时就已通过，
> 但每个任务仍须实跑验证并留证——沿用旧结论视为未完成。内部函数名（如 `Get-HostCleanSubtreeStat`）
> 不在改名清单内（`design.md` Migration Plan 第 1 条只列 `@component` 头与 schema 串），避免无价值改动。
>
> 顺序依赖：1（改名）与 2（测试载体）必须最先，其后各组在**新路径**上作业；3 的 `scope` 列与
> 4 的动作轴是 5–8 的输入；7 依赖 3 的 `win.migrate.tsv` 与 6 的门；9 依赖 1/3/7 的最终命名与标准文件。

## 1. 改名与骨架迁移

- [x] 1.1 目录改名 `skills/and-host-clean/` → `skills/and-host-govern/`，同步 `SKILL.md` frontmatter `name`、脚本 `@component` 头、产物 schema 串（`and-host-govern/result|ledger|suggestions/1`）、命令面 `.opencode/commands/and-host-govern.md`、测试内硬编码名与临时目录前缀。验证：`Select-String -Pattern 'and-host-clean' -Path skills,.opencode -Recurse` 0 命中（`openspec/changes/add-host-clean-skill/` 与 `dev-notes/host/` 历史证据除外），且 `skills/and-host-govern/SKILL.md`、`.opencode/commands/and-host-govern.md` 存在。
- [x] 1.2 再生运行期副本并清除旧副本目录：`python skills/_shared/local_copy_sync.py` 后 `python skills/_shared/tests/check_skill_copy_sync.py`。验证：守卫输出 0 处不一致；`.opencode/skills/and-host-govern/SKILL.md` 存在且 `.opencode/skills/and-host-clean/` 不存在。
- [x] 1.3 更新 `SKILL.md` 的 `name` / `description` / 触发与反触发边界，使 description 同时覆盖 `clean` 与 `migrate` 两类意图并写明「`migrate` 必须显式指定」。验证：`python skills/_shared/tests/check_skill_contracts.py` 通过，且 description 中 `clean`、`migrate` 两个词各命中。
- [x] 1.4 校准所有 `.ps1` 的 UTF-8 BOM 与 `locations/*.tsv` 的无 BOM 约定（改名后重跑归一化），并复核 `$PSCommandPath` 相关调用已显式传 `-SkillRoot`。验证：脚本断言逐文件 BOM 存在、TSV 无 BOM；`Get-HostCleanCatalogPath` 在 dot-source 场景下返回 `skills/and-host-govern/locations/**`。

## 2. 测试载体与进程防孤儿（可靠性·测试侧）

- [x] 2.1 新建 `skills/and-host-govern/tests/lib/entry.ps1`：统一以 `System.Diagnostics.Process` 调入口脚本（`Start-Process -PassThru` 的 `ExitCode` 在本机 PS 5.1 回空，弃用），默认 120 秒超时后 `taskkill /T /F` 连同子进程树强杀，超时判失败并回显最后若干行 stdout/stderr。验证：用 `-TimeoutSeconds 1` 对一个 `Start-Sleep 60` 的桩脚本断言「被强杀 + 判定失败」，且事后本测试派生的同名桩进程 0 残留。
- [x] 2.2 把现有全部 `tests/*.test.ps1` 的入口调用改为走该 helper，重点覆盖 `config.test.ps1` 的 G3 用例（历史孤儿来源）。验证：逐个运行均在 120 秒内结束，运行前后 `Get-Process powershell` 的进程数与私有内存无可疑增长（记录前后数值）。
- [x] 2.3 在 `references/cleanup-standards.md` 增设「测试载体与进程纪律」小节（入口超时强杀、断言退出码与产物、失败不留后台进程），并在 `design.md` 已述理由处只做指针不回述。验证：grep 命中「超时」「强杀」「不留后台进程」三处表述。

## 3. catalog 分表与校验

- [x] 3.1 改写 `tests/catalog.test.ps1`：断言两表存在且表名正确；`win.clean.tsv` 八列（`domain` / `target` / `mechanism` / `param` / `risk` / `scope` / `elevated` / `note`）；`win.migrate.tsv` 十一列（含 `destination` / `verify` / `rollback`）；`domain` 与 `scope` 的枚举值；`scope` 与 `elevated` 不可互推（存在「machine 且无需提权」与「user 且需提权」两类样本）；清理表机制闭集四值、迁移表机制闭集三值；系统域禁 `age-sweep`；迁移表禁系统目录条目；路径唯一；TSV 无 BOM；合法 / 非法两组样例断言非法行被拒收。验证：运行该测试先红，并列出全部断言项。
- [x] 3.2 拆表落盘：由现 28 条生成 `locations/win.clean.tsv` 并补 `scope` 列；新建 `locations/win.migrate.tsv` 首批条目（逐条核实该工具是否原生支持配置改道，支持的标 `config-redirect`，不支持的标 `move-link` 并声明 `rollback`）。验证：3.1 全绿，且每条迁移行的 `note` 写明核实依据（官方文档链接或本机 `--help` 实测结论）。
- [x] 3.3 在 catalog 读取层返回 `scope`，并让扫描结果每条候选携带该字段。验证：3.1 全绿；一次 `report-only` 的 `result.json` 中每条候选均含 `scope` 且取值在枚举内。

## 4. 参数解析与机制分派（两族）

- [x] 4.1 扩 `tests/config.test.ps1`：断言 `action` 默认 `clean`、显式 `migrate` 生效、未知动作报错、`all` 不被接受；声明链改读 `.opencode/andops.yaml` 的 `skills.and-host-govern.*`；两族机制按表分派；跨族混用被拒（清理条目声明 `move-link`、迁移条目声明 `age-sweep` 均拒收并记账）；`report-only` 对两动作都零副作用。验证：运行该测试先红并列出失败断言。
- [x] 4.2 实现动作解析（单次单动作）、按表分派、跨族混用拒收、声明面新路径读取（最小 YAML 子集不变）。验证：4.1 全绿。
- [x] 4.3 在 `references/cleanup-standards.md` 补「动作轴与机制族分派」节（两族七机制定义、跨族拒收理由、单次运行只执行一个动作）。验证：grep 命中七个机制名与「单次运行只执行一个动作」，且机制名与 `specs/and-host-govern/spec.md` 逐字一致。

## 5. 观测 scan（有界与防环）

- [x] 5.1 扩 `tests/scan.test.ps1`：构造 junction 指回祖先目录，断言子树统计不死循环且按已访问集合去重；断言目录数上限与墙钟上限触发时记「未判定」而非静默截断或硬算；画像三字段（字节 / 条目数 / 子树最大最后写入时间）；子树判据（目录自身陈旧但含近期写入 → 活跃）；缺项 no-op；非 Windows 报「不支持」且不执行；未知发现受大小与深度阈值约束；按 `action` 选表。验证：运行该测试先红并列出失败断言。
- [x] 5.2 加固 `Get-HostCleanSubtreeStat`（已访问集合按规范化长路径去重、目录数与墙钟双上限、超限返回未判定标记）并在 scan 中按动作选表。验证：5.1 全绿；对本机一个真实大目录跑一次观测，记录耗时与「未判定」计数，证明有界（耗时不超过配置上限）。
- [x] 5.3 在 `references/cleanup-standards.md` 补「扫描有界与防环」节（已访问集合判据、双上限、未判定语义）。验证：grep 命中「已访问集合」「目录数上限」「墙钟上限」「未判定」四个关键词。

## 6. 清理执行 clean

- [x] 6.1 扩 `tests/clean.test.ps1`：断言过门即删、删前复验（扫描后写入 → 保留）、deny-list 强制跳过、单目标锁失败跳过并继续其余目标、`report-only` 零删除、边界外未知目录永不删除，以及动作隔离（入口以 `migrate` 运行时清理分支不删除任何目标）。验证：运行该测试先红并列出失败断言。
- [x] 6.2 在实现中引入动作门，使删除路径只在 `action=clean` 时可达。验证：6.1 全绿。
- [x] 6.3 校准 `references/cleanup-standards.md` 的「年龄门与删除判定」节（判据定义、删前复验、deny-list 与容错语义）。验证：grep 命中「子树最大」「删前复验」「deny-list」「跳过继续」四个关键词，且与 spec 对应 Requirement 不矛盾。

## 7. 迁移执行 migrate（三段式与回滚）

- [x] 7.1 新建 `tests/migrate.test.ps1`：断言预检三条件（目标卷可用空间 < 源 × 1.1 只报告、目标在源子树内拒收、源被占用只报告）；三机制成功路径各一次（`config-redirect` 改配置且原位置不建链接、`move-link` 搬移后原路径为可解析联接、`official-relocate` 以桩命令替代）；对账失败回滚（人为破坏目标字节数 → 回滚后原路径恢复为实体目录并记「已回滚」）；系统目录条目被拒；`report-only` 零搬移。验证：运行该测试先红并列出失败断言。
- [x] 7.2 实现 `scripts/lib/migrate.ps1`：预检三段、三机制执行器、ACL 保留、对账（字节一致 + 原路径可达）、失败回滚与记账、系统目录禁区校验（`Windows` / `WinSxS` / `System32` / `Windows\Installer` / 驱动存储）。验证：7.1 全绿。
- [x] 7.3 新建 `references/migration-standards.md`（三机制定义与优先级、三段式、禁区清单、回滚责任按 `scope` 标注、与清理标准的边界）。验证：grep 命中三个机制名、预检三条件、「已回滚」、五个禁区路径名。
- [x] 7.4 扩 `SKILL.md` 正文：动作轴与「`migrate` 必须显式」、标准驱动章分别指针两份标准、停止纪律（回滚失败保留现场并单列 `failed`）。验证：`python skills/_shared/tests/check_skill_contracts.py` 通过，且 `SKILL.md` 同时命中 `cleanup-standards.md` 与 `migration-standards.md`。

## 8. 证据产物与自进化（动作字段与回涨）

- [x] 8.1 扩 `tests/artifacts.test.ps1`：断言账本每行带 `action` 且两动作写同一文件；报告按动作分节（`clean` 四节、`migrate` 五节）；五类信号各带证据字段（出现次数 / 累计字节 / 最后出现）、单次建议上限、低置信度进「观察中」；跨动作回涨（迁移成功后原路径重新增长 → 产出「回涨」信号）；未知目录只建议不删；静态断言执行侧不读取 `suggestions.json`。验证：运行该测试先红并列出失败断言。
- [x] 8.2 实现 `report.ps1` 的动作分节、账本 `action` 字段、回涨判据扩展与 schema 串更新。验证：8.1 全绿；手工检查一次 `migrate` 报告含已迁移 / 保留 / 跳过 / 回滚 / 失败五节。
- [x] 8.3 在 `references/cleanup-standards.md` 校准「证据产物与建议回路」节，并在 `references/migration-standards.md` 补「迁移证据与回滚记账」节。验证：grep 命中五类信号名与「建议箱不参与执行」；迁移标准侧命中「源 / 目标 / 重定向类型 / 回滚结果」四要素。

## 9. 文档与装配面同步

- [x] 9.1 改写 `tests/docs-consistency.test.ps1`：断言 `business.md`、`skill-system/README.md` 的 skill 计数与 `skills/and-*/` 目录数一致；`entry-matrix.md` 含 `and-host-govern` 行且同时给执行入口 / 操作对象 / 主产物；`ops-skills-manual.md` 覆盖两动作与档位；根 `README.md` 提及本能力；`.opencode/andops.yaml` 若声明则路径为 `skills.and-host-govern.*`。验证：运行该测试先红并输出两侧计数。
- [x] 9.2 更新 `docs/technical/skill-system/entry-matrix.md`、`docs/technical/skill-system/README.md`、`docs/architecture/business.md`、`docs/user-guide/ops-skills-manual.md`、根 `README.md`。验证：9.1 全绿，且各处相对链接指向存在的文件。
- [x] 9.3 装配声明面：`.opencode/andops.yaml` 存在则新增 `skills.and-host-govern.*`，不存在则记录「走兜底」结论。验证：声明存在时 4.1 的解析链测试覆盖该路径并全绿。

## 10. 集成验收

- [x] 10.1 编写 `tests/integration.test.ps1`：受控 fixture 上端到端跑 `clean` 与 `migrate` 各自的 `report-only` / `apply` 四组合，断言结果 JSON 可解析、双产物与账本落盘、连续两次同动作幂等、空 catalog 子集下全项 no-op 不报错、账本两动作各留一行且 `action` 正确。验证：运行该测试全绿。
- [x] 10.2 本机 `report-only` 跑一次 `clean` 并提交产物到 `dev-notes/host/<hostname>/`（`result.json` + `<ts>.md` + `ledger.jsonl` + `suggestions.json`）。验证：四文件存在、JSON 可解析、账本恰增一行、schema 为 `and-host-govern/*`；人工复核画像与建议并记录结论（首轮不跑 `apply`）。
- [x] 10.3 本机 `report-only` 跑一次 `migrate`：产出迁移候选与预检逐条结论，不执行任何搬移。验证：报告含预检三条件的逐条结论与目标盘可用空间数值；`ledger.jsonl` 新增行的 `action` 为 `migrate`。
- [x] 10.4 全量回归：依次运行 `tests/*.test.ps1` 与 `python skills/_shared/tests/check_skill_contracts.py`、`check_skill_copy_sync.py`、`check_norms.py`。验证：全部 0 失败、守卫 0 违规；跑完 `Get-Process powershell` 无孤儿进程。
- [x] 10.5 改名四面终检（活跃面）：目录 / `name` / 命令面 / 运行期副本一致，且文档、测试、`andops.yaml` 中旧名 0 残留。验证：`Select-String -Pattern 'and-host-clean' -Path skills,.opencode,docs,README.md -Recurse` 0 命中；仅 `openspec/changes/add-host-clean-skill/` 与 `dev-notes/host/` 历史证据允许保留旧名。

## 11. 迁移侧门禁补齐（准出核对触发）

- [x] 11.1 核对触发修复：`add-feature-qualify` 的 change↔代码一致性核对报出两条带位置证据的 CRITICAL——迁移侧缺 deny-list 门、缺风险档 / 提权门（spec 要求覆盖迁移，实现只在清理侧建门）。人判「治本：覆盖迁移侧，补实现」。验证：`dev-notes/test-reports/add-host-clean-skill/consistency-report.md` §二记录证据与消解。
- [x] 11.2 实现迁移侧三道门：`scripts/lib/migrate.ps1` 新增 `-DenyList` / `-HighRisk` 入参并在动作门、系统目录禁区之外补 deny-list 强制跳过、`risk=high` 未开启只建议、需提权无管理员降级为只报告（三道门只在非只读档生效，`report-only` 仍给逐条预检结论）；`scripts/host-govern.ps1` 迁移分派补传两参数。验证：`tests/migrate.test.ps1` M7–M9 共 17 条断言 + M5.5/M5.6 只读档两条断言全绿；`tests/integration.test.ps1` I10 覆盖声明面 → 入口 → 执行层。
- [x] 11.3 口径对齐：`references/migration-standards.md` §三补「进入预检前先过三道共用门」、§六表拆分「专属门 / 共用门」，版本 0.1 → 0.2；`.opencode/andops.yaml` 声明注释改为「清理与迁移共用地板」。验证：grep 命中三道门名，「删除侧地板」0 残留。
- [x] 11.4 全量回归：`tests/*.test.ps1` 十个文件 591 断言 0 失败，`check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_norms.py` / `check_verification_pipeline.py` 均 exit=0。

## Workflow follow-up

- 待用户明确同意后删除被取代的 `openspec/changes/add-host-clean-skill/`（其 D1–D13 已并入本 change 的 `design.md`）。
- 当前分支名为 `feature/add-host-clean-skill`，与本 change 名不一致；按 `design.md` Migration Plan 的纪律，改名四面终检须在合并进 master 之后复跑一次（10.5 只在分支内成立）。
- 实现与验收完成后归档本 change（`/opsx-archive`）。
