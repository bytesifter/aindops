# Design

## Context

动机与证据见 `proposal.md`（台账 F-59）。实现现状与约束（只读勘察所得，均为观测事实）：

- 入口以自身工作目录定位源码：`deploy/deploy.sh:18`（`REPO_ROOT`）；规范侧同义条款见 `./norms/AGENTS-deploy.md` §二「入口 = 被部署分支自带的版本」与 §三「入口从自身工作目录取部署源码」。
- Job 装配底座：`job_submit`（`deploy/deploy.sh:796-857`）设一次性域 `JOB_OUT`（异步缺省嵌套 ns，`:805`；同步沿用 `tmp/andops/<job>`，`:918-922`），三卷为 `/work` = `hostPath ${REPO_ROOT}`（`:850`）、`/out` = `hostPath ${JOB_OUT}`（`:852`，`DirectoryOrCreate`）、`/root/.ssh`（`:854`）。Job 生命周期：`backoffLimit: 0`（`:829`）、`activeDeadlineSeconds: 3600`（`:830`）、`ttlSecondsAfterFinished: ${JOB_TTL}`（`:831`，下限 3720s，`:769-778`）。
- 提交路径共四条走 `job_submit`：异步 unit/systest（`deploy/deploy.sh:1285-1317`，句柄 `andops-<layer>-<身份段>-<fp8>` 于 `:1301`，认领行 `:1312`）；异步 static（`:1415-1446`）；同步 unit/systest（`job_run`，`:914-939`，句柄尾段为 epoch 秒、不写认领行）；同步 static（`:1450-1489`）。`e2e` 在入口进程内做动词演练（`:1373-1404`）；`carrier: local` 在本机直跑（`local_run` / `local_static_run`，`:720-739`）。
- 收证：`test --collect`（`deploy/deploy.sh:1176-1266`）读句柄 → 终态确认 → 指纹校验 `:1216-1217`（与当前树不符即 die）→ 派生证据 → 摘认领行 `:1249-1253` → 清域 `:1254` → 删 Job `:1257`。
- 指纹单源：入口经 `skills/_shared/worktree_merge_check.code_fingerprint`（`deploy/deploy.sh:374`，`[禁止]` 在入口另行实现算法 `:376`）取 HEAD 树指纹；缓存 `FP_CACHE`（`:370`，注记即「执行期内树冻结假设」）。算法本体 `skills/_shared/worktree_merge_check.py:400-434`（`git ls-tree -r --full-tree HEAD` 剔排除段后 sha256）。
- 清理：`sweep_orphans`（`deploy/deploy.sh:954-973`）只扫 `tmp/andops/<ns>/` 下 `andops-*` 域目录（终态且无认领行即 `rm -rf` 整域）；`gc_domain`（`:975-979`）随 ns 回收清整域；同步路径收证后 `rm -rf` 域（`:1358`、`:1479`）。
- 同一 Job 的容器脚本会写源码树：`cli` 的 `npm ci` / `npm run build`、pytest 的 `__pycache__` / `.pytest_cache` 等产物都落在工作目录内——**执行树必须可写**，这排除了「多 Job 共享一份只读执行树」的挂载形态。
- 目标机工作树由 skill 建 / 删（`./norms/AGENTS-deploy.md` §二 / §五）；入口 `[禁止]` 依赖目标机另一份固定 checkout。现行 §五 明写「一次性域里 [禁止] 放代码副本 / [禁止] 新造『验证装置 / 沙箱』」——这是本 change 与现行规范唯一正面冲突处，须开**有界例外**（D8）。

## Goals / Non-Goals

Goals：

- Job 的执行树在提交时刻固定，运行期不被任何并发 git 动作（`fetch` / `checkout` / `reset --hard`）改变。
- 执行树内容 = 证据指纹所描述的树（HEAD 树），消除「指纹描述 A 树、Job 执行 B 内容」的分叉。
- 同一 (ns, HEAD) 只物化一份快照，多个并发 Job 复用——成本按轮摊销而非按 Job 叠加。
- 执行树身份可机械校验：提交期写、收证期读；树漂移时给出可操作信号而非静默卡死。
- 不新增生命周期对象、不改证据形状、不改指纹口径与门禁引擎。

