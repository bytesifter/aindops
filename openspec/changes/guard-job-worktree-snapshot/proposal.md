# Proposal：Job 执行树快照——目标机 Job 与 worktree 变更解耦

## Why

观测事实（台账 F-59，`dev-notes/issues.md:38`；本条由本批迭代派发锁定，`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:5`）：

- 目标机 Job 以 hostPath 挂载实时工作树：`deploy/deploy.sh:850`（`hostPath: {path: ${REPO_ROOT}, type: Directory}`），`REPO_ROOT` 由入口自身工作目录派生（`deploy/deploy.sh:18`）。Job 运行期读到的树因此可被任意并发 git 动作（`fetch` / `checkout` / `reset --hard`）替换。
- 2026-11-16 在 101 上实测：Job `andops-unit-andops-e187e85d` 的 hostPath 指向 `~/.andops/worktrees/andops/feature/closeout-chain-hardening`，运行期间该目录被 `git reset --hard 79699e51` 替换；pod 1/1 Running 46 分钟无终态（`activeDeadlineSeconds=3600`，`deploy/deploy.sh:830`），本机 load 113、SSH 连接被重置，测试无效且读不到任何错误信号（`dev-notes/feature/2026.11.16-closeout-chain-hardening/test-reports/qualify-report.md:80`）。
- 现行一致性判据只在事后：`test --collect` 以句柄 `fp8` 对照当前树指纹，不符即拒收（`deploy/deploy.sh:1216-1217`；`./norms/AGENTS-deploy.md` §三）。卡死的 Job 走不到 collect，运行期没有任何判据；入口代码自己写着这条隐含假设——`deploy/deploy.sh:370`「执行期内树冻结假设」。
- 证据身份本应描述 HEAD 树：`code_fingerprint` 取 `git ls-tree -r HEAD` 并剔除证据 / 治理路径段（`skills/_shared/worktree_merge_check.py:400-434`；`./norms/AGENTS-test.md` §3.2）。实时挂载使「指纹描述的树」与「真正被执行的内容」随时可相互偏离——未提交改动同样偏离，且当前无判据。
- 规范侧「取证后冻结全树」只是契约预期（`./norms/AGENTS-test.md` §3.2），没有机械手段。同族缺陷 F-43（T2 共享 master 树）已用每轮独立 detached 树收口（`./skills/and-feature-admit/references/integration-standards.md` §8.1），但那只覆盖 T2 供给轮，不覆盖在跑 Job 与并发改树的冲突。

为什么现在：本批迭代把「目标机 Job 树一致性」列为三件收敛对象之一（`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:3`）。执行树若仍可被并发替换，T2 任何层证据都可能无效（G1 即实例）。

## What Changes

以下为提议（观测事实与提议方案分开记；取证细节与备选对照见 `design.md`）。

- Job 执行树改为**共享 HEAD 快照**：`shared-runner` 载体的 Job（unit / systest / static，同步与异步形态）在提交前把 HEAD 树物化到 `${ANDOPS_HOME}/tmp/andops/<ns>/_tree/<fp8>/`，**同一 (ns, 指纹) 只物化一份**；该目录以 `readOnly` 挂到 Job 的 `/src`，容器在运行前 `cp -a /src/. /work/`（`/work` 改为 pod 内 `emptyDir`）。[禁止] Job 直接挂实时工作树；[禁止] 每 Job 各拷一份到宿主。
- 快照身份留痕：`<tree>/tree.meta` 记 `fp8` / HEAD sha / 时刻；提交段以 `_fingerprint_compute` 现算指纹（[禁止] 复用缓存值）与句柄 `fp8` 比对，不一致即拒提交；同 (ns, 指纹) 命中已存在且 `sha` 一致时幂等复用、不重物化。
- 提交前置：按 `fingerprint.excludes` 排除段过滤后，工作树存在未提交 / 未跟踪改动即 [必须] 拒提交——快照取 HEAD 内容，静默放行等于让证据身份与执行内容分叉。
- 收证判据升级为三合一：句柄 `fp8` = 快照 `tree.meta` 的 `fp8` = 当前树指纹；外加快照完整性（条目数复算）。任一不符即拒收证，文案点名两侧指纹与快照 `sha`，快照、一次性域与认领行保留（把当前树恢复到快照 `sha` 后可重收证）。
- 快照生命周期不新增对象类型：collect 摘完认领行后按「ns 内是否仍有认领行引用该 `fp8`」清理（无引用即清），`sweep_orphans` 扩为带年龄门清扫 `_tree/*`，ns 回收随域清理。
- 规范与项目落点：`./norms/AGENTS-deploy.md` §三（执行树 = 提交快照 / 收证三合一）、§五（一次性域的**有界例外**：仅共享执行树快照，路径固定、按 (ns, HEAD) 共享、随域清理、[禁止] 供人使用或扩为通用副本）、§八（快照随一次性域回收）；`deploy/README.md` 载体与动词行；skill 侧收证处置口径（跨域交接，见 tasks）。

