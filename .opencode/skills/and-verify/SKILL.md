---
name: and-verify
version: 0.1.0
description: "feature 侧开发后验证（执行入口=feature worktree，单 skill，AI 自主执行）：在有代码修改的 feature worktree 内完成验证闭环——固化（提交本次代码修改）→ 同步主干（merge master）→ 冲突解决（业务逻辑判定，尽可能 AI-native：无冲突自动解决、有冲突停下交人工）→ 部署目标环境（驱动项目声明的部署入口）→ 分层测试（unit 本地 / 系统内+e2e 环境）→ 生成测试报告（dev-notes/test-reports/<feature>/，供 and-integrate 合并门禁消费）→ 推送 feature 分支。执行入口为 feature worktree（非 master；master 会话拒绝），操作对象为当前 feature worktree。当开发者完成一轮开发、需要验证并推送可合并分支时使用。反触发：master 侧合并/归档（走 and-integrate）、环境看管与游离态固化（走 and-local-governance）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# and-verify 开发后验证（执行入口=feature worktree · 先合并后验证 · 冲突看业务逻辑）

本 skill 是 **feature 侧开发后验证的唯一入口**：在**有代码修改的 feature worktree** 内，把一轮开发收口为「已固化、含最新主干、已验证、已推送」的可合并分支，并产出分层测试报告供 `and-integrate` 合并门禁消费。

**执行入口 vs 操作对象**：执行入口 = 当前会话所在的 **feature worktree**（非 master）；操作对象 = **当前 feature worktree**。

**验证标准权威源**：`references/verify-standards.md`（skill 内部唯一权威，随 skill 分发，定义执行入口、验证闭环、冲突判定、部署驱动、报告体例）。
**共享引擎**：`../_shared/worktree_ops_gate.py`（执行入口门禁判定）。

## 硬边界

- **执行入口**：仅当当前会话 checkout 在**非 master** 的 feature worktree（`feature/<change>`）时执行；master 会话 SHALL 拒绝并报告「验证须在 feature worktree 执行」。
- **隐含前提**：当前 worktree 有代码修改（本次开发产物）；无代码修改时停下报告，不空跑。
- **固化范围**：只固化**当前 feature worktree** 的代码修改；游离态固化归 `and-local-governance`。
- **先合并后验证**：先 merge master（可信基线）再验证，保证「测试通过的内容 = 最终要合并的内容」。
- **冲突判定**：以业务逻辑为判定依据、尽可能 AI-native——无业务冲突自动解决，有业务冲突停下交人工（AI 给建议），SHALL NOT 自动决定语义冲突解法。
- **部署驱动**：驱动项目声明的部署入口（引导实现）；无声明则停下报告。
- **执行上下文强制锁定**：[禁止] 使用无目录 git 命令；全部 git 命令 SHALL 显式 `git -C <目录>`。
- **只产测试报告**：本 skill 只产分层测试报告；环境治理报告归 `and-local-governance`、集成收口报告归 `and-integrate`。
- **git 拒绝即停**：[禁止] `git push --force`；git 命令失败 SHALL 停下报告。

## 执行步骤

### Step 0 门禁（feature worktree 执行入口）

1. 从当前会话获取会话 ID 与所在 worktree 目录。
2. 校验执行入口：当前会话 worktree 的分支为 feature 分支（非 master）。用 `python ../_shared/worktree_ops_gate.py --dir <目录>` 判定当前上下文（该模块判 master 拒绝——本 skill 语义相反：非 master 放行）。
3. master / 游离态 → **停下**，报告「验证须在 feature worktree 且当前 worktree 有代码修改」。
4. 无代码修改（工作区干净且无本次迭代提交）→ 停下报告。

### Step 1 固化（当前 feature worktree）

```bash
git -C <feature worktree> add -A && git -C <feature worktree> commit -m "<message>"
```

- commit message 基于本轮开发主题化总结；不满意可 `--amend`。
- 固化只针对当前 feature worktree 的代码修改。

### Step 2 同步主干

```bash
git -C <feature worktree> merge master --no-edit
```

- master 是绝对验证过的可信基线，先合入让冲突尽早暴露在验证之前。

### Step 3 冲突解决（业务逻辑判定）

- 无业务冲突的机械冲突 → 尝试自动解决，继续。
- 有业务冲突的语义冲突 → **停下**，给出解决建议，交人工解决；[禁止] 自动决定解法。

### Step 4 部署

```bash
# 驱动项目声明的部署入口（示例：项目提供 deploy 编排）
<项目部署入口> <env>
```

- 项目未声明部署入口 → 停下报告，不臆断。

### Step 5 测试（分层）

- `unit`（本地零依赖）/ `integration`（目标环境）/ `e2e`（目标环境，按需）。
- 按 `./norms/AGENTS-test.md` §一 分层执行。

### Step 6 生成测试报告

- 落 `dev-notes/test-reports/<feature>/`：`unit-report.md` / `integration-report.md` / `e2e-report.md`。
- 每份含：用例数 / 通过 / 失败 / 覆盖率 / 关键风险；失败字段格式 `失败：<数字>`；未执行记「未执行」。

### Step 7 推送分支

```bash
git -C <feature worktree> push -u origin <当前分支>
```

- 推送失败 → 停下报告（[禁止] `--force`）；推送成功后分支供 `and-integrate` 合并门禁消费。

## 停止纪律（git 拒绝即停 · 无异常不停止）

无异常时连续执行、不停顿，仅在以下情形停下并报告：

- **门禁不过**：master 会话 / 游离态 / 无代码修改 → 停下报告。
- **git 命令失败**：commit / merge / push 任一报错 → 停下报告，不用 `--force`。
- **语义冲突**：停下给出建议，交人工解决。
- **部署入口缺失 / 部署失败**：停下报告。
- **测试失败**：报告记录失败，不自动修复业务缺陷。
- **调用者显式中断**。

## 标准驱动

- 执行入口、验证闭环、冲突判定、部署驱动、报告体例 SHALL 运行时引用 `references/verify-standards.md`（skill 内部唯一权威，随 skill 分发）。
- 分层测试与报告落点遵循 `./norms/AGENTS-test.md` §一 / §三。

## 反触发

- master 侧合并 / 归档 / M 链收口 → `and-integrate`，不在本 skill 范围。
- 环境看管 / 游离态固化 / 会话回收 → `and-local-governance`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及开发后验证 → 不触发本 skill。

## 与共享模块的协作边界

- 执行入口门禁经 `../_shared/worktree_ops_gate.py` 判定（只读）。
- 本 skill 负责编排、冲突判定、部署驱动、报告生成与推送。
