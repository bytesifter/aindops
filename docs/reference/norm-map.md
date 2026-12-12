# 规范地图（规范体系资源清单）

## 1. 定位与读者

- **本文**：`norms/` 的**规范地图**——按主题列出权威文件、层、加载条件与消费方；契约族清单；缺口与规划；阅读路径。查表用，不叙事。
- **读者**：规范作者、skill 作者、维护者、项目接入者。
- **不覆盖**：层定义与**成员清单**只在根 [`../../AGENTS.md`](../../AGENTS.md) §二 维护（§六.1），本文不复制成员表；规则正文归各 `norms/` 文件；分发行为归 [`../../cli/README.md`](../../cli/README.md)。
- **口径**：一张表一行一个主题；「层」列取 §二 的层标签（`core` / `flow` / `team` / `取值面`）；「消费方」只记主要读者，不追全部调用点。
- **对拍**：本文与 §二 与 `norms/` 目录三方一致由 `../../skills/_shared/tests/check_norm_map.py` 守护。

## 2. 四层与基址

```text
core / flow / team ── AINDops 仓 ── 项目根 AGENTS.md 单源指针（[禁止] 复制进项目）
project            ── <项目>/norms/project/ ── 随项目走（aind update 不写）
取值面              ── norms/agents-defaults.yaml ── 各层读取，项目经声明面覆盖
```

层定义、偏离权与成员见 [`../../AGENTS.md`](../../AGENTS.md) §2.1 / §2.2 / §2.3；本节不复述。

## 3. 主题清单（规范正文）

| 主题 | 权威文件 | 层 | 加载条件 | 主要消费方 |
|---|---|---|---|---|
| 语言政策 | `./norms/core/AGENTS-writing.md` | core | 无条件（横切） | 全部产物；`check_norms` 语言检查 |
| 项目类型判定 | `./norms/core/AGENTS-project.md` | core | 无条件（横切） | 进入项目第一步；aind-project-audit |
| 名词索引 | `./norms/core/AGENTS-glossary.md` | core | 无条件（横切） | 术语查表 |
| 测试对象与分层 | `./norms/core/AGENTS-test.md` | core | 程序项目 | aind-feature-qualify / admit（证据）；aind-feature-assess |
| 文档类型与落点 | `./norms/core/AGENTS-docs.md` | core | 程序项目 | aind-project-audit；aind-feature-qualify（三件套） |
| skill 产物形态 | `./norms/core/AGENTS-skill.md` | core | 触发：开发 / 修改 `skills/` | aind-project-audit；check_skill_contracts |
| 规范写作判据 | `./norms/core/AGENTS-norm-authoring.md` | core | 触发：写 / 改 `AGENTS-*.md`，或裁决规范准入 | 规范作者；aind-project-audit |
| 项目审计（对象 / 谓词 / 树缺陷词族 / 矩阵 / 循环） | `./norms/core/AGENTS-audit.md` | core | 触发：审计作业（点名审计、审计 skill 开发、审计报告产出） | aind-project-audit |
| 工作台流程 | `./norms/flow/AGENTS-workbench.md` | flow | 触发：openspec 操作 | 全部 change 操作 |
| 部署域 | `./norms/flow/AGENTS-deploy.md` | flow | 触发：修改 `deploy/` / 收口链 | aind-feature-qualify / admit / tidy / discard；aind-machine-* |
| 工作项定级 | `./norms/flow/AGENTS-priority.md` | flow | 触发：登记 / 定级 / 排批次 | aind-workitem-register / grade / dispatch / close |
| 测试流程 | `./norms/flow/AGENTS-test-flow.md` | flow | 触发：迭代准出 / 测试计划 | aind-feature-qualify |
| 文档流程 | `./norms/flow/AGENTS-docs-flow.md` | flow | 触发：文档编写 / 变更映射 | aind-iteration-draft；aind-feature-qualify |
| 开发语言规范 | `./norms/team/AGENTS-code.md` | team | 程序项目 | 程序项目开发 |
| 语言默认：Go | `./norms/team/AGENTS-code-go.md` | team | 命中语言栈 | 程序项目开发 |
| 语言默认：Java | `./norms/team/AGENTS-code-java.md` | team | 命中语言栈 | 程序项目开发 |
| 语言默认：Python | `./norms/team/AGENTS-code-python.md` | team | 命中语言栈 | 程序项目开发 |
| 语言默认：Spring Cloud | `./norms/team/AGENTS-code-spring-cloud.md` | team | 命中语言栈 | 程序项目开发 |
| 语言默认：TypeScript | `./norms/team/AGENTS-code-ts.md` | team | 命中语言栈 | 程序项目开发 |
| 语言默认：Vue | `./norms/team/AGENTS-code-vue.md` | team | 命中语言栈 | 程序项目开发 |
| 测试栈约定 | `./norms/team/AGENTS-test-conventions.md` | team | 程序项目 | 程序项目测试 |
| 文档文风 | `./norms/team/AGENTS-docs-style.md` | team | 程序项目 | 项目文档 |
| 文风偏好 | `./norms/team/AGENTS-writing-style.md` | team | 无条件（横切） | 全部产物 |
| 技术文章 | `./norms/team/AGENTS-article.md` | team | 触发：`articles/` 产物 | aind-article-validate |
| 文档项目结构 | `./norms/team/AGENTS-notebook.md` | team | 文档项目 | 文档项目 |
| 飞书使用 | `./norms/team/AGENTS-feishu.md` | team | 触发：遇到飞书链接 | 触发场景的 agent |

