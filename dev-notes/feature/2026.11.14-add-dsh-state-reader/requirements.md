# 迭代需求：2026.11.14 add-dsh-state-reader

- 分支：feature/add-dsh-state-reader
- 批次：2026.11.14

## 需求清单

- R-1 DSH 装配面的项目锚点与会话清单可解析：目录名快路径 + 首帧 / 投影 `identity.cwd` 校验，碰撞记 `ambiguous`、未命中记 `not-found`，[禁止] 路径前缀猜测
- R-2 会话双形态覆盖：top-level `session-<id>/` 与 subagent 裸 UUID `<id>/` 同时入列；subagent 首帧 `parentSession` 映射为 `parent_id`
- R-3 投影缺失时目录兜底并记 `cache-miss`；投影、目录均缺不得当作「无会话」
- R-4 归档态按 `workspace.json` 的 `global.archivedSessionIds` 判定；subagent 继承父会话归档态，父不可解析记 `unknown`（[禁止] 默认判活）
- R-5 闲置口径取会话文件 `session.v4.jsonl.zstd` 的**文件** mtime，输出 `idle_source=file-mtime`；[禁止] 目录 mtime
- R-6 工作树与分支面以 `git worktree list --porcelain` 为事实，输出 `worktree_source=git`；宿主无注册表时 `unregistered_worktrees=null`、E3 记 N/A（[禁止] 空表差集）
- R-7 契约与消费方同步：`inventory-contract` 补 DSH 端点 / 四对象映射 / 记因值 / 能力登记表；audit / tidy / discard 与报告模板改为指针消费
- R-8 §六 身份链补步：DSH 建树 name 传 change 名 → `git switch -c feature/<change>` → 确认非空分支；裸 `<change>` 分支 fail-closed；降级条款改为可执行判据
- R-9 opencode 源链行为不回归：既有 db → API → CLI 回退、输出结构与测试断言保持不变

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 项目锚点是全部 DSH 会话面的前置；错误锚点会系统性漏读 |
| R-2 | P1 | 双形态覆盖决定会话数与父子关系是否完整 |
| R-3 | P1 | 投影是缓存，缺失必须兜底，否则「无会话」误报 |
| R-4 | P1 | 归档继承影响活跃清单正确性，默认判活会污染在途看板 |
| R-5 | P1 | 闲置判定是 tidy 回收的唯一信号；目录 mtime 会系统性偏大 |
| R-6 | P1 | 工作树面跨宿主零成本，且 E3 误报会制造假孤儿 |
| R-7 | P1 | 消费方拿不到新口径会把 N/A 误做成动作 |
| R-8 | P2 | 身份链补步只影响 DSH 建树后的分支落点，代价低但必要 |
| R-9 | P2 | 回归面由既有测试守护，无需新功能 |

## 判据摘要

- R-1：`test_dsh_source.py` 覆盖 mangled 投影、双形态目录、`ambiguous`、`not-found`；实跑 `project_id_source=dsh`
- R-2：`test_dsh_sessions.py` 断言 subagent `parent_id` 取首帧 `parentSession`，与投影无关
- R-3：投影缺失用例断言 `title` 为空且 `source=dir-scan`、`source_reasons` 含 `cache-miss`
- R-4：归档命中 top-level 被排除、subagent 随父排除；父不可解析保留并记 `archived=null` / `parent-unknown`
- R-5：断言 `time_idle` 来自会话文件 mtime、`idle_source=file-mtime`；实现不读目录 mtime
- R-6：`test_git_worktrees.py` 解析四字段；实跑工作树清单与 `git worktree list` 逐条一致，`worktree_source=git`、`unregistered_worktrees=null`
- R-7：`inventory-contract` 新增取值均可在引擎输出中找到；三个消费方 skill 均含契约指针；`check_skill_contracts.py` 0 命中
- R-8：`test_identity_chain_requires_feature_prefix`：`feature/<change>` → `ok`，裸 `<change>` → `missing`；`check_norms.py` 无新增错误
- R-9：`test_worktree_inventory.py` 既有 opencode 用例全绿；全量 `pytest skills/_shared/tests` 409 通过

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
