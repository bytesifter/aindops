# 迭代需求：add-async-test-verbs

- 分支：feature/add-async-test-verbs
- 批次：2026.11.07

> 本迭代为测试动词异步化：入口新增 `test --async`（提交即返确定性句柄 + 认领）/ `wait`（burst 式等待 + 事件脉搏）/ `test --collect`（收证 + 认领移除）三动词形态，`recycle` 顺带一次性域 GC；配套立法 `norms/AGENTS-deploy.md` §三 动词表 + §3.1 test 豁免面退役。动机与量化证据（48 个自造轮询脚本、sleep 轮询累计 476min、单机 1809min 阻塞）见 openspec change `add-async-test-verbs` 的 proposal.md（Why）。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `add-async-test-verbs` 引用本文档。
> 最后更新：2026-11-08

## 需求清单

| # | 需求 |
|---|------|
| R-1 | 异步提交动词（`test --async`） |
| R-2 | burst 等待动词（`wait`） |
| R-3 | 等待期跨缝可观测 |
| R-4 | 收证与回收闭环（`test --collect` + recycle GC） |
| R-5 | 规范立法与默认值 |
| R-6 | 契约测试（TDD 先行） |
| R-7 | 同步路径零扰动 |
| R-8 | 迭代目录批次改「受理日」日粒度（adjust-iteration-batch-granularity 同分支承载） |

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | 高 | 驱动链路被同步阻塞卡死的直接出口：提交即返解除会话长占（业务影响：48 个自造轮询脚本的根源） |
| R-2 | 高 | 等待解耦的另一半：无 burst 等待则提交即返后的消费方无判定入口（验证成本 x 风险：句柄与 rc 词汇是并发正确性的门面） |
| R-3 | 高 | §3.1 全静默禁令的义务回归面：无脉搏与心跳则异步等待期重新沦为盲区 |
| R-4 | 高 | 一次性域用后即清（§五）与认领锚闭环：无收证与 GC 则异步域裸奔积累 |
| R-5 | 高 | 立法与默认值是动词族的契约面：无立法则下游消费无权威依据（§六.5 默认值分离） |
| R-6 | 高 | TDD 先行纪律：契约组红态是四个实现任务的验收标尺 |
| R-7 | 高 | 零扰动是无 BREAKING 声明的实证义务：同步路径回归红即推翻 proposal 承诺 |
| R-8 | 中 | 布局收敛非行为变更：受理日与受理月同为受理时刻快照（不随时长漂移）；月内多迭代时序不可读 + 同月同名目录展示消歧缺失（adjust proposal Why）；prose 级 + 2 正则 + 1 shell 快路径，代价已知且小 |

## 判据摘要