Non-Goals：

- 不做互斥租约 / 锁，不改 `git` 写权归属（`./norms/AGENTS-deploy.md` §二）。
- 不在 Job 内做周期性漂移检测 / 看门狗（不覆盖所有卡死形态，见 Risks）。
- 不改 `activeDeadlineSeconds` / TTL / 僵尸 pod 回收判据（F-36 域）。
- 不改 `e2e` 与 `carrier: local` 的实时树执行（Q1）。
- 不改 `skills/_shared/worktree_merge_check.py`（不触发 bootstrap 双指纹通道）。
- 不把快照身份写入 `summary.json`（证据形状另案，Q4）。

## Decisions

### D1 选型：共享 HEAD 快照 + Job 内拷贝（方案 A）

备选与否决理由：

- **B 互斥租约**（入口提交时占租约，变更方先取租约）：否决。① 写权归属在 skill 侧（`./norms/AGENTS-deploy.md` §二），入口无权要求全部变更方配合，G1 的 `reset --hard` 恰恰发生在任何统一收口点之外；② 持锁进程崩溃会阻塞全部变更方，需接管 / TTL 语义，等于新增生命周期对象与一类死锁；③ 锁只解决「同时」，不解决「内容与指纹不一致」。
- **C 容器内先拷贝再跑（源 = 实时树）**：否决。拷贝源仍可被并发替换，撕裂落进拷贝窗口；不改变「执行树 ≠ 指纹树」的根因，只缩小窗口。**注意：本 change 采纳的是同形态但源换成不可变快照**（D2），二者根因不同。
- **D git worktree 快照**（`git worktree add --detach` 另建一棵树供 Job 挂载）：否决。建 / 删 worktree 属 skill 写权（§二），且工作树路径是分支的纯函数（§五），入口自建等价于新造「验证装置」，需更大规范改写且落进 worktree 盘点面。
- **E 仅运行时漂移检测**（启动断言 + 周期校验 + 失败信号）：不足。能给出信号，但不能阻止运行期读到撕裂树；本 change 只吸收其「提交期与收证期各一次身份校验」精神，不引入 Job 内看门狗。

采纳 A 的关键理由：快照是入口 runtime 侧的单方动作，不需要任何消费方配合；且快照内容天然等于 `code_fingerprint` 描述的 HEAD 树。

### D2 共享快照的物化与挂载

- 落点：`${ANDOPS_HOME:-/root/.andops}/tmp/andops/<ns>/_tree/<fp8>/`。以 (ns, HEAD 指纹) 为键，**同一键只物化一次**；并发 Job 共享同一个源。[禁止] 落到 `~/.andops/worktrees/` 或任何分支派生路径（避免进入 worktree 生命周期与盘点面）。
- 物化：`git -C "${REPO_ROOT}" archive --format=tar <pinned-sha> | tar -x -C "<tree>"`；[必须] 流式管道（不落中间 tar）；[禁止] 带入 `.git` 或工作区未提交内容。
- 幂等复用：[必须] 先查 `<tree>/tree.meta` 是否存在且 `sha` 与本次 pin 一致——一致则复用（不再物化），不一致或缺失则重建该目录。
- 挂载（三卷改为四卷）：
  - `/src` = `hostPath <tree>`，`type: Directory`，**readOnly: true**（多 Job 共享，必须只读）；
  - `/work` = `emptyDir: {}`（Job 内一次性可写树；容器脚本前缀 `cp -a /src/. /work/ &&`，其余脚本零改动）；
  - `/out` = `hostPath ${JOB_OUT}`（`:852`，不变）；`/root/.ssh`（`:854`，不变）。
