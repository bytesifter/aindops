# 迭代技术方案：add-async-test-verbs（测试动词异步化）

技术方案对齐迭代需求（`../requirements/add-async-test-verbs/README.md`），上游判据 = `norms/AGENTS-deploy.md` §三 / §3.1 / §3.3 / §四 / §五；落地载体 = openspec change `add-async-test-verbs`（决策全文见其 `design.md`），此处为决策摘要映射。
最后更新：2026-11-08

## 决策摘要（R 项 → 技术决策）

| 需求 | 决策 | 摘要 |
|------|------|------|
| R-1 | D1 / D6 | 句柄 = `andops-<layer>-<unit>-<fp8>`（fp 为**并发安全件**非消歧件，分支身份不进句柄——ns 已承载作用域，截断碰撞面是自造弱点）；一次性域嵌套 ns：`tmp/andops/<ns>/<job>`（继承 ns_derive 消歧）；提交即返（无等待段）+ ns 内重名显式报错（[禁止] 同名替换）+ 提交成功后写认领行 + 提交前孤儿域清扫 |
| R-2 | D2 | wait rc 词汇 0/1/2/3（complete / failed 含 reason / timeout / burst 尽=节拍非错误）；判定权威 = Job conditions（§3.3，事件只作脉搏与 reason 文本）；句柄不含 ns 段，ns 由 `--branch` 派生并校验归属；观测中断[禁止]早失败（续报至 `--timeout`）；`--json` stdout 单对象、脉搏只在 stderr |
| R-3 | D3 / D4 / D5 | 脉冲源 = 轮询事件回放（k8s events 是保留日志，断连缺口重连首轮补齐），watch 被否（流式断连即丢 + 变回长连接）；空闲合成心跳（防纯事件回显静默违 §3.1）+ 中断诚实上报；双腿形态 **B2 = ns 全量拉取 + 客户端前缀过滤（`<job>-` 尾连字符）**——组 0 spike 真机钉死（单腿丢 5/7 事件；field-selector 无前缀通配，B2 恒 2 次往返） |
| R-4 | D6 / D8 | **认领锚 `.handle` = 逐行句柄集合**：提交成功后写入（清扫判定面）、collect 收证后移除、防重收由域已清承担——提交时写入使并发清扫竞态闭合（旧「单值锚 + collect 时写」存在 [终态→后继提交清扫→collect 扑空] 窗口，已弃）；collect 五步：校验→终态确认→收证→移除认领行→清域；recycle ns 确认删除后连带 GC `tmp/andops/<ns>/` |
| R-5 | D7 | `norms/AGENTS-deploy.md` §三 动词表三新条目（`--async` / `wait` / `--collect`）+ recycle GC 语义 + §3.1 test 豁免面退役；`norms/agents-defaults.yaml` 增 `deploy.pulse_interval` / `deploy.burst_wait`（规范只引用不写死，§六.5）；`deploy/README.md` 动词表同步 |
| R-6 | D9 | 契约测试四组离线桩场景（(8)-(11)，假 kubectl 桩 + 调用序列留痕 + apply 体捕获 + 事件 custom-columns 五列档位，桩数据形态出处注释照旧）；红名单与场景矩阵见测试计划 |
| R-7 | D8 | `job_run` 拆三段（`job_submit` / `job_poll` / `job_pulse`），同步形态改组合、行为与谓词 change 后等价（先准入者为准），异步动词族消费同一底座 |

## 关键实现约束（实现轮必读）

- **`AM_LIB_ONLY` 早退模式是测试规格的一部分**：契约 (8) 组以 `AM_LIB_ONLY=1 source` 直测底座函数，入口参数解析前遇此变量即早退（不触发 VERB 分发）——实现任务 1.2 落地。
- **认领锚时序**：提交路径 = 清扫（幂等、预算内）→ 装配 + apply → 成功后追加认领行 → stdout 句柄；认领行 [必须] 在 apply 成功后写入（失败提交不留认领）。
- **与 `fix-deploy-wait-predicate` 的合并界面**：两 change 同触 `job_run` 区域与桩变量（`RC_JOB_COND_MODE` / `RC_JOB_SEQ` / `RC_JOB_REASON` 同名）——rebase 时桩 case 分支按档位名人工合并，底座拆分以彼分支实现为基底。
- **测试缝**：`ANDOPS_PULSE_INTERVAL`（wait 轮询节拍）与 `ANDOPS_JOB_WAIT_BUDGET`（同步底座预算，谓词 change 已引入）仅测试注入，注释标明、不入 README 契约面。

## 影响面

- 文件清单：`deploy/deploy.sh`（底座拆分 + 三动词形态 + recycle GC）、`deploy/tests/entry-contract.test.sh`（新增 (8)-(11) 场景组与桩扩展）、`norms/AGENTS-deploy.md`（立法，已完成 5.1）、`norms/agents-defaults.yaml`（两新键）、`deploy/README.md`（动词表同步）。
- 零新增依赖（bash 内建 + sleep + kubectl 自带 jsonpath / custom-columns，无 jq），执行机薄基线约束不受影响。
- 无 BREAKING：异步动词为纯增量，同步 `test` / e2e 演练 / 既有消费方零扰动；一次性域新路径仅异步路径使用（同步路径现状保持）。
- 合并顺序依赖：`fix-deploy-wait-predicate` 先准入并 master，本 change rebase 取齐后实施（proposal Impact 声明）。
