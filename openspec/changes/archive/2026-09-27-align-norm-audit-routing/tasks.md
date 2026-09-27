# Tasks

## 1. skill 定位改造

- [x] 1.1 修改 `skills/and-norm-audit/SKILL.md` Step 0：从"确认存在 `AGENTS.md` 与 `AGENTS-*.md`"改为"读根 `AGENTS.md` 路由表（§二 层归属表），经其路径定位 `AGENTS-*.md` 与 `agents-defaults.yaml`（如 `norms/AGENTS-x.md`）"；验证：Step 0 不再假设同目录，含"经路由表解析路径"表述
- [x] 1.2 修改 `skills/and-norm-audit/references/audit-dimensions.md` 引用目标检查：从"`./AGENTS-x.md` 是否存在"改为"按路由表解析规范文件所在目录后判断引用目标存在"；验证：引用检查描述含"按路由表解析目录"，不再假定 `./AGENTS-x.md` 与规范文件同根

## 2. 验证

- [x] 2.1 在 AndOps 仓库（AGENTS-*.md 已在 norms/）运行 and-norm-audit，确认能经路由表定位 norms/ 下规范文件、八维度审计正常；验证：审计输出覆盖 norms/ 下全部规范文件，无"文件不存在"误报
- [x] 2.2 `openspec validate --all` 通过（spec delta 合法）；验证：validate 全绿
- [x] 2.3 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/norm-audit/spec.md` 含新定位需求且 `openspec validate --all` 通过；验证：主 spec 更新、validate 全绿
