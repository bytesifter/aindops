# AndOps 系统概览

## 1. 定位与读者

AndOps（AI 原生产研工具）是一个**仓库形态的工具**（不是运行时服务）：以 git 分发「规范 + skill + 安装器」，装配到各目标项目的 `.opencode/`。

- **本文**：AndOps 的**系统架构概览**——系统由哪些层与组件构成、三段时间线如何流转、契约与证据落在哪。
- **读者**：AndOps 维护者 / 贡献者（可含实现细节）。
- **不覆盖**：规则正文见 `norms/AGENTS-*.md` 与各 `SKILL.md`；愿景与未完成清单见 `../roadmap.md`。三者互补，本文只描「系统长什么样」。

## 2. 系统上下文与分层

```mermaid
flowchart TD
  subgraph Repo["AndOps 仓库（源）"]
    N["norms/ 规范体系（规则正文）"]
    S["skills/ 技能 + _shared（执行）"]
    C["cli/ @andops/cli（安装器）"]
    O["openspec/ change 与 spec（落地）"]
    D["docs/ 愿景 / 架构（参照系）"]
  end
  C -->|"and init / and update"| T
  subgraph Target["目标项目 .opencode/（副本，随 git 走）"]
    T["commands/ + skills/ + andops.yaml + machines/ + manifest"]
  end
```

| 层 | 目录 | 职责 | 权威源 |
|----|------|------|--------|
| 规范层 | `norms/` | 规则正文（语言 / 项目 / 代码 / 测试 / 文档 / 部署 / skill …） | `norms/AGENTS-*.md` |
| 技能层 | `skills/` | 可执行 skill + 共享引擎 `_shared` | 各 `SKILL.md` |
| 安装层 | `cli/` | 把规范入口 + skill 副本装配到目标项目 | `cli/README.md` |
| 落地层 | `openspec/` | change 驱动开发；`spec` 为行为契约 | `openspec/specs/` |
| 参照层 | `docs/` | 愿景 / 架构（本文） | `../roadmap.md` |

**声明面（目标项目侧 `.opencode/`）**：

| 项 | 作用 |
|----|------|
| `andops.yaml` | 项目对收口 / 看管三件套的**唯一声明**（如 `env`、skill 可迭代默认值）；缺项按「未声明」处理 |
| `machines/active` + `<id>.env` | 机器声明面（当前目标机），与应用 / 技能层分开 |
| `commands/*.md` | `/and-*`（AndOps）与 `/opsx-*`（OpenSpec）入口 |
| `skills/` | `and-*` 技能副本 + `_shared`（随 git 走） |
| `.andops-manifest.json` | 已部署文件清单（`and update` 增量与反向清理依据） |

## 3. Skill 全景

`skills/` 下 12 个 skill，按家族：

| 家族 | 成员 | 一句辨识 | 权威源 |
|------|------|----------|--------|
| 机械层（非 skill） | `and` CLI | `and init` / `and update`：装配 + 退役清理 + 刷指针 | `cli/README.md` |
| 就绪 · 机器 | `and-env-ready` | 项目配置五面**只读**诊断 + 智能修复 + 整备 | `skills/and-env-ready/SKILL.md` |
| | `and-machine-manage` | 机器域供给 / 修复 / 观测 / 执行（**仅 andops**） | `skills/and-machine-manage/SKILL.md` |
| 环路执行 | `and-feature-qualify` | feature 侧准出（固化 → 测试 → 证据 → 推送） | `skills/and-feature-qualify/SKILL.md` |
| | `and-feature-admit` | master 侧准入（合并门禁 → 合并 → 归档 → 集成验证） | `skills/and-feature-admit/SKILL.md` |
| | `and-env-tidy` | 环境看管（游离态固化 / 会话回收 / 制品分析） | `skills/and-env-tidy/SKILL.md` |
| | `and-feature-discard` | 受控废弃（未合并迭代对象的删除） | `skills/and-feature-discard/SKILL.md` |
| | `and-version-release` | **占位 · 未实现** | `skills/and-version-release/SKILL.md` |
| 审计校验 | `and-norm-audit` | 规范体系八维自审计（只读） | `skills/and-norm-audit/SKILL.md` |
| | `and-implementation-audit` | 实现 vs 设计自洽（只读） | `skills/and-implementation-audit/SKILL.md` |
| | `and-design-system-audit` | 设计文档体系合理性（只读） | `skills/and-design-system-audit/SKILL.md` |
| | `and-openspec-upstream-audit` | change 上游引用完整性（只读） | `skills/and-openspec-upstream-audit/SKILL.md` |
| | `and-article-validate` | 技术文章校验（只读） | `skills/and-article-validate/SKILL.md` |

