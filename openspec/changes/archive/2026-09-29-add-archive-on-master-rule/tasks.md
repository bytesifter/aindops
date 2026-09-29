# Tasks

## 1. AGENTS-openspec.md 规则正文与钩子

- [x] 1.1 在 `norms/AGENTS-openspec.md` 新增「五、归档时机」节（位于 §四 工具用法之后、元数据之前）：[必须] 归档（含 spec 合并进主 spec）在 master 分支上执行；[禁止] 在 feature worktree 上执行归档，feature 合入 master 后再归档；验证：文件含「五、归档时机」节且含 master 分支约束
- [x] 1.2 在 `norms/AGENTS-openspec.md` §二 openspec-archive-change 阶段检查表新增一行：`| 归档前 | 当前 worktree 处于 master 分支（feature worktree 不执行归档）| ./norms/AGENTS-openspec.md §五 |`；验证：archive 阶段表含 master 分支检查行且依据列指向 §五
- [x] 1.3 更新 `norms/AGENTS-openspec.md` 尾部版本 2.4 → 2.5、「最后更新」为 2026-09-28；验证：尾部版本字段为 2.5

## 2. 验证与归档

- [x] 2.1 验证 `AGENTS-project.md` 未被修改（无 openspec 归档规则混入）、`AGENTS.md` §二 路由表无需变更（无新规范文件）；验证：git diff 确认 AGENTS-project.md 无本 change 相关改动
- [x] 2.2 运行 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
- [ ] 2.3 归档本 change（**在 master worktree 执行**，遵守新规则）后再次 `openspec validate --all` 通过；验证：validate 全绿
