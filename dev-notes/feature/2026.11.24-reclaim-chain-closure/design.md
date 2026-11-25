# 迭代技术方案：reclaim-chain-closure

- 分支：feature/reclaim-chain-closure
- 批次：2026.11.24

## 背景与约束

- 判据层已完备且不动：分支可删性 = `skills/_shared/references/reclaim-contract.md` §二（对本地 master 的 ancestor 成立）；内容可还原 = `safety-redlines.md` §三；授权三档与四态账 = `reclaim-contract.md` §一 / §三；盘点三态与记因 = `inventory-contract.md`。本轮问题是**对象可见性**与**授权执行面**，不是判据缺失。
- 目标机 bare 仓无工作树：`git stash list` 报「must be run in a work tree」；`branch -d` 的「已合并」检查**先看 upstream、再看 HEAD**，故基线陈旧只对**无 upstream** 的 ref 造成假拒。
- 盘点 JSON 字段面受范围过滤契约约束：新增对象面 [必须] 同轮登记 `FILTER_TYPES` / `FACE_SOURCE_KEYS` / summary 投影映射，否则 `--only` 视其为未知面。
- 三态纪律：任一源不可得 [必须] 记 `unobserved:<reason>` 并置 `null`，[禁止] 用空集冒充；`ls` 子面不可得只置子项为未观测并出一行记因。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 会话枚举改「全域前缀归属 + 分隔符边界」，`category` 沿用既有三值 | 孤儿目录只需可见，`orphan` 定义已覆盖；新增枚举会打穿契约闭集、报告分区键与 classify 矩阵 | 新增 `worktree-missing` 取值：否决（三处契约同时破） |
| D2 | stash 面双源；bare 侧用 reflog + `diff A^ A` + 第三父 `^3`；`restorable` 统一排除 `refs/stash` | bare 无工作树使 `stash list` 不可用；`--all` 含 `refs/stash` 自身致活 stash 恒判可还原（实测假绿） | 继续用 `stash list`：否决（bare 报错）；保留 `--all`：否决（假绿） |
| D3 | 目标机分支与工作树合并为 `fetch_target_side` 一次 ssh 双面；A 表 identity 泛化为 `<worktree-name>` | 复用同一 porcelain 面板零新增往返；detached 树无 `<branch>` 可填 | 新增 `target-worktree-detached` 对象类型：否决（与既有类型几乎无差别、放大维护面）；不动 A 表：否决（报告有对象而 C 表无类型） |
| D4 | 判据与守卫分离；**先探 `%(upstream)`** 决定是否对齐基线 | 与 `safety-redlines.md` §三 末条「摘 upstream 去误因」同一逻辑；判据始终是本地 ancestor，`-d` 只作守卫 | 直接把判据改成「对本地 master」并弃用 `-d`：否决（放弃 git 侧守卫） |
| D5 | 授权单元 = 树 + 其 ref（回到 `reclaim-contract.md` §一「批量清单 + 一次授权」原义） | 原契约的授权单位本就是「残留批」；实现拆两轮属执行面偏离 | 维持按对象类型逐轮授权：否决（结构上必留残留） |

## 关键取舍

- **不新立判据、只让执行面回到既有契约**：代价是三份标准文本与报告模板改动、一次目标机基线快进（可还原、不改写提交）；收益是准入自证链条短。
- **目标机 stash 可还原改为远端三态**：代价是每次盘点多一次 ssh（10s 超时）、远端起算 `rev-list`；收益是不再把假绿复制到新来源。远端不可判记 `undecidable`，[禁止] 默认判可还原。
- **`update-ref -d` 仅作「去误因失败」时的既有 `authorized` 通道复用**：代价仍为逐对象授权 + 尖端 SHA 留痕；放弃「新增旁路判据」路径。
- **未合并对象的门槛不放宽**：授权单元只解决授权与候选面，甲档逐对象授权与丢失清单义务原样保留。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
