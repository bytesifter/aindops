# and-verify 验证标准（skill 内部权威）

本文档是 `and-verify` skill 的**行为标准唯一权威**：定义 feature 侧开发后验证的判定规则——固化、同步主干、冲突解决、部署、分层测试、报告、推送。本文件随 skill 分发（位于 `skills/and-verify/references/`），skill 运行时直接引用本文件执行，不依赖项目规范体系。

**边界**：本 skill 在**当前会话所在 worktree（非 master；`feature/<change>` 或游离态）**内执行；**其他会话 / 无会话的游离态**固化与环境看管归 `and-local-governance`，feature→master 合并、master 收口提交（M 链）、变更归档归 `and-integrate`。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-verify` skill 分发）
- 执行入口：**当前会话所在 worktree（非 master）**（`feature/<change>` 或游离态；master 会话拒绝）
- 操作对象：**当前 worktree**（游离态先落 `feature/<change>` 分支；隐含前提：有代码修改）
- 加载条件：执行 `and-verify` 时加载
- 边界：本文件只收验证约定；`openspec/specs/and-verify` 仅保留采用声明与指针

## 二、执行入口与操作对象

[必须] 执行入口为当前会话所在 worktree（非 master；`feature/<change>` 或游离态）；当前会话位于 master worktree 时 [必须] 拒绝并报告「验证须在非 master worktree 执行」。操作对象为当前 worktree（游离态先落 `feature/<change>` 分支）。[必须] 全部 git 命令显式 `git -C <目录>` 锁定。

## 三、验证闭环流程

[必须] 按以下顺序执行验证闭环：

```
1. 固化      游离态先 git switch -c feature/<change> 落分支；再 git -C <当前 worktree> add -A && commit（提交本次代码修改；message 主题化）
2. 同步主干  git -C <当前 worktree> merge master --no-edit
3. 冲突解决  见 §四
4. 部署      驱动项目声明的部署入口（见 §五），部署当前分支到目标环境
5. 测试      按分层执行（unit 本地 / integration+e2e 环境；见 §六）
6. 报告      产出分层测试报告（见 §六）
7. 提交并推送 先提交验证产物（冲突解决结果 + 分层测试报告），再 git -C <当前 worktree> push -u origin <当前分支>
```

**为何先合并再验证**：master 是绝对验证过的可信基线，先合入让冲突尽早暴露在验证之前，保证「测试通过的内容 = 最终要合并的内容」。

[必须] 固化只提交**当前 worktree** 的代码修改；**当前会话所在的游离态**由本 skill 先落 `feature/<change>` 分支再提交；**其他会话 / 无会话的游离态**固化归 `and-local-governance`。

[必须] 验证产物（冲突解决结果 + 分层测试报告）[必须] 在推送前提交进当前分支，使 `dev-notes/test-reports/<feature>/` 成为分支的一部分（证据留存 + 远端可消费），[禁止] 以未提交状态推送。

## 四、冲突解决判定（业务逻辑锚定，尽可能 AI-native）

[必须] 同步主干（merge master）产生冲突时，以**业务逻辑**为判定依据、尽可能 AI-native：

- 经判定**无业务冲突**的机械冲突（重命名 / 格式 / 无重叠改动）→ [必须] 尝试自动解决，继续验证流程。
- 经判定**有业务冲突**的语义冲突（同一逻辑区域双方修改）→ [必须] 停下、给出解决建议并交人工解决，[禁止] 自动决定语义冲突解法。

原则：尽可能 AI-native，但不是完全 AI-native；判定锚定业务逻辑，业务冲突由人拍板。

## 五、部署驱动

[必须] 部署时驱动**项目声明的部署入口**（引导实现，不绑定具体项目实现）——如项目声明的环境配置 + 部署编排脚本。

[必须] 部署前 [必须] 派生**部署 seed = 当前分支名（剥 `feature/`）**（`git -C <当前 worktree> branch --show-current`），随部署入口驱动一并传入。

[必须] 部署命名空间命名 = **`<项目前缀>-<seed>`**：**前缀属项目部署配置**（如 `deploy/envs/<env>.local.env` 的 `NS_PREFIX`，per-person）、**由项目部署入口合成**；本 skill [禁止] 读取或拼接前缀，只提供 seed。

[必须] 项目未声明部署入口时 [必须] 停下报告，[禁止] 臆断部署方式。

## 六、分层测试与报告体例

[必须] 按 `./norms/AGENTS-test.md` §一 分层执行测试，报告落 `dev-notes/test-reports/<feature>/`（§3.2）：

| 层 | 文件 | 运行位置 |
|----|------|---------|
| 单元 | `unit-report.md` | 本地（零依赖） |
| 系统内 | `integration-report.md` | 目标环境 |
| 端到端 | `e2e-report.md` | 目标环境（按需） |

- 每份报告含：用例数 / 通过 / 失败 / 覆盖率 / 关键风险。
- 报告「失败」字段格式为 `失败：<数字>`（供 `and-integrate` 门禁解析）；未执行阶段记「未执行」。
- 这三份报告 SHALL 作为 `and-integrate` 合并门禁（G3 测试完整性）的输入。

## 七、停止纪律

[必须] 仅在以下情形停下并报告，其余情形无异常连续执行：

1. git 命令失败（commit / merge / push 报错，[禁止] `--force`）
2. 语义冲突（停下给出建议，交人工）
3. 部署入口缺失或部署失败
4. 测试失败（报告记录失败，不自动修复业务缺陷）
5. 调用者显式中断

## 八、报告要求

[必须] `and-verify` 产出分层测试报告（§六），落 `dev-notes/test-reports/<feature>/`。不产出环境治理报告（归 `and-local-governance`）或集成收口报告（归 `and-integrate`）。

**最后更新**：2026-10-04
**版本**：1.0
**相关文件**：../SKILL.md（执行步骤）、./norms/AGENTS-test.md（§三 测试计划/报告）、./norms/AGENTS-docs.md（§1.8 四层分层）