- **运行者视角**（怎么用 / 何时用 / 交接什么）：`docs/ops-skills-manual.md`；**编写者视角**：`norms/AGENTS-skill.md`。
- 另有 OpenSpec 自带的 `opsx-*` 命令与 `openspec-*` skill（vendored，非 AndOps 作者维护）。
- 每个 skill 的行为契约见 `openspec/specs/<skill>/`；`and-version-release` 无 spec（占位）。

## 4. 三条时间线

系统有**三个独立生命周期**，不要混为一谈：

```mermaid
flowchart LR
  A["A 机器初始化<br/>and-machine-manage<br/>裸机 → 运行时 + registry UI + k8s + 监控 + buildkit"] --> B["B 项目接入<br/>and CLI + and-env-ready<br/>目标项目 → .opencode 装配 + 就绪"]
  B --> C["C 目标机代码供给<br/>norms/AGENTS-deploy.md<br/>git 派生 worktree + 标准入口部署"]
```

| 线 | 从 | 到 | 归属（权威源） |
|----|----|----|----------------|
| A 机器初始化 | 裸机 / 半装 | runtime + registry（含**人面向 UI**，声明 `REGISTRY_UI`）→ k8s → 监控 → buildkit 就绪 | `and-machine-manage` |
| B 项目接入 | 目标项目（空 `.opencode`） | 规范入口 + skill 副本 + 声明面就绪 | `and` CLI + `and-env-ready` |
| C 目标机代码供给 | 已接入项目 + 已就绪机器 | 目标机上的 worktree + 部署实例 | 收口 / 看管 skill + 项目入口 `deploy/deploy.sh`（契约见 `norms/AGENTS-deploy.md`） |

- 三条线**单向依赖**：C 依赖 B 依赖 A；A 未就绪则 B 无法验证环境、C 无法部署。
- 语义分工：**A 管机器 · B 管项目 · C 管代码到目标机的流动**。

## 5. 共享引擎与契约

**`skills/_shared/`**（所有 skill 共享的只读判定与模板）：

| 组件 | 作用 |
|------|------|
| `worktree_inventory.py` | 盘点 worktree / 分支 / 会话 |
| `worktree_classify.py` | 归类游离态 vs feature 态 |
| `worktree_gate.py` · `worktree_ops_gate.py` | 准入 / 收口门禁判定 |
| `worktree_merge_check.py` | 合并门禁 G3（测试证据兑现 + 代码指纹） |
| `worktree_branch_changes.py` | 分支变更集 |
| `iteration_metrics.py` | 迭代速率度量 |
| `skill_cache.py` | skill 运行缓存 |
| `references/` | 契约（`base-definition` / `gate` / `inventory` / `classify` / `safety-redlines`） |
| `templates/` | 证据模板（`test-report` / `integration-report` / `governance-report`） |
| `tests/` | `check_*.py`（规范一致性 / 声明键 / 副本同步）+ 单测 |

**关键契约（缝合点）**：

