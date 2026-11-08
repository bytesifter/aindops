# 迭代技术方案：add-async-test-verbs（测试动词异步化）

- 分支：feature/add-async-test-verbs
- 批次：2026.11.07

> 技术方案对齐迭代需求（本迭代目录 `requirements.md`），上游判据 = `norms/AGENTS-deploy.md` §三 / §3.1 / §3.3 / §四 / §五；落地载体 = openspec change `add-async-test-verbs` 与 `adjust-iteration-batch-granularity`（同分支双 change 承载，决策全文见各自 `design.md`），此处为决策摘要映射。
> 最后更新：2026-11-08

## 背景与约束

- 现行 `test` 动词经 `job_run` 提交 Job 后**同步等待终态**（`fix-deploy-wait-predicate` 已在途把等待谓词改为「任一终态早返回」，未并 master），驱动方必须挂长连接烧满测试墙钟；`/out` 一次性域为机器全局路径 `tmp/andops/<job>`（deploy.sh L517），无归属消歧。
- 约束：`norms/AGENTS-deploy.md` §3.1（长动作可观测、全静默禁令、test 豁免面）、§3.3（判定权威 = 真实终态、事件不当判定、观测中断语义）、§四（ns 派生与消歧规则）、§五（一次性域用后即清）；执行机薄基线（[禁止] 本地项目工具链，只能用目标机既有 kubectl 与 bash 内建）。

## 决策摘要

| 需求 | 决策 | 摘要 |
|------|------|------|
| R-1 | D1 / D6 | 句柄 = `andops-<layer>-<unit>-<fp8>`（fp 为**并发安全件**非消歧件，分支身份不进句柄——ns 已承载作用域，截断碰撞面是自造弱点）；一次性域嵌套 ns：`tmp/andops/<ns>/<job>`（继承 ns_derive 消歧）；提交即返（无等待段）+ ns 内重名显式报错（[禁止] 同名替换）+ 提交成功后写认领行 + 提交前孤儿域清扫 |
| R-2 | D2 | wait rc 词汇 0/1/2/3（complete / failed 含 reason / timeout / burst 尽=节拍非错误）；判定权威 = Job conditions（§3.3，事件只作脉搏与 reason 文本）；句柄不含 ns 段，ns 由 `--branch` 派生并校验归属；观测中断[禁止]早失败（续报至 `--timeout`）；`--json` stdout 单对象、脉搏只在 stderr |
| R-3 | D3 / D4 / D5 | 脉冲源 = 轮询事件回放（k8s events 是保留日志，断连缺口重连首轮补齐），watch 被否（流式断连即丢 + 变回长连接）；空闲合成心跳（防纯事件回显静默违 §3.1）+ 中断诚实上报；双腿形态 **B2 = ns 全量拉取 + 客户端前缀过滤（`<job>-` 尾连字符）**——组 0 spike 真机钉死（单腿丢 5/7 事件；field-selector 无前缀通配，B2 恒 2 次往返） |
| R-4 | D6 / D8 | **认领锚 `.handle` = 逐行句柄集合**：提交成功后写入（清扫判定面）、collect 收证后移除、防重收由域已清承担——提交时写入使并发清扫竞态闭合（旧「单值锚 + collect 时写」存在 [终态→后继提交清扫→collect 扑空] 窗口，已弃）；collect 五步：校验→终态确认→收证→移除认领行→清域；recycle ns 确认删除后连带 GC `tmp/andops/<ns>/` |
| R-5 | D7 | `norms/AGENTS-deploy.md` §三 动词表三新条目（`--async` / `wait` / `--collect`）+ recycle GC 语义 + §3.1 test 豁免面退役；`norms/agents-defaults.yaml` 增 `deploy.pulse_interval` / `deploy.burst_wait`（规范只引用不写死，§六.5）；`deploy/README.md` 动词表同步 |
| R-6 | D9 | 契约测试四组离线桩场景（(8)-(11)，假 kubectl 桩 + 调用序列留痕 + apply 体捕获 + 事件 custom-columns 五列档位，桩数据形态出处注释照旧）；红名单与场景矩阵见测试计划 |
| R-7 | D8 | `job_run` 拆三段（`job_submit` / `job_poll` / `job_pulse`），同步形态改组合、行为与谓词 change 后等价（先准入者为准），异步动词族消费同一底座 |
| R-8 | adjust D1-D6 | 迭代目录批次改「受理日」日粒度（`\d{4}\.\d{2}\.\d{2}`，受理时刻快照不随时长漂移，仍由人建目录时写入）：两正则精确收紧（`_ITER_RE` / `RE_FOOTER_BATCH`，D2）+ `iter_dir()` shell 快路径同步识别（D3）+ 存量边界条款「月粒度零采纳无迁移」（D4）+ 契约套件补 `iter_dir` 最小场景组 (6d)/(6i)（D5）；本 change 与异步 change 同迭代三件套承载——本文件与 requirements 的 R-8 / D 增行即 D6 落实，admit 两 change 一并归档。决策全文见 `openspec/changes/adjust-iteration-batch-granularity/design.md` |

