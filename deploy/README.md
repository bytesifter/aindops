# deploy/ — 部署域（零工作负载入口）

aindops 自身的构建部署域：定义零工作负载项目如何经标准入口 `deploy/deploy.sh` 在目标机完成「先测试、后构建」的完整链路——空清单构建、仅建 ns 的部署、以共享 runner 镜像 Job（Job 以提交时 HEAD 快照为执行源，只读挂载 `/src`、运行前拷贝进 pod 内 `/work`，零镜像构建）承载分层测试、ns 幂等生存期与证据产出。

> 本文件是入口契约的项目落点（`openspec/config.yaml` context「项目实现」节指入）。跨项目动词接口与就绪三态见 `norms/flow/AGENTS-deploy.md`；验证执行顺序的唯一权威见 `skills/_shared/references/verification-pipeline.md`。

## 目录

| 路径 | 内容 |
|------|------|
| `deploy.sh` | 标准入口（动词见下表；动词与退出码的跨项目契约见 `norms/flow/AGENTS-deploy.md` §三） |
| `project.yaml` | 项目部署声明（应用面 + 被测单位义务清单 `test_units`） |
| `envs/` | 部署环境声明 |
| `tests/` | 分层测试的入口侧编排（ns Job 定义等） |

## 入口动词契约（零工作负载）

生产镜像清单为空——本域不构建、不部署任何应用镜像。

