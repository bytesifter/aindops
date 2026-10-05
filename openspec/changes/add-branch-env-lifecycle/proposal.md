# Proposal

## Why

部署按「**每 worktree / 分支一个 k8s namespace**」隔离（项目 `deploy/deploy.sh` 已支持 `--ns` 显式与 `${NS_PREFIX}-<worktree>` 派生）。但实测链路有断点：

- **ns 落环境名**：部署实机在 101（**非 git 工作树**）→ `derive_ns` 取不到 worktree → 回落环境名（`ns=k8s`）。根因是「seed（分支/worktree 名）」**只有 skill（在 worktree 里）能提供**，而部署在别处执行。
- **集成缺验证**：`and-integrate` 合并 master 后不部署、不测试；多 feature 并入后的**集成态**没有验证证据。
- **环境不回收**：feature 用完的 `前缀-<分支>` namespace **无人清理**（泄漏）。

补齐后，「分支 ↔ 环境」的生命周期（**部署 / 集成验证 / 回收**）在三个 ops skill 上闭环，ns 派生的两个输入各归其位：**seed 由 skill 给、前缀由项目 deploy 合成**。

## What Changes

- **`and-verify`（feature 侧）**：部署前派生 **seed = 当前分支名（剥 `feature/`）**，传入项目部署入口（不读、不管前缀）。
- **`and-integrate`（master 侧）**：收口流程**末步新增**「**部署 master（seed=`master`）+ 完整测试（unit + 系统内 + e2e）→ 报告**」。该步**非门禁**：失败仅出报告，由报告驱动**新迭代**，不阻断收口 / 不自动回滚。顺序上因"镜像从推送代码构建"故在**推送之后**。
- **`and-local-governance`（环境看管）**：清理对象由 4 类（`change` 门控 / worktree / feature 分支 / 会话）**扩到 5 类（+ 环境 ns）**——退役 worktree / 清理分支时，顺带 `clean` 对应 `前缀-<分支>` namespace。
- **团队约定（规范层）**：部署 namespace 命名 = `<项目前缀>-<seed>`；**前缀属项目部署配置**（如 `deploy/envs/<env>.local.env` 的 `NS_PREFIX`）、**由项目部署入口合成**；skill 只提供 seed。
- 本 change 为 **skill 行为标准变更**，`.openspec.yaml` 声明 `skip_specs: true`（行为正文在 `references/`，不动采用声明 spec）。

## Capabilities

### New Capabilities

无（skill 行为变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（`and-verify` / `and-integrate` / `and-local-governance` 的 spec 为「采用声明 + 指针」，行为正文变更不同步 spec）。

## Impact

- **skills/**：`skills/and-verify/`（SKILL Step 4 + `references/verify-standards.md`）、`skills/and-integrate/`（SKILL + `references/integration-standards.md`）、`skills/and-local-governance/`（SKILL + `references/governance-standards.md`）。
- **跨仓配套（不写进本 change）**：项目 `deploy/`（如 myagent）的部署入口需**接受 seed 并合成 ns**（`deploy.sh` 侧，另仓处理）。
- **不涉及**：`norms/`（团队约定写在 skill 内部标准）、openspec 用语、`cli/`、`.opencode/` 生成物（后续 `and update` 再生）。
