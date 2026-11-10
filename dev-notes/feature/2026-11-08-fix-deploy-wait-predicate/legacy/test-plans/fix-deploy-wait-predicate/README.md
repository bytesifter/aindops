# 测试计划：fix-deploy-wait-predicate

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `fix-deploy-wait-predicate` 与合并门禁（表态段解析）引用本文档。
> 上游判据：`norms/AGENTS-deploy.md` §3.3（等待语义早失败义务）+ `../requirements/add-deploy-wait-semantics/README.md` §三 row 1（本仓承接债）。
> 最后更新：2026-11-07

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 改动面为 deploy/deploy.sh（入口运行时）与 deploy/tests/entry-contract.test.sh；声明面静态检查 shell-syntax（bash -n deploy/deploy.sh deploy/tests/*.test.sh …）直接覆盖两文件语法面，单元套件兼作全仓回归锁（守卫脚本与 CLI 构建随分支树复跑）
  - layer: systest
    stance: not_needed
    reason: systest 载体面为 pytest skills/_shared/tests 与 skills/*/tests/*.test.sh，不触及 deploy/ 域（entry-contract 不在该 glob，其真机面由 e2e 演练内嵌执行）；本轮零 skills 层行为变化
  - layer: e2e
    stance: needed
    reason: 本轮改动入口运行时等待行为（job_run 等待谓词）；e2e 全动词演练内嵌 entry-contract 契约套件（AM_CONTRACT_GUARD 防递归），新增等待谓词场景组随套件在真机复验（桩离线面 + 真机环境双覆盖），Job 真实失败路径只有真机可证
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`（andops：unit+systest / cli：unit / e2e 恒项目一份）；本轮激活 unit（andops + cli）与 e2e，systest 显式豁免（以表态段为准，`norms/AGENTS-test.md` §1.3）。

## 二、场景矩阵（契约套件离线组 + 声明面静态检查）

等待谓词契约组（`deploy/tests/entry-contract.test.sh` (7)，假 kubectl 桩、离线确定性）：

| 场景 | 方式 | 期望（代理判定面） | 对应需求 | 对应设计 |
|------|------|-------------------|---------|---------|
| (7-a) 失败早返回 | 桩首查即 `Failed=BackoffLimitExceeded`，`test --layer unit --app cli` 全链进 job_run | stderr 含 `Job <名> Failed (reason=…)`；调用留痕含轮询 `get job`、不含 `wait`、含 `logs` 转储 | R-1 / R-2 | D2 / D4-a |
| (7-b) 空 conditions 继续等待 | 桩首查空 conditions、次查起 `Complete` | stderr 无 `reason=`、无超时提示；`logs` 未被调用（新旧实现皆绿的回归守卫） | R-1 | D4-b |
| (7-c) 超时兜底 | 桩恒进行态 + `ANDOPS_JOB_WAIT_BUDGET=2` 注入短预算 | stderr 含超时提示；调用留痕含轮询 `get job`、不含 `wait`、含 `logs` 转储 | R-3 | D3 / D4-c |
| (5) 矩阵回归 | 既有 recycle 五场景 + json 读面 24 断言 | 全绿（桩面不受本改影响） | R-4 | 回归锁 |

**代理判定面说明**：桩即时应答、无真实时长可测，`job_run` 内部 rc 不可直接观测；rc 判定经两个代理面映射——① stderr 标记（`reason=` / 超时提示仅由新谓词失败路径输出）；② kubectl 调用留痕（轮询 GET vs 长 timeout wait 的出口形态）。三场景桩数据形态出处见测试文件桩注释（batch/v1 Job `status.conditions` type/reason 字段）。

配套场景：`bash -n deploy/deploy.sh deploy/tests/*.test.sh …`（声明面 shell-syntax）rc=0；真机面由 e2e 演练内嵌契约套件补足桩外部效度（qualify 阶段执行）。

## 三、TDD 红→绿留痕

- **红态采集（2026-11-07，谓词实现前）**：`entry-contract.test: pass=28 fail=8 skip=5`——(7-a) 4 红 / (7-c) 4 红 / (7-b) 4 绿 / (5) 矩阵 24 绿不动（基线 24/0/5）。红因：现行 `job_run` 等待段（deploy.sh:556-561）在桩面 `wait --for=condition=complete` 即返 rc0 → 场景 a/c 的 `reason=` 输出、轮询 GET、超时提示、logs 转储断言全部落空，且 `wait` 在调用留痕中被检出（正中 §3.3「超时作唯一失败出口」违例形态）。
- **过程勘误（测试基建，不改断言语义）**：`run_test_unit` 初版以 `"$@"` 直传 `VAR=value` 附加赋值——bash 不把展开结果识别为赋值前缀，场景 c 入口未启动（`command not found` rc=127）产生一条假 PASS；修正为经 `env` 中转后，上表红态才真实成立。
- **绿态复跑（2026-11-07，谓词实现后）**：`entry-contract.test: pass=36 fail=0 skip=5`——(7) 组 12 断言全绿（红→绿翻转）、(5) 矩阵 24 断言全绿、真机段 5 SKIP（本机无 kubectl，执行条件缺失非契约失败）；`bash -n deploy/deploy.sh` 通过。离线满绿基准 = 24 + 12 = 36。

## 四、计划 → 证据映射

| 计划场景（§二） | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| (7) 等待谓词契约组 | `deploy/tests/entry-contract.test.sh` (7-a/b/c) 离线断言 | apply 阶段执行（红→绿留痕 §三） |
| (5) 矩阵回归 | 同套件 (5-a…i) | apply 阶段执行（全绿） |
| unit 回归锁 | unit 证据 `latest/unit/andops`、`latest/unit/cli` | qualify 执行 |
| shell-syntax（声明面静态检查） | `latest/checks/shell-syntax.json` | qualify 执行 |
| e2e 真机内嵌契约（含 (7) 组真机复验） | e2e 证据 `latest/e2e/` | qualify 执行 |
