# 迭代测试计划：2026.11.14 add-dsh-state-reader

- 分支：feature/add-dsh-state-reader
- 批次：2026.11.14

## 覆盖取舍

- R-1 至 R-9 全部落在 `skills/_shared/` 的纯函数与小模块，主要由 unit 层覆盖；DSH 读取器以临时目录构造双形态会话、投影、workspace 与 git 输出，不依赖真实宿主。
- systest 覆盖 skill 契约守卫、shell 套件与报告模板引用，验证消费方指针与副本同步未回潮。
- e2e 不覆盖：本变更不新增部署对象、不改入口动词与运行时链路；零工作负载 e2e（build/up/check/smoke/recycle）对本变更无增量判别力，且 DSH 读取不经目标环境。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "DSH 源、会话投影 / 归档 / 闲置、git 工作树解析与源链回归均为纯函数，适合 pytest 直接覆盖"
  - layer: systest
    stance: needed
    reason: "skill 契约守卫、shell 套件与 .dsh 副本同步需真实仓库结构验证，防止消费方判据与指针回潮"
  - layer: e2e
    stance: not_needed
    reason: "本变更不新增部署对象、不改入口动词或运行时链路，零工作负载 e2e 无增量判别力"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿（409 项，含 `test_dsh_source` / `test_dsh_sessions` / `test_git_worktrees`）；opencode 既有用例零回归。
- systest：`check_skill_contracts.py` 0 处命中；`check_skill_copy_sync.py` 0 处不一致；`check_norms.py` errors / warnings 均为 0。
- 集成抽样：DSH 自仓盘点工作树清单与 `git worktree list` 逐条一致；`source_reasons` 含 `dsh-projcache`；`idle_source=file-mtime`；E3 记 N/A。
