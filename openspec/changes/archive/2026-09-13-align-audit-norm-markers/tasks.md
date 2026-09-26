## 1. 对齐审计说明书

- [x] 1.1 更新 `skills/audit-norms/references/audit-dimensions.md` ⑦：改为指针式检查项「模态标记是否符合 `AGENTS.md` §六.3（当前三档 `[必须]`/`[禁止]`/`[推荐]`）；是否存在用加粗承担模态」，并注明由脚本 #11 / #14 判定；验证：该文件不含 `[参考]`，⑦ 条款含 `§六.3` 与三档
- [x] 1.2 执行 `bash skills/audit-norms/sync.sh` 并核对部署副本；验证：`diff -r --exclude=sync.sh skills/audit-norms "$HOME/.config/opencode/skills/audit-norms"` 无差异

## 2. 验收

- [x] 2.1 复核 skill 内无四档 / `[参考]` 残留；验证：`skills/audit-norms/` 下 grep `[参考]` 无输出
