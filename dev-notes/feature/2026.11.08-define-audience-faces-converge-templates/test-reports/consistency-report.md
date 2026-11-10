# change↔代码一致性核对报告 —— define-audience-faces-converge-templates

- 时间：2026-11-08
- 执行入口：feature worktree（`feature/define-audience-faces-converge-templates`）
- 核对基线：`f1fd57f`（merge master 后 HEAD）；本迭代实现产物 = `d1258d8..5151884`
- 档位：delivery
- 核对方法：openspec verify-change 工作流（设计决策 × 代码证据，带 `file:line` 取证 + 模式一致性核查）；本 change 声明 `skip_specs`，spec 差异类核对不适用
- 任务完整性：21/21 complete（`worktree_merge_check.py --completeness-only` 判定 `complete`）

## 结论（先看这里）

- **一致性判定：pass**——8 项设计决策全部落点，Non-Goals 四项零越界，无 CRITICAL。
- **可复核 CRITICAL 数：0**
- findings 共 1 条（LOW，边界外先存残留，记账继续，不阻断闭环）。

## 设计决策落点核对（D1-D8）

| 决策 | 判定 | 证据（file:line） |
|------|------|------------------|
| D1 三面词表与条款落点（writing.md 新章） | 一致 | `norms/AGENTS-writing.md:334`（§十一 章头）、`:336`（11.1 三面定义）、`:346`（11.2 纪律条款）、`:353`（11.3 旧词映射）；`norms/AGENTS-glossary.md:58-60`（机器读面/交接面/人读面三词条指针式登记） |
| D2 声明行机制（模板声明，实例跟随） | 一致 | 报告模板 fence 外声明：`skills/_shared/templates/governance-report.md:5`、`integration-report.md:5`、`qualify-report.md:5`；骨架头 `- 受众面：` 行：governance `:15`、integration `:15`、qualify `:14`；三件套仅 fence 外声明：`requirements.md:15`、`design.md:15`、`test-plan.md:17`，骨架内受众面行数 = 0（docs_triad 判据零扰动，回归 292 passed 佐证） |
| D3 人读面密度示范句 | 一致 | 示范句（`<示例：「…」>` 格式）：governance `:26`、integration `:25`、qualify `:25`；填写规则「[禁止] 照抄」纪律见 qualify `:73` 区域 |
| D4 交接面两形态 + 格子锚点化 | 一致 | 契约小节型：governance `## 候选对象（未合并）` `:44`、`## 派生残留（无主）` `:52`（独立 `##` 维持）；固定列型：qualify 填写规则「格子锚点化」`:75`（条款锚 + 短事实入格，完整论证移节尾说明）；changelog 留痕 `:83` |
| D5 审计家族结构抽取边界 | 一致 | 五份模板实体在 `skills/_shared/templates/`：norm-audit / worktree-audit / upstream-audit / design-audit / implementation-audit-report.md；五家 standards 指针句：`and-norm-audit:104`、`and-worktree-audit:161,234`、`and-upstream-audit:49`、`and-design-audit:60,74`、`and-implementation-audit:54,66`；worktree-audit 两面→三面正典化 `:239` 区域（结论页=人读面、证据附录=交接面） |
| D6 模板双根归置与声明落点 | 一致 | 规则正文：`norms/AGENTS-docs.md` §1.8「模板双根」条目（[禁止] 第三处模板实体）；双根 README 就地声明：`skills/_shared/templates/README.md:1,3,5,6`、`cli/templates/README.md:1,3,5,6`；`docs/architecture/data.md:38-39`（史前三树归档事实 + 双根口径） |
| D7 机械守卫 I8 | 一致 | `skills/_shared/tests/check_skill_contracts.py:50`（`TEMPLATE_ROOTS` 显式两根）、`:311`（fence 外文本提取）、`:316`（`template_audience_issues`）；守卫回归 0 命中 |
| D8 旧词入台账 | 一致 | `norms/retired-names.yaml:100`（双面结构）、`:103`（两面口径）、`:106`（两件套）；`allow` 登记 4 条带 reason；I2 兜底 `check_norms.py` 全仓 0 错误 |

## Non-Goals 越界核查

| Non-Goal | 判定 | 依据 |
|----------|------|------|
| 不迁三件套位置、不改 `dev_notes_layout.py` 路径与 `worktree_merge_check.py` 判据机制 | 无越界 | 本迭代自身面（`d1258d8..5151884`）零触碰 `skills/_shared/dev_notes_layout.py`；合并带入的引擎改动属 master 侧动作分类学工作（`d96fe84`），非本迭代产物 |
| 不改 `deploy.sh` `evidence_emit` 渲染逻辑 | 无越界 | 本迭代自身面零触碰 `deploy/`（`d1258d8..5151884` 为空）；`deploy/tests/entry-contract.test.sh` 93 pass 7 skip 回归绿 |
| 不迁移 localenv-govern / env-ready 报告口径 | 无越界 | 两 skill 报告结构未入本轮 diff |
| 不设人读面字数硬线 | 无越界 | writing.md §11.2 无字数条款，密度治理仅示范句驱动（D3 落点吻合） |

## 代码模式一致性（Code Pattern Consistency）

- **迁入形态与 2026-10-06 先例同构**：五家 standards 原结构段均改为「结构以 `../../_shared/templates/<x>-report.md` 为唯一权威」指针句，判定标准 / 词表 / 排版禁令原地保留——与 governance / integration 报告迁入先例的「standards 留规则、模板持结构」分工一致。
- **声明行双层同款**：4+5 份报告模板 fence 外说明区与 fence 内骨架头部使用同款短语（D2 机制），实例报告照抄自带声明。
- **守卫扩面显式化**：I8 独立于 I1-I7 扫描面，`TEMPLATE_ROOTS` 元组显式列两根，无隐式复用。
- **旧词正典行预期内**：`norms/AGENTS-writing.md:359-360` 为旧词映射表自身条目（定义旧词→新词的权威行），属合法出现。

## Findings

### F1（LOW）：deploy.sh 注释残留退役词「两件套」，台账未 allow 登记

- 证据：`deploy/deploy.sh:7`（`# 执行分层测试并落证据（§3.2 两件套）`，blame 源 `96c881e0` 2026-10-25，先于本迭代）；所指 `norms/AGENTS-test.md` §3.2 已被 sweep 为三面口径（`:123`），指针 `§3.2` 本身仍有效。
- 判定依据：① 本迭代自身面零触碰 `deploy/`（词表 sweep 范围 = standards / SKILL.md / docs，与 design Migration Plan ④ 一致）；② I2 扫描面（AGENTS.md / README.md / norms/ / docs/ / skills/ / cli/README.md）不含 `deploy/`，属守卫盲区而非漏检；③ 注释非执行逻辑，指针对仍解析。
- 处置：记账继续（未达 CRITICAL 停止线）；建议后续增量二选一——注释改三面口径，或 `retired-names.yaml` `allow` + reason 登记（deploy/ 不在 I2 扫描面）。
- [禁止] 以本 finding 阻断闭环或作为 admit G3 输入。

## 复核留痕

- 证据采集命令与行号均可在基线 `f1fd57f` 上用 `Select-String` / `git blame` / `git diff d1258d8..5151884 --name-only -- <path>` 复现。
- 回归佐证：pytest 292 passed、契约守卫 0 命中、`check_norms.py` 0 错误（合并后全绿）。

**最后更新**：2026-11-08
**版本**：1.0
