# 迭代技术方案：entry-contract-convergence

- 分支：feature/entry-contract-convergence
- 批次：2026.11.24

## 背景与约束

- **现状（均为实测事实）**：目标机 Job 以 `hostPath ${REPO_ROOT}` 挂载实时工作树（`deploy/deploy.sh:850`），G1 实测出现「Job 运行期树被 `git reset --hard` 替换 → 卡死 46 分钟且无信号」；契约测试组 (17) 因主 shell `unset EV_ROOT EV_LATEST`（`deploy/tests/entry-contract.test.sh:1098`）失供沙箱而恒红 7 条；`--help` 只列 7 个动词、缺 `wait` 与 `test --collect`；`docs/architecture/system-model.md:133` 的 deploy port 动词面停在五动词闭集。
- **不可动的边界**：① 指纹算法与排除面单源在 `skills/_shared/worktree_merge_check.py`，本迭代不改（不触发 bootstrap 双指纹）；② `git` 写权归 skill（`./norms/AGENTS-deploy.md` §二），入口只做只读 git 查询；③ 本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），5 个 change 均声明 `skip_specs: true`；④ 台账单写者在 master 侧，本迭代树不改 `dev-notes/issues.md` / `backlog.md`。
- **验证环境**：目标机 101（kubectl 可用）；本机为 Windows 宿主且无 `bash`（WSL 未装），故所有运行时验证标 `<!-- window -->`，编辑期只能做静态 grep / `bash -n` 之外的推断。
- **同文件三 change**：F-131 / F-162 同改 `deploy/tests/entry-contract.test.sh` 组 (17)；F-59 / F-99 / F-89 各自改 `deploy/deploy.sh`、`deploy/README.md`、`docs/`——归属按段落切分，避免重复改写。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 测试 Job 的执行源改为**共享只读 HEAD 快照**：`tmp/andops/<ns>/_tree/<fp8>/` 按 (ns, 指纹) 一份，`readOnly` 挂 `/src`，Job 内 `cp -a /src/. /work/`（`/work` 改 `emptyDir`） | 快照是入口单方动作，不需消费方配合；共享使成本按轮摊销而非按 Job 叠加；容器脚本会写源码树，故必须 Job 内拷贝而非只读直挂 | 互斥租约（写权在 skill 侧，管不住流程外 git 动作）；每 Job 各自物化（N×33.7MB）；`git worktree` 快照（属 skill 写权且落进 worktree 盘点面） |
| D2 | 收证升级为**三合一**（句柄 `fp8` = 快照记录 = 当前树指纹）+ 完整性复算；**旧形态 Job 无兼容窗口** | 合法路径要求「收证入库 → 才合并」，合并才是入口版本切换点，故跨版本存活只可能是弃单 / 调试遗留 | 指纹软窗口（重开「执行树一致性未证明」的洞）；放宽到「有 Job 就行」（假绿） |
| D3 | 提交前置**脏树 fail-closed**（按 `fingerprint.excludes` 过滤后仍脏即拒）；旁路 `ANDOPS_ALLOW_DIRTY=1` 仅契约测试注入 | 准出要全量测试，全量测试必须跑在可复现的树上；「先 commit → 取快照 → 跑测试」正是准出序列本身 | 允许脏树但快照样 HEAD（未提交改动被静默跳过）；快照工作树（指纹与内容对不上） |
| D4 | 快照**按引用清理**：collect 摘行后无引用即清；同步路径收尾同判；`sweep_orphans` 只清年龄 ≥ `JOB_TTL` 且无引用者；ns 回收随域清 | 不新增生命周期对象类型（A/B/C 三表不动）；年龄门防误删另一进程在跑的源树 | 新增 TTL / 独立清理动词（多一类对象与一类死锁面）；永不清理（§五 用后即清义务失守） |
| D5 | 沙箱基座纠正：删 `:1098` 主 shell `unset`，改为四条 test 调用（`:1137` / `:1154` / `:1164` / `:1177`）逐调用 `env -u` | 与 (6n) 既有正例同构，且同文件注释早已写明「[禁止] 主 shell unset」；`EV_ROOT` 只被 `evidence_root` / 证据寻址 / `sweep_orphans` 消费，`build` / `up` / `check` / `recycle` 不读，故其余 8 处调用语义不变 | 只做组内钉入（保留「主 shell 拆基座」缺陷类，下次同类改动再中一次） |
| D6 | 组 (17) **双段显式钉入**（`EV_ROOT` + `EV_LATEST`）+ 7 条假绿互斥守卫（沙箱自证 / 拒跑文案互斥 / 源码形态） | 该组必须在缺陷树上先判红，守卫的存在意义由红绿判别本身自证；双段是因为单段会落到「半显式」分支 | 单段钉入（`EV_LATEST` 缺段不构成沙箱声明）；只靠源码形态守卫（证明不了运行时行为） |
| D7 | 17 系**修断言、不修实现**：17-e 改为「查无同名正常提交 + epoch 句柄形态 + 底座形态守卫」；`job_run:920` 的前置 `delete` 保留 | 同步句柄带 epoch 后缀，同名不同秒不可能发生；§三 的同名义务作用域是 `test --async`；改同步句柄会打穿 `collect` 寻址并牵连 (7-e)/(13-i) 计数 | 给同步路径补确定性句柄（新契约，须另立 change）；删 `:920` 防御 delete（改两处组外计数断言） |
| D8 | 17 系文案**不升格进 norms §三**，文案权威落点 = `deploy/README.md:26` | 规范管行为义务，措辞属 adapter 落点；升格会让换 adapter 必须复刻文案 | 升格（改一句话就要动规范，跨项目义务化） |
| D9 | 异步族可发现性：`usage()` 补 `wait` 与 `test --collect`，`deploy/README.md` 新增「ns 派生与 `--branch` 缺省」小节（只写后果与处置，规则指 §四） | 帮助面是未知动词的唯一对外陈述；派生口径不只靠文档，还要现场可读 | 从分发表机械生成 `usage`（参数形态不在表内）；把规则正文写进 README（违反单一权威） |
| D10 | `wait` / `test --collect` 的 NotFound 报错**就地改写括号处置**（命中 detached 形态时点名 HEAD 短 SHA 与显式 `--branch`；未命中保留原文案） | 原设计「追加第二行」会让文案自相矛盾；就地改写让一句只说一个真相 | 追加第二行（自相矛盾）；改全新错误串（打断既有断言与消费方）；写进 `stdout`（违 §3.1） |
| D11 | `docs/architecture/system-model.md:133` 改为**权威指针 + 计数 + 暴露差异**（必备 7 / 可选 2；暴露 8；例外 `prune` 判据待补、`warm` 未暴露），`compatibility.md:26` / `skill-map.md:180` 同口径 | 架构层不存第二份动词清单（`AGENTS.md` §六.7）；adapter 暴露差异是架构层独有事实 | 列全 7+2 动词名（第二份权威，必然二次漂移）；只写「见 §三」一句（丢失 Port 速览与暴露事实）；维持五动词（缺陷本体） |
| D12 | 同文件多 change 的**段落切分**：`deploy/README.md` 动词表 `:22-30` 归 F-89、`:32` 归 F-131、`:34-38` 归 F-99；页脚 `版本 1.4 → 1.5` 只由 F-99 一次性推进，其余只刷「最后更新」 | 三个 change 同改一个文件，版本号多处推进必冲突；段落切分杜绝「两边都推给对方」 | 按文件切分归属（已实证造成循环交接）；三处各刷版本（页脚 hunk 冲突） |

