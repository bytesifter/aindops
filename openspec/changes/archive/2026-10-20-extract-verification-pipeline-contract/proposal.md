# Proposal

## Why

验证执行顺序目前有四个陈述点，产出三种行为：

- `norms/AGENTS-test.md` §4.3 要求 `[必须]` 单元测试先于构建，失败即停；
- `norms/AGENTS-deploy.md` §三 把同一条降为 `[推荐]`；
- `and-feature-qualify` 的步骤表是「步骤 6 build/up -> 步骤 7 测试（单元在构建前）」，同一张表自相矛盾；
- `and-feature-admit` 的集成验证是「build/up -> 再跑完整测试（含 unit）」。

两个真正执行顺序的 skill 都在构建之后才跑单元测试，与规范的 `[必须]` 相反。这不是文档口味问题，是准出 / 准入第一道闸的执行错误。

同时，`check_norms.py` 中「skills 不得硬编码 AGENTS 文件名」的旧守卫因「无规范条款」被挂起待裁决。本 change 按根 `AGENTS.md` §六.7 的「只可指针引用」给出裁决，并补上可解析的引用基准。

## What Changes

- 新增 `skills/_shared/references/verification-pipeline.md`：验证**执行顺序约束**的唯一权威。它只拥有偏序（`unit < build < up < systest < e2e`）、前置闭包、失败即停、证据产出点；层 / 义务 / 证据形状 / 动词 / 就绪 / 安全语义全部指针引用现规范，不复述。
- 重接 `and-feature-qualify`：验证步骤引用契约，unit 在当前 worktree 先跑（不等待目标机），删除自述的 build-before-unit 顺序；档位到步骤的映射留在本 skill。
- 重接 `and-feature-admit`：集成验证引用契约，删除 build/up -> test 的顺序自述；`delivery` / `unit-only` 档位映射留在本 skill。
- 修剪 `norms/AGENTS-test.md` §4.3：保留通用约束（unit 先于 build、失败即停、测试镜像 != 生产镜像、systest 跑构建产物），移除五步序列；移除 §1.2 与 §4.3 重复的「便宜在前」`[推荐]`。
- 修剪 `norms/AGENTS-deploy.md` §三：删除 `test --layer unit` 的 `[推荐] 构建前执行` 与 §4.3 指针；保留「unit 不依赖环境」与动词 / 退出码接口。
- 统一引用声明：引用规范的 skill 标准文件补「引用基准：AndOps 仓库根」；其中 5 个把「不依赖项目规范体系」改为「随 skill 分发；规范语义依赖 AndOps 规范体系（根相对引用），本文件只写编排」（措辞，不改行为）。
- 新增确定性检查：skill -> 规范引用可解析、锚点存在；qualify / admit 引用流水线契约；契约的步骤 / 关系覆盖 deploy 的 `test --layer` 层。
- 修正 `check_no_action_verbs.py` 的 docstring（收窄到实际 denylist）与 `check_norms.py` 的 `base_dir` 死参数（注明根相对 / 删除），不改变检查结果。
- 同步 `.opencode/skills/` 运行期副本（`and update`），并跑既有检查器。

**BREAKING**：无对外 API / 入口契约变更；仅 skill 内部执行顺序修正与规范归属调整。

## Capabilities

### New Capabilities

- 无。本 change 不引入 spec 级行为契约；按项目规则设置 `skip_specs: true`。

### Modified Capabilities

- 无。两个 skill 的 spec 目前是采用声明 + 指针，不承载执行顺序；顺序修正属于实现对齐，不改 spec 级要求。

## Impact

- `norms/AGENTS-test.md`、`norms/AGENTS-deploy.md`
- 新增 `skills/_shared/references/verification-pipeline.md`
- `skills/and-feature-qualify/SKILL.md`、`references/verify-standards.md`
- `skills/and-feature-admit/SKILL.md`、`references/integration-standards.md`
- 5 个 `skills/*/references/*-standards.md` 的头部引用声明（措辞，不改行为）
- 其余引用规范的 skill 文件补「引用基准：AndOps 仓库根」（至少 `discard-standards.md`、`base-definition.md`、`safety-redlines.md`）
- `skills/_shared/tests/`：新增 / 扩展引用与流水线检查器 + 单测
- `skills/_shared/tests/check_no_action_verbs.py`、`check_norms.py`：声明 / 死参数修正，不改检查结果
- `.opencode/skills/`：经 `and update` 同步
- 非目标：证据定义副本（2N+1 / `summary.json` 字段）、deploy 规范点名 skill、spec 第四份定义、清理流程副本；这些另立 change。
