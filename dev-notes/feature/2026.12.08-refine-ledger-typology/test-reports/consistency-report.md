# change↔代码一致性核对报告：refine-ledger-typology

- **profile**：delivery
- **核对能力**：openspec 自带 verify 能力（`openspec-verify-change`；CLI 无 verify 动词，按 verify-standards §四「skill 名与命令以自带 skills 为准」）
- **核对时点**：2026-12-09（qualify 步骤 4，合入 master `e65413b8` 之后、推送之前）
- **核对对象**：本 change 的实现面 = `skills/aind-workitem-register/references/ledger-standards.md`（§二 + §2.0.1）、`skills/aind-workitem-register/SKILL.md`、`skills/_shared/scripts/ledger/ledger.py`（三册 doc_header，master `74c29e37`）、`norms/core/AGENTS-glossary.md`、`.dsh` 镜像 ×3

## 结论

**可复核 CRITICAL 数：0**

## Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | 10/10 tasks（openspec apply progress：all_done） |
| Correctness | Not applicable（skip_specs: true，无 delta specs——规格依赖类检查整体不适用） |
| Coherence | Design Adherence 全部遵循（6 决策逐条对账）；Code Pattern 1 处偏差已当场修复 |

## Design Adherence 逐条对账

| 决策 | 实现证据 | 判定 |
|------|----------|------|
| D1 判据单源 §二、册头只留摘要+指针 | ledger.py D/M/T 三册 doc_header 为「一句 + 见 `ledger-standards.md` §二」形态；判据集仅在 §二 | 遵循 |
| D2 能力轴判据 + 问序 + 排除句 + 反例锚 | §2.0 判据表含 T→F→M→D 四行、典型征兆 / 排除句 / 反例锚三条 bullet | 遵循 |
| D2.1 T2「交付形态未定」+ 三条保护闸 + F-12/F-72 活先例 | §2.0 T 行 T2 措辞 + 「T2 保护闸」bullet 三款 + 先例表两行 | 遵循 |
| D3 M 行名保持里程碑 + glossary 命名史注记 | glossary「里程碑台账」行含「里程表 / roadmap 已退役」句；doc_header M 册保留「路线图层级」 | 遵循 |
| D4 master 独立提交（代码 + 投影同笔）+ feature rebase 不承载 | master `74c29e37`（ledger.py + 四册投影 + .dsh ledger.py）；`diff master...HEAD` 无 ledger.py / dev-notes 四册 | 遵循 |
| D5 retype 首笔四笔入 §2.0.1 | §2.0.1 首笔 = D-23→M-23、D-03→M-03、F-12→T、F-72→T | 遵循 |

## Code Pattern Consistency

| finding | 级别 | 证据 | 处置 |
|---------|------|------|------|
| `skills/aind-workitem-register/SKILL.md` frontmatter `version` 未随行为契约修订升版（修 description / 义务句后仍 0.3.3；契约锚 `AGENTS-skill.md` §五「frontmatter version = 行为契约唯一版本锚」） | WARNING | `skills/aind-workitem-register/SKILL.md:3` | **已修复**：升版 0.3.3 → 0.3.4，`.dsh` 镜像同笔同步，`check_skill_copy_sync.py` 0 处不一致 |

## 边界说明

- 本变更 `skip_specs: true`：Spec Coverage / Requirement Implementation Mapping / Scenario Coverage 三检查 **Not applicable**（非豁免、非未验——schema 声明无规格面）。
- 需求侧逐条判据（R-1..R-6）已由 `requirements.md` 判据摘要 + test-plan 覆盖映射承载，准出门禁（docs_triad 互引）在引擎 `docs_triad.cross_refs` 修复后判 ok。
