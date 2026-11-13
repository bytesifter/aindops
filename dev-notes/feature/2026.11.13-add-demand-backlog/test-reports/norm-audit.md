# 规范体系审计报告（and-norm-audit · 内容面路由 norm）

- 审计范围：本轮触碰面——`norms/AGENTS-priority.md`（v0.2）、`norms/AGENTS-docs.md`（§1.2 / §1.8 / §三）、`norms/AGENTS-project.md`（§6.3）、`norms/AGENTS-glossary.md`（v1.4）、`norms/retired-names.yaml`、`norms/agents-defaults.yaml`（layout 两行）、`dev-notes/backlog.md`（头部立法 v1.0）、`docs/charter.md`（v1.8）
- 确定性段：`check_norms.py .`（AGENTS.md §六声明的规范一致性检查器，绝对路径运行）→ `errors: 0, warnings: 0`（2026-11-13 实测）
- 判定依据：`AGENTS.md` §六 元规则族 + 各触碰文件自身条款；只读不自动修；不引入严重度分级

## 一行结论

本轮规范立法与改名在确定性五维（①②④⑥⑦）全绿；语义四维（③④⑤⑧）逐项判定通过，1 条信息项（单写者位置约束无机械强制）记「非不合规」。

## 八维度判定板

| 维度 | 判定 | 依据与证据 |
|------|------|-----------|
| ① 归属与加载 | 通过 | priority / docs 触发层加载条件未变（`AGENTS.md` §二）；backlog.md 头部加载指针已入 priority §九 就近行 |
| ② 交叉引用 | 通过 | check_norms ② 维零发现（引用目标存在 + 章节锚可解析）；glossary 新词条指针式不释义（§六.7）；改名后活跃引用零残留（grep 白名单校验在案） |
| ③ 边界与重复 | 通过 | 台账 schema 唯一权威 = `dev-notes/backlog.md` 文件自身，`AGENTS-docs.md` §1.8 只给位置与类型规则（§六.7 主题单一权威；复述禁令已遵守）；三种档位语义仅在 priority §六 单点维护 |
| ④ 内部一致性 | 通过 | priority §一适用对象 ↔ §六三语义 ↔ §七记法 ↔ §九入口表互洽；docs §1.8「白名单两处」↔ backlog / issues 文件头定位句一致；charter §一 / §七 / §十 三处台账指针口径一致 |
| ⑤ 可执行性 | 通过 | 五态闭集、暂缓必带复议触发点、已拒绝必含理由均可由 `check_demand_backlog.py` 机械判定（12 项 pytest 在案）；打分记法与 issues 台账同款（跨台账分数不可比原则 §十 未破坏） |
| ⑥ 元数据 | 通过 | check_norms ⑥ 维零发现；backlog.md v1.0 / charter v1.8 / priority v0.2 / glossary v1.4 版本字段齐且随改动递增 |
| ⑦ 语言政策 | 通过 | check_norms ⑦ 维零发现（模态标记 [必须]/[禁止] 方括号制、无 SHALL/MUST、无中英夹杂强调词） |
| ⑧ 时效性 | 通过 | `roadmap` 旧名经 `retired-names.yaml` 登记入守卫扫描（check_skill_contracts rc=0 在案）；charter 自述定位与 §六现状表述一致 |

## Finding 三分区

**确证问题区**：无。

**待人工确认区**：无。

**信息·通用项区**（非不合规）：
1. 【⑤】`backlog.md` 单写者为**位置约束**（[禁止] feature worktree 修改），机械面无强制——与 `issues.md` 同构（其单写者同样为编排纪律）。依据：`AGENTS-docs.md` §1.8（「可在 master 侧…直接更新」同为编排约束）。事实记录：`dev-notes/backlog.md:5`。
2. 【②】引擎 `resolve_iteration` 仍按页脚 `**分支**` 行确认身份（`worktree_merge_check.py:460`），与 `AGENTS-docs.md` §1.8「**分支** 行已删除」存在过渡期偏差——本仓以「兼容注记」实践处置（先例 2026.11.12），属既有债非本轮引入。

**D9 融合增量复验（2026-11-13）**：`AGENTS-priority.md` v0.3（三种语义 ∪ F-34 裁决行并存）落定后复跑 `check_norms.py .` → errors 0 / warnings 0；④ 内部一致性语义复判通过（三语义管措辞、裁决管问题侧状态合法性，正交无矛盾）；`backlog.md` 8 列评分口径与 `check_issue_ledger.py` 同款断言对齐（`check_skill_contracts.py` rc=0）。前述判定板结论维持。

**最后更新**：2026-11-13
**版本**：1.0