## 关键取舍

- **句柄不带分支段**（D1）：选 ns 承载分支作用域 + fp8 并发安全件；放弃「句柄含 branch24 截断段」——截断碰撞面（前缀 24 重叠 × 同指纹）是自造弱点，且名字膨胀使 unit 预算从 39 字符缩到 14。代价：句柄单看不含分支身份，ns 归属校验须依赖 `--branch` 派生。
- **轮询事件回放弃 watch**（D3）：选「保留日志 + 每轮全量拉取 + 时间戳去重」，断连缺口重连首轮补齐、客户端死掉零损失；放弃 watch 流式——断连即丢且把 wait 变回长连接形态，与 burst 短连接驱动模式（抖动免疫）相抵触。代价：每轮一次全量事件拉取（ns 作用域事件量小，可接受）。
- **双腿选择器 B2 形态**（D5）：选「ns 全量事件拉取 + 客户端前缀过滤」，恒 2 次 kubectl 往返；放弃 Job 级 field-selector 单腿（丢 Pod 级 Pulling/Pulled/Started 5/7 事件）与「逐 Pod field-selector」（N+1 次往返）。代价：客户端过滤（ns 内事件量小，成本可忽略）。
- **认领行提交时写入**（D6）：选「apply 成功后追加 `.handle` 行」，并发清扫竞态闭合（并发 waiter 的域不会在终态后、collect 前被后继提交误清）；放弃「单值锚 + collect 时写」——存在 [终态 → 后继提交清扫 → collect 扑空] 窗口。代价：认领行残留无害且有限，不设主动修剪。
- **受理日批次而非完成日回写**（adjust D1）：受理日 = 人建目录时刻快照，入口 / 门禁照旧 [禁止] 自造；放弃「按完成日回写」——完成时刻事后才能确定，违背受理时刻语义且门禁无法自造。代价：受理日与工件内验证日期可不同日（本迭代即 11.07 受理 / 11.08 验证），两口径各自独立。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（skill 侧 burst 循环改造另立下游 change；目标项目采纳各自承接） | 否 | 无 |

## 关键实现约束（实现轮必读）

- **`AM_LIB_ONLY` 早退模式是测试规格的一部分**：契约 (8) 组以 `AM_LIB_ONLY=1 source` 直测底座函数，入口参数解析前遇此变量即早退（不触发 VERB 分发）——实现任务 1.2 落地。
- **认领锚时序**：提交路径 = 清扫（幂等、预算内）→ 装配 + apply → 成功后追加认领行 → stdout 句柄；认领行 [必须] 在 apply 成功后写入（失败提交不留认领）。
- **与 `fix-deploy-wait-predicate` 的合并界面**：两 change 同触 `job_run` 区域与桩变量（`RC_JOB_COND_MODE` / `RC_JOB_SEQ` / `RC_JOB_REASON` 同名）——rebase 时桩 case 分支按档位名人工合并，底座拆分以彼分支实现为基底。
- **测试缝**：`ANDOPS_PULSE_INTERVAL`（wait 轮询节拍）与 `ANDOPS_JOB_WAIT_BUDGET`（同步底座预算，谓词 change 已引入）仅测试注入，注释标明、不入 README 契约面。

## 影响面

- 文件清单：`deploy/deploy.sh`（底座拆分 + 三动词形态 + recycle GC）、`deploy/tests/entry-contract.test.sh`（新增 (8)-(11) 场景组与桩扩展）、`norms/AGENTS-deploy.md`（立法，已完成 5.1）、`norms/agents-defaults.yaml`（两新键）、`deploy/README.md`（动词表同步）。
- adjust-iteration-batch-granularity 影响面（同分支承载）：`skills/_shared/dev_notes_layout.py` / `skills/_shared/worktree_merge_check.py`（两正则日粒度）、契约套件 (6d)/(6i) 组、三份 dev-notes 模板与 qualify-report 模板骨架批次段、`norms/AGENTS-docs.md` / `AGENTS-test.md` / `AGENTS-glossary.md` / `agents-defaults.yaml` 措辞、`dev-notes/README.md` / `openspec/config.yaml` 同步、两 pytest 测试文件断言同步。
- 零新增依赖（bash 内建 + sleep + kubectl 自带 jsonpath / custom-columns，无 jq），执行机薄基线约束不受影响。
- 无 BREAKING：异步动词为纯增量，同步 `test` / e2e 演练 / 既有消费方零扰动；一次性域新路径仅异步路径使用（同步路径现状保持）。
- 合并顺序依赖：`fix-deploy-wait-predicate` 先准入并 master，本 change rebase 取齐后实施（proposal Impact 声明）。
