# Design

## Context

- 提交底座：`job_submit()`（`deploy/deploy.sh:731-777`）——「提交即返（无等待段）」，stdout 输出句柄（= Job 名），经全局 `JOB_OUT` 暴露一次性域路径。同步 `job_run` 与异步族（`test --async` / `wait` / `collect`）共用该底座（`:732` 注释「底座拆分 D8」）。
- 投递方式：`kubectl apply -n <ns> -f -`（`:744`），失败分支的 `die` 文案却写着「AlreadyExists 等」——**`apply` 在对象已存在且 spec 未变时返回成功（unchanged），不产生 AlreadyExists**；`:735` 注释「[禁止] 同名替换——无 delete 前置；ns 内重名由 apiserver 显式报错（失败提交可见，不静默）」对 `create` 成立、对 `apply` 不成立。
- 句柄确定性：`handle="andops-${layer}-${spec_app}-${fp8}"`（`:1223`），static 侧 `andops-static-<检查名>-<fp8>`（`:1341`）。同分支 + 同层 + 同身份 + 同指纹 ⇒ **必然同名**；重跑必然撞名，不是偶发。
- 生命周期：`collect` 收证后即删 Job（`:1179-1182`）；同步收证后亦删（`:1284-1287` / `:1405-1408`）；`ttlSecondsAfterFinished` 由 `JOB_TTL` 控制（`:724-729`，缺省 7200s、下限 3720s，兜底路径）。
- 放大源：`sweep_orphans()`（`:876-895`）只 `rm -rf` 一次性域目录、**不删 Job**——卡死 Job 的域被清后，Job 本体残留；此时按同句柄重提 → apply unchanged 成功 → 返回残留的死 Job，且域被重建为空 `DirectoryOrCreate`，后续 `collect` 会收到空域。
- 现状失败形态：`test --async` 只打印句柄（`:1236`），消费方无法区分「新提交」与「复用旧 Job」。

## Goals / Non-Goals

**Goals:**

- 同名句柄存在时**必然报错**，且报错可执行（含句柄 / 状态 / 处置命令）。
- 同步与异步两条路径同款生效（共用底座，不在单条路径打补丁）。
- 离线可验证：三分支都有假 `kubectl` 桩覆盖，不需要真集群。
- 修正错误注释，避免下一位读者被「apiserver 会报错」误导。

**Non-Goals:**

- 不改句柄编制规则（句柄即身份，加 attempt 序号会打穿 `collect` 的句柄解析契约 `:1104-1117`）。
- 不改 `sweep_orphans` 的清扫语义（只清域不删 Job 记为本 change 的放大源与 F-？ 待登记项，不在此扩面）。
- 不做自动删除 / 自动替换（删除 Job 属集群变更，见 D4 的通道约束）。
- 不动 `wait` / `collect` 的终态判定与收证逻辑。

## Decisions

### D1 探测点 = `job_submit()` apply 之前（共用底座）

- 位置：`kubectl apply`（`:744`）之前、`ns_ensure`（`:738`）之后——ns 存在才可能查到同名 Job。
- 理由：底座共用 ⇒ 同步 `job_run`、异步 `test --async`（unit / systest / static）、以及任何未来复用底座的动词自动获得拒复用语义，不需要逐个动词补。替代方案（否决）：只在 `test --async` 分支加探测——会漏同步路径；在 `wait` / `collect` 侧加——句柄已知，但那时已经晚了（Job 已复用）。

### D2 三分支判据（查无才提交；存在一律拒）

| 探测结果 | 判据 | 处置 |
|----------|------|------|
| 查无（`--ignore-not-found` 空结果） | 无同名 Job | 走现行提交路径，输出新句柄 |
| 存在且**非终态** | `.status.conditions` 不含 `Complete` / `Failed`，或 `.status.active > 0` | `die`「不可复用（非终态）」：句柄 / 当前状态 / 处置（`wait --job <h>` 等终态；真卡死则记因交人 / 经 `recycle` 收域后重提） |
| 存在且**终态** | `conditions` 含 `Complete` 或 `Failed` | `die`「不可复用（终态未收证）」：处置 [必须] 指向 `test --collect --job <h>`（收证后即删 Job，`:1179-1182`），或 `recycle` 收域 |

- 「终态也拒」而不是「终态允许替换」：`apply` 的 unchanged 语义意味着允许替换等于继续静默复用；终态旧 Job 的合法出口是 `collect`（收证 + 删除）或 `recycle`（收域），两条都在既有红线内。**此条为推荐**，若人判定「终态已收证（Job 已删）」场景才是常态（实际会查无 → 走提交），则该分支极少触发，保留拒复用成本可接受。
- `die` 前的探测 [必须] 只读（`get`），[禁止] 任何 `delete` / `apply` 前置动作。

### D3 探测实现形态（判别不存在 vs 查询失败）

