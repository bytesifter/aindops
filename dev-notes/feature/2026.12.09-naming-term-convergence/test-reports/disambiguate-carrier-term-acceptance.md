# disambiguate-carrier-term 验收证据（Task 9）

- 迭代：2026.12.09-naming-term-convergence
- change：`disambiguate-carrier-term`（F-88 + D-08）
- 日期：2026-12-09
- 判据：design.md D9（机械层 A9-1…A9-6 + 人工层抽样）

## 一、机械层断言结果

| 编号 | 断言 | 结果 |
|---|---|---|
| A9-1 | `skills/**/SKILL.md` 中 `**执行载体**：` 形态 | **0 命中**（6 个 skill 已改 `**引擎**：`） |
| A9-2 | `BEHAVIOR_CARRIER_SUFFIX` / `carrier_state`（大小写敏感） | **0 命中**（白名单内部函数名保留：`parse_carrier` / `_classify_carrier` / `_carrier_segment` / `carrier_problems`） |
| A9-3 | 「执行载体」非测试义 | **0 越界**——白名单外仅 3 处，经核均为测试执行载体义（`readiness-standards.md:69` `CARRIER` 声明键、`cleanup-standards.md:320` §八 标题、`machine-standards.md:200` runner 镜像段） |
| A9-4 | `check_core_snapshot.py` | **OK**（权威对拍；快照 19 件；本轮 `sync_core_snapshot.py` 更新 7 件） |
| A9-5 | `check_skill_copy_sync.py` | **0 处不一致**（`local_copy_sync.py` 镜像 38 件） |
| A9-6 | 声明面无漂移 | **29 个 `aind-*` skill 目录**，与 `docs/reference/mode-matrix.md` 声明「29 个」一致 |

## 二、全量回归

`python -m pytest skills/_shared/tests -q` → **889 passed**（0 failed，rc=0）；与归档基线（refine-ledger-typology 记录的 889 passed）同数。

规范一致性 `check_norms.py .` → errors 0 / warnings 11（与 master 基线同数，属 F-178 既有链接基址 advisory）。

契约守卫 `check_skill_contracts.py` → 2 处命中（**均为既有** `roadmap` 旧名标注：`AGENTS-glossary.md:63`、`ledger-standards.md:51`，与本 change 无关，`git diff` 证明这两行未被本 change 触碰）。

## 三、人工层抽样复核（≥10 处，覆盖 #1 承载形态 / #4 行为面 / #6 引擎 / #8 迭代载体）

| # | 位置 | 原句 | 改后 | 语义 |
|---|---|---|---|---|
| 1 | `docs/architecture/system-model.md:104` | `## 7. mode / contract / carrier` | `## 7. mode / contract / 承载形态` | 未失真 |
| 2 | `docs/architecture/system-model.md:122` | `**carrier**：skill（AI 编排）…carrier 只承载` | `**承载形态**：…承载形态只承载` | 未失真 |
| 3 | `norms/core/AGENTS-skill.md:80` | `## 七、载体与 mode 类型` | `## 七、承载形态与 mode 类型` | 未失真 |
| 4 | `norms/core/AGENTS-skill.md:84` | `**载体（carrier）**：…载体不是类型` | `**承载形态**：…承载形态不是类型` | 未失真 |
| 5 | `docs/reference/objects.md:81` | `owner：aind CLI（carrier）` | `owner：aind CLI（承载形态）` | 未失真 |
| 6 | `norms/core/AGENTS-test.md:73` | `执行载体由声明面 …` | 补「本体系 `carrier` 只指这一义，其余四义另有其名」 | 未失真（判别性增强） |
| 7 | `norms/flow/AGENTS-deploy.md:356` | `键 test_units …` | 补「本体系 `carrier` 只指此义，本键是其唯一落点」 | 未失真 |
| 8 | `norms/core/gate-rubric.md:73` | `仅行为载体（程序面内 .md）改动` | `仅行为面（程序面内 .md）改动` | 未失真 |
| 9 | `norms/agents-defaults.yaml:440` | `# 行为载体例外：…` | `# 行为面例外：…` | 未失真 |
| 10 | `skills/aind-machine-provision/SKILL.md:16` | `**执行载体**：scripts/machine.sh（…本 skill 为承载者）` | `**引擎**：…（…本 skill 为承载者）` | 未失真（「承载者」保留） |
| 11 | `skills/aind-feature-abandon/SKILL.md:23` | `…载体回收、会话归档…` | `…迭代载体回收、会话归档…` | 未失真 |
| 12 | `norms/core/inventory-contract.md:146` | `载体感知活跃字段（可选键）` | `在途活跃感知字段（可选键）` | 未失真 |
| 13 | `skills/aind-worktree-audit/references/audit-standards.md:51` | `进度来源（载体感知）` | `进度来源（在途活跃感知）` | 未失真 |
| 14 | `norms/core/reclaim-contract.md:25` | `判据与载体无关；载体只决定…` | `判据与承载对象无关；承载对象只决定…` | 未失真 |

## 四、契约冻结例外（[禁止] 改名，本 change 保留原样）

| 冻结串 | 约束来源 |
|---|---|
| `## 已合并载体残留（无主）` | `test_governance_report_template.py:21` `ANCHOR_BEFORE` 硬绑；`reclaim-contract.md` 乙档判据引用（§11.2 小节名冻结） |
| 看板列名 `载体 / 进度` | §11.2 列名冻结（`audit-standards.md` §5） |
| `承接失效（载体已回收）→ 可重派` | `ledger.py` `STALE_CANDIDATE_REASON`；`test_dispatch_parallel.py:159` 等断言 |
| 声明面键 `carrier` | A1 裁决冻结（不允许跨项目） |

## 五、实施期偏差与处置（留痕）

1. **D6 前提被推翻**：原写「裸『载体』33 处、全为迭代级」，实测 `norms` 72 行 / `skills` 80 行、十余概念。经人裁决（2026-12-09「全面」）改为「术语面 100% 覆盖 + 契约冻结例外」，design D6 与 tasks 7.2 已同步修正。
2. **误改交接面小节名**：首轮把 `## 已合并载体残留（无主）` 改为「迭代载体残留」，触碰 `test_governance_report_template.py:21` 硬绑与 §11.2 → 已全量回退并记入冻结表。
3. **CRLF 噪声**：批量文本改写一度把若干 CRLF 文件按 LF 落盘，产生整文件假 diff → 已按 `git show HEAD:` 对拍回退 6 个纯噪声文件，其余按字节级改写，最终 diff 无整文件级伪变更。
4. **版本号二次自增**：手工已 bump 的 6 个文件在后续批量 bump 中再自增一次（如 glossary 1.7→1.9）。副作用仅为修订号偏大，无门禁断言依赖单调性，不回改。
