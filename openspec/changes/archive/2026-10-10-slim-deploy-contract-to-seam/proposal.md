# Proposal

## Why

`norms/AGENTS-deploy.md` §二 把**缝（契约）**与**机制**焊在同一句里：line24「入口在目标机本地执行……**由执行机经 ssh 驱动**；`[禁止]` ssh 回目标机」——ssh 是"如何到达目标机"，属机制，却写进了契约。同一节标题只列**三方**（git 归 skill · runtime 归入口 · 机器供给归 and-machine），正文却多出**第四方**「应用制品归**应用侧**」，而"应用侧 = 入口 + 收口 / 看管 skill"把 skill 与入口的边界又糊了回去；`应用制品`（应用镜像）还与机器域的 `制品`（二进制缓存，§二机器回收行）撞名。结果是：契约里混着机制（实现一换就误判违规），且分工由三方变四方、边界模糊。

## What Changes

- **§二 line24 重写（拆机制）**：保留「入口 = **被部署分支自带的版本**」+「以**自身工作目录**定位部署源码」+「`[禁止]` 用与所部署分支不同的副本作为入口或源码」；**撤除**「由执行机经 ssh 驱动」「`[禁止]` ssh 回目标机或在别处执行」（后者被"禁不同副本"吸收）。
- **立「缝 / 机制」原则句**：本规范只约束跨仓**缝**（谁拥有什么 / 传什么 / 不变量）；两侧内部**机制**（如何到达目标机、入口如何构建 / 部署）不在约束内。
- **§二 边界归一（**BREAKING** 语义表述）**：删独立的「应用制品归应用侧」段，并回 **runtime 归入口**（构建含镜像生产 / 基础镜像预热；应用制品清理）；机器供给行末补「`[禁止]` 生产或选择性删除**应用制品**」。
- **消「制品」歧义**：机器域那处明确为「**机器制品缓存**」（二进制缓存），应用域为「**应用制品**」（应用镜像）。
- **§一 尾注 / §六 目标机基线**：留"目标机可被驱动"的**前置（缝）**；把"人工放 `~/.ssh` / 装 git"的 **how（机制）** 指向 andops `and-machine`。
- **§八 应用制品清理表述**：改为归**入口**（看管 skill 经人工确认驱动）。
- **连带面**：`skills/_shared/references/safety-redlines.md` §二 同步；`and-qualify` / `and-admit` / `and-tidy` 相关口径行去"应用侧"话术。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本仓约定：规范内容变更走 `skip_specs`；skill 行为变更只维护在 `references/`，`openspec/specs` 保留采用声明与指针。与 `deploy-target-local-git-supply` 先例一致。）

## Impact

- **规范**：`norms/AGENTS-deploy.md`（§一 / §二 / §六 / §八）
- **共享红线**：`skills/_shared/references/safety-redlines.md` §二
- **skill 口径**：`skills/and-qualify/references/verify-standards.md`、`skills/and-admit/references/integration-standards.md`、`skills/and-tidy/references/governance-standards.md`（去"应用侧"话术）
- **副本**：`.opencode/skills/**`
- **依赖**：`unify-deploy-branch-vocabulary`（身份词统一）先行或同批
- **不动**：契约的动词语义、`ns` 合成、三对象不变量、就绪三态
