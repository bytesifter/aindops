## 1. 建立 audit-norms skill

- [x] 1.1 创建 `skills/audit-norms/SKILL.md`：frontmatter（name: audit-norms、description、version、metadata）+ 工作流（读规范体系 → 8 维度审计 → 只读报告），验证：文件存在且含 8 维度索引与反触发边界
- [x] 1.2 创建 `skills/audit-norms/references/audit-dimensions.md`：逐维度判定细则（① 归属与加载 ② 交叉引用 ③ 边界与重复 ④ 内部一致性 ⑤ 可执行性/正确性 ⑥ 元数据 ⑦ 语言政策 ⑧ 时效性），每条注明"确定性 / 语义"及依据的元规则，验证：8 维度齐全、每维度有检查项与依据
- [x] 1.3 创建 `skills/audit-norms/sync.sh`：部署到 `~/.config/opencode/skills/audit-norms/`（对齐现有 audit skill），验证：脚本可执行且内容与 `audit-design-system/sync.sh` 同构

## 2. 确定性检查

- [x] 2.1 扩展 `.githooks/check-spec-consistency.sh` 覆盖 2 个确定性维度中尚缺的项：交叉引用可达/无环（②）、元数据齐全无重复（⑥）（⑦ 中英夹杂/加粗模态已具备），验证：脚本运行输出 `OK`，且新增检查在 `test-check-spec-consistency.sh` 有对应用例

## 3. 部署与冒烟

- [x] 3.1 运行 `skills/audit-norms/sync.sh` 部署到用户级目录，验证：目标目录含 SKILL.md 与 references/
- [x] 3.2 冒烟：对当前规范体系跑一次 audit-norms，验证：产出可按八维度分组的只读问题清单（人工确认结构）

## 4. 校验与收尾

- [x] 4.1 运行 `openspec validate add-norm-audit-skill --strict`，验证：无 ERROR
- [x] 4.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
