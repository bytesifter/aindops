# Tasks：add-async-test-verbs

> 前置：实施在 `fix-deploy-wait-predicate` 准入并 master 之后 rebase 取齐 `job_run` 区域（proposal Impact 声明的合并顺序依赖）；底座拆分以其分支的实现为基底。

## 0. spike：事件脉搏双腿选择器（design D5 深水区先行）

- [x] 0.1 spike 真机验证：在 115 目标机对一个测试 Job 并行跑「Job 级精确 field-selector」与「Pod 名前缀双腿」两形态，记录各自抓到的事件谱（Job 级 Missing/Completed vs Pod 级 Pulling/Pulled/Started/BackOff），钉死选择器精确形态（前缀通配 vs Pod 显式列表）；结论落 `dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md`（含命令与输出留痕），并回填 design.md D5 结论注记；验证：analysis 文档含可复跑命令与两形态对照表，design D5 增补「已钉死」注记

## 1. 底座拆分：`job_run` 拆三段（TDD 配对，design D8）

- [x] 1.1 编写测试：`deploy/tests/entry-contract.test.sh` 新增底座场景组（假 kubectl 桩 + 调用序列记录，桩数据形态出处注释照旧）：a `job_submit` 提交即返（断言返回句柄且桩调用序列无等待段调用）、b `job_poll` conditions 四态判定（Complete→0 / Failed→1 含 reason / 空 conditions→进行态 / 无 conditions 键→进行态）；验证：桩模式离线可跑，场景在拆分前按预期红（红因：现行 `job_run` 提交与等待一体，无可独立调用的 submit/poll 函数），红名单留痕入测试计划
- [x] 1.2 实现代码：`deploy/deploy.sh` `job_run` 拆出 `job_submit`（装配+提交，返回句柄）与 `job_poll`（单次 conditions 判定），同步 `job_run` 改为两者组合、行为与谓词 change 后等价（先准入者为准）；验证：组 1 场景 a/b 全绿，既有等待谓词场景组回归不红（同步行为等价）

## 2. 异步提交：`test --async`（TDD 配对，design D1/D6）

- [x] 2.1 编写测试：契约场景组新增 `--async` 组：a 句柄格式断言（`andops-<layer>-<unit>-<fp8>`，fp 与 fingerprint 实现一致）、b `/out` 一次性域嵌套（断言 Job 清单 hostPath 为 `tmp/andops/<ns>/<job>`）、c 提交即返（断言 stdout 仅句柄一行、无 stderr 进度）、d ns 内重名提交失败显式报错（桩返回 AlreadyExists，断言非零退出含对象名）；验证：桩模式离线可跑，场景在实现前按预期红（红因：`verb_test` 无 `--async` 形态，未知参数即 die），红名单留痕入测试计划
- [x] 2.2 实现代码：`verb_test` 增 `--async` 形态（`job_submit` 消费 + 句柄输出）、`JOB_OUT` 改嵌套 `<ns>/<job>`（异步路径）、提交成功后写认领行（`latest/<layer>/<unit>/.handle` 追加）、提交前同 ns 终态且无认领行的孤儿域清扫（预算内幂等）；验证：组 2 场景 a–d 全绿

## 3. 等待动词：`wait`（TDD 配对，design D2/D3/D4）

- [x] 3.1 编写测试：契约场景组新增 `wait` 组：a rc 词汇四态（complete→0 / Failed 含 reason→1 / `--timeout` 用尽→2 / burst 到期仍在跑→3 且 `--json` 含 phase）、b 空闲合成心跳（桩零事件 + 测试缝短 `pulse_interval`，断言 stderr 心跳行周期出现、stdout 无进度）、c 观测中断不早失败（桩前 N 次查询报错，断言 stderr 中断续报、直到 `--timeout` 才 rc=2）、d 事件回放去重（桩事件列表两轮重叠，断言第二轮不重复转述旧事件）、e `--json` 面分离（stdout 单对象 JSON、脉搏只在 stderr）；验证：桩模式离线可跑，场景在实现前按预期红（红因：`wait` 动词不存在），红名单留痕入测试计划
- [x] 3.2 实现代码：新增 `verb_wait` 与 `job_pulse`（事件取数 + 时间戳去重 + 空闲/中断合成心跳，双腿选择器消费组 0 spike 结论）、`--max-wait`/`--timeout`/`--json` 参数面与 rc 词汇；验证：组 3 场景 a–e 全绿，`bash -n deploy/deploy.sh` 通过

