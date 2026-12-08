# Design

## Context

体积现状与动机见 proposal.md「Why」。本设计只记影响方案的事实与约束（2026-12-05 采集，2026-12-06 按 HEAD 跟踪面复核）：

- **分项现状**：工作树口径 `runs` 20,608,177 B / 2,627 件、`over=true`；git 跟踪口径（HEAD 树）19,913,939 B / 2,597 件。其余三项两口径均未超（raw_manifest ≈16.1 KB / 1 件、events ≈524 KB / 2 件、archive ≈6.07 MB / 1,741 件）。
- **分项构成**（跟踪口径）：206 个证据根、902 个 run 目；`junit.xml` 554 件 / 18,944,923 B，占 `runs` 95.1%；迭代侧 `test-reports/runs` 103 根 / 1,639 件 / 13,013,390 B，治理侧 `evidence/runs` 102 根 / 950 件 / 6,834,003 B，另 1 根 8 件 / 66,546 B。
- **增长事实**：30 天前树（`git rev-list -1 --before='30 days ago' HEAD` = `feb84c42`）的 `runs` 为 2,553,333 B / 546 件，HEAD 为 19,913,939 B / 2,597 件，**30 天净增 17,360,606 B**；而治理报告记录的「30 天净增 0 行」来自失效 pathspec。
- **工具缺陷（均实测）**：
  1. `skills/_shared/scripts/volume_report.py:81` 读 `norms/defaults/agents-defaults.yaml`，现行文件为 `norms/agents-defaults.yaml`；`load_budget()` 返回 `None`，静默回退 `DEFAULT_BUDGET`（与现值同值 12 MiB，故未显形）。
  2. `volume_report.py:39` 的 30 天净增 pathspec `dev-notes/**/test-reports/**/runs` 在 git 下命中 0 行；加 `/**` 后 `dev-notes/**/runs/**` 命中非零，且现测量面覆盖 `test-reports/runs` 与 `evidence/runs` 两类，growth 面却只覆盖前者。
  3. 工作树扫描把 `.gitignore` 忽略的本机残留计入：`.gitignore:30` 忽略 `*.log`，`dev-notes` 下 41 条忽略项，工作树与 HEAD 树差 694,238 B（主要是历史 `*.log` 与 `__pycache__`）。
- **约束**：
  - 留档闭集与回传义务不可动：`norms/flow/AGENTS-test-flow.md` §1.2（`runs/<时间戳>-<指纹>`，闭集 `junit.xml` / `rc.txt` / `suites.rc` / `summary.json`，[禁止] `*.log`）；`skills/aind-feature-qualify/references/verify-standards.md` §7.1 与门 11 要求目标机与迭代侧文件名集合相等、逐件 blob 相等。
  - `skills/_shared/references/raw-evidence-contract.md` 是 `norms/core/raw-evidence-contract.md` 的生成快照（文件头 + `sync_core_snapshot.py`），[禁止] 手改；`.dsh/skills/` 是 `skills/` 的镜像（`local_copy_sync.py`）。
  - 红线：瘦身只作用于增长面（外置 / 归档 / 清理），[禁止] 历史重写（`norms/flow/AGENTS-deploy.md:278`）。
  - F-142 与本 change 同对象（`dev-notes/issues.md:43`），派发报告要求两者合并裁决或只取其一、不与 F-137 同批（`dev-notes/analysis/20261205-dispatch-batch-plan/plan-v2.md:202-204`）。

## Goals / Non-Goals

**Goals**

- 合流后 master 侧 `python skills/_shared/scripts/volume_report.py D:/code/andops` 的 `runs` 分项 `over=false`（当前预算 12 MiB 不变）。
- 修复预算读取、计量面、30 天净增三处口径缺陷，使后续治理报告的数据可复核。
- 存量瘦身无损：保留最近轮次原样，更早轮次可解压复原。
- 把 raw / `runs` 的边界与 F-142 的裁决面写成单一指向，避免误用外置通道。

**Non-Goals**