- R-1：句柄 `andops-<layer>-<unit>-<fp8>`（fp 与 fingerprint 实现一致）；提交即返（无等待段调用）；ns 内重名显式报错、[禁止] 同名替换；`/out` 一次性域嵌套 ns（`tmp/andops/<ns>/<job>`）；提交成功后写认领行（`latest/<layer>/<unit>/.handle` 集合锚，孤儿清扫判定面）；提交前清扫「终态且无认领行」孤儿域（幂等）。判据：design.md D1/D6 + 契约 (9) 组全绿
- R-2：rc 词汇 0/1/2/3（complete / failed 含 reason / timeout / burst 尽仍在跑=节拍非错误）；判定权威 = Job conditions（§3.3，事件不当判定）；观测中断不早失败（续报至 `--timeout`）；`--json` stdout 单对象、脉搏只在 stderr；ns 归属经 `--branch` 派生校验。判据：design.md D2 + 契约 (10) 组全绿
- R-3：事件脉搏按 B2 形态（ns 全量 + 客户端前缀过滤，spike 已钉死）回放去重；空闲合成心跳（纯事件回显静默违反 §3.1 全静默禁令）；中断心跳诚实续报。判据：design.md D3/D4/D5 + spike 文档 + 契约 (10-b)(10-c)(10-d) 全绿
- R-4：collect：终态确认 → 证据落 `latest/<layer>/<unit>/` → 移除认领锚本句柄行 → 一次性域用后即清（防重收由域已清承担）；句柄格式与 ns 归属校验拒绝；recycle：`ns` 确认删除后连带清 `tmp/andops/<ns>/`、未确认删除[禁止]清。判据：design.md D6/D8 + 契约 (11) 组全绿
- R-5：`norms/AGENTS-deploy.md` §三 动词表三新条目 + recycle GC 语义 + §3.1 test 豁免面退役（异步等待期脉搏即心跳）；`norms/agents-defaults.yaml` 增 `deploy.pulse_interval` / `deploy.burst_wait`（规范只引用不写死，§六.5）；`deploy/README.md` 动词表同步。判据：5.1/5.2/5.3 各自验证项
- R-6：`deploy/tests/entry-contract.test.sh` 新增 (8)-(11) 场景组（假 kubectl 桩离线确定性，桩数据形态出处注释照旧——conditions jsonpath / events custom-columns 五列 / apply 体捕获）；红名单留痕入本文档「实施前置与红名单」与测试计划
- R-7：既有同步 `test`（含 e2e 演练）、`job_run` 外部契约、既有消费方行为不变；既有契约组 (1)-(6) 全绿回归。判据：契约套件全量回归零 fail
- R-8：批次段为受理日 `\d{4}\.\d{2}\.\d{2}`（本目录前缀 `2026.11.07` 即受理时刻快照——spike 执行日受理；工件内「最后更新 2026-11-08」为验证时刻，受理与验证两口径并存不冲突）；`iter_dir()` 日粒度识别 + 页脚确认 + 页脚不符 fail-closed + 缺迭代目录回落根路径报缺；引擎两正则（`_ITER_RE` 批次组 / `RE_FOOTER_BATCH`）同步收紧；新布局月粒度目录零采纳、无迁移规则。判据：adjust change design D1-D4 + 契约 (6d)/(6i) 组全绿 + 引擎与模板 pytest（unit/andops 307 项全量，含 `test_dev_notes_templates.py` / `test_worktree_merge_check.py`）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（skill 侧驱动形态改造与目标项目采纳均已声明范围外，各项目自行承接；本迭代契约纯增量） | 否 | 无 |

## 非目标

- skill 侧驱动形态改造（`skills/and-feature-qualify/references/verify-standards.md` 的 burst 循环）——下游另立 change。
- myagent 等目标项目对异步动词的采纳——各项目自行承接。
- e2e 演练异步化——保持同步（整项目一份语义不变）。
- 同步 `job_run` 行为改造——在途 change `fix-deploy-wait-predicate` 已认领（等待谓词轮询化），本 change 只拆内部函数复用底座（D8），实施以彼分支先准入为前置。
- 事件驱动 / watch 作为等待机制——§3.3 非目标，D3 明确弃用（事件是保留日志，轮询回放可补断连缺口）。

## 实施前置与红名单

- **合并顺序依赖**：`fix-deploy-wait-predicate` 先准入并 master，本 change rebase 取齐 `job_run` 区域（两 change 均触该区域）；底座拆分以其分支实现为基底。
- **红名单（2026-11-08 实测，基线 pass=37 fail=0 之上新增 (8)-(11) 组）**：合计 92 断言，红 39 / 绿守卫 16。(8) 组红 9（job_submit/job_poll 不存在）；(9) 组红 7（`--async` 形态不存在，未知参数 die；含「提交写认领行」断言）；(10) 组红 16（`wait` 动词不存在；(10-b) stdout 零进度红因 usage 文本污染 stdout，实现后转绿）；(11) 组红 7（`--collect` 形态与 recycle GC 段不存在）。绿 16 = 「新旧皆绿」守卫 14 + 巧合绿 2（(10-a)/(10-c) 的 rc=2 期望恰被未知动词 usage 退出命中——各由一条「stderr 含超时提示」红断言门控，实现后四条齐绿）。红→绿随实现任务 1.2/2.2/3.2/4.2 完成。

## 引用关系

- 技术方案：本迭代目录 `design.md`（决策摘要，沉淀 change design D1-D9）；测试计划：本迭代目录 `test-plan.md`（层表态与场景矩阵）；spike 结论：`dev-notes/analysis/add-async-test-verbs/pulse-selector-spike.md`。
- openspec change `add-async-test-verbs` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威：`norms/AGENTS-deploy.md` §三 / §3.1 / §3.3 / §四 / §五；三方案齐备与对齐判据：`norms/AGENTS-docs.md` §1.8。
