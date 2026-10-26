# Tasks

> 上游引用说明：本变更无新增行为设计，不涉及愿景 / 架构 / 技术方案层（全仓 grep 已核实 `docs/` 零提及）。上游依据 = 已归档 change `fix-worktree-orphan-residue`（工具来源）与 `dev-notes/analysis/ai-native-practice/README.md` 演化债表第 5 行（删除依据的审计结论）。
>
> 文档影响分析（AGENTS-docs §三）：「移除 / 废弃」映射行要求 CHANGELOG.md——本项目无此文件（已核实），豁免；受影响活文档仅 `dev-notes/analysis/ai-native-practice/README.md`（任务 2.3 覆盖）。`dev-notes/governance/` 与 `dev-notes/test-reports/` 为证据快照，不改写（design 决策 2）。

## 1. 移除前基线（引用面测试先行）

- [x] 1.1 编写并运行引用面核查测试：全仓 grep `orphan-reclaim|reclaim\.py`，核对命中仅限①证据快照（`dev-notes/governance/`、`dev-notes/test-reports/fix-worktree-orphan-residue/`）②本 change 目录，且 `skills/`、`openspec/specs/`、`docs/` 零命中；基线结果留存于本 change 目录（验证方式：grep 命令输出与基线清单一致）

## 2. 工具移除实现

- [x] 2.1 实现工具目录移除：删除 `scripts/opencode-orphan-reclaim/` 整目录（`reclaim.py` / `README.md` / `report-template.md`），验证方式：`git status --porcelain` 显示且仅显示该目录 3 个 `D`
- [x] 2.2 实现 `.gitignore` 配套清理：删除第 31-32 行（工具注释 + `/plan.json` pattern），验证方式：diff 仅 -2 行、无其他行变动
- [x] 2.3 文档更新：`dev-notes/analysis/ai-native-practice/README.md` 演化债表第 5 行摘除「orphan-reclaim 脚本」项及其路径引用（该行另两项——CLI spec 写死 command 文件、.opencode 挂载——保留，不整行删），验证方式：该表全文无 `orphan-reclaim` 字样且第 5 行仍存在

## 3. 回归核查（跨任务集成检查）

- [x] 3.1 复跑引用面核查测试并与 1.1 基线对比（命中增量应为零，仅证据快照与 change 目录）；`git status --porcelain` 核对总改动面 = 1 目录删除 + `.gitignore` -2 行 + README 1 行修改、无超出声明的改动；运行 `openspec validate --change remove-orphan-reclaim-tool` 确认通过（验证方式：三项检查输出全部符合预期）
