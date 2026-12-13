# 迭代测试计划：add-audit-conformance-dimension

- 分支：feature/add-audit-conformance-dimension
- 批次：2026.12.13

## 覆盖取舍

- 本轮触碰面 = 规范正文三件（AGENTS.md 修宪 / AGENTS-audit.md 三维度 + 登记簿瘦列并迁出 `references/cells.md` / AGENTS-skill.md §四从属行）+ skill 侧（SKILL.md 点名 / audit-run-standards / conformance-face.md / cells.md 行登记簿 / 四 face 归属）+ 守卫测试 + `.dsh` 镜像；`deploy/`、`cli/`、入口动词未触碰。
- 验证重心压在**机器可判定面**：守卫测试 6 断言（三维度立法与登记簿瘦列的结构性锚）+ 守卫族 checker 全家（check_norms / check_skill_contracts / check_docs / check_skill_copy_sync / check_core_snapshot）+ 全量 pytest 回归——覆盖 R-1..R-11 全部判据（机器可判定面）；语义面（立法与现实的符合性，R-1 / R-6 / R-7）由准出阶段一致性核对复判。
- 取舍：`deploy/` 与入口动词零触碰 → 部署域演练无新验证面；`cli/` 零触碰 → cli 单位无新面。e2e 的必要性取决于零触碰是否成立（以 merge_check 触碰面复核为准）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "守卫测试 6 断言（迁移完整性 / 口径一致 / 引擎存在 / 列闭集 / 单权威 / 立法在场）+ 全量 pytest 为本轮全部可观察判据的机器承载（基线 975 passed）；人判：会话用户 2026-12-13"
  - layer: systest
    stance: needed
    reason: "shell 守卫套件覆盖规范 / 契约 / 副本守卫面回归（本轮触碰 norms 与 skills 面）；人判：会话用户 2026-12-13"
  - layer: e2e
    stance: not_needed
    reason: "deploy/ 与入口动词零触碰（merge_check 触碰面复核确认），部署域演练无新验证面；人判：会话用户 2026-12-13"
```

> 表态确认记录：unit=needed / systest=needed / e2e=not_needed，确认人 = 会话用户，2026-12-13（第二轮起草报告「待确认三行」裁决）。

## 通过标准

- unit（R-1 / R-2 / R-6 / R-7 / R-9 / R-11 立法在场断言，逐条）：AGENTS-audit.md §3.1 维度闭集三名词序恰为「树模型 / 符合性 / 规范体系自洽」；AGENTS.md 含「11. **规范与能力的内容边界**」+ 单一权威家族行含 §六.11；登记簿 `references/cells.md` 列头恰为「编号 / 锚 / 引擎 / 状态」且 29 格 + X1–X7 各恰一次；AGENTS-audit.md 无行表残留 + 登记簿指针在场；§1.1 落点两形态句与 §3.1 扫漏条款在场；`dev-notes/analysis` 在 AGENTS-audit.md 零命中
- unit（R-3 / R-4 / R-5 / R-8 / R-10 守卫与细则面）：`python -m pytest skills/_shared/tests -q` 全绿（基线 ≥975 passed，含守卫文件 6 用例）；`check_skill_contracts.py` 0 命中；`check_skill_copy_sync.py` 0 不一致；`check_core_snapshot.py` OK；run-standards 头部 §六.11 消费面声明在场
- unit（守卫族 checker）：`check_norms.py .` 0 错；`check_docs.py` rc=0
- systest（R-1..R-11 守卫面回归）：shell 守卫套件（`deploy/tests/*.test.sh` + `skills/*/tests/*.test.sh`）全 rc=0
- e2e（R 无涉——表态 not_needed）：不适用，无部署域新验证面
