# 规范审计报告（本轮规范面 · aind-norm-audit）

- 时间：2026-12-09
- 迭代：`2026.12.09-checker-consistency`（内容面 `mixed` 的 norm 面）
- 审计对象：本轮 diff 触及的规范面——根 `AGENTS.md` §六.2、`norms/core/AGENTS-skill.md` §7.2、`norms/flow/AGENTS-deploy.md` §九、`docs/reference/mode-matrix.md` / `skill-map.md` 页脚、`skills/aind-design-audit/{SKILL.md,references/audit-standards.md}`、三份 `SKILL.md` 页脚删除
- 执行方式：确定性面 = `skills/_shared/tests/check_norms.py .`（rc=0，errors 0 / warnings 11 存量 advisory）；语义面 = AI 按八维度逐项判定

## 结论

**pass**（无不合规项；2 条 `note` 为合规的迁移记录；11 条 advisory 为存量且本轮未新增）

## 八维度判定

| 维度 | 类型 | 判定 | 依据 / 事实 |
|---|---|---|---|
| ① 归属与加载 | 确定+语义 | 合规 | 层成员仍只在 §二 维护；本轮未改层表。`check_norms` ① rc=0 |
| ② 交叉引用 | 确定+语义 | 合规 | 目标存在 / 锚解析 rc=0；本轮新增指针（`references/audit-standards.md` §适用范围、`../../references/report-contract.md` §五）均可解析；`norm-ref-direction` 11 条与基线同数、无新增 |
| ③ 边界与重复 | 语义 | 合规 | §六.2 版本分派只改口径、未复制他处规则；§九 机器口径扩 specs 为同一权威文件内的范围扩展，未另立正文 |
| ④ 内部一致性 | 语义 | 合规 | 三份 SKILL 页脚删除后，版本锚唯一（frontmatter）；`AGENTS-skill` §7.2 与 §五 版本条款不再冲突 |
| ⑤ 可执行性 / 正确性 | 语义 | 合规 | 新守卫判据可机械执行（`norm-path-existence`）；白名单闭集与示例豁免均有单测；事实断言均有出处（本仓实测） |
| ⑥ 元数据 | 确定 | 合规 | `check_norms` ⑥ rc=0；根 `AGENTS.md` 页脚 2026-12-09 / 4.18；两份 docs 页脚已校正到正文末次改动日（2026-12-06） |
| ⑦ 语言与表述 | 确定 | 合规 | `check_norms` ⑦（模态 / SHALL-MUST / 中英夹杂）rc=0 |
| ⑧ 时效性 | 语义 | 合规 | 本轮修订以当轮实测为准（路径探测 199/11、29 份 SKILL 页脚 0、schema 11→0） |

## findings

| 级别 | 位置 | 事实 | 处置 |
|---|---|---|---|
| note | `norms/core/norm-ownership-contract.md:49` | `norms/business/` / `norms/defaults/` 出现于「3.x BREAKING 迁移后果」句 | 合规（§六.6 允许的约定后果）；守卫记 `note`，不删迁移记录 |
| note | 同上 | 同上（第二条 token） | 同上 |
| advisory（存量） | `norm-ref-direction` 11 条 | 跨层承载引用清单 | 与 master 基线同数，本轮未新增；交 AI 复核面 |
| 通用项 | `check_norms` 白名单 5 项 | 外置层 / 下游文档类型 / 已删除别名 / 退役层 | 经验项，已由单测锁定集合；后续按噪音收敛 |

## 说明

- 本报告只覆盖**本轮规范面改动**（审计范围 = 迭代 diff），不外推全仓存量；全仓形态审计由治理面按轮执行。
- 报告 [禁止] 作为 `aind-feature-admit` 合并门禁输入（门禁只消费分层 `summary.json`）。
