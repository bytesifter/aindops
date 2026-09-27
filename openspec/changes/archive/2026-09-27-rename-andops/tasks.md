# Tasks

## 1. 文档改名

- [x] 1.1 更新 `README.md` 标题与描述：`MyAgents.md — 团队规范中心` → `AndOps — AI Native for DevOps`，仓库内容清单中的自称同步更新；验证：grep README 无 `MyAgents` 残留，标题为 AndOps
- [x] 1.2 更新 `docs/process-vision.md` 中的项目自称（如含"myagents.md 仓库"）为 AndOps；验证：grep docs/ 无当前自称残留
- [x] 1.3 检查根 `AGENTS.md` 是否含项目自称，如有则更新为 AndOps；验证：根 AGENTS.md 不含 myagents 自称
- [x] 1.4 扫描其余当前文档（README/docs 外）中的"myagents.md 仓库/本项目"自称并更新；验证：全文扫描区分"当前自称"（已改）与"历史/示例引用"（保留）

## 2. 迁移说明

- [x] 2.1 在 README 增加"仓库改名迁移说明"：目录 `D:/code/myagents.md` 与远端 `myagents.md.git` 改名需手动处理，受影响点（其他项目 AGENTS.md 指针、opencode `references.agents.path`）逐项列出；验证：README 含迁移说明小节，受影响点清单完整

## 3. 集成验证

- [x] 3.1 验证改名完整性：README/docs/根 AGENTS.md 当前自称统一为 AndOps，历史 change 中 myagents.md 引用保留未动；验证：grep 结果区分两类引用且符合预期
- [x] 3.2 归档本 change：`openspec archive` 后 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