- 不实施 F-142（原始件外置到 `~/.aindops/evidence` + manifest）；不写外置根、不碰 `raw_evidence.py`。
- 不改收证闭集、回传义务、`latest/` 与门禁寻址（`AGENTS-test-flow.md` §1.2、`verify-standards.md` §7.1）。
- 不改报告模板表头与四分项 schema（仅新增向后兼容字段）。
- 不上调 `runs_max_bytes` 以消除 over；不做历史重写；不清理闭集外历史残留件（另案）。
- 不引入硬门禁；预算仍是软监控。

## Decisions

**D1 瘦身对象：裁 `runs` 增长面（保留窗口 + 仓内归档压缩），不上调预算线，不收敛收证闭集。**

- 三案取舍：
  - **裁 `runs` 增长面（选）**：存量归档压缩直接作用于超线的净值面，落在红线允许的「归档 / 清理」内，结果可由测量器机械验收；无损压缩保留审计可读性。
  - **预算线上调（弃）**：抬到 20 MiB 以上可立即 `over=false`，但不减字节，只是把 F-137 的立案理由（「登记不阻断」使超线长期驻留）制度化，且使 F-142 的结构收益无法度量。
  - **收证策略收敛（弃，另案）**：动闭集 / 回传就动 `AGENTS-test-flow.md` §1.2 与门 11 集合相等，跨准出、准出与准入两侧；「不再入库」正是 F-142 的外置方向，放进本 change 会与同对象裁决冲突。
- 窗口取 **每个证据根保留最近 3 个 run 目**：902/206 平均 4.4 目；按跟踪面试算保留 510 目 7,918,168 B，归档 392 目（98 个 zip）实测压缩 2,071,464 B，合计 **9,989,632 B**（低于 12,582,912 B 约 20.6%）。K=2 也可达标（保留 4,076,259 B + 压缩 2,820,445 B ≈ 6.90 MB），但只留 2 轮对照偏少；K=3 留 3 轮（`latest/` 已持有当前轮副本）且余约 2.5 MB，取作可读性与余量的折中；K=4 未压缩保留已 11.73 MB（608 目），叠加压缩约 13.14 MB，超线。
- 归档形态：每个证据根一个 `runs/archive.zip`，保留原相对路径；按固定排序与固定时间戳确定性打包（重复执行可比对）；zip 中央目录 + CRC 自校验；不建 manifest（文件仍在仓内，与 raw 外置契约的 manifest 语义不同）。
- 纯删除（只留 3 轮、不压缩）可达约 7.55 MB，但旧证据只剩 git 历史、HEAD 不可直读；压缩多付约 2.0 MB 换可读性，仍在预算内，故选压缩。
- 一次性与复发：本 change 只解当前存量，不声称结构性解决「每轮收证即入库」；余量约 2.5 MB，若按近 30 天 +17.36 MB 速率（含派发批次，可能非典型）继续，会较快复超；届时交 F-142 裁决或台账复议，不静默上调预算。

**D2 动 `volume_report.py` 口径：动，三处确定性缺陷；字段只增不改，报告模板不动。**

1. **预算读取**：`norms/defaults/agents-defaults.yaml` → `norms/agents-defaults.yaml`。修复后仍读同值 12 MiB，价值在让取值面生效——若本 change 或后续调整预算，测量必须跟随。
2. **计量面**：四分项「字节 / 件数」改为 `git ls-tree -r -l HEAD` 的 blob 字节与路径计数（输出增 `basis: "git-head"`），git 不可用时回退工作树扫描（`basis: "worktree"`）。理由：工作树口径把 `.gitignore` 忽略的本机残留算进仓库体积（实测差 694,238 B），且忽略残留会在本机重复产生；预算应对「已入库字节」负责。
3. **30 天净增**：pathspec 改为覆盖全部 `runs` 根的形态（实现以实测为准，`dev-notes/**/runs/**` 在 30 天窗口命中非零），修复 `runs` 恒 0；新增 `growth_30d_bytes`（HEAD 与 30 天前树的同面字节差），保留 `growth_30d_lines`（修复后按行）供既有报告表头继续使用。

