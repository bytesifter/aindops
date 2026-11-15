# 迭代需求：add-requirement-harvest

- 分支：feature/add-requirement-harvest
- 批次：2026.11.15

## 需求清单

- R-1 新增 `and-requirement-harvest`：第 17 个 `and-*`；单 mode `harvest`；capability；知识线；`observe→assess`；无终态 / 无门；契约 `report`。
- R-2 五轮（真实度 / 意图 / 现实 / 台账 / 变更映射）是**推荐方法**；义务是 D/F 候选 + 变更覆盖矩阵 + 证据；只读。
- R-3 报告落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；不改 docs / skills / `issues.md` / `backlog.md`。
- R-4 `docs/reference/mode-matrix.md` 加 harvest 行；W7 已合并，不改 `AGENTS-skill` 计数 / 归类清单。
- R-5 D-06 只记录、不实施；台账登记交 master 侧 `and-workitem-ledger`。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 新增采集能力是 W6 的工具面；单 mode、无代码，风险低 |
| R-2 | P1 | 五轮误写成 flow 会让 capability 语义回退；必须按 W7 口径 |
| R-3 | P2 | 报告落点与只读红线是行为边界；无运行时风险 |
| R-4 | P2 | docs 投影一致性；W7 已收口，W6 只加一行 |
| R-5 | P2 | D-06 是需求记录，不实施；登记在 master 侧 |

## 判据摘要

- R-1：`skills/and-requirement-harvest/SKILL.md` 存在；mode 表含 `harvest`；`check_skill_contracts.py` 对 17 skill rc=0。
- R-2：`harvest-standards.md` 含五轮与「推荐方法 / 可调整」句；样例报告含 D/F 候选 + 覆盖矩阵；`git diff` 不含 docs / 台账改动。
- R-3：报告路径存在；`harvest-report.md` 含七节；`git diff -- dev-notes/issues.md dev-notes/backlog.md` 为空。
- R-4：`mode-matrix` 含 harvest 行；`check_docs.py` rc=0；`git diff -- norms/AGENTS-skill.md` 为空。
- R-5：W6 proposal / design 含 D-06 证据与三选项；未拆 skill；`git diff -- dev-notes/backlog.md` 为空。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

**最后更新**：2026-11-15
**版本**：1.0
