# Design

## Context

见 `proposal.md - Why`。要点：`seed` 在 `norms/AGENTS-deploy.md §四` 被定义为把手，但实现里只用于推导 `ns`（`myagent/deploy/deploy.sh` 的 `SEED_NAME` 仅一处功能用法）。skill 行为契约 spec（`openspec/specs/and-*`）为**指针式**，且 and-qualify spec 明确声明"行为正文变更不同步 spec"。

## Goals / Non-Goals

**Goals:**

- 把"被部署的把手"在全部现行文本中统一为 **`分支`**（CLI `--branch`）。
- 删除 `seed` 的"概念包装"（"派生三对象同生共死"），保留其中的**派生不变式**。
- 不改任何行为契约语义。

**Non-Goals:**

- 不改任何实现（入口 `--seed` → `--branch`、目标机工作树路径为分支纯函数均属外仓）。
- 不新增 / 修改任何 `openspec/specs/`。
- 不设计机器域 skill（另见 `add-machine-env-skill`）。
- 不改历史归档（`openspec/changes/archive/` 保留原措辞）。

## Decisions

### D1 用「分支」而非「ref」

范围内（`AGENTS-deploy.md §一` 仅开发/测试机）被部署的东西**恒为一个分支**（feature 分支 / master），tag/commit 部署属发布、不在范围。`ref` 是 git plumbing 术语（`show-ref` / `for-each-ref`），团队日常不用，引入它为零收益的通用性付出学习成本。

备选：**`ref`**（否决——陌生、过泛）；**保留 `seed`**（否决——玄学别名，无共享语义）。规范自己的注解"seed（分支名，原样传，变换归入口）"已表明其本体就是分支名。

### D2 保留「派生纯函数」不变式，删除「三派生对象」概念包装

把 §四 的"`seed` 派生三对象并同生共死"改写为一句陈述：**一个 `(项目, 分支)` 在目标机对应 一工作树 + 一 ns + 一镜像 tag**；并把"目标机工作树路径为 `seed` 的纯函数"改写为"为 `分支` 的纯函数"。

理由：纯函数不变式是 `recycle --branch` **无需额外路径即可定位、且幂等**的根据，必须保留；而"同生共死 / 三对象"是把该不变式拔高成的概念，删除后信息不丢。

### D3 输入用「分支」、不可变身份用「rev」

§四 已有"镜像身份绑定 `rev`（否则'部署了哪个 ref'不可观测）"。沿用：**`分支` 是输入把手（可变名）、`rev` 是该分支解析出的不可变提交（绑镜像 tag）**。二者分工，避免一个词同指两物。

### D4 `skip_specs: true`

纯规范/措辞变更：按 `AGENTS.md §六.9` 规范变更走 `skip_specs`；skill 行为契约 spec 为指针式、且自带"行为标准变更不同步 spec"，故零 spec delta。已在 `.openspec.yaml` 置 `skip_specs: true`。

## Risks / Trade-offs

- **[措辞跨多处，易漏改]** → tasks 列出全量文件清单（规范 2 + 三件套 references/SKILL.md + docs 2 + 副本）；收尾以全仓 `seed` 搜索做自测（历史 archive 为豁免区）。
- **[规范已说 `--branch`、外仓实现仍 `--seed`，出现不一致窗口]** → Impact 标注外仓承接；本 change 不改实现，跨仓不变量由外仓 change 收口，窗口期记为已知过渡态。
- **[去掉"三派生对象"后有人质疑契约弱化]** → D2 明确保留纯函数不变式；`recycle` 免路径/幂等的根据未变。
- **[分发副本 `.opencode/skills/*` 漂移]** → 由 CLI `and update` 同步；tasks 含同步与核对项。
- **[同形词 `seed` 误伤]** → `SEED_DEFAULTS` / `SEED_MODEL` / `SEED_*` / `seed.sql` / "播种" 是**应用域**语义（演示集播种），与部署把手无关；自测与改写不得触及（tasks 4.2 显式区分）。

## Migration Plan

1. 改源文本（规范 → glossary → 三件套 references/SKILL.md → docs）。
2. 同步分发副本（`and update` 或按 CLI 机制）。
3. 自测：全仓搜索 `seed`，确认非 archive 区无残留。
4. 回滚：纯文本变更，`git revert` 即可；无运行时影响。
