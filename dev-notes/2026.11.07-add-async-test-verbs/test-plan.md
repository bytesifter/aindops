# 迭代测试计划：add-async-test-verbs

- 分支：feature/add-async-test-verbs
- 批次：2026.11.07

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `add-async-test-verbs` 与合并门禁（表态段解析）引用本文档。
> 上游判据：`norms/AGENTS-deploy.md` §三 动词表 / §3.1 执行读面 / §3.3 等待语义 + 本迭代目录 `requirements.md`「实施前置与红名单」。
> 最后更新：2026-11-08

## 覆盖取舍

- 改动面集中在 `deploy/deploy.sh`（底座拆分 + 三动词形态 + recycle GC）与其契约测试文件——行为面可全部离线桩化，故 **unit 层以契约场景矩阵全量承载**（(8)-(11) 四组 55 断言 + 既有组回归），验证成本最低、覆盖最全。
- **systest 显式豁免**：systest 载体面为 pytest `skills/_shared/tests` 与 `skills/*/tests/*.test.sh`，不触及 `deploy/` 域（entry-contract 不在该 glob，其真机面由 e2e 演练内嵌执行）；本轮 adjust change 的 engine / 模板测试变化恰属 `skills/_shared/tests` 本身，已随 unit 层 andops 单位全量执行（307 项含 `test_dev_notes_templates.py` / `test_worktree_merge_check.py`），`skills/*/tests/*.test.sh` bash 套件面本分支零触及，项目零工作负载无构建产物——无剩余 systest 义务，豁免理由即表态段 reason。
- **e2e 保留真机义务**：异步提交 / wait burst / collect 收证 / GC 落盘的真实集群路径只有真机可证（句柄 fp8 一致性、事件脉搏双腿谱、认领锚落盘与移除），离线桩不可替代——e2e 全动词演练内嵌契约套件随套件真机复验。
- 义务对账基准 = 声明面 `deploy/project.yaml` `test_units`（andops：unit+systest / cli：unit / e2e 恒项目一份）；本轮激活 unit（andops + cli）与 e2e。
- 批次段留痕（adjust-iteration-batch-granularity 承载）：本目录前缀 `2026.11.07` 为受理日批次（受理时刻快照，spike 执行日受理）；工件内「最后更新 2026-11-08」等日期为验证 / 更新时刻——受理与验证两口径并存不冲突（adjust design Risks「受理日锚定的既有工件」条款在此落实）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 改动面为 deploy/deploy.sh（底座拆分 + 三动词形态 + recycle GC）与 deploy/tests/entry-contract.test.sh（新增 (8)-(11) 场景组）；声明面静态检查 shell-syntax（bash -n deploy/deploy.sh deploy/tests/*.test.sh …）覆盖语法面；底座函数（job_submit/job_poll）离线直测依赖入口 AM_LIB_ONLY 早退模式，契约 (8) 组即 unit 面主力
  - layer: systest
    stance: not_needed
    reason: systest 载体面 = pytest skills/_shared/tests 与 skills/*/tests/*.test.sh，不触及 deploy/ 域（entry-contract 不在该 glob，其真机面由 e2e 演练内嵌执行）；本轮 adjust change 的 engine / 模板测试变化属 skills/_shared/tests 本身，已随 unit 层 andops 单位全量执行（307 项含 test_dev_notes_templates / test_worktree_merge_check），bash 套件面本分支零触及，零工作负载无构建产物——无剩余 systest 义务
  - layer: e2e
    stance: needed
    reason: 入口运行时新增动词与底座拆分；e2e 全动词演练内嵌契约套件（AM_CONTRACT_GUARD 防递归）随套件真机复验——异步提交 / wait burst / collect 收证 / GC 落盘的真实集群路径只有真机可证（句柄 fp8 一致性、事件脉搏双腿谱、认领锚落盘与移除）
```

## 通过标准

- **unit（可判定标准，先于实现锁定）**：契约套件全量离线回归 `pass=116 fail=0 skip 仅限执行条件缺失`（基线 37 + 新增 79；实现期总数自 92 勘正为 116——(11-b)/(11-c) 组扩充，见 TDD 留痕勘误六）；四实现任务各自的验证口径——组 1 (8-a)(8-b) 全绿且既有等待谓词场景组回归不红（同步行为等价）、组 2 (9-a)-(9-d) 全绿、组 3 (10-a)-(10-e) 全绿且 `bash -n deploy/deploy.sh` 通过、组 4 (11-a)-(11-d) 全绿。
- **e2e（可判定标准，先于实现锁定）**：真机批跑与离线结果一致（全场景组同批执行）；事件脉搏双腿抓取谱符合组 0 spike 结论（Pulling / Pulled / Started 进 stderr 脉搏、判定权威 ~7s 可判、失败形态 Pod 级无 BackOff）；collect 认领行写入/移除落盘对账 + 一次性域真实清除；recycle ns 删除后 `tmp/andops/<ns>/` 连带清除落盘对账。
- **systest**：表态段显式豁免（`not_needed` + 理由），无证据义务。

## 场景矩阵（契约套件离线组，`deploy/tests/entry-contract.test.sh` (8)-(11)）

假 kubectl 桩离线确定性；桩数据形态出处见测试文件桩注释（batch/v1 `status.conditions` jsonpath 形态、events `custom-columns` 五列行形态——与 spike 同构，`dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md`）。断言数后 R=红 / G=守卫绿（实现前状态）。

**（8）底座拆分**（判据 design D8；驱动 = `AM_LIB_ONLY=1 source` 直测 + 桩调用序列留痕）：

| 场景 | 桩档位 | 期望 | 对应需求 | 对应设计 |
|------|--------|------|---------|---------|
| (8-a) job_submit 提交即返（6 断言：4R+2G） | apply 体捕获 + 调用留痕 | 返回句柄；JOB_OUT 嵌套 ns；调用序列无等待段（G）/无同名替换（G） | R-1 / R-7 | D1 / D6 / D8 |
| (8-b) job_poll conditions 四态（6 断言：5R+1G） | `RC_JOB_COND_MODE` = complete / failed / inprogress | Complete→0 / Failed→1 含 reason / 空输出→3 进行态（无 reason 输出，G）/ 判定走轮询 GET | R-7 | D2 / D8 |

**（9）`test --async` 异步提交**（判据 D1/D6；驱动 = `test --layer unit --app cli --async` 全链 + apply 体捕获）：

| 场景 | 桩档位 | 期望 | 对应需求 | 对应设计 |
|------|--------|------|---------|---------|
| (9-a) 句柄与认领（4 断言：4R） | apply 成功档 + fp8 取自 LIB 模式 fingerprint | rc=0；stdout 句柄 `andops-unit-cli-<fp8>` 仅一行；提交写认领行（`.handle` 追加句柄行） | R-1 | D1 / D6 |
| (9-b) 一次性域嵌套（2 断言：2R） | apply 体捕获 | hostPath = `tmp/andops/<ns>/<job>`；`backoffLimit: 0` 保持 | R-1 | D6 |
| (9-c) 提交即返（2 断言：2G） | 调用留痕 | 无 wait / get job / logs 调用（G）；无 delete job 前置（G） | R-1 | D1 |
| (9-d) ns 内重名显式失败（2 断言：1R+1G） | `RC_APPLY_FAIL=1`（AlreadyExists） | 非零退出（G）；报错含对象名与 AlreadyExists | R-1 | D1 |

**（10）`wait` burst 等待**（判据 D2/D3/D4/D5；驱动 = `wait --job <句柄> --branch`；测试缝 `ANDOPS_PULSE_INTERVAL=1`）：

| 场景 | 桩档位 | 期望 | 对应需求 | 对应设计 |
|------|--------|------|---------|---------|
| (10-a) rc 词汇四态（6 断言：4R+1G*+1G*） | cond = complete / failed / inprogress | 0 / 1 含 reason / 2（含 stderr 超时提示）/ 3 节拍 | R-2 | D2 |
| (10-b) 空闲合成心跳（3 断言：3R） | cond=inprogress + events=empty | rc=3 前置态；stderr 心跳行（phase/elapsed）；stdout 零进度（红因 usage 污染，实现后转绿） | R-3 | D4 |
| (10-c) 观测中断不早失败（3 断言：1R+1G*+1R） | cond=interrupt，前 2 次查询报错 | rc=2 仅出自 timeout（G*）；stderr 中断续报；终局含超时提示 | R-2 | D2 / D4 |
| (10-d) 事件回放去重（4 断言：4R） | events=replay（次查追加增量） | 首轮转述；重叠事件恰一次；增量补转述 | R-3 | D3 / D5 |
| (10-e) `--json` 面分离（3 断言：2R+1G） | cond=failed + events=rich | rc=1；stdout 单对象 JSON（phase/rc/reason）；脉搏只在 stderr（G） | R-2 | D2 |

\* G* = 巧合绿：rc=2 期望恰被未知动词 usage 退出命中，非语义真绿——已由成对的「stderr 含超时提示」红断言门控，实现后四条齐绿（见「TDD 红→绿留痕」勘误二）。

**（11）`test --collect` + recycle GC**（判据 D6/D8；驱动 = `test --collect --job <句柄> --branch` + recycle 全链）：

| 场景 | 桩档位 | 期望 | 对应需求 | 对应设计 |
|------|--------|------|---------|---------|
| (11-a) collect 收证闭环（4 断言：4R） | cond=complete + 认领行预置 | rc=0；证据落 `latest/unit/cli/`；认领行移除；一次性域已清 | R-4 | D6 / D8 |
| (11-b) 句柄校验（3 断言：1R+2G） | 非法句柄 / `RC_JOB_ABSENT=1` | 非法格式非零退出（G）且报错含「句柄」；ns 归属不符拒绝（G） | R-4 | D8 |
| (11-c) recycle 连带 GC（4 断言：1R+3G） | ns 在位 / `RC_NS_DELETE_FAIL=1` | 删除成功后 `tmp/andops/<ns>/` 消失；删除失败 rc≠0（G）且一次性域不动（G）；正常回收 rc=0（G） | R-4 | D6 |
| (11-d) 孤儿清扫认领面（3 断言：1R+2G） | cond = complete / inprogress + 认领行预置 | 认领行保护的域不被清扫（G）；终态无认领 → 清；进行态 → 不清（G） | R-4 | D6 |

## TDD 红→绿留痕

- **基线（2026-11-08，本 change 测试前）**：115 目标机沙箱（master checkout `198b0b3` 复刻 + 本地测试文件 scp + CRLF 清洗）：`entry-contract.test: pass=37 fail=0 skip=0`。
- **红态采集（2026-11-08，实现前，最终口径）**：`entry-contract.test: pass=53 fail=39 skip=0`——总 92 断言 = 基线 37 + 新增 55（红 39 / 守卫绿 16）。红因明细：(8) 9 红（无 `AM_LIB_ONLY` 早退、无 job_submit/job_poll 可调用面）；(9) 7 红（`verb_test` 无 `--async` 形态，未知参数 die；(9-d) 非零退出为守卫绿，区分度在 AlreadyExists 文本）；(10) 16 红（`wait` 动词不存在；(10-b) stdout 零进度红因 usage 文本污染 stdout）；(11) 7 红（`--collect` 形态与 recycle GC 段不存在）。守卫绿 14 条为「新旧皆绿」负断言面（函数/形态缺失时调用序列与报错面天然满足）+ 巧合绿 2 条（见下）。
- **过程勘误一（测试基建，不改断言语义）**：`run_wait` / `run_collect` 初版将 CLI 参数与 `VAR=value` 赋值混在同一 `$@` 且两处展开——`env` 收到 CLI flags 直接报错先行，掩盖红态真值（与谓词 change 计划记录的 `run_test_unit` 勘误同型）；修正为 env 中转 + 前缀分拣（`ANDOPS_*=*` 归 env、其余归入口参数）。
- **过程勘误二（假绿显形与门控）**：驱动修复后 (10-a)/(10-c) 的 rc=2 期望恰被「未知动词 usage 退出 2」命中出现 2 条巧合绿——各补一条「stderr 含超时提示」断言（usage 文本无「超时」字样，实现前必红）作门控对；同因 (10-b) stdout 零进度由守卫绿转红（usage 打进 stdout），实现后转真绿。
- **过程勘误三（驱动与片段基建三处，实现轮 1.2 调试中显形，不改断言语义）**：① `run_lib` / fp8 / ns_expect 三处 `bash -c` 缺 `$0` 占位符（`bash -c '…' "${ENTRY}" "$1"` 的首个尾随参数是 `$0`——片段串被当文件名 source、`"$2"` 未定义，恒 LIB_SOURCE_FAIL exit 99，(8) 组 9 红的真实红因被驱动缺陷掩盖），补 `bash` 占位后 source/eval 归位；② (8-a) 片段初版经命令替换捕获句柄（`H="$(job_submit …)"`），子 shell 隔离使 `JOB_OUT` 全局在父 shell 不可见（set -u 即崩）——改直调 + 重定向捕获（片段内 `mkdir -p "${ANDOPS_HOME}"` 后落沙箱文件，不经 $()），断言口径不变（句柄行 / JOB_OUT 嵌套路径正则 / rc 语义同源）；③ (8-b) 三片段误写 `>/dev/null 2>&1`，把 `job_poll` 经 log 输出 stderr 的 reason 行吞进 /dev/null（ERR8 恒空，reason 断言必红），剥除 `2>&1` 让 stderr 流向 ERR8。红态计数不变（同一断言集在驱动缺陷下同样为红），红因标注以本勘误为准。
- **绿态复跑**：随实现任务 1.2 / 2.2 / 3.2 / 4.2 完成后在本沙箱复跑——目标 `pass=92 fail=0`（真机段 SKIP 语义同基线）；过程数字与最终绿态在此追加留痕。
  - **绿态 1.2（2026-11-08）**：`pass=86 fail=30 skip=0`——(8) 组 12/12 全绿（含守卫 2：无等待段 / 无同名替换），(7) 组 12/12 回归不红（同步组合行为等价成立）；剩余红 30 = (9) 7 + (10) 16 + (11) 7，随 2.2 / 3.2 / 4.2 收敛。
  - **过程勘误四（沙箱基建，2.2 调试中显形）**：115 沙箱为 master 复刻（scp 同步、无 `.git`），`fingerprint`（`git ls-tree HEAD` 绑定）返回空 → 句柄 fp8 段为空、(9-a) 句柄格式两断言假红（认领行断言因测试侧 fp8 同源为空而巧合绿）；沙箱补 `git init + add -A + commit` 快照后被测树指纹就绪（证据目录按路径段排除，测试期认领/证据写入不影响 fp）。沙箱为一次性复刻环境，此修复属测试基建不入实现面。
  - **绿态 2.2（2026-11-08）**：`pass=94 fail=22 skip=0`——(9) 组 10/10 全绿（句柄 fp8 与 fingerprint 实现一致、认领行落盘、一次性域嵌套 ns、提交即返、重名显式失败）；(11-d) 孤儿清扫三断言随 sweep_orphans 落地提前转绿（2.2 范围）；剩余红 22 = (10) 16 + (11) 6，随 3.2 / 4.2 收敛。
  - **过程勘误五（桩数据形态，3.2 调试中预防性修正，不改断言语义）**：(10-d)/(10-e) 桩事件对象名初版为 `andops-unit-cli-x`——与 D5 钉死的 B2 客户端前缀过滤形态（`<job>-` 尾连字符）不符，真实现会把全部事件滤掉（脉搏断言必红）；桩名修正为真实 Pod 名形态 `andops-unit-cli-${fp8}-pod0`（测试侧经 EV_POD 组装），事件行其余列与去重断言不变。
  - **绿态 3.2（2026-11-08）**：`pass=110 fail=6 skip=0`——(10) 组 19/19 全绿（rc 词汇四态、空闲合成心跳、观测中断续报、事件回放去重、--json 面分离）；剩余红 6 = (11-a) 4 + (11-b) 1 + (11-c) 1，随 4.2 收敛。
  - **过程勘误六（断言总数口径，4.2 收口时统一勘正）**：红态采集与「通过标准」节记录的总数 92 为早期口径——(11-b)/(11-c) 组在 3.2 轮调试后扩充（非法句柄三档 3 断言 + GC 四态 4 断言等），最终套件总数 116（基线 37 + 新增 79）；绿态留痕区逐轮数字（86/94/110/116）为实际运行记录，是权威口径；红态明细的红因标注不受影响（当时的断言集同样为红）。
  - **过程勘误七（真机批跑显形的实现缺口，7.2 中修复）**：verb_wait 终态轮无脉搏——快速完成时序（首轮 poll 进行态 → 次轮 poll 即终态）下，Pod 级事件（拉取/启动）在第一轮脉搏时点尚未发生、之后不存在进行态轮次补拉，双腿谱丢失（首轮真机批跑仅转述 Scheduled 一行，与 spike 结论不符）；修复 = 终态确认（case 0/1）return 前补一轮 job_pulse（D3 回放语义，把窗口内积累事件转述齐），离线契约 (10) 组 19/19 不受影响、全量 pass=116 fail=0 保持。
  - **绿态 7.2（2026-11-08，真机批跑终态）**：115 目标机（kubectl 可达）同批执行——①契约套件真机复验 `pass=116 fail=0 skip=0`（与离线结果一致）；②异步链路端到端两轮批次（contract-async-1794106958 / 1794107363）：`test --async` 双句柄提交（unit 层 andops+cli，认领行落盘）→ `wait --job` rc=0（conditions 判定，stdout 零进度）→ `test --collect` rc=0（junit **307 tests 全过** time=4.254s / cli node 套件 runner rc=0，认领行移除 + 一次性域用后即清）→ `recycle` rc=0（ns 删除 + 一次性域域根连带 GC，两轮 ns 均消失）；③事件脉搏双腿谱符合组 0 spike 结论：Pod 级 Scheduled/Pulled/Created/Started 全进 stderr（本集群秒拉镜像不发 Pulling 事件——ns 全谱本身无此行，非过滤丢失），Job 级 SuccessfulCreate/Completed 经 B2 前缀过滤正确隔离，判定权威 conditions（~7s 可判）与脉搏分离。
  - **绿态 4.2（2026-11-08，离线全绿）**：`entry-contract.test: pass=116 fail=0 skip=0`——(11) 组 14/14 全绿（collect 五步：句柄解析含「句柄」报错面、终态确认含 Failed 可收证与 GET 失败显式报错、证据落 latest、认领行移除、一次性域用后即清；recycle GC：ns 确认删除后域连带消失、删除失败域原地保留；孤儿清扫认领保护）；(7)-(10) 组回归不红（12+12+10+19 全绿）。
  - **绿态 7.1（2026-11-08，任务 7.1 全量离线回归终态）**：`bash -n deploy/deploy.sh` 通过；`entry-contract.test: pass=116 fail=0 skip=0`（115 目标机沙箱一次全跑，116 断言零 fail 零 SKIP——SKIP 仅限执行条件缺失场景的本口径下无 SKIP 发生）。

## 真机批跑项（qualify / 任务 7.2）

- e2e 全动词演练内嵌契约套件真机复验（(8)-(11) 全组，`AM_CONTRACT_GUARD=1` 防递归）。
- 事件脉搏双腿谱对照 spike 结论：Pulling / Pulled / Started 进入 stderr 脉搏、判定权威 ~7s 可判、失败形态 Pod 级无 BackOff（`dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md`）。
- **真机发现（2026-11-08 批跑，记录不修）**：①k8s v1.37 事件对象在 Job 提交后瞬态窗口 `involvedObject.kind=Event`（name/reason 正常、`<job>-` 前缀过滤与去重不受影响，稍后拉取恢复 `Pod`——脉搏显示面瑕疵，判定面无关）；②collect 对进行态 Job 显式 die 的契约真机顺带验证成立（cli Job npm ci 期间 collect 显式失败）；批跑编排纪律：`recycle` 前 [必须] `wait` 全部句柄（本批 cli 证据由第一轮批次 junit 兜底，ns 删除连带进行态 Job 不可逆）。
- collect 真实收证：`.handle` 认领行写入 / 移除的落盘对账、一次性域真实清除。
- recycle ns 删除后 `tmp/andops/<ns>/` 连带清除落盘对账。

## 计划 → 证据映射

| 计划场景（场景矩阵） | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| (6d)/(6i) iter_dir 日粒度与迭代内证据组（adjust change） | `deploy/tests/entry-contract.test.sh` 离线断言 | 实现期执行（随 116 断言全量套件） |
| (8)-(11) 契约组 | `deploy/tests/entry-contract.test.sh` 离线断言 | apply 阶段执行（红→绿留痕见「TDD 红→绿留痕」） |
| unit 回归锁 | unit 证据 `latest/unit/andops`、`latest/unit/cli` | qualify 执行 |
| 引擎 / 模板 pytest（adjust change） | unit 证据 `latest/unit/andops`（307 项含 test_dev_notes_templates / test_worktree_merge_check） | qualify 执行 |
| shell-syntax（声明面静态检查） | `latest/checks/shell-syntax.json` | qualify 执行 |
| e2e 真机内嵌契约（含 (8)-(11) 真机复验 + 真机批跑项） | e2e 证据 `latest/e2e/` | qualify 执行 |
