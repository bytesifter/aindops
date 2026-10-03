# Proposal

## Why

团队测试规范 `./norms/AGENTS-test.md` 的三层分层表只定义了目录 / 职责 / 运行时机 / 成本取向，**没有「基础设施依赖」维度**——本地单测是否依赖数据库 / Redis、系统内与端到端测试缺组件时应如何表现，规范正文完全没有覆盖。实测已暴露后果：某个平台项目 biz 层 `TestClient(app)` 因 Redis 不可达无限等待挂死（`RedisMessageBus.subscribe` 无连接超时），而 `skip_no_redis` 只保护显式标记的测试、覆盖不到 app 启动链路。这正是「本地单测应零依赖」「缺组件不得挂死」没有成文导致的落地裂缝。

三阶段测试框架的「单测替掉所有协作者、不需要基础设施」边界已在一个项目 spec 中验证过，但那是项目级 spec，不构成跨项目通用约束；且其同样缺少「缺组件时的行为」条款。需要把这些已验证的边界提升为团队规范正文，补齐缺失行为条款。

## What Changes

- **修改** `./norms/AGENTS-test.md` §一 测试分层：
  - 分层表增加「基础设施」列：单元测试 = 零依赖（替身）；系统内测试 = 完整基础设施；端到端测试 = 真实环境
  - 表后新增基础设施依赖规则（[必须] 单测零依赖、[推荐] 测试基础设施声明式提供、[必须] 缺组件显式跳过或快速失败且 [禁止] 无限等待挂死）
- 本 change 为纯规范正文变更，不产生任何行为 spec 变更，`.openspec.yaml` 声明 `skip_specs: true`（对齐 `AGENTS.md` §六.9：规范内容变更走 skip_specs，不建行为 spec）。

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力；项目层三阶段框架 spec 的对齐/瘦身属跨仓库后续，不在本 change 范围）。

## Impact

- **规范体系**：`./norms/AGENTS-test.md` §一 分层表加列 + 新增环境依赖规则；元数据「最后更新 / 版本」同步更新（对齐 §六.2）。
- **程序项目**：所有程序项目在本地单测与测试基础设施使用上获得明确约束；「缺组件挂死」从实测问题升级为规范禁止项。
- **无代码 / 无 API / 无 spec 变更**：不触碰任何 `openspec/specs/`、`skills/`、`cli/`、`.opencode/`。