| 动词 | 行为 |
|------|------|
| `build` | 幂等成功且不产出任何镜像，不触发镜像构建 |
| `up` | 仅幂等确保目标 ns 存在，不部署任何工作负载 |
| `check --json` | 按就绪读面契约产出；凭据缺失时 `overall=fail` + reason。**标准形态 = `check --env <env> --json`**（`--json` 位序无关：可置于 `--env <env>` 之后，verb 层全参数扫描兜底） |
| `test --layer` | 分层测试（unit / systest / e2e）同步形态：阻塞至层内 Job 全部终态后收证；**收证后即删 Job**（与 `test --collect`「收证即清」同源，连带其 pod；删除请求失败只记账不改判定，`ttlSecondsAfterFinished` 兜底不变；local 载体无集群对象不涉及）；`--layer static` 执行 `static_checks` 静态检查（证据落 `latest/checks/`，不属测试层）。e2e 层 [禁止] `--async`（整项目一份语义保持同步） |
| `test --async` | 异步提交形态（unit / systest / static）：**提交前置 = 物化共享 HEAD 快照并留 `tree.meta`（`fp8` / `sha`，同 (ns, 指纹) 只物化一份）+ 指纹面脏树拒提交（先固化再取）**。**提交义务覆盖层内全部义务对象**（unit / systest 按声明面义务单位逐一提交，static 按声明检查逐一提交，各 Job 并行；`--app` 过滤断言除外，§三「层内并行执行语义」）。提交前对同 ns「终态且无认领行」孤儿一次性域清扫（幂等，单次判定不等待；**对象侧（Job）只对账不删除**——主删除归 `test --collect` 与 TTL）→ 装配 + Job 投递（`backoffLimit: 0` 失败不重试；**`ttlSecondsAfterFinished` = `deploy.job_ttl`**，缺省 7200s、下限 3720s = `activeDeadlineSeconds`(3600) + 收证窗口，低于下限入口直接 die）→ 写认领行 → stdout 逐对象一行句柄、提交即返。句柄命名 `aindops-<layer>-<身份段>-<fp8>`：unit / systest 身份段 = 被测单位，**static 身份段 = 检查名**（与证据寻址 `checks/<name>.json` 同名同源）。认领锚：unit / systest `latest/<layer>/<unit>/.handle`、**static `latest/checks/.handle`**。**提交前同名句柄探测**（`kubectl get job <句柄> --ignore-not-found -o jsonpath={.status.active}…`，只读）：查无 → 提交；同名**非终态** → 拒复用（处置：`wait` 等终态 → `test --collect`）；同名**终态未收证** → 拒复用（处置：`test --collect --job <句柄>`，收证后即删 Job，或 `recycle --ns` 收域）；探测失败（连接类）→ fail-closed 拒提交。`kubectl apply` 对同名且 spec 未变的 Job 返回**成功（unchanged）**、不报 `AlreadyExists`（`create` 才报），故重名可见性由本探测承担，apply 失败分支只兜竞态。认领行在 apply 成功后写入（失败提交不留认领）。注意 `sweep_orphans`（`test --async` 提交前）只清「终态且无认领行」的**一次性域目录**、**不删 Job 本体**——残留 Job 正由本探测拦住，[禁止] 重试同一句柄。systest 装配体注入 worker 池参数（`AINDOPS_SUITE_WORKERS`，缺省 `deploy.suite_workers`；自适应并行度经 `summary.json` 的 `parallelism` 字段留痕） |
| `test --collect --job <句柄>` | 收证形态（unit / systest / static，layer 与身份段从句柄解析，`--layer` 不参与；static 身份段 = 检查名，且检查名必须仍在当前 `static_checks` 声明中——声明变更后旧证据拒收）：句柄校验 → 终态确认（`Failed` 亦可收证；查询失败分型——**NotFound**（查无此 Job）报「不在预期 ns」、进行态报「先用 wait 等待终态」）→ **三合一校验**（句柄 `fp8` = 快照 `tree.meta` 的 `fp8` = 当前树指纹，并复算快照完整性；任一不符即拒收，文案点名两侧指纹与快照 `sha`）→ 派生证据（unit / systest：`derive_verdict` 派生 `summary.json` + `report.md` 落 `latest/<layer>/<unit>/`，junit / rc.txt / suites.* 归档 `runs/<ts>-<fp7>/<layer>/<unit>/`；static：`checks/<name>.rc` 派生 `latest/checks/<name>.json`，归档 `runs/.../checks/<name>/`）→ 移除认领行 → 清一次性域（无其他认领行引用该 `fp8` 时连带清 `_tree/<fp8>`；失败时快照、域与认领行保留，把树恢复到 `tree.meta` 的 `sha` 后可重收） → **删除该 Job**（收证即清，连带其 pod；删除请求失败只记账，TTL 兜底）。判定与同步路径同一实现；防重收由「域已清」承担（二次 collect 显式报错）。unit / systest 证据携带计量字段：`timing`（submit/terminal/collected 三点 + elapsed）与 `parallelism`（本轮 worker 数 + 套件最长耗时），字段可选（存量证据无字段合法） |
| `wait --job <句柄> [--branch <分支>] [--max-wait N] [--timeout S] [--json]`（`--branch` 缺省派生与 detached 处置见「ns 派生与 `--branch` 缺省」节） | burst 式等待：轮询至多 `--max-wait` 秒（缺省 `deploy.burst_wait`，见 `norms/agents-defaults.yaml`），轮询节拍缺省 `deploy.pulse_interval`；判定权威 = 被等 Job 的真实终态 conditions。退出码词汇：`0` complete 且（域内 `runner_rc` 缺失或 0）；`1` failed 或 Complete 但 `runner_rc≠0`（[必须] 含首要 reason）；`2` `--timeout` 用尽（超时兜底出口）；`3` burst 尽仍在跑（**节拍非错误**——消费方转述脉搏后驱动下一轮 burst）。查询失败分型：**观测中断**（连接类失败——线索缺失，以中断心跳续报至 `--timeout` 认负）与 **NotFound**（查无此 Job——**首轮显式拒绝**（句柄与派生 ns 不符 / 句柄非法），**轮中提前失败**（对象已消失，等不出终态），[禁止] 烧满超时）。stderr 输出事件脉搏（ns 全量 events 按 `<job>-` 前缀过滤 + 时间戳去重回放）与空闲/中断心跳；`--json` 时 stdout 单对象 `{"phase","rc","runner_rc","reason"}`（phase ∈ complete/failed/timeout/burst；`runner_rc` = 域内 `rc.txt` 事实，缺失为 `null`） |
| `smoke` | 只回答 ns 与入口自身存活 |
| `prune [--scope images\|tmp\|all]` | **可选**·已暴露：`--scope images`（缺省，保持旧语义）为应用制品清理抓手，判据四步见 `norms/flow/AGENTS-deploy.md` §3.2（当前候选非空时只报「未执行 / 不应删（判据不可得）」）；`--scope tmp` 回收目标机一次性域——枚举 `~/.aindops/tmp/aindops/` 域目录与 `~/.aindops/tmp/` 根级一次性件，按 `deploy.tmp_reclaim_age_days`（缺省 7 天）年龄门筛选，`--dry-run` 逐条列路径 / 字节 / mtime，`--yes` 才删；目录不存在记 `not_applicable` |
| `recycle` | 幂等回收 `ns` + 镜像 tag（判据：`norms/flow/AGENTS-deploy.md` §3.2 四步，单位 = digest）：**段一 目标事实**——先读被回收 `ns` 的 Running Pod 镜像引用（删 `ns` 前）；**kubectl 不可用 / 集群不可达 = 判据不可得**（记 `不应删` 附因并指名执行侧，**不记「已不存在」**——假幂等即漏回收），判据不可得或读不到即**全停**（rc=2，零删除、`ns` 不删：无目标事实时 `ns` 是该批镜像的唯一索引；回收须在目标机执行）。**段二 镜像判据**——候选**为空集**时**免采快照**（无判定对象，判据不适用）；候选非空才采七类引用快照（`deploy,sts,ds,rs,job` / `cronjob` / `pod` 三条命令**逐类采集**，失败报因**点名失败类型**并附 `kubectl` 摘要）。采集或 digest 解析失败 ⇒ 候选一律「**不应删**（判据不可得，引用串入账保留回收索引）」，**不阻断** `ns` 回收与一次性域 GC。四态报告：已回收 / 已不存在 / 不应删（附因）/ 删除失败。幂等重入命中「已不存在」态（NotFound 判定）、重复执行无副作用、退出码 0；存在「删除失败」→ rc=1；删除后**复核不可得**（kubectl / 集群不可达）→ 「删除失败」（rc=1，[禁止] 以「请求已发出」冒充回收完成）；目标事实不可得 → rc=2。`ns` 确认删除（复核消失）后其一次性域 `tmp/aindops/<ns>/` 连带 GC；删除失败不进该分支，域原地保留。`--json` 产出四态报告机器读面（逐项状态 + 聚合退出码，与 `check` 的 AM_JSON 约定同构）。**运行态防护**：ns 内含 Running pod 即拒收；`--reclaim-stale` 仅在「全部 Running pod 均为超 deadline 的 Job pod」时放行，逐 pod 依据（name / startTime / deadline / overdue）落 stderr；判据见 `norms/flow/AGENTS-deploy.md` §3.2 |