- 备选与取舍：
  - 只修预算路径（最小）：留下「0 行」假象与忽略残留两项误导，弃。
  - 净增只留字节字段并改名：需同步 `skills/_shared/templates/governance-report.md:124` 表头与历史报告口径，本 change 不扩该面，弃。
  - 保持工作树口径、删除忽略残留：残留会随本机测试再次出现，治标不治本，弃。
- 实施后历史对比注记：2026-12-05 起「字节」= HEAD 树面；旧报告含工作树残留，差值已量化，不追溯。
- `DEFAULT_BUDGET` 保留为 `agents-defaults.yaml` 缺失时的兜底，并与 YAML 同值，防止分发副本缺文件时测量器崩溃。
- **与同批 `summarize-engine-output` 的兼容**：该 change 先合入，为 `volume_report.py` 加统一信封（`schema` / `engine` / `as_of` / `root` / `detail_path`）与 `--out`；本 change 不改该信封，`basis` 作顶层新增键、`growth_30d_bytes` 归入 `sections.runs`。若两 change 顺序反转，以后合入的信封为准补齐，不建第二套输出形态。

**D3 与 F-142 的边界：两 change 同批处理，按「存量 vs 增量」分工，不处理同一批字节。**

- 同一对象：`runs` 体积。F-142（`relocate-runs-volume`）做**未来轮次**按龄外置到 `~/.aindops/evidence` 并 manifest 记账；本 change 只做**当前存量**的仓内归档压缩。两者都搬同一对象，但时间面互斥，不在同一批 run 目上各执行一次。
- 分工：本 change 的 392 个旧 run 目 → 98 个仓内 `archive.zip`；F-142 从本 change 合流后的下一轮取证起生效，把超出保留窗口的 run 目外置，[禁止] 触碰本 change 已归档的 392 目与 98 个 zip。
- 顺序：**F-137 先、F-142 后**。F-137 先把存量降到预算内并锁定边界；F-142 再改未来轮次的落点与保留策略。两 change 同迭代承载，F-142 的实施前置 = 本 change 的数据提交已合流。
- 备选与否决：① F-142 先行、本 change 只留口径/边界（原 B 案）——本迭代无法验收 `over=false`，且 F-142 会处理本 change 已规划的存量，双份处理，否决；② 两 change 合并为一个——对象虽同、验收与回滚面不同（存量数据提交 vs 未来取证策略），合并会放大评审面，否决。
- 护栏（写进 tasks 前置）：本 change [禁止] 写 `~/.aindops/evidence`、`manifest.jsonl`、`raw_evidence.py` 或收证路径；F-142 [禁止] 处理本 change 已归档的 392 目；同一批 run 目不得被两 change 各处理一次。

**D4 契约权威源与触碰集：落 §五须扩 `norms/core/raw-evidence-contract.md`；快照与镜像只能生成。**

- 事实：主触碰集只列 `skills/_shared/references/raw-evidence-contract.md` 与 `.dsh/...` 两份副本，但前者是生成快照（文件头 `<!-- andops:snapshot from norms/core/raw-evidence-contract.md @ 5f2530908f84 -->`，由 `sync_core_snapshot.py` 生成、`check_core_snapshot.py` 对拍），手改即红且违反核心层单一权威。
- 决定（2026-12-06 人裁决：批准）：触碰集补入权威源 `norms/core/raw-evidence-contract.md` 与新增测试 `skills/_shared/tests/test_volume_report.py`；顺序 = 改核心源 → `sync_core_snapshot.py` → `local_copy_sync.py` → 三个守卫。
- §五 内容边界（不含 F-142 的台账编号，避免规范绑定工单）：`runs` 留档件不是 raw 原件，[禁止] 走 raw 外置通道；`runs` 的体积治理 = 仓内留存窗口 + 归档压缩；把 `runs` 原件外置到外置根属 F-142 的独立通道，本契约不为其授权。版本 1.0 → 1.1，`最后更新` → 2026-12-05。
- 已批准，不再保留「不扩范围」分支；若实现期发现契约与代码不可调和，停下交人，不手改生成快照。
- 备选：把边界写进 `norms/flow/governance-standards.md`——归属错位（raw 与 runs 的证据形态归 `_shared` 契约，治理标准只管超线处置动作），弃。

