# Tasks

## 1. 目录移动

- [ ] 1.1 新建 `norms/` 目录，`git mv` 全部 `AGENTS-*.md`（15 个）与 `agents-defaults.yaml` 到 `norms/`；验证：norms/ 含 16 个文件，根目录仅剩 AGENTS.md + README + cli/ skills/ docs/ openspec/ .gitignore .opencode
- [ ] 1.2 确认根 `AGENTS.md` 保留在根目录（opencode 发现机制硬约束）；验证：根 AGENTS.md 存在，norms/ 不含 AGENTS.md

## 2. 引用更新

- [ ] 2.1 更新根 `AGENTS.md` 路由表：所有 `./AGENTS-x.md` → `./norms/AGENTS-x.md`、`./agents-defaults.yaml` → `./norms/agents-defaults.yaml`；验证：路由表引用均含 norms/ 前缀
- [ ] 2.2 更新 15 个规范文件内部交叉引用：`./AGENTS-y.md` → `./norms/AGENTS-y.md`；验证：全文扫描 norms/ 下无 `./AGENTS-` 裸引用（均带 norms/ 前缀）
- [ ] 2.3 检查 README 及 docs/ 中是否有指向根目录 AGENTS-*.md 的路径引用，如有更新为 norms/；验证：仓库当前文档无裸 `AGENTS-*.md` 路径（除 AGENTS.md 本身）

## 3. 验证与归档

- [ ] 3.1 端到端验证 skill 规范定位：经项目根 AGENTS.md 能定位到 norms/ 下的适用规范（抽查 and-norm-audit 或 and-validate-article 的定位逻辑）；验证：AGENTS.md 路由表更新后 skill 指引路径可达 norms/ 文件
- [ ] 3.2 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
- [ ] 3.3 归档本 change：`openspec archive` 后 `openspec validate --all` 通过；验证：validate 全绿
