# Design：fix-deploy-wait-predicate

## Context

现状（`deploy/deploy.sh` `job_run` 等待段，L556-561）：`kubectl wait --for=condition=complete --timeout=3600s` 失败（含 Job 已 Failed 与真超时两种情形）后，才落到 `kubectl wait --for=condition=failed --timeout=120s` → 打日志 → `return 1`。Job 侧事实：`backoffLimit: 0`（容器失败即 Job 终态 Failed，数秒可判）、`activeDeadlineSeconds: 3600`（到点自终止为 Failed/DeadlineExceeded）。

上游机制事实（2026-11 检索核实）：`kubectl wait` 的多条件 `--for` 于 2026-03 合入（kubernetes#136855），语义为 **AND**——「complete ∨ failed 任一即返回」无原生表达；上游 issue kubectl#1629 正是本场景，维护者认可的最接近解法是 bash 轮询。

约束（动机见 proposal.md Why）：`norms/AGENTS-deploy.md` §3.3 要求判定出自被等对象**真实终态**、早失败[必须]指明失败对象与首要原因、[禁止]超时作唯一失败出口；同时明文不要求事件驱动/watch 等特定机制、不设数值阈值（机制属实现侧自由度）。执行机薄基线：纯 bash + kubectl + coreutils，无 jq。契约测试落点：`deploy/tests/entry-contract.test.sh` 既有假 kubectl 桩模式（PATH 注入、离线确定性）。

## Goals / Non-Goals

**Goals:**

- 等待谓词「任一终态即返回」：`Complete` → rc=0；`Failed` → 提前 rc=1 并输出失败对象与首要原因；超时仅作兜底出口。
- 成功路径等待预算不变（3600s，与 `activeDeadlineSeconds` 对齐）。
- 契约断言离线可跑且绿（桩模式，无 kubectl 环境仍可验证谓词行为）。
- 零新增依赖（bash 内建算术 + sleep + kubectl 自带 jsonpath 输出）。

**Non-Goals:**

- 不引入 watch / 事件驱动机制（§3.3 非目标明文不要求）。
- 不改动词外部契约：动词集合、退出码语义、证据形状（`summary.json` / junit）均不动。
- 不改 Job 模板其余部分（`backoffLimit` / `activeDeadlineSeconds` / 容器定义原样）。
- 不动 §3.1 test 豁免面（等待期静默，承接 change 非目标明文「另议」，即盲区 D1）；不做目标项目 spec 降级（承接表 row 2，归目标仓，即盲区 D2）。

## Decisions

**D1 等待机制 = 短周期轮询 Job 真实终态条件**（读 `status.conditions[*].type`），备选逐一排除：

- 备选 A（否）：`kubectl wait --for=condition=complete --for=condition=failed`——上游多条件语义为 AND，两条件互斥永不满足，必烧满 timeout，比现状更糟。
- 备选 B（否）：交替短 timeout 的 `kubectl wait` 循环（上游维护者在 kubectl#1629 给出的示例形态）——可行，但每周期两次 watch 子进程、语义藏于 shell 技巧，可读性与桩可测性差。
- 备选 C（选）：轮询 `kubectl get job -o jsonpath` 读 conditions——每周期一次 GET，单一命令；`Complete` / `Failed` 判定与 reason 提取同构（`conditions[?(@.type=='Failed')].reason`）；无 jq 依赖；桩测试只需伪造一次 GET 输出，确定性最强。轮询间隔常量（3s，实现侧自由度）+ 以 `date +%s` 算术维护截止预算（bash 内建）。
- 谓词实现落点：`job_run` 内等待段抽为局部辅助函数（命名如 `job_wait_terminal`）；是否抽函数属实现细节，不强制。

**D2 失败输出形态**：提前失败时 stderr 明示「失败对象 + 首要原因」（形如 `Job <名> Failed (reason=BackoffLimitExceeded)`）并保留既有 `kubectl logs --tail=50` 诊断转储；conditions 缺 reason 字段时输出 `reason=unknown` 仍返回 1——字段缺失[禁止]退化为静默失败（§3.3「指明失败对象与首要原因」的下限兑现）。

**D3 预算与可测缝**：等待预算常量默认 3600（对齐 `activeDeadlineSeconds`），允许经测试专用环境变量（`ANDOPS_` 前缀，注释标明「仅测试注入」）覆盖；生产契约面（`deploy/README.md`）不记载该变量。预算到点仍 rc=1 超时退出——「超时兜底仍为最后出口」的语义保留，场景 c 依赖此缝离线可测。

**D4 契约测试场景组**（`entry-contract.test.sh` 新增，沿用假 kubectl 桩纪律，桩数据形态出处注释照旧）：

| 场景 | 桩行为 | 断言 |
|------|--------|------|
| a 失败早返回 | 首次 GET 即报 `Failed`（含 reason） | rc=1；输出含 Job 名与 reason；轮询未烧满预算（桩无 watch，天然秒级）；logs 转储被调用 |
| b 成功路径 + 首查空 | 首查返回空 conditions，次查起报 `Complete` | rc=0；**空 conditions 继续等待**（Job 刚 apply 后 conditions 未填充是真实边界，首查即误判为本场景守卫点） |
| c 超时兜底 | 恒报空/进行态；测试注入短预算 | 预算到点 rc=1，输出含超时提示 |

**D5 承接表划账 = 追加注记不改写**：`dev-notes/requirements/add-deploy-wait-semantics/README.md` §三 表下追加一条划账记录（row 1 已由本 change 承接，附承接提交指向），原行内容不动——遵循仓内「只追加、不改写」勘误惯例，承接口径以追加记录为准。

## Risks / Trade-offs

- [轮询 API 调用量上升（每 3s 一次 GET，长任务最多约 1200 次/小时）] → 单 Job 单 ns 量级对 apiserver 可忽略；间隔为常量可调，不影响契约。
- [首查空 conditions 误判为可判定失败] → 判定只认显式 `Complete` / `Failed` 条件，空一律继续等待；场景 b 为永久回归守卫。
- [桩与真实 jsonpath 输出形态漂移] → 沿用 entry-contract 现行「桩数据形态样例出处」注释纪律，桩输出与真实 `-o jsonpath` 同构。
- [jsonpath 老版本 kubectl 的引号/转义差异] → 表达式取最小面（`.status.conditions` 切片 + 等值过滤），不用高级特性；场景 a/b/c 覆盖空值与含值形态。
- [预算覆盖变量被生产误用] → 变量仅测试缝定位（注释 + 不入 README 契约面）；生产默认 3600 由场景 c 外的全部路径隐式验证。

## Migration Plan

入口为「被部署分支自带版本」：本 change 落地后由消费分支的入口自行生效，无存量对象迁移（等待谓词无派生物、无命名物化）。回滚 = 分支级 revert 单提交即恢复旧谓词。划账注记（D5）随本 change 提交入库；承接表 row 1 的最终划账确认归准出 / 收口流程（上层治理状态驱动，不设本 change 任务行）。