不改：指纹算法与排除面（`skills/_shared/worktree_merge_check.py` 不动）、证据形状（`summary.json` 字段不变）、Job 生命周期（`activeDeadlineSeconds` / `ttlSecondsAfterFinished` 不变）、ns 派生与派发层 `--branch` 缺省。

## Capabilities

### New Capabilities

无。本仓不设 specs（`AGENTS.md` §六.9）；本 change 改入口执行树的取得方式与收证一致性判据，属实现面 + 契约面，无 spec 级行为声明（`.openspec.yaml` 已声明 `skip_specs: true`）。

### Modified Capabilities

无。

## Impact

- 代码：`deploy/deploy.sh`（`job_submit` 四卷改造：`/src` 只读挂快照 + `/work` 改 `emptyDir`、域路径纯函数单源、共享快照物化与幂等复用、提交前置、collect 三合一与按引用清理、`sweep_orphans` 年龄门扩展）；容器脚本本体不改——只在其 args 前缀加 `cp -a /src/. /work/`，脚本仍以 `/work` 为源码树、以 `/out` 为产物域、不依赖 `.git`。
- 规范：`./norms/AGENTS-deploy.md` §三 / §五 / §八。
- 文档：`deploy/README.md:42`（载体描述）、`:26-27`（异步 / 收证行）、`:32`（契约测试覆盖）；`./skills/and-feature-qualify/references/verify-standards.md` §7.1 与 `./skills/and-feature-admit/references/integration-standards.md` §8.3 的收证处置（跨域交接）。
- 测试：`deploy/tests/entry-contract.test.sh` 新增断言组（与同批 `fix-entry-contract-dup-assertions` / `pin-contract-test17-evidence-sandbox` 同文件，追加、不重编号）。
- 运行成本：宿主磁盘按**每 (ns, HEAD) 一份**（本仓 HEAD 树 6388 条 / 约 33.7 MB，`git ls-tree -r -l HEAD` 实测），并发 Job 复用同一份；Job 内 `cp -a` 约 1–2s 启动开销、落 pod `emptyDir` 随 pod 消失；目标机实测数据待验，列入 tasks 验收。
- 台账：F-59（`dev-notes/issues.md:38`，状态已派发锁定）。

## 不覆盖

- F-43（T2 共享 master 树）：已由每轮独立 detached 树收口（`./skills/and-feature-admit/references/integration-standards.md` §8.1）；本条不改 T2 供给。T2 的 Job 经同一提交底座自动获得快照，属副产品而非契约变更。
- F-132（收口链入口资格 / 增量实质）：不改门禁 / 评估器 / 入口资格判据，不改 `skills/_shared/worktree_merge_check.py` 与 `skills/_shared/worktree_merge_form.py`，因此不触发 bootstrap 双指纹通道。
- 同名 Job 拒复用（G2，`deploy/deploy.sh:809-819` 已落）、卡死 pod 的回收判据（G3 / F-36）、`activeDeadlineSeconds` 与 TTL 数值：均不动。
- `e2e` 与 `carrier: local` 维持实时树执行（e2e 是宿主进程内动词演练，local 是目标机本机执行）：**已裁决不在本条**（design Q1），另案处理。
- 不改指纹算法 / 排除面 / 证据字段；**快照身份不写入 `summary.json`**（已裁决，design Q4）。
- **跨入口版本的在途 Job 不给兼容窗口**（已裁决，design Q5）：无 `tree.meta` 的旧形态 Job 一律 [禁止] 收证。限界：本条约束的是同一分支 / 同一 ns 内的**入口版本衔接**，与宿主 / agent 无关；合法路径「收证入库 → 合并」使跨版本存活只可能是弃单 / 调试遗留 / 收证失败，属异常对象。
