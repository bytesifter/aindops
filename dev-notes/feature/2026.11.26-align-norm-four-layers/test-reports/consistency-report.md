# change↔代码一致性核对报告：align-norm-four-layers

- 核对时间：2026-11-26（qualify 步骤 4，本步重取携带集，不复用前置门禁快照）
- 携带 change：`align-norm-four-layers`（`worktree_branch_changes.py --dir .` → 1 条，source=branch，complete 33/33）
- 核对方式：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；对象 = proposal / design / tasks + `git diff master...HEAD`（225 文件，+2095/−1015）
- 判定档位（profile）：**delivery**
- **可复核 CRITICAL 数：0**

## Verification Report: align-norm-four-layers

### Summary

| Dimension    | Status           |
|--------------|------------------|
| Completeness | 33/33 tasks；specs skipped（skip_specs: true，本仓不设 specs） |
| Correctness  | Not applicable（无 delta specs：skip_specs 声明，requirements 以迭代三件套 R-1..R-8 承载） |
| Coherence    | Design Adherence：D1–D11 全部遵循；Code Pattern Consistency：1 条 SUGGESTION |

### Checks

- Task Completion：`openspec instructions apply` → total=33 / done=33 / remaining=0，state=all_done（机械值）。
- Spec Coverage / Requirement Implementation Mapping / Scenario Coverage：**Not applicable**（`.openspec.yaml` 声明 `skip_specs: true`；本仓 `openspec/` 不设 specs，判据根 `AGENTS.md` §六.9）。需求级覆盖由迭代 `requirements.md` R-1..R-8 与 `test-plan.md` 通过标准承载，语义对齐结论落 qualify-report「三件套语义对齐结论」节。
- Design Adherence：逐决策核对（证据均带位置）：
  - D1/D2 层模型：`AGENTS.md` §2.1–2.3 四层六列表在位；契约 §一 指针化；`覆盖公式` / `项目扩展 >` 全仓活跃面 0 命中
  - D3 指针送达：`deployDefaultNorms` / `DEFAULT_NORM_SETS` 残留 0；`deployProjectNormDir` / `PROJECT_NORM_DIR` 于 `cli/src/opencode.ts:1078,1168,1204-1205`；`--force-norms` 空操作告警于 apply 路径
  - D5 迁移：`planNormMigration` / `applyNormMigration` 于 `cli/src/opencode.ts:723,891,1112,1180`；单测夹具覆盖未改删除 / 已改迁入 / 幂等
  - D7 类型面：46 份 norms + 根路由表带 `> 类型：`；`check_norms` type-metadata errors=0
  - D8 地图对拍：`docs/reference/norm-map.md` + `check_norm_map.py`（48 件成员 ↔ §二 ↔ 目录一致）
  - D10 权威指针：7 份契约投影 + contracts/README + skill-map 判据层权威改指 `norms/core/`
- Code Pattern Consistency：SUGGESTION 1 条——`cli/src/opencode.ts` 内 `LEGACY_NORM_DIRS` / `teamSeedName` 等迁移常量为模块内私有，未提升至共享声明面；当前无第二消费方，不构成偏离（无位置证据，记账继续）。

### Issues by Priority

- **CRITICAL**：无（无「带 `<file>:<lines>` 证据的 CRITICAL」）
- **WARNING**：无
- **SUGGESTION**：1（上条 Code Pattern；无位置证据，不阻断）

### Final Assessment

No critical issues or warnings. 1 suggestion(s) to consider. 适用检查全通过；spec 依赖检查按 `skip_specs` 声明记 Not applicable（非 Not verified）。

## 备注

- `andops-norms.json` 在 `cli/src/opencode.ts:1120` 的唯一命中是迁移逻辑**读取**旧基线（判已改/未改），属设计内消费，非写入残留。
- 本报告不作为 `and-feature-admit` 门禁输入（判据 verify-standards §七）。

**最后更新**：2026-11-26