- 命令：`kubectl get job "<name>" -n "<ns>" -o json --ignore-not-found`。
- 判定：空 stdout = 不存在（提交）；非空 JSON = 存在（解析 `.status`）；退出码非零且 stdout 空 = **查询失败**（[必须] `die`「探测失败（不可判定同名）」而非默认放行——fail-closed 与 F-82「执行侧判据不可得」同源纪律）。
- 解析口径只看 `.status.conditions[].type` 与 `.status.active`，[禁止] 解析 `.spec`（避免把「spec 是否等价」当成身份判据）。

### D4 处置通道与红线对齐

- 本 change 的 `die` 文案只**指向**既有合法通道（`wait` / `collect` / `recycle` / 人工），[禁止] 在探测分支内直接执行 `kubectl delete job`——删除属集群变更动作，安全地板 `safety-redlines.md` §二 的受控变更门槛要求「被作用对象由控制器自动重建」，Job 不满足，须回落人工代执行通道。
- 若将来要在入口内自动清理终态旧 Job，须先立「Job 属可回收一次性对象」的受控变更条款（另立 change，不在本 change 预支）。

### D5 `sweep_orphans` 放大源：记因不扩面

- 事实：`:876-895` 清域不删 Job ⇒ 卡死 Job 的域被清后 Job 残留，重提命中同名且新域为空。
- 本 change 处置：不改清扫语义；在 `deploy/README.md` / 脚本注释记明该放大源与本 change 的探测如何拦住它（探测在提交前，故残留 Job 必然被拒，不会静默复用）。是否让 sweep 连带删 Job，留作独立议题（可能会撞 D4 通道约束）。

### D6 根因核实（已核实，2026-11-21）

- **核实方法**：以 `git show HEAD:deploy/deploy.sh` 复制一份「修复前」入口（同目录、`DEPLOY_ENTRY` 指认），用离线假 `kubectl` 桩（`get job -o 'jsonpath={.status.active}{"|"}{.status.conditions[*].type}' --ignore-not-found`：absent 空输出 / active `1|` / terminal `|Complete`）驱动 `test --async`。
- **核实结果**：同名 Job 处于 **active / terminal 均为 `rc=0` 且 stdout 返回旧句柄**（stderr 记「已提交」）——静默复用**已复现**：`kubectl apply` 对同名且 spec 未变的对象返回成功（unchanged），不报 `AlreadyExists`。`:735` 旧注释「ns 内重名由 apiserver 显式报错」对 `apply` 不成立（对 `create` 成立），是缺陷的成因表述。
- **修复后对照**（同桩）：active → `rc=1` + 文案含句柄与「非终态」且**未调用 apply**；terminal → `rc=1` + 处置指向 `test --collect --job`；探测失败 → `rc=1` + 「探测失败」fail-closed；查无 → `rc=0` + 句柄格式不变。
- **目标机实测**：本机无集群（无 `kubectl` 二进制），真集群语义（apply unchanged）以桩形态 + 上述离线对照确认；**目标机实测标记「未验证」**（按 `AGENTS.md` §六.6，不把未核实结论写成规范事实；`deploy/README.md` 仅陈述 `apply` 语义并注明由探测承担重名可见性）。
- **附带发现**：既有 `(9-d)` 桩「`RC_APPLY_FAIL/RC_APPLY_DUP` → apply 报 AlreadyExists」与真实 apply 语义不符，那只是 `create` 的形态；该档保留为「竞态下 apply 拒绝」的兜底断言（文案仍含 `AlreadyExists`），新增 `(17)` 组承载真实复现。

### D7 边界

- F-59（目标机 Job 与 worktree 变更互斥或快照）：对象是 Job 与 worktree 的并发语义，与本 change 的句柄复用不同，不并入。
- F-61（recycle 判据无 health / deadline 感知）：回收侧判据，不并入。

## Risks / Trade-offs

- **拒复用会挡住合法重跑**：同分支同身份同指纹的重跑必然撞名；若前一次已成功但未收证，本轮必须先 `collect` 或等 TTL。这是**有意的摩擦**（换来不静默），代价是验证流程多一步；文档同步一句即可，不改流程。
- **探测查询失败时的 fail-closed**：集群短暂不可达会让提交被拒。对冲 = 文案明确「探测失败（不可判定同名）」，与「Job 不可复用」区分开，避免误判。
- **桩与真集群语义漂移**：离线桩只能证明「代码分支正确」，证明不了 apply 的真实语义（D6 的核实任务承担这一层）。
- **只读探测的性能**：每次提交多一次 `get`，纳秒级；可接受。

## Open Questions

- 「终态旧 Job」是否允许入口内自动删除（D4 已给否决理由与另立条款路径），待裁决。
- `sweep_orphans` 是否应连带删 Job（D5 记为本 change 外议题），需在 F-？登记后单独裁决。
- `recycle` 是否已在清理 ns 时连带删除 Job（若已连带，D2 的处置指引可简化；实现前核实）。
