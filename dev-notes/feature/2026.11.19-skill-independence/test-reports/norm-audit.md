# 规范体系审计（内容面 = norm · 范围收敛至本轮改动面）

- 审计载体：`and-norm-audit`（本轮范围收敛：`AGENTS-skill.md` §三 两处改写、`mode-system.md` §2、`retired-names.yaml` 4 条）
- 机械面：`python skills/_shared/tests/check_norms.py .` → rc=0（0 errors / 0 warnings）
- 判据：八维度（归属与加载 / 交叉引用 / 边界与重复 / 内部一致性 / 可执行性 / 元数据 / 语言政策 / 时效性）

| 维度 | 结论 | 证据 / 说明 |
|---|---|---|
| 归属与加载 | pass | 改写落在 `norms/AGENTS-skill.md` §三（触发层，skill 开发时加载）；`mode-system.md` 仅补口径，不改归属 |
| 交叉引用 | pass | 引用均为相对路径 + `§` 锚（`../docs/technical/mode-system.md` §4、`../../norms/AGENTS-skill.md` §三）；`check_norms` 死引用 0 |
| 边界与重复 | pass | 删除「包多 mode / >3 复核」旧规则，未在别处复制；`mode-system` §2 示例同步更新为「当前形态例外」 |
| 内部一致性 | pass | 一 skill 一 mode 与 checker（`mode_issues` 至少一行 mode）一致；命名动作段动词与 `retired-names` 旧名清零一致 |
| 可执行性 | pass | `check_skill_contracts.py` 已按新规则断言（mode 表 / 命名 / 旧名 / 章结构） |
| 元数据 | pass | `AGENTS-skill.md` 3.1（2026-11-19）、`mode-system.md` 3.1（2026-11-19）；retired-names 新条目带 since |
| 语言政策 | pass | 全部简体中文；技术术语（mode / skill / gate 等）保留英文 |
| 时效性 | pass | 两文件「最后更新」均为 2026-11-19 |

## 结论

- **pass**，findings 0；无 needs_human。
- 范围说明：本轮未做全仓规范八维度深审（非本迭代改动面）；全仓审计仍由 `and-norm-audit` 单独触发。

**最后更新**：2026-11-19
**版本**：0.1