## 4. 收证与回收：`test --collect` + recycle GC（TDD 配对，design D6/D8）

- [x] 4.1 编写测试：契约场景组新增 collect/GC 组：a collect 收证（桩终态 Job，断言证据落 `latest/`、认领行移除（`.handle` 集合锚预置后 collect 移除）、job 域已清）、b 句柄校验（非法格式 / 非 ns 归属拒绝）、c recycle 顺带 GC（断言删 ns 成功后 `tmp/andops/<ns>/` 消失、ns 删除失败时不动一次性域）、d 孤儿清扫认领面（认领行在则留、无则清、进行态必留）；验证：桩模式离线可跑，场景在实现前按预期红（红因：`--collect` 形态与 recycle GC 段不存在），红名单留痕入测试计划
- [x] 4.2 实现代码：`verb_test --collect --job <句柄>`（校验→终态确认→收证→移除认领行→清理）与 `recycle` 一次性域 GC（ns 确认删除后连带 `rm -rf`）；验证：组 4 场景 a–d 全绿

## 5. 规范立法与文档（design D7）

- [x] 5.1 立法 `norms/AGENTS-deploy.md`：§三 动词表增 `wait` 条目（含 rc 词汇）与 `test --async` / `--collect` 形态条目、§3.1 test 豁免面退役（异步等待期脉搏即心跳，长动作集合与豁免表述修订）；验证：文内 §锚引用一致（无悬空指针）、模态标记 `[必须]/[禁止]/[推荐]` 合规、与 §3.3 判定权威无强度冲突
- [x] 5.2 增默认值 `norms/agents-defaults.yaml`：`deploy.pulse_interval` / `deploy.burst_wait` 两键；验证：YAML 可解析、`deploy/deploy.sh` 经引用消费（grep 可见键名）、规范正文未写死数值（§六.5）
- [x] 5.3 同步 `deploy/README.md` 动词表：`test` 异步形态、`wait` 全条目（参数 / rc 词汇 / `--json` 形状 / 句柄命名）；验证：文档条目与入口实际参数面一致（对照 deploy.sh case 分支逐项核对）

## 6. 迭代三方案（AGENTS-docs.md §1.8 义务）

- [x] 6.1 建立 `dev-notes/requirements/add-async-test-verbs/`（需求清单 R 项，含承接关系——上游判据 AGENTS-deploy.md §3.1/§3.3/§四）；验证：R 项与 proposal Why/What Changes 对齐无缺
- [x] 6.2 建立 `dev-notes/proposals/add-async-test-verbs/`（决策摘要映射 D1–D9 对 design.md）；验证：D 项与 design.md Decisions 一一对应
- [x] 6.3 建立 `dev-notes/test-plans/add-async-test-verbs/`（场景矩阵，映射契约场景组 a–e 各组 + 红名单 + 真机批跑项）；验证：场景矩阵覆盖组 1–4 全部场景且标红绿态

## 7. 集成回归

- [ ] 7.1 契约套件全量离线回归：既有五场景矩阵 + 底座/async/wait/collect/GC 新增组一次全跑；验证：pass 零 fail，SKIP 仅限执行条件缺失场景；`bash -n deploy/deploy.sh` 通过
- [ ] 7.2 真机批跑（kubectl 可达环境，同批执行全场景组）；验证：与离线结果一致，事件脉搏双腿抓取谱符合组 0 spike 结论

## Workflow follow-up

- 准出（qualify）与准入（admit）按项目收口流程执行；准入顺序遵守 proposal 声明的合并顺序依赖——`fix-deploy-wait-predicate` 先并 master，本 change 取齐后准入。
- 实施完成、工件齐备后经 `/opsx-archive` 归档（归档不在本 tasks 勾选范围）。