## Risks / Trade-offs

- [压缩后旧证据需解压才可直读] → 保留最近 3 轮原样 + zip 内保留原相对路径 + 独立数据提交；审计按 zip 中央目录检索，[禁止] 删除 zip。
- [归档新增约 1.9 MB git 对象，克隆体积不降反增] → 结论如实写：本 change 只回收检出 / 工作树体积，历史是审计面不动；克隆增长的结构处置交 F-142 增量外置。
- [合流后 master 分支点后新增 run 目使余量收窄] → 合流后复测；若仍紧按同一策略再压一轮（任务 4.2），并在报告记录前后原值。
- [预算线维持 12 MiB，增长快时复超] → 余量约 2.5 MB；台账复议点 + F-142 裁决，不静默上调、不重复「只登记不处置」。
- [98 个二进制 zip 不可 diff、损坏风险] → 确定性打包 + CRC + 每个 zip 可从 git 历史重取原目录；数据提交单独一个，便于整体回退。
- [计量面从工作树改为 HEAD 影响历史可比性] → 输出 `basis` 字段；变更点写入 design 与报告；旧值不追溯（差值已量化）。
- [30 天净增仍以行计，对 XML 字节不敏感] → 新增 `growth_30d_bytes` 供预算判断；表头迁移另案，不阻塞本 change。
- [契约源扩范围未获准] → 已获准（2026-12-06），任务 2.2 直接执行；若实现期发现不可调和，停下交人，不手改快照。
- [F-142 裁决未下] → 已裁决同批（2026-12-06）：本 change 先做存量、F-142 后做未来轮次；F-142 落地前本 change 的数据组即可执行。
- [收证闭集不变，未来仍会入库] → 明列为 Non-Goal；本 change 只解当前存量，结构性止损由同批 F-142（`relocate-runs-volume`）承接。

## Migration Plan

1. **裁决与基线**：决策已记录（F-142 同批按存量/增量分工、契约扩触碰集获准）；跑 `python skills/_shared/scripts/volume_report.py D:/code/andops` 留清理前基线。
2. **口径修正**：改 `volume_report.py`（预算路径 / HEAD 树计量 / 净增覆盖与字节字段）→ 新增 `test_volume_report.py` → `python -m pytest skills/_shared/tests/test_volume_report.py -q` 与相关共享测试绿。
3. **取值面与契约**：改 `agents-defaults.yaml` `volume` 段注释（值不变）→ 改 `norms/core/raw-evidence-contract.md` §五 → `sync_core_snapshot.py` → `local_copy_sync.py` → `check_core_snapshot.py` / `check_skill_copy_sync.py` / `check_norms.py .` 绿。
4. **存量归档**：先 dry-run 生成「每根保留 3 / 归档清单 / 预估总量」，确认 `projected < 12,582,912` 且无整根删除；再逐根打包并 `git rm` 已归档目录；zip 全量 `testzip()` 校验；独立数据提交。
5. **合流后复测**：master 侧 `python skills/_shared/scripts/volume_report.py D:/code/andops` 要求 `any_over=false`；若因分支点后新增仍 over，按同策略再压并复测。
6. **回滚**：三类提交各自独立回退——口径提交、契约 / 取值面提交、数据提交；数据回退用 `git checkout <删除提交>^ -- <路径>` 恢复原目录并删 zip；外置根零副作用；测量器回退后仍能回工作树口径。

## Open Questions

- **已裁决（2026-12-06）：F-142 同批处理**——本 change 存量仓内归档，F-142 未来轮次按龄外置；顺序 F-137 → F-142，互不处理同一批 run 目。
- **已裁决（2026-12-06）：契约权威源纳入触碰集**——`norms/core/raw-evidence-contract.md` 写 §五并升版 1.1，快照与 `.dsh` 镜像由生成器同步。
- **30 天增长速率是否典型**（近 30 天含派发批次）：不影响本 change 验收，留待下一治理轮复核；若持续，由同批 F-142 的结构止损承接。
