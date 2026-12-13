# 一致性核对报告：2026.12.13-add-audit-conformance-dimension

- 迭代：`dev-notes/feature/2026.12.13-add-audit-conformance-dimension/`（批次 2026.12.13，双 change）
- diff 基线：`master...HEAD`（8 提交，分支 tip `1e2cd955`）
- 方法：逐 change 声明触面（proposal What Changes + design 决策）× 实际 diff 机械交叉 + 语义抽查（file:line 指针）；判定按证据强度（仅带 `<file>:<lines>` 证据的 CRITICAL 停闭，其余记账）

## Change 1：add-audit-conformance-dimension

| 声明触面 | 实际落地 | 判定 | 证据指针 |
|---|---|---|---|
| AGENTS-audit.md 三维度立法（维度闭集 + 29 格迁位 + X1–X7） | §3.1 维度闭集行 + 维度声明块 §3.3.1–3.3.3；行表本体按 D16 迁出 | 对齐（迁出为追加 change D16 决策，随实现演进） | `norms/core/AGENTS-audit.md:74` |
| conformance-face.md（X1–X7 细则） | 文件在场，X1/X3/X6/X7 行锚引用 | 对齐 | `skills/aind-project-audit/references/conformance-face.md:1-83` |
| SKILL.md 点名与口径同步 | frontmatter description :4 / scope :37 / 维度一览 :79 | 对齐 | `skills/aind-project-audit/SKILL.md:4,37,79` |
| run-standards 选格口径 | §一 维度点名 + 维度③适用性（:9-10 区域） | 对齐 | `skills/aind-project-audit/references/audit-run-standards.md:9` |
| 守卫测试三断言先红后绿 | `test_audit_conformance_cells.py` 断言①②③ | 对齐 | `skills/_shared/tests/test_audit_conformance_cells.py:63-101` |
| `.dsh` 镜像同步 | mirrored 8 件（local_copy_sync rc=0） | 对齐 | `check_skill_copy_sync` 输出（0 处不一致） |

## Change 2：add-meta-rule-content-boundary

| 声明触面 | 实际落地 | 判定 | 证据指针 |
|---|---|---|---|
| §六.11 修宪（4.23） | 条目 11 + 归族行 + 页脚 4.23 | 对齐 | `AGENTS.md:146,166` |
| AGENTS-audit.md 登记簿瘦列并迁出（2.2） | §3.2 登记簿指针 + §3.3 维度声明块（行表零残留，守卫断言断言）+ §1.1 落点两形态 | 对齐 | `norms/core/AGENTS-audit.md:10,88-95,97-116` |
| run-standards 吸收与单权威声明 | 头部 §六.11 消费面声明（迁出项经核原地覆盖 §二/§五） | 对齐 | `skills/aind-project-audit/references/audit-run-standards.md:3` |
| AGENTS-skill.md §四 从属声明 | line 51 从属句 | 对齐 | `norms/core/AGENTS-skill.md:51` |
| 守卫扩展 ④⑤⑥ | 断言④⑤⑥在场且绿 | 对齐 | `skills/_shared/tests/test_audit_conformance_cells.py:104-136` |

## 触碰面越界核对

本轮 diff 文件集 = 两 change 声明触碰面并集 + dev-notes 迭代产物 + openspec 工件（三件套/报告/lifecycle）——无越面文件。

## 结论

- **CRITICAL：0**（无可停项）；WARNING 2 条无位置证据记账（见下）；SUGGESTION 0。
- WARNING-1：AGENTS-audit.md §3.3 维度声明块的行清单（如「行：C4、BC1」）与 cells.md 行表存在弱耦合——行增删需两处同步（cells.md 为唯一权威，声明块为索引）；处置 = 守卫断言①已锁两侧一致性，记账不复核。
- WARNING-2：`AGENTS.md:166` §六.11 跨层引用（AGENTS-skill.md §四）进 norm-ref-direction 嫌疑清单（+1）——义务本体在 §六.11 内本地完整表述（判据句自含），按通用项口径记账，交维度②审计复核。
