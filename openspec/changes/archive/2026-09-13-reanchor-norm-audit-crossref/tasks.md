## 1. 依据重锚（skill 细则）

- [x] 1.1 `skills/audit-norms/references/audit-dimensions.md` ② 重锚：依据行改为「目标存在/章节锚 → §六.4；单向/成环 → §六.7（规则依赖判定）；可达 → 通用项」；检查项拆为「确定性(§六.4) / 语义·§六.7(单向、无环) / 语义·通用项(可达)」；判定行把「可达」标为通用项、不表述为不合规；验证：② 条不再出现「单向/可达/无环」统标通用项，含 §六.7 与「可达…通用项」
- [x] 1.2 `skills/audit-norms/SKILL.md` ② 行改为「目标存在/章节锚(§六.4)；单向/环(§六.7)；可达(通用项)」，Step 2 中「② 的循环语义」改为「② 的单向/环语义」；验证：两处与 `audit-dimensions.md` 一致
- [x] 1.3 执行 `bash skills/audit-norms/sync.sh`；验证：`diff -r --exclude=sync.sh skills/audit-norms "$HOME/.config/opencode/skills/audit-norms"` 无差异

## 2. 验收

- [x] 2.1 复核 spec 与 skill 口径一致：主 spec ② 依据映射 = skill ② 依据映射；「可达」在两者均为通用项；验证：`openspec show norm-audit --type spec` 与 `audit-dimensions.md` ② 描述一致
- [x] 2.2 归档本 change 后确认主 spec 已合并：验证：`openspec show norm-audit --type spec` 的 ② 含「§六.7」「可达 → 审计通用项」，且「判定依据指向规范正文」只把「可达」列为通用项
