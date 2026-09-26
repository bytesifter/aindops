## 1. 收紧 skill 层级与依据

- [x] 1.1 `skills/audit-norms/SKILL.md` 增「层级与范围」段：本 skill 是工具、以规范元规则为给定标准、审规范文件、不判元规则本身；规范为权威、skill 只读不定义，验证：段落含"工具定位 / 给定标准 / 不判元规则本身 / 单向层级"要点
- [x] 1.2 `skills/audit-norms/references/audit-dimensions.md`：所有「依据」改引规范**正文**（`AGENTS.md` §六 / `AGENTS-*.md` 条款），不再出现 `norm-layer-model` 等内部 spec 名；④ 内部一致性、⑧ 时效性 显式标注为「审计方法的通用项」并给判定口径，验证：文件内无内部 spec 名，④⑧ 有通用项标注

## 2. 部署

- [x] 2.1 运行 `skills/audit-norms/sync.sh` 重新部署，验证：用户级目录 `~/.config/opencode/skills/audit-norms/` 内容与源一致

## 3. 校验与收尾

- [x] 3.1 运行 `openspec validate clarify-norm-audit-scope --strict`，验证：无 ERROR
- [x] 3.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