e2e 层为部署域全动词演练：按 `build → up → check → smoke → recycle`（幂等重入）完成链路并产出整项目一份端到端证据。env 解析顺序：`--env` > `deploy/envs/` 唯一 `*.env`（排除 `example.env` / `*.local.env` / `*.secrets.env`）> 快速失败（多环境未显式指定时报「缺 --env」并列出可选）；六步以数组传参，空值不改变参数结构。契约测试（`tests/entry-contract.test.sh`）离线覆盖：(1r)-(6r) 等既有场景矩阵 + 底座函数组（job_submit/job_poll）+ `test --async`/`--collect` 全形态 + `wait` rc 词汇四态与脉搏回放 + 同名 Job 拒复用（组 (17)：29 条，含沙箱基座自证 1 / 拒跑文案互斥 4 / 源码形态守卫 1 / 场景断言 23） + 执行树快照（组 (18)：12 条——`/src` 只读卷 / `/work` emptyDir / `cp -a` 前缀 / `tree.meta` 四键 / 受控脏树拒提交 / 排除面免拒 / 旁路生效 / 幂等复用 / 截断拒收） + `recycle` 五场景矩阵与一次性域 GC（幂等重入 / 正常回收 / 仍被引用 / 删除失败 rc=1 / 快照全停 rc=2）+ e2e env 解析三场景，真集群幂等重入另经 (5r) 场景补外部效度。整套件实测 `pass=294 fail=0 skip=0`（目标机 101，指纹 `c7ac2cd9…`）。

