# change↔代码一致性核对：fix-integration-evidence-integrity

- **退出判定：可复核 CRITICAL 数：0**
- **档位（profile）**：delivery
- **核对时点**：2026-11-13（准出步骤 4，同步主干后）
- **核对对象**：change `fix-integration-evidence-integrity`（openspec-verify-change 能力，只读；三态 = complete 8/8）

## 维度结论

| 维度 | 状态 |
|------|------|
| Completeness（任务完备） | 8/8 complete（`--completeness-only` verdict=complete） |
| Correctness | Not applicable（skip_specs: true——无 delta spec；行为判据由 unit / 契约测试确定性覆盖） |
| Coherence | 遵循（design D1-D3 逐条与实现对上，见下） |

## 关键声明 → 实现证据（逐条对上）

| 声明（design / tasks） | 实现证据 | 判定 |
|---|---|---|
| D1 排除面扩 `docs` / `articles` | `skills/_shared/worktree_merge_check.py:301`（常量含两段）+ 单测 `test_code_fingerprint_ignores_docs_and_articles` | 一致 |
| D2 环境值优先进 `evidence_root`（缺省段推导补齐） | `deploy/deploy.sh:343`（`${EV_ROOT:-${d_root}}` / `${EV_LATEST:-${d_latest}}`）+ 契约 (14) 组六断言 | 一致 |
| D3 一轮 T2 一个目录（skill 契约） | `integration-standards.md:161`（§八口径）+ §九新增义务条 + `norms/AGENTS-test.md:114`（规范语义句） | 一致 |
| D2 修正记录（1.2 发现 verb_test 覆盖外部值） | `deploy/deploy.sh:343` 与 `verb_test`（:1060 调用点零改动）互证；契约 (14-a)~(14-d) 由红转绿 | 一致（design 修正已回写 design.md 无需——修正记录在 tasks 1.2/2.2 留痕） |

## findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

- S-1（无位置证据）：design.md「被修订先例」两处的谱系引用依赖归档 change 目录长期在位；若未来归档清理策略变更，谱系链需随动。建议：归档清理策略立项时把「被修订先例引用」纳入考虑清单。不影响本轮判定。

## 判定依据说明

- 本核对仅 CRITICAL 带 `<file>:<lines>` 证据才阻断（verify-standards §三）；本轮 0 条 CRITICAL，闭环继续。
- skip_specs 声明使 spec 维度（Spec Coverage / Requirement Mapping / Scenario Coverage）整体 Not applicable，不计入未核。