- 为什么必须「共享源 + Job 内拷贝」：容器脚本会往源码树写（`npm ci` / `npm run build` / `__pycache__`）。只读共享挂载会直接让这些步骤失败；而每 Job 在宿主上各拷贝一份又回到 N×33.7 MB。`emptyDir` 拷贝发生在节点本地磁盘、随 pod 消失，成本与宿主磁盘解耦。
- `/work` 用 `emptyDir` 而非 hostPath：Job 崩后不残留写产物，也不与 `/out` 的「用后即清」语义纠缠。
- 拷贝失败即 Job 非零失败（`cp` 非零 → `set -e` 语义下立即退出），[禁止] 降级为在 `/src` 上直接跑。

### D3 身份留痕与提交期双读校验

- `<tree>/tree.meta`：键值行形态（与 `parallelism.txt` 的 `workers=` 先例同形，`:1310`）——`source=HEAD` / `sha=<40 hex>` / `fp8=<8 hex>` / `created_at=<ISO>`。
- 提交顺序（每条提交路径）：`pin_sha="$(git -C "${REPO_ROOT}" rev-parse HEAD)"` → 若 `<tree>` 已存在且元数据一致则复用，否则物化 → 以 `_fingerprint_compute`（`:371`，缓存内层）现算指纹并与 `fp8` 比对（[禁止] 复用 `FP_CACHE` 值——缓存会让「树是否仍为同一棵」不可判）→ 写 `tree.meta` → 再读一次 `rev-parse HEAD` 与 `pin_sha` 比对 → 全一致才 `apply`。
- 任一不一致 → `die`「提交期间树被改动（HEAD 漂移 / 指纹不一致）」，句柄不产出、认领行不写（apply 之前失败天然无残留）。
- 身份判据不依赖进程内缓存：句柄 `fp8`（`:1301`）、`tree.meta` 的 `fp8` / `sha`、收证期现算指纹三处比对。

### D4 提交前置：脏树 fail-closed 与完整性校验

- 脏树拒提交：[必须] 取 `git status --porcelain -uall`，按 `fingerprint.excludes` 排除段过滤（经 `worktree_merge_check` 的 `FINGERPRINT_EXCLUDES` / `load_fingerprint_excludes` 消费，[禁止] 入口另写排除面，纪律同 `:376`），过滤后非空即 `die`（点名首个路径 + 「先固化再取」处置）。
- 理由：指纹只看 HEAD，快照也取 HEAD。放行脏树 → 未提交改动不会被测试，却仍产出标 HEAD 指纹的 `pass` 证据，这是同一类诚实性缺陷。
- 完整性：物化后 `find "<tree>" -type f | wc -l` 与 `git ls-tree -r --full-tree <sha>` 条目数相等；不等即 `die`「快照不完整」。复用已有快照时同样 [必须] 复核条目数（防陈旧残留）。
- 测试缝：`ANDOPS_ALLOW_DIRTY=1` 绕过脏树判据（仅契约测试注入，[禁止] 进生产路径）；默认档必须有断言证明脏树被拒。

### D5 收证三合一

- 判据一：`<tree>/tree.meta` 存在，且其 `fp8` = 句柄 `fp8` → 否则 `die`「快照身份缺失 / 与句柄不符」，[禁止] 收证。
- 判据二：快照目录仍完整（条目数复算；域被外力清空即拒收）。
- 判据三：保留既有「句柄 `fp8` vs 当前树指纹」（`:1216-1217`）——执行树本身已固定，此判据的作用转为「证据是否对应当前分支树」，不符即拒收并点名两侧指纹与快照 `sha`。
- 三档失败都发生在摘认领行（`:1249`）与清域（`:1254`）之前，故快照、域与认领行天然保留；把当前树恢复到 `tree.meta` 的 `sha` 后可重收。
- 同步形态不增设第二套判据：同步证据的指纹取同一进程内的 `fingerprint` 缓存（提交时算过），与执行树同源。

### D6 生命周期：快照不是新对象类型

- 三处回收触发（[禁止] 新增 TTL / 独立清理动词 / 独立对象类型；A / B / C 三表不动）：
  1. **收证后按引用清**：collect 摘完认领行后，若 ns 内已无任何 `.handle` 认领行引用该 `fp8`，即 `rm -rf _tree/<fp8>`；
  2. **同步路径收尾**：`job_run` 完成后同样按「无引用」判定清理（同步不写认领行，通常即时可清）；
  3. **兜底清扫**：`sweep_orphans` 扩展为同时清扫 `_tree/*`——只清「年龄 ≥ `JOB_TTL` 且无认领行引用」的目录（年龄门避免误删另一进程在跑 Job 的源树）；
  4. `recycle --ns` 确认后 `gc_domain`（`:975-979`）清整域，快照随之消失。
