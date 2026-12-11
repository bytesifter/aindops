# AINDops 技术架构

## 1. 定位与读者

- **本文**：AINDops 的**技术架构**——用了什么技术、各自落点在哪、靠什么机器自检、基础设施立场是什么。
- **读者**：AINDops 贡献者。
- **不覆盖**：组件职责见 `system-model.md`；选型动机无成文记录处显式标注「待维护者确认」（§3），本文不编造依据。

## 2. 技术栈清单

| 技术 | 用途 | 落点（可指认） |
|------|------|----------------|
| TypeScript | 自举安装器 CLI（npm 包 `@aindops/cli`，bin `aind`，`tsc` 构建） | `../../cli/`（`src/` · `templates/` · `package.json`） |
| node --test | CLI 自身单元测试 | `../../cli/test/*.test.mjs` |
| Python | skill 共享判定引擎与一致性检查器 | `../../skills/_shared/`（`worktree_*.py` · `iteration_metrics.py` · `skill_cache.py`） |
| pytest | 引擎与检查器单元测试 | `../../skills/_shared/tests/`（`test_*.py`） |
| Markdown | 规范正文、`SKILL.md`、架构与技术文档、行为契约、文章 | `../../norms/` · `../../skills/` · `../../docs/` · `../../openspec/` · `../../articles/` |
| YAML | 可迭代默认值、change 元数据、项目声明 | `../../norms/agents-defaults.yaml` · `../../openspec/changes/*/.openspec.yaml` · `../../<宿主装配面>/aindops.yaml` |
| JSON | 部署清单、安装登记表、测试证据摘要 | `../../<宿主装配面>/.aindops-manifest.json` · `~/.aindops/installs.json` · `dev-notes/**/summary.json` |
| git | 分发通道、版本化、脏源检测、worktree 派生 | 全仓库 |
| mermaid | 架构图 / 流程图 / 数据流转图 | `../../docs/` 与规范内图示 |

## 3. 选型依据

**待维护者确认**（仓库无成文记录，不编造动机）：

- 为什么 CLI 选 TypeScript；
- 为什么判定引擎选 Python 而非 TypeScript；
- 为什么规范与技能以 markdown 为载体。

可从仓库现状陈述的特征（事实描述，非动机）：markdown-as-code 使规则可被 AI 按需加载、可 `git diff` 审阅、可被检查器机器校验（§4）；现状是两类运行时分工——node 侧负责装配（CLI），Python 侧负责判定（`_shared`），二者以文件为唯一交接面。

## 4. 自检基础设施

机器可判定规则由检查器族守护，不依赖人肉遵守（声明处：根 `../../AGENTS.md` §六）：

| 检查器 | 职责（权威出处） |
|--------|------------------|
| `check_norms.py` | 规范体系元规则一致性（`../../AGENTS.md` §六） |
| `check_skill_contracts.py` | skill 契约守卫（`../../AGENTS.md` §六） |
| `check_skill_copy_sync.py` | `../../<宿主装配面>/` 副本与源同步（`system-model.md` §4 / `deployment.md` §6） |
| `check_verification_pipeline.py` | 验证流水线契约、档位与引用（`system-model.md` §7） |
| `check_declaration_keys.py` | 声明键（`contracts/declaration.md`） |
| `check_base_definition.py` | `base-definition` 契约（对应 `../../skills/_shared/references/base-definition.md`） |
| `check_no_action_verbs.py` · `check_no_loose_defaults.py` · `check_ns_normalization.py` · `check_skill_residue.py` · `check_skill_self_ref.py` | 职责见各脚本内注释与规范引用，未逐一并入本文 |
| `test_*.py` | 引擎与检查器单元测试（pytest 运行） |

落点统一在 `../../skills/_shared/tests/`；收口套件与 `aind-project-audit` 按绝对路径调用（`../../AGENTS.md` §六）。

1.3 目标增量（待后续 change 实现，不在本 change 改 checker）：

- 环契约检查：五环八字段、环间接口、终态处置。
- 对象生命周期检查：A / B / C 三表与终态处置一致。
- mode 的 `环` 字段检查：每个 mode 一个主环；`type` 仍只有流程 / 能力。

## 5. 基础设施立场

- **无运行时服务**：无数据库、无消息中间件、无常驻进程；git 远端即分发基础设施（见 `deployment.md` §2）。
- **CLI 获取通道**：npm registry（`npm install -g @aindops/cli`）或 `npm link` 开发模式（见 `../../cli/README.md`）。
- **用户级状态仅一处**：`~/.aindops/installs.json`（安装登记表），损坏报错不自动重建（见 `../../cli/README.md`）。

**最后更新**：2026-11-20
**版本**：1.3.0
**相关文件**：system-model.md（系统模型）、contracts/evidence.md（数据形态）、deployment.md（运行时依赖）、../../skills/_shared/tests/（检查器与单测）
