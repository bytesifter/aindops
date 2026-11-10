# 迭代技术方案：fix-deploy-wait-predicate（等待谓词轮询化）

技术方案对齐迭代需求（`../requirements/fix-deploy-wait-predicate/README.md`），上游判据 = `norms/AGENTS-deploy.md` §3.3 + 承接表 row 1；落地载体 = openspec change `fix-deploy-wait-predicate`（决策全文见其 `design.md`），此处为决策摘要映射。

## 决策摘要（R 项 → 技术决策）

| 需求 | 决策 | 摘要 |
|------|------|------|
| R-1 | D1 | 等待机制 = 短周期轮询 `kubectl get job -o jsonpath` 读 `status.conditions`（3s 间隔 + bash 内建算术维护截止预算）；多条件 `wait --for` 为 AND 语义（互斥条件永不满足）、交替短 timeout wait 可读性与桩可测性差，均排除 |
| R-2 | D2 | 失败输出形态 = stderr 明示「失败对象 + 首要原因」（形如 `Job <名> Failed (reason=…)`）；缺 reason 字段输出 `reason=unknown` 仍 rc=1；保留 `kubectl logs --tail=50` 转储 |
| R-3 | D3 | 预算与可测缝 = 默认 3600s，允许 `ANDOPS_JOB_WAIT_BUDGET`（仅测试注入，注释标明、不入 README 契约面）覆盖短预算；到点 rc=1 超时退出为最后出口 |
| R-4 | D4 | 契约测试场景组 = entry-contract 假 kubectl 桩离线三场景——a 失败早返回 / b 空 conditions 继续等待（首查空不误判）/ c 超时兜底；桩数据形态出处注释纪律照旧 |
| R-5 | D5 | 承接表划账 = 表下追加注记不改写原行，附承接提交指向 |

## 影响面

- 文件清单：`deploy/deploy.sh`（`job_run` 等待段）、`deploy/tests/entry-contract.test.sh`（新增契约场景）、`dev-notes/requirements/add-deploy-wait-semantics/README.md`（划账注记）；不触及 `norms/` 与 `skills/`（无镜像同步义务），`deploy/` 声明面（`project.yaml` / `envs/`）不动。
- 零新增依赖（bash 内建算术 + sleep + kubectl 自带 jsonpath，无 jq），执行机薄基线约束不受影响；无 BREAKING——`test` 动词外部契约不变，无迁移对象（回滚 = 分支级 revert 单提交）。