证据根约束：显式 `EV_ROOT` 必须为**绝对路径**、[禁止] 含全角冒号与反斜杠，且落点限于仓库根、`~/.aindops` 或执行机临时根（`/tmp` / `$TMPDIR` / `/var/tmp`）；`EV_LATEST` 只允许 `.` 或单段目录名。入口在写盘前断言，非法值拒跑并回显原值（判据见 `norms/core/evidence-contract.md` §四）。

## 流水线顺序与 ns 自举

- 偏序 `unit < build < up < systest < e2e`；任一后续步执行前其全部前置步已满足（唯一权威：`skills/_shared/references/verification-pipeline.md` §一 / §二）。
- `test --layer unit` 可在 `build` / `up` 之前独立执行：自行幂等确保目标 ns 存在（不要求 `up` 先行），不依赖任何生产镜像或部署产物。
- 失败即停：单元阶段失败不进入 `build`；任一选中步 fail 后续选中步不执行（`verification-pipeline.md` §三）。

## ns 派生与 `--branch` 缺省

- 派生唯一实现：`ns_derive`（`deploy/deploy.sh:254-263`）→ `<namespace>[-<ns_prefix>]-<分支归一>`（归一 = 小写、非字母数字转 `-`、折叠连续 `-`、去首尾；超 63 截断 + 8 位哈希）。本仓 `namespace: aindops`、`ns_prefix` 空（`deploy/project.yaml:14`、`:18`）。
- `--branch` 缺省由分发层一次性填充：`deploy/deploy.sh:1906-1907` 取当前分支；detached 树退化为 `detached-<HEAD 短 SHA>`（**不是**证据指纹 `fp8`——`fp8` 是被测树指纹前 8 位）。接受 `--branch` 的动词：`up` / `test` / `wait` / `recycle`。
- 因此「不传 `--branch`」不报缺参，而是静默按当前树派生。T2 树按 `skills/aind-feature-admit/references/integration-standards.md` §8.1 恒为 detached，缺省派生的 ns 与提交侧（`--branch master`）不一致，`wait` / `test --collect` 会报「不在预期 ns」。
- 可执行处置：在 detached 树内对等待 / 收证显式传提交侧分支——`wait --job <句柄> --branch master`、`test --collect --job <句柄> --branch master`。入口在命中 detached 形态时也会在报错里给出同一指引。派生规则与存量迁移权威见 `norms/flow/AGENTS-deploy.md` §四（本节只写后果与处置，不复述规则正文）。

## 测试执行载体（共享 runner 镜像 Job）