## 关键取舍

- **快照成本 vs 执行树确定性**：接受每 (ns, HEAD) 一份约 33.7 MB（6388 文件）+ 每 Job `cp -a` 约 1–2s 启动开销，换取「执行树 ≡ 指纹树」；不接受用「互斥租约」换便宜，因为写权在 skill 侧、管不住流程外动作。
- **流程收紧 vs 迭代手感**：接受「改完代码要先 commit 才能跑测试」；放弃「边改边跑还能产出准出证据」的便利——后者正是本迭代要消灭的读数与事实不符。
- **证据严格性 vs 跨版本连续性**：接受旧形态在途 Job 一律拒收（只能重跑）；放弃指纹软窗口，因为那会让「证据必须能证明它跑在哪棵树上」退化。
- **规范有界例外 vs 保持禁令原样**：接受在 `./norms/AGENTS-deploy.md` §五 开一条**有界例外**（仅共享执行树快照、路径固定、随域清理、[禁止] 供人使用 / 扩为通用副本），放弃「不碰规范」的洁癖，因为不改规范就只能违反它。
- **措辞权威下沉 vs 规范统一**：接受文案只在 `deploy/README.md:26`，放弃「17 系措辞进 §三」的统一感，代价是换 adapter 时措辞可各异。
- **窗口外不扩面**：`F-53` 的 prune 判据四步不在本迭代派发集，F-89 只交付契约表挂靠点与「判据待补」表述，留复议触发点。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

> 说明：`./norms/AGENTS-deploy.md` §三 / §五 / §八 的修订随 `and update` 分发到下游，属规则同步；下游项目无需手工改造，也无 BREAKING 契约变更。
