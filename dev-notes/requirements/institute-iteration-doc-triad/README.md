# 迭代需求:institute-iteration-doc-triad

> 本迭代为「迭代三方案」补上**产出义务、机械门禁与编排接入**:落点规范早已声明(`AGENTS-docs.md` §1.8),但实测 195 个归档 change 中 proposals 为 0(被 openspec design.md 顶替)、3 轮 admit / 5 次门禁全部因「测试计划缺失」被拦——计划在 skill 与钩子层面**无作者**。现状证据见 change `institute-iteration-doc-triad` 的 proposal.md(Why)。
> 本文件是**迭代层需求文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `institute-iteration-doc-triad` 引用本文档。
> 最后更新:2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | proposals 产出义务入规范 | 高 | 进入实施的迭代 [必须] 随迭代建立 `dev-notes/proposals/<迭代名>/`;义务向前生效,存量不追溯;条款与 §1.8 既有 requirements 触发条款同构 |
| R-2 | 对齐语义条款(机械 / 语义分写) | 高 | 机械判据(三目录同名 + 非空壳 + 互引可检)与语义判据(R 项 → 技术决策 → needed 层通过标准的链覆盖,AI 判定留痕)分写入 §1.8;[禁止] 在 norms 写引擎字段名 |
| R-3 | 引擎存在性检查(docs_triad) | 高 | `worktree_merge_check.py` 对每 change 判三目录同名、README 非空壳、互引可检;输出 `docs_triad` 字段,任一 missing / hollow / broken 即门禁 fail(fail-closed 无过渡期),reasons 直连补课路径 |
| R-4 | 治理报告退出指纹树 | 中 | `FINGERPRINT_EXCLUDES` 加 `dev-notes/governance/`——治理报告不是被测代码;三方案文档 [必须] 留在树内(证据指纹必须覆盖含计划的树) |
| R-5 | skill 门禁接入(双门同语义) | 高 | `and-feature-qualify` [门禁] 区与 `and-feature-admit` 加三方案校验;判据一律指针句(「见 AGENTS-docs.md §1.8」),[禁止] 复述判据正文;qualify 准出时刻判、admit 准入时刻重判 |
| R-6 | 声明面清单补全 | 低 | `openspec/config.yaml` context 的 dev-notes 清单补 `test-plans/` 与 `proposals/`,与实际目录一一对应 |

## 二、判据摘要(可判定性自检)

1. 缺任一方案文档 → 门禁 missing 拦截,报错给出补课落点(拒绝得了「无计划进入验证」)
2. 空壳文件(有文件无实质)→ hollow 拦截(拒绝得了「为过门禁造空文件」)
3. 互引断裂(requirements 无 R-<n> / test-plans 不引需求项 / proposals 不含迭代名)→ broken 拦截(拒绝得了「三件互不相干」)
4. 治理报告变更导致 master 证据自指过期 → 指纹排除后消除(拒绝得了「T2 回写污染」)

## 三、非目标

- 不补 0/195 的 proposals 存量(义务向前生效即可)
- 不钉死三方案产出时机(门禁只认时刻快照)
- 不做语义对齐的全自动判定(语义面 AI 判定留痕)
- 不改 `AGENTS-test.md` §三(:98 已写「准出与合并门禁只认计划表态」)
- 无 BREAKING:门禁收紧属行为收紧,无接口变更

## 四、引用关系

- 技术方案:`dev-notes/proposals/institute-iteration-doc-triad/README.md`(决策摘要,沉淀 change design D1-D5);测试计划:`dev-notes/test-plans/institute-iteration-doc-triad/README.md`(层表态与场景矩阵)。
- openspec change `institute-iteration-doc-triad` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威:`norms/AGENTS-docs.md` §1.8「迭代三方案齐备与对齐」。
- 依赖:change `align-skill-norm-pointer` 先行(本 change 的 skill 校验面按其确立的指针纪律写)。