- `[禁止]` 为快照新增独立域目录（否则逃逸 `sweep_orphans` 与 `gc_domain` 的遍历面）。

### D7 覆盖范围与残留

- 覆盖：全部 `shared-runner` Job —— 异步 unit / systest、异步 static、同步 unit / systest、同步 static（四条提交路径）。
- 残留（本期不改）：`e2e`（`:1373-1404`）在入口进程内按动词演练，无 Job 边界；`carrier: local`（`:720-739`）按定义在目标机本机执行。二者仍读实时树——记 Q1。
- `e2e` 末步的契约测试（`:1385-1392`）在宿主侧运行，不受快照影响。

### D8 规范修订要点（有界例外）

- `./norms/AGENTS-deploy.md` §三：`test` / `test --async` 条增「shared-runner Job [必须] 以提交时 HEAD 树快照为执行源，[禁止] 直接挂实时工作树；同 (ns, 指纹) 只物化一份；快照身份随一次性域留痕」；`test --collect` 条写三合一与漂移处置。
- 同文件 §五：一次性域条目增**唯一例外**——「入口为测试 Job 物化的共享执行树快照」，限定四条：路径固定 `tmp/andops/<ns>/_tree/<fp8>/`、按 (ns, HEAD) 共享、随本域清理（无引用即清 / 年龄门清扫 / ns 回收）、`[禁止]` 供人使用、`[禁止]` 扩为通用代码副本或长期沙箱。其余「代码副本 / 验证装置」禁令不变。
- 同文件 §八：集群一次性负载条补「（含其执行树快照）」。
- [禁止] 改 §二归属（`git archive` 属只读查询，与既有 `ls-tree` 消费同型）；[禁止] 改 `./norms/AGENTS-test.md`（证据形状与指纹口径未变）。

### D9 验证设计

- 契约断言（离线，`deploy/tests/entry-contract.test.sh` 追加组 (18)，不重编号）：① apply 体含 `/src` 只读卷与 `/work` 的 `emptyDir`；② apply 前 `_tree/<fp8>/tree.meta` 存在且四键齐；③ 容器脚本以 `cp -a /src/. /work/` 起首；④ 缺 `tree.meta` 的 collect 拒收；⑤ `tree.meta` 与句柄 fp8 不符拒收；⑥ 当前树漂移拒收且文案含两侧指纹与快照 sha；⑦ 脏树提交 die；⑧ `ANDOPS_ALLOW_DIRTY=1` 可提交（测试缝生效）；⑨ 同 (ns, 指纹) 第二次提交不重建快照（幂等复用，断言 `tree.meta` 的 `created_at` 不变）。
- 真集群回归（目标机，窗口内）：复现 G1——提交 async unit Job → 运行中把目标机工作树 `git reset --hard <另一 sha>` → Job 须正常跑到终态（不再读撕裂树）→ `wait` 返回终态 → collect 因判据三拒收并点名 → 恢复树后可重收，`summary.json` 的 `code_fingerprint` 与提交时同值。
- 成本实测（目标机）：首次物化 + 每 Job `cp -a` 耗时；宿主磁盘增量 = 每 (ns, HEAD) 一份约 33.7 MB（6388 条），pod 内空目录随 pod 消失。

## Risks / Trade-offs

