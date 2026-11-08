# 迭代需求：fix-deploy-wait-predicate（等待谓词任一终态早返回）

## 背景

`add-deploy-wait-semantics` 立法（`norms/AGENTS-deploy.md` §3.3 等待语义早失败义务）生效后，其承接表 row 1 登记的本仓欠条成为活违例：`deploy/deploy.sh` `job_run` 只等 `complete` 条件（`kubectl wait --for=condition=complete --timeout=3600s`），而测试 Job 配置 `backoffLimit: 0`（失败数秒即成终态 Failed）——失败事实早已可判定，动词却以烧满 3600s 超时为唯一失败出口，正中 §3.3 [禁止] 形态。代价真实持续：每轮 qualify 只要一个单元测试失败，最坏空等 2 小时墙钟才报错，验证管线直接受损（2026-11-07 盲区盘点 A1 项，唯一在产生实际代价的问题，故最先销账）。

## 需求清单（优先级 + 判据摘要）

| 编号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| R-1 | 等待谓词任一终态早返回：轮询 Job 真实终态条件，`Complete` 与 `Failed` 任一出现即终止等待 | 高 | 判定只认显式 `Complete` / `Failed` 条件（首查空 conditions 继续等待，Job 刚 apply 后未填充是真实边界）；成功 rc=0，失败提前 rc=1；不再以超时为失败主出口 |
| R-2 | 失败输出指明对象与首要原因：stderr 明示 Job 名与 condition reason（如 `BackoffLimitExceeded` / `DeadlineExceeded`） | 高 | conditions 缺 reason 字段时输出 `reason=unknown` 仍返回 1，[禁止] 退化为静默失败（§3.3 下限兑现）；既有 `kubectl logs --tail=50` 诊断转储保留 |
| R-3 | 预算缝与超时兜底：总预算维持 3600s（对齐 `activeDeadlineSeconds`），预算到点仍 rc=1 超时退出 | 高 | 允许经测试专用环境变量（`ANDOPS_` 前缀）注入短预算；生产契约面不记载该变量；「超时兜底仍为最后出口」语义保留且离线可测 |
| R-4 | 契约测试同步：`deploy/tests/entry-contract.test.sh` 随实现同步（承接表 row 1 明文义务） | 高 | 沿用假 kubectl 桩纪律新增离线场景——失败早返回 / 空条件继续等待 / 超时兜底；既有 json 读面矩阵回归锁不动 |
| R-5 | 承接划账只追加：承接表 row 1 划账注记追加不改写，附承接提交指向 | 高 | 原行内容不动，遵循仓内「只追加、不改写」勘误惯例；最终划账确认归准出 / 收口流程 |

## 下游承接项

无——本迭代为入口运行时内部等待行为的缺陷修复，`test` 动词外部契约不变（动词集合、退出码语义、证据形状均不动），无 BREAKING 派生；承接表 row 1 的 BREAKING 标注指上游立法产生的债务等级，随本迭代落地划账销账。
