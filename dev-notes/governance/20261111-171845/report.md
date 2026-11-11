# 集成收口报告 20261111-171845

- 时间：2026-11-11 17:18:45
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.8

## 要点（先看这里）

- 本轮合并 1 个分支（record-known-issues，携带 record-known-issues / backfill-known-issues / migrate-self-host-face-to-dsh 三个 change），未合并 1 个（feature/hidden-harbor-rescue 门禁未过）。
- 归档 3 个 change；收口提交与发布待本轮末步执行。
- 需要你处理 / 异常：入口 `recycle` 报「引用快照采集失败，全停」（ns / 镜像 tag 未回收）；本地工作树删除在 dsh 宿主无 OpenCode 等价受控入口（N/A），工作树与本地分支保留，交 `and-env-tidy` 兜底。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/record-known-issues | 2026.11.11-record-known-issues | record-known-issues, backfill-known-issues, migrate-self-host-face-to-dsh | unit（systest / e2e 全 not_needed，各带理由） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`） | 已合并(--no-ff) `b4465f9` | 分支已删除（origin，尖端 `4599024b`）；master 待发布 |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-openspec.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。**唯一例外**：纯文档豁免成立（页脚声明 `**形态**：纯文档` + 机械复核本轮 diff ⊆ 白名单通过，判据 AGENTS-docs.md §1.8「纯文档迭代豁免」）→ G3 判 `not_applicable`（计划表态列记「纯文档豁免」，声明与复核结论 `pure_doc` 留痕本行）。
- 三件套列取值与 `docs_triad` 输出字段一一对应（`ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，全字段同值）；R=requirements / D=design / T=test-plan / 互引=cross_refs），任一非 `ok` / `exempt` 即门禁未过。
- 证据寻址：按 `summary.json` 的 `code_fingerprint` 在「迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` ∪ 根 `dev-notes/test-reports/*/latest/**`」定位，目录名只是组织标签；采信来源见判定输出的 `evidence_source`。
- 门禁未过 → 不合并，原因记入「未合并（原因）」。

门禁实测（`worktree_merge_check.py --dir <feature worktree> --branch feature/record-known-issues`，原始判定 `evidence/gate-record-known-issues.json`）：`allowed=true`、`reasons=[]`、`per_layer` = unit `pass` / systest `skipped` / e2e `skipped`（后两层计划表态 `not_needed` 且理由非空 = 显式豁免）、`per_check` shell-syntax `pass`、`iteration_binding.status=ok`（`carried` 3 项 = `declared` 3 项、`orphans=[]`）、`docs_triad` 全 `ok`、`task_completeness` = record-known-issues 12/12、backfill-known-issues 6/6、migrate-self-host-face-to-dsh 22/22、`pure_doc` `not_declared`（本迭代含 `skills/` 与 `cli/` 代码改动，纯文档豁免不适用）。证据来源 `evidence_source` = `unit/andops` 与 `unit/cli`，均解析到迭代 `2026.11.11-record-known-issues`，`code_fingerprint` = `042c99f…`。

AI 门禁层复核（叠加于机械判定之上）：两份 `summary.json` 由入口收集方从 junit / Job 结果派生（`carrier=shared-runner`），计数桶齐备（andops 349/349、cli 112 通过 + 2 跳过 + 0 失败），`timestamp`（16:46 / 16:47）与入口 Job 时间线一致；静态检查 `shell-syntax` `rc=0` 且同指纹 → 形状与声明面无矛盾，复核放行。

合并前置归一（本轮实际处置，证据在 `evidence/pre-merge/`）：master 工作区存在声明面分裂遗留（未入库 `.dsh/andops.yaml` 与空 `.dsh/machines/`）及三个将被合并覆盖的脏文件。处置：① 备份后移除未入库 `.dsh/andops.yaml`（676 字节旧模板，与分支版 1374 字节不同）与 `.dsh/machines/.gitkeep`；② 恢复 `.opencode/.andops-manifest.json`（归 andops-cli 的工具件）与两个 `.dsh/skills` 测试夹具到索引版本——删除前已核对后两者工作区内容与分支 blob 逐字节相同（`28ec9925` / `f2979b21`），合并不丢内容；③ 备份件（`git-status.txt`、`untracked-dsh-andops.yaml`、`modified-opencode-manifest.json`、两个夹具）已随本报告入库。归一后与分支变更的重叠为 0，`git merge --no-ff` 零冲突。

合并小节尾说明段（分支派生对象回收）：

- 目标机工作树：**已移除**——经 ssh 直驱 `git -C ~/.andops/repos/andops.git worktree remove ~/.andops/worktrees/andops/feature/record-known-issues` rc=0（无 `--force`）；删前 `git status` 干净；删后 `worktree list` 已无该项。
- 本地工作树：**未删除（N/A）**——宿主为 dsh，无 OpenCode `DELETE /api/worktree` 等价受控入口（base-definition §七 记 `N/A（dsh 不支持 本地工作树删除）`）；工作树 `.agents/worktrees/dsh-7ece9a84-46de` 保留，交 `and-env-tidy` 兜底。
- 本地分支：**未删除**——工作树仍 checkout 该分支，`git branch -d` 前提不成立；随工作树一并交 `and-env-tidy`。
- 本地分支/远端：远端 `feature/record-known-issues` 已删除（尖端 `4599024b` 已记入本行，为唯一还原线索）；本地 ref 保留。
- ns + 镜像 tag：**未回收**——标准入口 `recycle --env test --branch feature/record-known-issues` 退出码 2，报「快照全停：引用快照采集失败（七类负载声明未取全，全停：一个对象都不删）」；`已回收=0 / 已不存在=0 / 仍被引用=0 / 删除失败=0`。按「记账 + 继续」处置，残留交 `and-env-tidy` 兜底。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.11-record-known-issues | R-1→D1/D2/D3；R-2→D4；R-3→D1/D3；R-4→D6/D7；R-5→D7；R-6→D8 | 对齐 | 六条 R 均有技术决策承接；`unit` 由 `not_needed` 转 `needed` 并给出双层被测单位（andops / cli）证据，`systest` / `e2e` 显式豁免理由与「无接口 / 无运行产物变化」一致；静态检查同指纹兑现 |

- 机械齐备通过后由 AI 逐迭代判定并留痕（语义判据见 AGENTS-docs.md §1.8），与门禁同刻填实；不对齐即门禁未过，不合并。纯文档豁免迭代（三件套全 `exempt`）无三件套可对齐，本表结论记「豁免」。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| record-known-issues | 过（unit needed；systest / e2e 豁免） | 已归档（`archive/2026-11-11-record-known-issues`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |
| backfill-known-issues | 过（同上） | 已归档（`archive/2026-11-11-backfill-known-issues`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |
| migrate-self-host-face-to-dsh | 过（同上） | 已归档（`archive/2026-11-11-migrate-self-host-face-to-dsh`） | 未合并进主 spec（`skip_specs`） | 是（T1 结构提交） |

- 归档先于收口提交执行；归档产物随收口提交（**仅本次产物路径**）入库。`openspec archive` 报错 → 记「异常」，停下。
- 合并后复判：三个 change 的关联分支均已合并 master（本轮刚合并），归档资格成立；任务完成度 12/12、6/6、22/22，无需人判放行。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: record-known-issues master 收口` | 成功 | T1 结构提交：归档产物随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261111-171845` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架）；HEAD 领先 `origin/master` → 发布；两者解耦，in-progress change 不门控。本轮未纳入工作区既有 CRLF 行尾类改动（非本次产物）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` rc=0（零工作负载 / 零镜像产出）；`up --env test --branch master` rc=0（幂等确保 ns `andops-master`） |
| unit | 已执行 | andops 349/349、cli 112 通过 + 2 跳过 + 0 失败（carrier `shared-runner`）；同指纹 `b9469192…`（master 集成树） |
| integration（系统内） | 已执行 | systest 28 套件 27 通过 / 1 失败——`skills/and-machine-manage/tests/registry-ui-surface.test.sh` 的 (a)「未解析到机器声明面（`/work/.opencode/machines/active`）」为唯一失败 |
| e2e | 未执行(前序失败) | 失败即停（`../_shared/references/verification-pipeline.md` §三）：systest 失败后不再执行 e2e |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/hidden-harbor-rescue | 无（missing） | define-audience-faces-converge-templates | 无计划（未表态） | 无迭代声明 / 迭代解析失败（missing）；三件套缺失；孤儿 change（携带但未被任何迭代清单声明）；测试计划缺失（沉默从严）；unit / systest / e2e 证据缺失；静态检查指纹过期 |

- `feature/hidden-harbor-rescue` 是历史游离副本固化：其唯一改动为把已归档 change `define-audience-faces-converge-templates` 的 4 个文件重新放进 `openspec/changes/`。不按准入对象处理，建议交 `and-feature-discard` 逐对象授权回收。

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）调用对应审计 skill 的结论；`code` 面无需填本表。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.11-record-known-issues | code | 不适用（`code` 面无需填本表） | — | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 分支派生回收（ns / 镜像 tag） | 入口 `recycle --env test --branch feature/record-known-issues` 退出码 2：「快照全停：引用快照采集失败（七类负载声明未取全，全停：一个对象都不删）」；未回收，交 `and-env-tidy` |
| 本地工作树 / 本地分支 | dsh 宿主无 OpenCode `DELETE /api/worktree` 等价受控入口（N/A）；工作树与分支保留，交 `and-env-tidy` |
| 工作区 | 12 个 `.dsh/skills` 文件仅有 CRLF 行尾差异（非本轮产物），未纳入本轮提交 |

## T2 追加（集成验证与发现即登记）

- 执行时间 2026-11-11 17:26–17:35；目标机 101（`ubuntu26-101`）。目标机 master worktree 供给：`fetch` + `merge --ff-only origin/master` 至 `4dcef38`（推送后代码），满足「镜像 / 产物从推送代码构建」前置。
- 就绪门（G0）：入口 `check --json` = `{"overall":"pass"}`，环境步全部执行；`test --layer unit` 先于 `build`。
- 证据回传：target 侧 `dev-notes/governance/20261111-172951/evidence/{unit,runs}` 与 `.../20261111-173225/evidence/{systest,runs}` 已回传入库至 `evidence/`（master 平铺目录按层落 `unit/<unit>/`、`systest/<unit>/`、`e2e/`；原始件落 `evidence/runs/<时间戳>-<指纹前 7 位>/`）；`code_fingerprint` = `b9469192…`（master 集成树）。
- 异步路径观察（记账，已登记 F-20）：async unit / systest 作业 `wait --job` 均返回 `{"phase":"complete","rc":0}`；但 async systest 作业目录内 `rc.txt` = `runner rc=1`（同一失败套件），wait 的 rc 与容器退出码不一致。
- 取证改道（记账，F-01 已知）：`test --collect` 只搬文件、不派生 `summary.json`（异步证据不可被门禁寻址），故 unit / systest 改用**同步** `test --layer` 复跑取证；systest 同步判定 `status=fail`（27/28），以该同步证据为准。
- 发现即登记（义务已随本轮 change 入 master）：F-17 / F-18 由 `migrate-self-host-face-to-dsh` 交付，状态刷新为 `已关闭`；本轮新增 F-19（迁移后 `registry-ui-surface.test.sh` 仍硬编码 `.opencode/machines`，同类残留另见三处测试）与 F-20（`wait --job` 对 async Job 的 rc 误报），均 `待修` + 去向 `fix-declaration-residue` / `fix-async-wait-rc`（拟立）；`docs/roadmap.md` 版本 1.2 → 1.3。
- 更正：要点首条「收口提交与发布待本轮末步执行」已由 T1 两次提交与推送完成；T1 原文不改，以此行更正（理由：T2 仅追加纪律）。
- 集成验证失败**不阻断收口**（`integration-standards.md` §九）：本轮合并 / 归档 / 收口提交 / 发布均已完成，失败证据驱动新迭代（`fix-declaration-residue`）。
- 目标机残留（记账）：master worktree 内 `dev-notes/governance/20261111-172612|172816|172818|172951|173225` 为本次执行产生的未入库目录（证据已回传），交 `and-env-tidy` 兜底。

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）。
