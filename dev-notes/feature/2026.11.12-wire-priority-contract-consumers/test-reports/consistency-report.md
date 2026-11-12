# change↔代码一致性核对报告：wire-priority-contract-consumers

- 档位（profile）：delivery
- 时刻：2026-11-12 22:50（Asia/Shanghai）；基线：`feature/wire-priority-contract-consumers` @ `8b6d6f52`
- 核对能力：openspec-verify-change（只读）；入参 = 前置门禁口径 change 列表（本步重取）：`wire-priority-contract-consumers`（10/10 complete）
- **结论字段：可复核 CRITICAL 数：0**

## Verification Report: wire-priority-contract-consumers

### Summary

| 维度 | 状态 |
|--------------|------------------|
| Completeness | 10/10 tasks（skip_specs：spec 覆盖类检查 Not applicable） |
| Correctness  | Not applicable（无 delta specs——本仓不设 specs，`.openspec.yaml` 声明 skip_specs） |
| Coherence    | Design Adherence 8/8 决策遵循；Code Pattern Consistency 通过（1 条 SUGGESTION 记账） |

### 检查适用性

- **Not applicable**（skip_specs / 无 delta specs）：Spec Coverage、Requirement Implementation Mapping、Scenario Coverage——本仓不设 specs（`AGENTS.md` §六.9），spec 级行为面为零，属一等豁免而非未验证。
- **已运行**：Task Completion、Design Adherence、Code Pattern Consistency。

## Design Adherence（D1–D8 逐条对照）

| 决策 | 实现证据 | 判定 |
|---|---|---|
| D1 评分列插「影响」「优先级」之间、原子记法不拆两列 | `skills/_shared/tests/check_issue_ledger.py:27`（`OPEN_HEADER` 含「评分」于「影响」后）、`:23`（`SCORE_RE` 原子格式）、台账 22 行实际列序 | 遵循 |
| D2 开放行迁移、历史行与锚点冻结 | `git diff master --name-only` 不含 `openspec/changes/archive/**`；关闭索引未动（checker 关闭表 4 列断言过）；迁移脚本终检证据列残留 0 | 遵循 |
| D3 校准补遗落 change design、注记撤销 | change `design.md`「校准补遗」节含 F-33..F-36 四行；台账三行注记随迁移剥除（`（首评：` 0 残留） | 遵循 |
| D4 F-34 裁决 = P0+已派发 合法、P0+暂缓 非法 | `norms/AGENTS-priority.md` §六裁决句 + §十检查器句同步；checker「P0 与暂缓互斥」断言；单测两态覆盖（`test_p0_deferred_rejected` / `test_p0_dispatched_allowed`） | 遵循 |
| D5 复算不进 checker | `check_issue_ledger.py` 无权重常量（仅格式正则），复算职责留登记纪律 | 遵循 |
| D6 双分发面同轮同步 | 八文件（四源 + 四副本）`git diff --no-index` 全 0；`.andops-manifest.json` 未触碰 | 遵循 |
| D7 指针落 references/ 一行、不复述判据正文 | 四标准各 1 处命中（verify-standards.md:177 / integration-standards.md:133 / governance-standards.md:98 / discard-standards.md:108），指针行无维度 / 权重 / 标签表内容 | 遵循 |
| D8 skip_specs | `.openspec.yaml` 声明存在，`openspec validate` 通过 | 遵循 |

## Code Pattern Consistency

- checker 编辑沿用既有形态（模块顶正则常量 + `findings.append` 判定表）；测试沿用「夹具 + `.replace()` 造坏样例」既有形态；norm 编辑过 `check_norms` 13 项检查（0 findings）。未发现显著模式偏离。

## Issues by Priority

### CRITICAL（必须修复）

（无——可复核 CRITICAL 数：0）

### WARNING（建议修复）

（无）

### SUGGESTION（可记账）

1. **`skills/and-feature-discard/references/discard-standards.md:27` 与 `:31` `## 三、候选清单与归纳` 章节标题重复**——前者内容实为 §二候选来源的续节（第三候选来源），后者才是真正的 §三取候选总则；重复使「§三」锚点歧义。**无位置证据**：否——位置证据 `discard-standards.md:27,31` 可直接复核。**判定**：非本 change 引入（既有缺陷），不构成 change↔代码偏离，记账继续；建议去向：并入台账（实施发现，master 侧登记定级）或随后续 discard 域 change 修复。

## Final Assessment

No critical issues found in the checks that ran. Not applicable（skip_specs）: Spec Coverage / Requirement Implementation Mapping / Scenario Coverage（本仓不设 specs，一等豁免）。1 suggestion(s) to consider（既有缺陷记账）。

> 本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3 测试完整性）的输入——G3 只消费分层证据 `summary.json`（判据 verify-standards §六）。
