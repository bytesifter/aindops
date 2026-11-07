# Tasks：fix-deploy-wait-predicate

## 1. 等待谓词契约测试（TDD 先行）

- [x] 1.1 编写测试：`deploy/tests/entry-contract.test.sh` 新增等待谓词契约场景组（假 kubectl 桩 + 桩内调用序列记录，离线确定性；桩数据形态出处注释照旧），覆盖设计 D4 三场景——a 失败早返回（首查即 `Failed` 含 reason：断言 rc=1、输出含 Job 名与 `reason=`、调用序列走轮询 GET 而非长 timeout `wait`）、b 首查空 conditions 次查 `Complete`（断言 rc=0，空 conditions 继续等待）、c 恒进行态 + 测试缝注入短预算（断言预算到点 rc=1 且含超时提示）；验证：桩模式无 kubectl 环境可跑；场景 a / c 在现行实现上按预期红（红因：现行失败路径无 reason 输出、依赖 `wait --for=condition=complete --timeout=3600s` 阻塞段），场景 b 为新旧实现皆绿的回归守卫；红名单留痕入测试计划

## 2. 谓词实现（与组 1 配对）

- [x] 2.1 实现代码：`deploy/deploy.sh` `job_run` 等待段改轮询谓词（设计 D1 备选 C：`kubectl get -o jsonpath` 读 `status.conditions`，`Complete` 返回 0 / `Failed` 提前返回 1；D2 失败输出含对象与首要原因，reason 缺失输出 `reason=unknown`，保留 `kubectl logs --tail=50` 转储；D3 预算常量默认 3600 经 `ANDOPS_` 前缀测试缝可覆盖）；验证：组 1 场景 a / b / c 全绿
- [x] 2.2 集成回归：entry-contract 契约套件全量（既有五场景矩阵 + 新增组）离线运行全绿，真 kubectl 可达环境跑 (5r) 同批执行；验证：pass 零 fail，SKIP 仅限执行条件缺失场景；`bash -n deploy/deploy.sh` 语法检查通过

## 3. 文档与划账

> 本文档变更无需更新：`deploy/README.md` 契约面（动词表 / 退出码 / 证据形状）未承载等待内部实现，现行 L43「不以等待超时替代」与本 change 行为一致（文档影响分析豁免，`norms/AGENTS-docs.md` §三）。

- [x] 3.1 承接表划账：`dev-notes/requirements/add-deploy-wait-semantics/README.md` §三 表下追加划账注记（row 1 已由本 change 承接，附承接提交指向；设计 D5 只追加不改写）；验证：该文件 diff 仅追加行、原表行零改动
- [x] 3.2 元数据核对：`deploy/deploy.sh` 头部组件注释描述如含等待语义表述则同步措辞（不改契约面语义），`deploy/README.md` 元数据不动；验证：grep 确认入口头部与 README 无与新谓词矛盾的表述残留

## Workflow follow-up

- 按 qualify 流程走本 change 准出：三方案（requirements / proposals / test-plans）齐备、分层测试取证（unit / systest / e2e 表态与激活判据依 `norms/AGENTS-test.md` §1.3 / §3.1）。
- 准入收口（and-feature-admit）后承接表 row 1 最终划账确认；上游确认注记：技术方案层不存在（常规修正，`norms/AGENTS-project.md` §6.3 显式标注），愿景 / 架构无同步义务。
