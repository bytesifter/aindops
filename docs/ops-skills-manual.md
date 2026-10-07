# 收口与看管 skill 操作手册

> 面向**运行者**（团队开发者 / AI agent）：如何用 `and-qualify` → `and-admit` → `and-tidy`（+ 发布占位 `and-release`）完成一轮「开发 → 验证 → 集成 → 环境看管」。
> 行为标准（权威）在各 skill 内部的 `references/`；本手册只讲**怎么用、何时用、交接什么**。

## 一、四件套一览

| skill | 执行入口 | 操作对象 | 产物 |
|-------|----------|----------|------|
| `and-qualify` | **非 master** worktree（`feature/<change>` 或游离态） | 当前 worktree | `dev-notes/test-reports/<feature>/`；已推 feature 分支 |
| `and-admit` | master worktree（唯一写主干） | feature 分支 / master / change / 环境 ns + worktree / 分支 | `dev-notes/governance/<ts>.md`；`dev-notes/test-reports/<master>/` |
| `and-tidy` | master worktree | 全部 worktree / 分支 / 会话（含游离态） | `dev-notes/governance/<ts>.md` |
| `and-release` | —（**占位 · 未实现**） | — | 被调用即停下报告，不做任何事 |

> 执行入口 = 在哪跑；操作对象 = 作用于谁。两者正交。

## 二、生命周期

```
开发(feature worktree)
   |
   v
[and-qualify]  固化 -> 合 master -> 冲突 -> 部署(三态) -> 测试(三态) -> 报告 -> 推分支
   |  证据: dev-notes/test-reports/<feature>/  +  已推分支
   v
[and-admit]  门禁(消费报告) -> merge --no-ff -> 回收 ns + 删 worktree/分支 + 核查 -> 归档 -> 收口提交/发布 -> master 集成验证
   |  证据: dev-notes/governance/<ts>.md + dev-notes/test-reports/<master>/
   v
[and-tidy]  盘点 -> 落报告总览(动手前) -> 游离态固化 -> 清理审计 + 兜底(含 ns) -> 补报告结果
   |  证据: dev-notes/governance/<ts>.md
```

- 交接只有一处：**verify → integrate**（`test-reports/<feature>/` + 已推分支）。
- **governance 是旁路**：不接在链上，随时可跑（看管本地残留、回收过期会话）。

## 三、各步要点

### and-qualify（feature 侧）

1. 入口：当前会话在**非 master** worktree，且有代码修改。
2. **前置门禁**：分支携带的 changes（命名匹配 ∪ diff 派生，由 `_shared/worktree_branch_changes.py` 取）**列出未完成任务 + 交人判**（apply 没做完=停 / archive 阶段=放行），判定与理由留痕。
3. 闭环：固化（游离态先落分支；仅当有改动才 commit）→ merge master → 冲突（机械自动 / 语义停）→ 部署（**三态**）→ 测试（**三态**）→ 报告 → 推分支。
4. **部署三态**：经**标准入口 `deploy/deploy.sh`**（git 级接口：`--env <active> --seed <当前分支>`），先 **ensure-ready**（探就绪读面 `check`；未就绪驱动入口 `init`）。无运行时产物 → 记「未执行」；有产物且就绪 → 部署；未声明 / 未就绪 / 无运行时 → 提示 + 环境层「未执行」，**继续**。
5. 产物必须随分支入库（`test-reports/` 在推送前提交）。

### and-admit（master 侧）

1. 入口：master worktree 会话。
2. 门禁：消费 `test-reports/<feature>/` + `test-plans/`（档位分治 + G3）；多 change 分支**逐个** change 判；change 未完成任务 → 列出 + 交人判并留痕；G3 未过记「未合并（原因）」。
3. 合并（`--no-ff`，只本地）→ **回收该分支派生 ns + 删该 feature 的 worktree / 分支 + 核查** → 归档 → 收口提交 / 发布（**仅本次运行产物**；领先则 push）→ **集成验证**（经标准入口部署 master，先 ensure-ready + 完整测试 **三层全跑**，非门禁）。
4. 唯一写主干；不碰 master 历史滞留。

### and-tidy（master 侧，环境）

1. 入口：master worktree 会话。
2. 盘点 → 处置判定（`_shared`）→ **报告总览节先落盘（动手前）** → 游离态固化（**非当前会话**）→ **清理审计 + 兜底** → **报告结果节补落**。
3. worktree / 分支的删除**归 `and-admit`**（合并时）；本 skill **审计**其是否真删、发现残留则**兜底**；ns 回收是**兜底**（主回收在 and-admit 合并时）。均经**标准入口**。
4. 不碰 feature 态脏对象（归 verify）、不做合并 / 归档（归 integrate）。

### and-release（占位）

- 未实现；被调用即停下报告。未来管「master 发布：版本 / tag」。

## 四、停止纪律（少用阻断）

- **只在「目标塌」时停**：入口不对 / 前置不满足 / 语义冲突 / git 写失败 / 调用者中断。
- **其余失败记账 + 继续到出报告**：部署失败、测试失败 / 未执行、门禁未过、归档报错、集成验证失败、环境回收失败。
- 原则：**能走到报告就走到报告**——失败也是证据。

## 五、集群操作与 ns

- **变更类**集群动作（集群部署 / 应用部署 / 应用升级）**必须经标准入口 `deploy/deploy.sh`**（动词经 `--help` 识别；就绪读面 `check --json`）；**测试验证类**只读访问可直连。
- skill ↔ 入口是 **git 级接口**：只传 `--env <active> --seed <当前分支>`；「以该 ref 构建并部署」归入口；skill 不 clone / init / 搬源码 / 诊断环境。
- 命名空间 `ns = <项目前缀>-<seed>`：**前缀属项目部署配置、由入口合成**；skill 只传 seed。
- 就绪三态：① 未声明 / ② 未就绪 / ③ 无运行时 → 提示 + 记「未执行」，不阻断闭环。
- ns / worktree / 分支生命周期：and-qualify 部署 feature ns → and-admit 合并后回收 ns + 删 worktree/分支（主）→ and-tidy 审计 + 兜底（次）。
- 权威：`skills/_shared/references/deploy-contract.md`。

## 六、与共享引擎的关系

- 三件套的判定经 `skills/_shared/`（`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_branch_changes`，均**只读**）；skill 负责编排与写操作。
- 契约见 `skills/_shared/references/`（inventory / gate / classify / deploy-contract）。

**最后更新**：2026-10-07
**版本**：1.2
**相关文件**：./process-vision.md（愿景）、../AGENTS.md（规范路由）、../skills/and-qualify/SKILL.md 等