- unit / systest 在目标环境 ns 内以 Job 执行——unit 为**双 Job**（python runner 跑仓库运行时 pytest 双目标：`skills/_shared/tests` + `skills/aind-article-validate/tests`，单 junit；node runner 跑 CLI 套件：`npm ci` → `npm run build` → `node --test`）；被测代码以提交时 HEAD 快照为执行源（只读卷 `/src`，运行前拷贝进 pod 内 `/work`，入口自身工作目录取快照），全程零镜像构建。
- **systest = shell 套件层**（AGENTS-test.md §1.2 替身边界：pytest 纯函数内容归 unit，不在本层重跑）：单 Job 内 **worker 池并行**执行 `skills/*/tests/*.test.sh`（并发数 = `deploy.suite_workers`，可被自适应控制律覆盖——入口提交时读本 worktree 已提交证据历史迭代 worker 数，慢于 `deploy.stage_target_seconds` 加 N、收益递减钳位，结论经 `summary.parallelism` 留痕）；每套件 `timeout` 包裹（`deploy.suite_timeout_seconds`，超时 rc=124 按失败计，防单套件卡死烧满 Job 预算）。`suites.rc` 行格式 `suite <path> rc=<n> elapsed=<s>`（elapsed = 套件耗时秒，旧格式无该列兼容读取），suites.log 按声明顺序确定性组装。
- 各层执行对象（spec_apps）由 `project.yaml` 的 `test_units` 声明派生（schema：`norms/flow/AGENTS-deploy.md` §10.1；义务口径：`norms/core/AGENTS-test.md` §1.1）；`--app` 过滤须为负有该层义务的已声明单位，未声明即快速失败。`summary.json` 键 `unit` = 被测单位（e2e 整项目一份，记 `null`）。
- 执行载体为机器域预热的**共享测试 runner 镜像**（python / node 栈，自本地 registry 拉取；供给与就绪判定归 `aind-machine-provision`，只读观测归 `aind-machine-observe`）。runner 镜像属**测试基础设施平台件**：不出现在任何项目的构建 `FROM` 或镜像清单中，不适用 ns 启发式的应用镜像删除口径。
- Job 只产出 junit 与原始计数；`summary.json` 的 `status` 由收集方派生。systest 层的 shell 套件经同一载体执行（含机器声明面 env 注入）。CLI Job 的 `npm ci` 属**被测前置**：失败记 `runner rc=2` → `status=not_executed`（区别于被测行为失败 `rc=1` → `fail`）。判定唯一实现 = 入口 `derive_verdict`（同步路径与 `test --collect` 共用）；单单位判定只读**本 Job** 事实，失败聚合只影响动词退出码，不污染单份证据状态。
- 共享 runner 镜像在本地 registry 不可达时，该层执行显式失败并报告缺失的镜像引用；不以等待超时或静默跳过替代。
- e2e 演练末步在**宿主侧**执行入口契约测试（`deploy/tests/entry-contract.test.sh`：runner 容器无 kubectl；`AM_CONTRACT_GUARD=1` 置位防递归），兼作 e2e 证据布局（`latest/e2e/` 无被测单位段）的永久回归守卫。
- `--layer static` 按 `project.yaml` 的 `static_checks` 声明逐条执行（每项绑定一个被测单位，复用其 `carrier`）；命令在 `/work` 下以 `bash -c` 执行、仅凭退出码判定，产物落 `/out/checks/<name>.json`，收集方补 `code_fingerprint` 后写 `latest/checks/<name>.json`。静态检查**不是测试层**：不产出 `summary.json`，不进其 `counts`（判定口径：`./norms/flow/AGENTS-test-flow.md` §2.4）。未声明或显式空列表 -> 无事可做、退出 0。
- **static 批次同样强制回传**：`runs/.../checks/<name>/` 原始件 [必须] 与层证据同强度收证回传（义务见 `../skills/aind-feature-qualify/references/verify-standards.md` §7.1 与 §三 第 11 门）；[禁止] 因「件小 / 快」跳过。

## 就绪与证据

- 目标机不可达或 runner 镜像缺失时，经 `test` 产出 `status=not_executed` 的证据并写明原因；不回退到执行机本地执行（执行机薄基线，见 `norms/flow/AGENTS-deploy.md`），不以文件缺省表达未执行，不在执行机上安装或调用任何项目工具链补跑。
- 证据形状与落点唯一权威：`./norms/flow/AGENTS-test-flow.md` §1.2（机器读面 + 人读面，收集方判定）。

**最后更新**：2026-11-24
**版本**：1.5
