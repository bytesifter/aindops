# 迭代测试计划：add-audit-conformance-dimension

- 分支：feature/add-audit-conformance-dimension
- 批次：2026.12.13

## 覆盖取舍

- 本轮触碰面 = 规范正文三件（AGENTS.md 修宪 / AGENTS-audit.md 三维度 + 瘦身 / AGENTS-skill.md §四从属行）+ skill 侧（SKILL.md 点名 / audit-run-standards / conformance-face.md / 四 face 归属）+ 守卫测试 + `.dsh` 镜像；`deploy/`、`cli/`、入口动词未触碰。
- 验证重心压在**机器可判定面**：守卫测试 6 断言（三维度立法与登记簿瘦列的结构性锚）+ 守卫族 checker 全家（check_norms / check_skill_contracts / check_docs / check_skill_copy_sync / check_core_snapshot）+ 全量 pytest 回归——规范立法类改动的一切可观察判据都有确定性校验承载，语义面（立法与现实的符合性）由准出阶段一致性核对复判。
- 取舍：`deploy/` 与入口动词零触碰 → 部署域演练无新验证面；`cli/` 零触碰 → cli 单位无新面。e2e 的必要性取决于零触碰是否成立（以 merge_check 触碰面复核为准）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <待确认>
    reason: "建议：needed —— 守卫测试 6 断言（迁移完整性 / 口径一致 / 引擎存在 / 列闭集 / 单权威 / 立法在场）+ 全量 pytest 是本轮全部可观察判据的机器承载（基线 975 passed）；待人裁 2026-12-13"
  - layer: systest
    stance: <待确认>
    reason: "建议：needed —— shell 守卫套件覆盖规范 / 契约 / 副本守卫面回归（本轮触碰 norms 与 skills 面）；待人裁 2026-12-13"
  - layer: e2e
    stance: <待确认>
    reason: "建议：not_needed —— deploy/ 与入口动词零触碰（merge_check 触碰面复核确认），部署域演练无新验证面；待人裁 2026-12-13"
```

> 待确认三行（人的唯一确认点）：unit / systest / e2e 三槽位为草案占位，人裁后由本 skill 或人写入正式 stance 与理由；确认记录落起草报告。

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 全绿（基线 ≥975 passed，含守卫文件 6 用例）；`python skills/_shared/tests/check_norms.py .` 0 错；`check_skill_contracts.py` 0 命中；`check_docs.py` rc=0；`check_skill_copy_sync.py` 0 不一致；`check_core_snapshot.py` OK
- unit（立法在场断言，逐条）：AGENTS-audit.md §3.1 维度闭集三名词序恰为「树模型 / 符合性 / 规范体系自洽」；AGENTS.md 含「11. **规范与能力的内容边界**」+ 单一权威家族行含 §六.11；AGENTS-audit.md §3.3 列头恰为「编号 / 锚 / 引擎 / 状态」且 29 格 + X1–X7 各恰一次；`dev-notes/analysis` 在 AGENTS-audit.md 零命中
- systest：shell 守卫套件（`deploy/tests/*.test.sh` + `skills/*/tests/*.test.sh`）全 rc=0
- e2e（若人裁 needed）：部署域全动词演练 `build→up→check→smoke→recycle×2→entry-contract` rc=0
