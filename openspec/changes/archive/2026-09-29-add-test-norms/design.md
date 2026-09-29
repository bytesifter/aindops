# Design

## Context

现状与动机见 proposal.md「Why」。设计所需的事实基线：

- 测试条文现状分布：`AGENTS-code.md` §1.5（3 条规则）+ §3 各语言小节、`AGENTS-project.md` §6.1（TDD）+ §6.2（质量门禁）、`AGENTS-openspec.md`（4 处引用 project）
- 愿景 `process-vision.md` §三承诺「验证分层：本地单测 / 系统内接口测试 / 端到端测试，便宜的检查在本地、贵的在远程」
- 体系元规则：§六.7「主题单一权威」（同一主题规则正文仅唯一权威文件）、§六.10「引用化原则」（官方/开源标准正文一行引用 + 链接，团队增量写全）
- 行业术语（已核实）：IEEE 829 测试文档标准含 Test Plan；ISO 29119 定义 test levels（组件/集成/系统/验收）与 test plan/strategy
- 约束：不改 skill 逻辑、不改 openspec 流程、不改细化链（§6.3，双层文档产物链属后续 change）、不改需求文档类型与验收标准归属

## Goals / Non-Goals

**Goals:**
- 测试主题收拢到唯一权威源 `AGENTS-test.md`，消除 3 处散落
- 落地三层测试定义（单元/系统内/端到端）与 `tests/` 分层目录，对齐愿景「验证分层」
- 引入测试计划（Test Plan）文档类型与 `docs/testing/` 落点，引用 IEEE 829 / ISO 29119 权威源
- 被收拢处改为指针引用，保持引用面零破坏

**Non-Goals:**
- 不重画细化链（§6.3 双层文档产物链重构是独立 change，本 change 不动）
- 不定义需求文档类型/验收标准归属（归需求文档，不归测试规范）
- 不修改 openspec 流程、skill 逻辑、`openspec/config.yaml`
- 不新增/修改行为 spec（skip_specs）
- 不做存量项目测试目录的强制迁移（渐进式）

## Decisions

### D1 新建 `AGENTS-test.md` 归程序项目层

测试是程序项目的产物/过程主题，与 code（代码质量）、docs（文档）并列。放程序项目层，进 `AGENTS.md` §二 层归属表。

**备选**：并入 `AGENTS-code.md`（测试是代码子域）——否决：测试不只是测试代码（还有分层、目录、测试计划文档），code 装不下；且收拢意图就是独立权威源，并入 code 仍是"子域"而非"主题"。

### D2 AGENTS-test.md 五段结构

```markdown
# AGENTS-test.md 测试规范
## 一、测试分层
   单元测试 / 系统内测试 / 端到端测试:职责、目录、运行时机、成本
## 二、测试目录
   tests/unit/  tests/integration/  tests/e2e/ 结构(layout.test 引用)
## 三、测试计划(Test Plan)
   文档类型、docs/testing/<topic>/ 落点、结构要点(IEEE 829 引用)
## 四、测试过程
   TDD 原则(原 project §6.1)、质量门禁(原 project §6.2)
## 五、语言专项
   各语言测试框架约定(原 code §3 对应小节)
```

**分层映射**（ISO 29119 test levels 收敛为三层，对齐愿景）：

| 层 | 目录 | 职责 | 运行时机 | 成本 |
|----|------|------|---------|------|
| 单元测试 | `tests/unit/` | 组件/函数/类 | 开发时即时 | 便宜/本地 |
| 系统内测试 | `tests/integration/` | 跨组件/接口/服务 | 构建/CI | 中等 |
| 端到端测试 | `tests/e2e/` | 全链路/用户场景 | 发布前 | 贵/按需 |

### D3 测试规则收拢方式：正文迁移 + 指针引用

- `AGENTS-project.md` §6.1（TDD）/§6.2（质量门禁）：规则正文移入 `AGENTS-test.md` §四，原处改为一句指针（"测试过程规则见 `./norms/AGENTS-test.md` §四"）
- `AGENTS-code.md` §1.5（测试）/§3 各语言测试约定：移入 `AGENTS-test.md` §五，原处改指针
- `AGENTS-openspec.md` 钩子表引用：`./norms/AGENTS-project.md` §6.1/§6.2 → `./norms/AGENTS-test.md` §四
- 遵守 §六.7：规则正文只在 `AGENTS-test.md`，其余文件指针

**备选**：不迁移只加指针（新文件只写新增的分层）——否决：不迁移则测试正文仍散落 3 处，未达成收拢目标；且两处并存违反主题单一权威。

### D4 测试计划（Test Plan）引用化而非自造结构

`AGENTS-test.md` §三 不展开 IEEE 829 的 Test Plan 全部章节（避免复述官方），而是：

```
- 测试计划文档类型遵循 IEEE 829(引用)+ ISO 29119(引用):见链接
- 落点:docs/testing/<topic>/README.md(总览)+ 按需拆篇
- 团队增量:分层映射表(§二)+ 通过标准先于实现(愿景"方案互锁")
```

**理由**：§六.10 引用化原则——官方正文引用 + 链接，团队增量（分层、验收先于实现）写全。避免重蹈 §5.3 分支管理"复述官方"覆辙。

### D5 tests/ 目录分层进 agents-defaults.yaml

`layout.test`（或并入各语言 layout）新增分层结构：

```yaml
tests/
├── unit/         # 单元测试
├── integration/  # 系统内测试
└── e2e/          # 端到端测试
```

**备选**：`test/` 单目录不分层——否决：用户明确"程序结构里面也应该分开"，分层是本次核心诉求。

### D6 版本与层归属表

- `AGENTS.md` §二 程序项目层加一行：`AGENTS-test.md` | 测试规范（分层/目录/测试计划/过程） | 程序项目
- 版本：`AGENTS.md` 4.3 → 4.4、`AGENTS-project.md` 4.3 → 4.4、`AGENTS-code.md` 1.0 → 1.1、`AGENTS-openspec.md` 2.5 → 2.6、`AGENTS-test.md` 新建 v1.0

## Risks / Trade-offs

- **[风险] 收拢导致引用面失效** → 缓解：tasks 末尾全量 grep 验证无指向被迁移条文的旧引用；openspec 钩子表同步更新
- **[风险] 迁移时误删团队增量** → 缓解：tasks 按规则逐条核对保留清单（TDD 三条模式、质量门禁检查项、语言测试约定全量保留）
- **[风险] tests/ 分层打破存量项目结构** → 缓解：新项目遵循；存量项目允许渐进迁移，不强制一次性重排
- **[风险] Test Plan 引用化后 AI 执行缺细节** → 缓解：链接 + 团队增量（分层映射、通过标准先于实现）写全；测试计划结构要点给方向
- **[风险] 审计类 skill 对规范文件结构变化敏感** → 缓解：skill 运行时经根 AGENTS.md 定位抽取、不写死文件名/章节；§二 层表加行不影响抽取逻辑

## Migration Plan

纯规范文档变更：新建 `AGENTS-test.md` + 规则收拢（project/code/openspec 改指针）+ 层表加行 + layout 更新。落地验证：

1. `openspec validate --all` 全绿
2. 全量 grep：无指向被迁移条文的失效引用；`AGENTS-test.md` 内引用目标全部存在
3. `and-norm-audit` 对改动后体系抽查通过（八维度，重点 ③ 边界与重复 / ④ 内部一致性 / ⑥ 元数据）
4. 各文件版本号与「最后更新」更新

无部署、无回滚（git 可追溯）。

## Open Questions

无。