## 4. 契约、标准与取值面

| 文件 | 主题 | 层 | 消费方 |
|---|---|---|---|
| `./norms/core/base-definition.md` | skill 基础定义（价值序 / 不变量 / 委托边界 / 声明面根 / 降级记法） | core | 全部 skill |
| `./norms/core/classify-contract.md` | 处置判定引擎契约 | core | `worktree_classify.py`；治理链 |
| `./norms/core/closeout-orchestration.md` | 收口链编排事实 | core | qualify / admit / tidy / discard |
| `./norms/core/declaration-contract.md` | 声明面 / 归属 / 缺省 | core | 全部 skill / 入口 |
| `./norms/core/evidence-contract.md` | 证据单元 / 字段 / 路径 | core | qualify / admit / 审计 |
| `./norms/core/gate-contract.md` | 门禁模块契约 | core | `worktree_gate.py` |
| `./norms/core/gate-rubric.md` | 准入准出判定 rubric | core | aind-feature-assess |
| `./norms/core/host-boundary.md` | 宿主边界（对象 × 动作 × 归属） | core | 环境环治理 skill |
| `./norms/core/inventory-contract.md` | 盘点数据源与输出契约 | core | aind-worktree-audit / tidy / admit / discard |
| `./norms/core/ledger-contract.md` | 台账交接面 | core | aind-workitem-*；aind-feature-admit |
| `./norms/core/lifecycle-object-contract.md` | A / B / C 三表 | core | 四收口 skill |
| `./norms/core/mode-schema.md` | skill mode 声明 schema | core | check_skill_contracts；全部 skill |
| `./norms/core/norm-ownership-contract.md` | 归属 / 基址 / 分发契约 | core | CLI；全部 skill |
| `./norms/core/raw-evidence-contract.md` | raw 原始件外置 | core | qualify / tidy / localenv-clean / discard |
| `./norms/core/reclaim-contract.md` | 回收判据 / 授权 / 账目 | core | admit / tidy / discard |
| `./norms/core/report-contract.md` | 报告 envelope / schema | core | 全部流程 |
| `./norms/core/safety-redlines.md` | 安全地板 | core | 四收口 skill；全部 skill |
| `./norms/core/skill-input-contract.md` | skill 入参章操作面 | core | 全部 skill |
| `./norms/core/retired-names.yaml` | 旧名台账（退役名登记） | core | check_skill_self_ref |
| `./norms/core/verification-pipeline.md` | 验证执行流水线 | core | qualify / admit |
| `./norms/flow/readiness-standards.md` | 就绪诊断 / 修复 / 整备 | flow | aind-env-diagnose / fix / warm |
| `./norms/flow/governance-standards.md` | 环境看管与巡检 | flow | aind-env-tidy / inspect |
| `./norms/flow/discard-standards.md` | 受控废弃与只读勘察 | flow | aind-feature-discard / inspect |
| `./norms/agents-defaults.yaml` | 可迭代取值面 | 取值面 | 各层读取；项目声明覆盖 |

## 5. 缺口与规划

| 项 | 状态 | 说明 |
|---|---|---|
| flow「可调整与扩充」的机制 | 缺 | 扩展点（额外步骤 / 门）的声明位置与 skill 读取面未定义；本批只改定义 |
| team 跨机 / 无源仓的降级口径 | 缺 | core 有 `snapshot-only`；team 无快照，跨机不可读时记 `N/A（无源仓，team 不可读）` |
| 7 份游离契约名 | 已裁决不改名 | `base-definition` / `safety-redlines` / `gate-rubric` 等保留语义名，以 `> 类型：契约` 标类型 |
| 存量项目副本迁移 | 本批落地 | `aind update` 一次性迁移，`--dry-run` 可预览 |
| `check_business_norms.py` 幽灵引用 | 本批删除 | 契约 §五 已不再承诺该脚本 |

## 6. 阅读路径

- **新人**：§2 四层 → §3 语言政策 / 项目类型 → 本项目命中的团队规范 → 本项目 `norms/project/`。
- **规范作者**：§3 主题清单定位权威文件 → §4 契约族 → 根 `AGENTS.md` §二 核对层与加载条件。
- **维护者**：§5 缺口与规划 → 增删规范时同改三处（§二 / 目录 / 本文），跑三方对拍。

## 7. 维护纪律

- 新增 / 删除 / 改名规范文件时，同批改：根 `AGENTS.md` §二、`norms/` 目录、本文；漏改由 `check_norm_map.py` 报红。
- 本文只做索引：不复述规则正文，不复制 §二 的成员全表（成员以 §二 为准）。

**最后更新**：2026-12-12
**版本**：1.3.0
**相关文件**：[`../../AGENTS.md`](../../AGENTS.md) §二、[`../reference/contracts/README.md`](contracts/README.md)（契约族导航）、[`../../cli/README.md`](../../cli/README.md)
