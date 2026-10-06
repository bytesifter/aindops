# AndOps 运维三件套操作手册

> 面向**运行者**（团队开发者 / AI agent）：如何用 `and-verify` → `and-integrate` → `and-dev-governance`（+ 发布占位 `and-release`）完成一轮「开发 → 验证 → 集成 → 环境看管」。
> 行为标准（权威）在各 skill 内部的 `references/`；本手册只讲**怎么用、何时用、交接什么**。

## 一、四件套一览

| skill | 执行入口 | 操作对象 | 产物 |
|-------|----------|----------|------|
| `and-verify` | **非 master** worktree（`feature/<change>` 或游离态） | 当前 worktree | `dev-notes/test-reports/<feature>/`；已推 feature 分支 |
| `and-integrate` | master worktree（唯一写主干） | feature 分支 / master / change / 环境 ns | `dev-notes/governance/<ts>.md`；`dev-notes/test-reports/<master>/` |
| `and-dev-governance` | master worktree | 全部 worktree / 分支 / 会话（含游离态） | `dev-notes/governance/<ts>.md` |
| `and-release` | —（**占位 · 未实现**） | — | 被调用即停下报告，不做任何事 |

> 执行入口 = 在哪跑；操作对象 = 作用于谁。两者正交。

## 二、生命周期

```
开发(feature worktree)
   |
   v
[and-verify]  固化 -> 合 master -> 冲突 -> 部署(三态) -> 测试(三态) -> 报告 -> 推分支
   |  证据: dev-notes/test-reports/<feature>/  +  已推分支
   v
[and-integrate]  门禁(消费报告) -> merge --no-ff -> 回收该分支 ns -> 归档 -> 收口提交/发布 -> master 集成验证
   |  证据: dev-notes/governance/<ts>.md + dev-notes/test-reports/<master>/
   v
[and-dev-governance]  盘点 -> 落报告总览(动手前) -> 游离态固化 -> 清理/回收(含 ns 兜底) -> 补报告结果
   |  证据: dev-notes/governance/<ts>.md
```

- 交接只有一处：**verify → integrate**（`test-reports/<feature>/` + 已推分支）。
- **governance 是旁路**：不接在链上，随时可跑（看管本地残留、回收过期会话）。

## 三、各步要点

### and-verify（feature 侧）

1. 入口：当前会话在**非 master** worktree，且有代码修改。
2. **前置门禁**：分支携带的 changes（命名匹配 ∪ diff 派生，由 `_shared/worktree_branch_changes.py` 取）**列出未完成任务 + 交人判**（apply 没做完=停 / archive 阶段=放行），判定与理由留痕。
3. 闭环：固化（游离态先落分支；仅当有改动才 commit）→ merge master → 冲突（机械自动 / 语义停）→ 部署（**三态**）→ 测试（**三态**）→ 报告 → 推分支。
4. **部署三态**：无运行时产物 → 记「未执行」；有产物且入口就绪 → 部署；有产物但入口缺失 / 失败 → 记「部署失败」+ 环境层「未执行」，**继续**。
5. 产物必须随分支入库（`test-reports/` 在推送前提交）。

### and-integrate（master 侧）

1. 入口：master worktree 会话。
2. 门禁：消费 `test-reports/<feature>/` + `test-plans/`（档位分治 + G3）；多 change 分支**逐个** change 判；change 未完成任务 → 列出 + 交人判并留痕；G3 未过记「未合并（原因）」。
3. 合并（`--no-ff`，只本地）→ **回收该分支派生 ns** → 归档 → 收口提交 / 发布（**仅本次运行产物**；领先则 push）→ **集成验证**（部署 master + 完整测试 **三层全跑**，非门禁）。
4. 唯一写主干；不碰 master 历史滞留。

### and-dev-governance（master 侧，环境）

1. 入口：master worktree 会话。
2. 盘点 → 处置判定（`_shared`）→ **报告总览节先落盘（动手前）** → 游离态固化（**非当前会话**）→ 清理 / 回收 → **报告结果节补落**。
3. ns 回收是**兜底**（主回收在 integrate 合并时）。
4. 不碰 feature 态脏对象（归 verify）、不做合并 / 归档（归 integrate）。

### and-release（占位）

- 未实现；被调用即停下报告。未来管「master 发布：版本 / tag」。

## 四、停止纪律（少用阻断）

- **只在「目标塌」时停**：入口不对 / 前置不满足 / 语义冲突 / git 写失败 / 调用者中断。
- **其余失败记账 + 继续到出报告**：部署失败、测试失败 / 未执行、门禁未过、归档报错、集成验证失败、环境回收失败。
- 原则：**能走到报告就走到报告**——失败也是证据。

## 五、集群操作与 ns

- **变更类**集群动作（集群部署 / 应用部署 / 应用升级）**必须经项目部署入口**；**测试验证类**只读访问可直连。
- 命名空间 `ns = <项目前缀>-<seed>`：**前缀属项目部署配置、由入口合成**；skill 只传 seed。
- ns 生命周期：verify 部署 feature ns → integrate 合并后回收（主）→ governance 清理时兜底（次）。
- 权威：`skills/_shared/references/deploy-contract.md`。

## 六、与共享引擎的关系

- 三件套的判定经 `skills/_shared/`（`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_branch_changes`，均**只读**）；skill 负责编排与写操作。
- 契约见 `skills/_shared/references/`（inventory / gate / classify / deploy-contract）。

**最后更新**：2026-10-06
**版本**：1.1
**相关文件**：./process-vision.md（愿景）、../AGENTS.md（规范路由）、../skills/and-verify/SKILL.md 等
