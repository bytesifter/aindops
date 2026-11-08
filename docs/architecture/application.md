# AndOps 应用架构

## 1. 定位与读者

- **本文**：AndOps 的**应用架构**——系统由哪些组件构成、组合根在哪、共享引擎与契约是什么、skill 之间如何编排、维护者从哪里扩展。
- **读者**：AndOps 维护者 / 贡献者（可含实现细节）。
- **不覆盖**：业务语义与能力地图见 `business.md`；规则正文见 `../../norms/AGENTS-*.md`；安装器完整用法（命令表 / 参数 / 登记表 / 回滚）见 `../../cli/README.md`，本文不复述其正文。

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
| 规范层 | `../../norms/` | 规则正文（语言 / 项目 / 代码 / 测试 / 文档 / 部署 / skill …） | `../../norms/AGENTS-*.md` |
| 技能层 | `../../skills/` | 可执行 skill + 共享引擎 `_shared` | 各 `SKILL.md` |
| 安装层 | `../../cli/` | 把规范入口 + skill 副本装配到目标项目 | `../../cli/README.md` |
| 落地层 | `openspec/` | change 驱动开发（变更工作台） | `../../openspec/changes/` |
| 参照层 | `docs/` | 愿景 / 架构（本目录） | `../roadmap.md` |

目标项目侧装配面的数据模型与声明纪律（`andops.yaml` / `machines/` / manifest）见 `data.md` §3。

## 3. 组合根：and CLI 装配

组合根是 `and` CLI（`../../cli/`，npm 包 `@andops/cli`）：所有部署面只从这里进入目标项目，装配产物不得绕过 CLI 手改。

`and init`（当前目录首次安装）落六个装配面：

| 装配面 | 动作 |
|--------|------|
| AGENTS.md 指针 | 由 `../../cli/templates/AGENTS.md.template` 渲染（占位符 `{{PROJECT_NAME}}` / `{{ANDOPS_REPO}}`）；目标已有 `AGENTS.md` 时**严格中断** |
| command | 遍历源仓库 `../../skills/` 的可分发 skill，生成 `../../.opencode/commands/and-*.md` |
| skills | 拷贝 `and-*` skill 与 `_shared/` 到 `../../.opencode/skills/`（副本，随 git 走） |
| 声明面 / 机器配置面 | 缺 `andops.yaml` 按模板生成；缺 `../../.opencode/machines/` 创建并补 `.gitkeep` |
| 部署清单 | 写 `../../.opencode/.andops-manifest.json`（faces、CLI 版本、`agentsMdSha256`） |
| 安装登记 | 写用户级 `~/.andops/installs.json`（登记表不进项目 git） |

`and update` 要点：未安装报错退出；增量更新并刷新 manifest 与指针；`AGENTS.md` 按「归属」分类处理（`create` / `noop` / `refresh` / `blocked` / `skip`——用户改过的指针 `blocked` 不覆盖，`--force-agents` 显式放行）；源仓库 `../../skills/` 有未提交改动默认阻止（脏源防线）；`and update --all` 顺手反向清理（`missing` / `not-installed` / linked worktree 移出登记表）。

组合根不变量：

- **命名空间边界**：CLI 只管理 `../../.opencode/commands/and-*.md` 与 `../../.opencode/skills/and-*` / `_shared/`，不触碰 `opsx-*`，不做项目其他内容的清理。
- **worktree 不是安装目标**：linked worktree 的 `../../.opencode/` 由 git 检出提供，外部部署会与分支状态竞争。
- **不代提交**：CLI 不执行 `git commit` / `git push`，项目改动由使用者自行提交。

## 4. 共享引擎与契约

**`../../skills/_shared/`**（所有 skill 共享的只读判定与模板）：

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
| `tests/` | `check_*.py`（规范一致性 / 声明键 / 副本同步）+ 单测（详见 `technology.md` §4） |

**关键契约（缝合点）**：

- **部署缝**：git 归 skill、runtime 归入口；入口在**目标机本地执行**（`deploy/deploy.sh`，动词经 `--help` 识别、就绪读 `check --json`）。正文见 `../../norms/AGENTS-deploy.md`。
- **声明面缝**：skill 读 `../../.opencode/andops.yaml`（唯一声明）；缺项按「未声明」处理，不臆断。
- **委托缝**：skill 经子 agent 执行；子 agent 不读父上下文（契约见 `../../skills/_shared/references/base-definition.md`）。
- **制品准备缝**：机器域 prepare 段保证制品缓存就绪，configure 段硬依赖缓存；准备失败即令能力单元失败（不静默），破坏性动作在稳定性校验之后。契约见 `../../skills/and-machine-manage/references/machine-standards.md` §四.8。

## 5. Skill 间编排

- **执行族主线交接**：`and-feature-qualify` 落测试证据（`../../dev-notes/feature/<迭代>/test-reports/`）→ `and-feature-admit` 的合并门禁 G3 消费证据与代码指纹（`worktree_merge_check.py`），放行才合并。
- **看管 → 废弃**：`and-env-tidy` 落环境治理报告；`and-feature-discard` 以**最近一份**看管报告为候选清单执行受控删除，不自行盘点决策。
- **审计族旁路**：五个审计 skill 只读运行、不写证据面，以工作区现状与规范 / 设计声明为输入，与执行族不共享运行状态。
- **就绪读面**：`and-env-ready` 以只读五面诊断提供就绪读数，B 线（项目接入）验证环境时消费。
- 各 skill 的一句辨识与权威源见 `business.md` §3；交接时的委托契约（子 agent 不读父上下文）见本文 §4 委托缝。

## 6. 维护者扩展点

- **新增 skill**：建 `../../skills/<name>/SKILL.md`（+ 可选 `references/`），遵循 `../../norms/AGENTS-skill.md`；`and update` 自动生成 `/and-<name>` 命令并拷贝副本。
- **新增命令**：CLI 遍历 `../../skills/` 自动生成，无需手改命令文件。
- **修改规范**：改 `../../norms/AGENTS-*.md`，用 `../../skills/_shared/tests/check_norms.py` 自检一致性。
- **验证流水线**：顺序契约在 `../../skills/_shared/references/verification-pipeline.md`，用 `../../skills/_shared/tests/check_verification_pipeline.py` 自检契约、档位与引用。
- **升级 CLI**：改 `../../cli/src/`，同步 `../../cli/package.json` 版本与 `../../cli/templates/`，`npm link` 本地验证。
- 副本不同步、manifest 过期等运行期漂移的发现与处置见 `deployment.md` §6。

**最后更新**：2026-10-24
**版本**：1.0
**相关文件**：business.md（业务域与能力地图）、deployment.md（分发拓扑与漂移）、data.md（声明面数据模型）、../../cli/README.md（安装器权威正文）