- **部署缝**：git 归 skill、runtime 归入口；入口在**目标机本地执行**（`deploy/deploy.sh`，动词经 `--help` 识别、就绪读 `check --json`）。正文见 `norms/AGENTS-deploy.md`。
- **声明面缝**：skill 读 `.opencode/andops.yaml`（唯一声明）；缺项按「未声明」处理，不臆断。
- **委托缝**：skill 经子 agent 执行；子 agent 不读父上下文（契约见 `skills/_shared/references/base-definition.md`）。
- **制品准备缝**：机器域 prepare 段保证制品缓存就绪，configure 段硬依赖缓存；准备失败即令能力单元失败（不静默），破坏性动作在稳定性校验之后。契约见 `skills/and-machine-manage/references/machine-standards.md` §四.8。

## 6. 证据与产物落点

| 产物 | 落点 | 产者 |
|------|------|------|
| 测试证据（单元 / 系统内 / 端到端） | `dev-notes/test-reports/<feature>/latest/<层>/<应用>/`（`summary.json` + `report.md`；端到端 `latest/e2e/`） | `and-feature-qualify` |
| 测试证据留档 | `dev-notes/test-reports/<feature>/runs/<时间戳>-<指纹前 7 位>/` | `and-feature-qualify` |
| 集成收口报告 | `dev-notes/governance/<YYYYmmdd-HHMMSS>.md` | `and-feature-admit` |
| 环境治理报告 | `dev-notes/governance/<YYYYmmdd-HHMMSS>.md` | `and-env-tidy` |
| 测试计划 | `dev-notes/test-plans/` | 需求 / 方案环节（待建） |
| 迭代需求 / 方案 | `dev-notes/requirements/` · `dev-notes/proposals/`（**零填充**） | 需求 / 方案环节（待建） |
| 迭代分析 | `dev-notes/analysis/` | 团队 |

- 每次收口 / 看管：**报告单独提交并推送**；提交纪律（含 `git add` 边界）见 `norms/AGENTS-deploy.md`。
- 模板统一在 `skills/_shared/templates/`，避免各 skill 自造格式。

## 7. 维护者扩展点

- **新增 skill**：建 `skills/<name>/SKILL.md`（+ 可选 `references/`），遵循 `norms/AGENTS-skill.md`；`and update` 自动生成 `/and-<name>` 命令并拷贝副本。
- **新增命令**：CLI 遍历 `skills/` 自动生成，无需手改命令文件。
- **修改规范**：改 `norms/AGENTS-*.md`，用 `skills/_shared/tests/check_norms.py` 自检一致性。
- **验证流水线**：顺序契约在 `skills/_shared/references/verification-pipeline.md`，用 `skills/_shared/tests/check_verification_pipeline.py` 自检契约、档位与引用。
- **升级 CLI**：改 `cli/src/`，同步 `cli/package.json` 版本与 `cli/templates/`，`npm link` 本地验证。
- **常见漂移**：`.opencode/skills/` 副本与源不同步（`check_skill_copy_sync.py`）· `manifest` 过期 · `andops.yaml` 缺项。

## 8. 权威源索引

| 主题 | 权威源 |
|------|--------|
| 规范体系路由 / 元规则 | `AGENTS.md` |
| 语言政策 | `norms/AGENTS-language.md` |
| 项目类型与通用规范 | `norms/AGENTS-project.md` |
| 代码规范 | `norms/AGENTS-code.md` |
| 测试规范 | `norms/AGENTS-test.md` |
| 文档 / README 规范 | `norms/AGENTS-docs.md` |
| 部署域规范 | `norms/AGENTS-deploy.md` |
| 验证执行顺序 | `skills/_shared/references/verification-pipeline.md` |
| skill 开发规范 | `norms/AGENTS-skill.md` |
| 名词定义（指针式） | `norms/AGENTS-glossary.md` |
| skill 运行手册 | `docs/ops-skills-manual.md` |
| 愿景 / 未完成清单 | `docs/roadmap.md` |
| 安装器 | `cli/README.md` |
| 行为契约 | `openspec/specs/` |

**最后更新**：2026-10-18
**版本**：1.4
**相关文件**：../roadmap.md（愿景 / 未完成清单）、../norms/AGENTS-docs.md §1.2（架构文档枚举）、../norms/AGENTS-project.md §6.3（细化链）
