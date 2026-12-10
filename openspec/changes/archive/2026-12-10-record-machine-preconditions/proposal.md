# Proposal

## Why

换测试机时「分支可达目标机」与「目标机可跑入口」两条前提一直隐式成立，未在规范登记（F-13）。它们只在 `AGENTS-deploy.md` §6.1 被部分覆盖（origin 有仓 / 凭据可达），换机场景下的完整判据缺失：分支是否已推送、目标机能否 `fetch` 到该 ref、目标机入口能否 `check --json` 执行。首次换机即可能踩空（取不到分支 / 无 kubectl / 入口不可执行），且失败会落在很晚的部署步骤。

## What Changes

- `AGENTS-deploy.md` §6.1 增「**换测试机前置（两条隐含前提显式化）**」：① 分支可达目标机（已推送 + 目标机可 fetch 到该 ref）；② 目标机可跑入口（`deploy/deploy.sh` 存在且 `check --json` 可执行；`git` / 项目工具链按 §6.2 只要求存在于目标机）。不可达 / 不可执行记「未就绪」按 §七 处置；[禁止] 以执行机本地可跑替代目标机事实。
- 页脚刷新（版本 5.4，最后更新 2026-12-10）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；流程规范文本补登，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，流程行为不变，只是把隐式前提写实。）

## Impact

- `norms/flow/AGENTS-deploy.md` §6.1。
- 无代码 / skill 执行面改动；`check_norms` 0 error / 12 warning 不变。

## 触碰路径

```text
norms/flow/AGENTS-deploy.md
```