- [共享快照被外力删除/改动] → 判据二（条目数复算）拒绝收证；且 Job 运行期 `/src` 为 hostPath 只读挂载，删除会表现为读取失败而非静默错误。
- [同步路径在并行调用下的引用判定] → 同步不写认领行，靠「年龄 ≥ `JOB_TTL`」门保护在跑 Job；并发极端场景记 Q3。
- [Job 内 `cp -a` 增加约 1–2s 启动开销（33.7 MB）] → 相对分层测试时长可忽略；若某项目树极大（>1 GB）需回 Q3。
- [脏树拒提交改变既有输入面] → **已裁决接受（Q2）**：迭代必须「先固化再取」；全量测试要在可复现的树上跑，脏树运行产物不可作为准出证据。旁路 `ANDOPS_ALLOW_DIRTY=1` 仅限契约测试注入。
- [入口只读 git 查询与「git 归 skill」边界] → `archive` / `rev-parse` / `ls-tree` 均不写对象库、不建分支 / worktree；既有 `:374` 先例同一性质。
- [目标机 `tar` / `cp` 可用性未验证] → 缺失时物化或 Job 启动立即失败并点名命令（早失败），不降级为实时树挂载。
- [在途旧形态 Job（无 `tree.meta`）] → 拒收（D5 判据一）；正当在途场景不可能缺该身份（Q5）。

## Migration Plan

1. TDD：先补组 (18) 断言（红）→ 实现 `job_domain_of` / `tree_of_ns_fp8` / `tree_snapshot_to`（含复用、双读、完整性）、提交前置脏树判据、`job_submit` 卷替换与脚本前缀、collect 三合一与引用清理 → 断言转绿。
2. 目标机验证：契约套件全绿；G1 复现回归；unit / static 全层回归；成本实测。
3. 规范与项目文档同步（D8），复跑 `check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py`。
4. 回滚：改动限于 `deploy/deploy.sh` + 文档 + 契约测试，无数据迁移；`git revert` 即回到实时树挂载（残留 `_tree/*` 由 `sweep_orphans` 或 `recycle --ns` 清掉）。

## Open Questions

- Q1（**已裁决 2026-11-24：不在本条，另案**）：`e2e` 与 `carrier: local` 无 Job 边界（e2e 是宿主进程内动词演练、local 是目标机本机直跑），要固定其执行树需另设计「进程内执行树固定」；塞进本条会把任务面撑到不可验收。可作后续台账候选。
- Q2（**已裁决 2026-11-24：接受为长期契约**）：脏树 fail-closed 长期化。理由：准出要的是**全量测试**，而全量测试必须跑在**可复现的树**上；「先 commit（固化）→ 取快照 → 跑测试」正是准出序列本身的动作顺序，不是额外摩擦。`ANDOPS_ALLOW_DIRTY=1` 仅作契约测试注入，其运行产物 [禁止] 进准出证据。
- Q3（**留待实测**）：目标机物化成本与 `cp -a` 开销上限——由 `tasks 5.5` 实测后回填数值；超限则退回「每 Job 独立快照」或改互斥租约（另立 change）。
- Q4（**已裁决 2026-11-24：不写**）：快照身份不进 `summary.json`——证据形状变更属另一件事（`./norms/AGENTS-test.md` §3.2），宜另案。
- Q5（**已裁决 2026-11-24：无窗口，一律拒收**）：在途旧形态 Job（无 `tree.meta`）不给兼容窗口。依据：非纯文档迭代必须「跑完测试 → 收证入库 → 才允许合并」，而合并才是入口版本切换点——因此合法流程中不可能存在跨版本存活的 Job；跨版本存活只可能是弃单、调试遗留或收证失败，属异常对象，拒收即把异常暴露出来。**限界说明**：本条约束的是**入口版本衔接**（同一分支、同一 ns 内的对象），与宿主 / agent 无关——不是「限定到某个宿主」，而是「证据必须能证明它跑在哪棵树上」。拒收文案须点名处置（`recycle --ns <ns>` 清域后按本轮入口重提），避免被误读为入口缺陷。
- Q6（**留待实测**）：契约套件因真实物化增时是否引入 `ANDOPS_TREE_SNAPSHOT=meta` 测试缝（只落 `tree.meta` 不物化）——由 `tasks 5.2` 量出增时，>30s 才引。
- Q7（**实施中观察**）：共享快照清理在「并发异步 + 长同步」交叉场景是否需要额外引用计数文件；当前机制 = 认领行引用判定 + `JOB_TTL` 年龄门，先不为假想场景加机制。
