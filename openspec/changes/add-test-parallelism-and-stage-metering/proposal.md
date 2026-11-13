# Proposal：测试执行层内并行化与阶段计量（add-test-parallelism-and-stage-metering）

## Why

验证链墙钟长且不可归因：qualify 单轮约 30 分钟、admit 集成验证 unit→systest→e2e 三袋间隔 23/18 分钟，e2e 的 entry-contract 在共享机高负载下 >20 分钟/轮（`dev-notes/governance/20261109-143838/report.md`、`dev-notes/analysis/ai-native-practice/README.md` §7.1）。`add-async-test-verbs` 已落地的异步动词族只优化了**驱动侧**（提交/等待/收证分离、可观测），**执行侧**的串行原样保留：systest 单 Job 内 28 套件串行且与 unit 重复跑同一批 pytest、消费方驱动逐单位阻塞；同时规范对「层内并行」没有任何显式规则，其他项目（如 myagent 的 5 单位严格串行）无从遵循。且证据 `summary.json` 无耗时字段，30 分钟里谁占多少无人能回答——优化无从验证。

## What Changes

- **规范显式化并行逻辑**（`norms/AGENTS-deploy.md`，跨项目通用）：
  - 层内并行提交义务：`test --async` [必须] 对层内全部义务单位逐一提交；
  - 并行不变量条款：层内并行执行 [必须] 保持——单份证据判定只取本 Job 事实、计数口径与证据形状不变、失败聚合语义不变、证据寻址（层×单位×检查名）不变；机制不做约束（附括号示例）；
  - 多 systest 义务单位合法；载体未覆盖多单位时 [必须] fail-closed 拒绝（收编 myagent 既有防御行为）；
  - static 异步形态的身份段 = 检查名（`andops-static-<检查名>-<fp8>`），补 collect 静态收证与认领锚位置（`latest/checks/.handle`）；
  - wait 对「句柄 NotFound」显式拒绝（与观测中断区分），消除坏句柄烧满 `--timeout` 的语义张力。
- **入口 `deploy/deploy.sh` 合规与提效**：
  - 补齐 static `--async` 提交/收证全链路（规范既有形态，实现缺失且静默降级）；
  - systest 套件 Job 内 worker 并行 + 每套件 timeout 包裹（修掉「单套件卡死烧满 3600s」）；
  - systest 去除与 unit 重复的 pytest（`skills/_shared/tests` 322 例同树双跑），`derive_verdict` 改层感知（systest 判定走 rc.txt + suites.rc，不再过 junit 门）——修正内容放错层的替身边界违例（AGENTS-test.md §1.2）；
  - `job_poll` 失败分类拆分（NotFound ≠ 观测中断）；
  - `fingerprint` 单次调用内复用（现一次动词全仓哈希多次）。
- **阶段计量与自适应并行度闭环**（git 历史即账本，无新状态存储）：
  - `summary.json` 增 submit/terminal/collect 三点耗时与 `parallelism` 字段（本轮 worker 数 + 控制律输入摘要）；`suites.rc` 增套件时长列（解析器同轮同步改）；
  - 入口提交时从本 worktree 已提交证据历史自读自调 worker 数（控制律护栏：K 轮中位数、pending 异常轮剔除、N 钳位、收益递减下界、e2e 不入环）；缺省值进 `norms/agents-defaults.yaml`（可迭代默认值，§六.5）；
  - `qualify-report` 模板增「阶段耗时与目标」小节（建议自动，进化留痕）。
- **契约面同步**：`deploy/README.md` 动词表、`deploy/tests/entry-contract.test.sh` 场景组。
- **spike**：28 个 shell 套件并发安全逐套件审计（抽查显示 mktemp 隔离为主，预计小尾巴修 1-2 处）。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。行为归属：入口契约的跨项目规则正文收 `norms/AGENTS-deploy.md`（动词语义与并行不变量，唯一权威），项目实现行为落 `deploy/README.md`（契约落点）与 `deploy/deploy.sh`（机制骨架范本）。

## Impact

- `norms/AGENTS-deploy.md`（§三 动词契约 + 新并行不变量条款）、`norms/agents-defaults.yaml`（deploy 段新键：worker 数缺省等）；
- `deploy/deploy.sh`、`deploy/project.yaml`（test_units 声明不动）、`deploy/tests/entry-contract.test.sh`、`deploy/README.md`；
- `skills/_shared/templates/qualify-report.md`（报告结构权威，小节增补）与 `skills/and-feature-qualify/references/verify-standards.md` 指针核对；
- 消费方 skill（and-feature-qualify / and-feature-admit）零改动（异步动词族与聚合退出码语义原样）；
- 无 **BREAKING**：动词形状向后兼容；`suites.rc` 为归档原始件，格式变更随解析器同轮落地；既有证据（无耗时字段）按字段可选处理，门禁寻址不受影响。
