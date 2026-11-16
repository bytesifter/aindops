# 迭代技术方案：2026.11.16-governance-trust

- 分支：feature/governance-trust
- 批次：2026.11.16

## 背景与约束

- 执行引擎是**只读纯函数**：盘点（`worktree_inventory`）、处置（`worktree_classify`）、门禁（`worktree_gate` / `worktree_branch_changes`）只判定不动作；写操作归流程 / 入口。
- DSH 是当前宿主：会话按 cwd 分目录存放（`~/.dsh/sessions/--<mangled>--`），实测本仓存在 master 目录与工作树目录并存；首帧 cwd / 投影 `identity.cwd` 都是启动时值。
- `openspec` 在 Windows 是 `.cmd` shim：裸名直调抛 `FileNotFoundError`（本机实测），只有经 which 解析为绝对路径才可执行。
- 零工作负载项目：无应用入口、无服务端行为；`deploy/` 空镜像清单，本迭代未改 `deploy/` 与入口动词。
- 已合并载体回收的授权形态现行按「已合并 = 无损」批量授权；实测目标机 23 棵工作树中 537 件未跟踪证据不在 git 对象库。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 外部命令统一经 `resolve_executable`（`shutil.which`，Windows 由 which 处理 PATHEXT）；解析失败返回 `unresolved:<name>` 并拒判 | which 是标准库语义，实测命中 `.CMD` 且 rc=0；不再把 FileNotFoundError 兜底当「源可用」 | 硬编码 `openspec.cmd`（跨平台脆弱）；`shell=True`（引号与输出解析脆弱，F-12 同类教训） |
| D2 | DSH 会话目录集 = master ∪ `.agents/worktrees/*`，由 `mangled_name` **正向计算**；逐会话归属取所属目录 | 宿主为每个 cwd 建独立目录是结构事实；首帧 / 投影 cwd 是启动时值，正是 F-52 的失真源 | 改读 projcache `identity.cwd`（实测全部折叠到仓库根）；反解 mangled 目录名（编码有损、撞名） |
| D3 | 数据面三态 `data_plane` 由盘点计算，`attribution=partial:<n>` 视同降级；下游只消费不重算 | 单一计算点避免两处口径漂移；partial 下「无会话」可能是漏扫，不是事实 | 任一族退化即整体拒输出（会让单源退化吞掉无关结论） |
| D4 | 拒判只落在清理方向：`cleanup` / `recycle` / `purge` 降 `keep` + `undecidable`；`solidify` 不动 | 固化是保工作，方向安全；清理是破坏，必须等数据可信 | 全处置一律拒判（过度，固化无需数据面） |
| D5 | 门禁与 change 三态判定共用 `data_plane.changes_code()` 生成 `changes_undecidable:<status>` | 同一真相应在两处同措辞，否则治理报告与门禁报告互相矛盾 | 各自拼串（漂移源，已有报告口径不一致先例） |
| D6 | 判据① 例外只认固定目录白名单 + 三前提（gitignore / 无受跟踪 / 报告列明），不含 `temp/` `runs/` `build/` `dist/` | 例外要锁在「工具生成、不承载人工改动」；证据与人工产物必须留在逐件判定面 | 按文件名 glob（脆弱）；忽略件整体移出取证面（放弃判定）；`clean -x` 一揽子清（禁令不变） |
| D7 | 授权形态按**可还原性**而非「是否已合并」：乙档 = 已合并且判据① 全满足；否则逐对象授权（通道 3，`path=authorized`） | 批量授权的正当性来自无损；F-38 的失败模式正是把 3–32 件未跟踪写成无损后批量放行 | 乙档维持批量但附逐条丢失清单（批量动作与逐对象确认不可分离）；脏载体整体划给 admit（admit 只管本轮生命终点） |
| D8 | 判据树第③支补授权出口；演练判据归本迭代，**真实删除**归准入后 discard | `safety-redlines` §一 / §五 把废弃入口限定在 master；feature 侧持删除权会越权 | 本迭代内直接跑真实删除（违反入口归属，且不可逆） |
| D9 | 三件套以 change 承载（`add-governance-trust-triad`） | 先例 `add-requirement-harvest-iteration` / `add-skill-classification-iteration`；让文档产出有 change 载体与复核点，不散落在会话 | 直接手写不入 change（无法复核，且无法解释「谁产出了它」） |
| D10 | 「三件套自动起草」延伸想法不入 R 集合，记 proposal / design，交 master 台账登记 | 需求清单只装本迭代要达成的行为；未来能力混入会污染 R 与 test-plan 映射 | 在 requirements 加「延伸想法」节（机制可行但语义污染） |

## 关键取舍

- **拒判优先于可用性**：数据面退化时治理轮可能「什么都不做」。接受——宁可不动，不可误删；报告须把「未可判 + 原因」列成人可处理的项。
- **乙档收紧让存量看起来更慢**：20 棵目标机工作树本就要逐对象授权，批量只是假快；代价是每轮 discard 的确认点变多。
- **判据① 例外的边界**：只收 5 个工具目录形态；`temp/`（本迭代前一轮实证有 71 件开发脚本）、`runs/`（证据副本）明确排除，宁可多一次逐件判定。
- **演练只定判据不执行删除**：换来的是入口不越权；代价是 F-65 的 9.2 仍要等准入后一轮才真正闭环。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（规范与 skill 随包分发；`data_plane` 是新增可选字段、处置闭集未变，目标项目无需迁移） | 否 | 无 |
