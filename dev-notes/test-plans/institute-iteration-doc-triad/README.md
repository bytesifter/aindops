# 测试计划:institute-iteration-doc-triad

> 本文件是本迭代的测试计划(迭代层权威,`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三);openspec change `institute-iteration-doc-triad` 与合并门禁(表态段解析)引用本文档。
> 需求文档:`../requirements/institute-iteration-doc-triad/README.md`(R-1-R-6);技术方案:`../proposals/institute-iteration-doc-triad/README.md`。
> 最后更新:2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 引擎 docs_triad 四态用例、FINGERPRINT_EXCLUDES 用例与收口套件全量是本迭代核心验证面
  - layer: systest
    stance: needed
    reason: 分支整树取证覆盖——门禁引擎与部署验证层在同一棵树上行使(树指纹含本迭代改动)
  - layer: e2e
    stance: needed
    reason: 分支整树取证覆盖——qualify/admit 门禁端到端两态演练即本迭代行为闭环
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`(andops: unit+systest / cli: unit / e2e 恒项目一份,共 4 份);证据按 `code_fingerprint` 寻址(`norms/AGENTS-test.md` §3.2)。本迭代无运行时产物改动(规范条款 / 引擎 / skill 门禁文本),systest / e2e 表态激活的理由是分支整树共享同一份四层证据与准出流程本身的端到端行使,非本迭代新增环境层场景。

## 二、场景矩阵(unit 层,本地离线)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| docs_triad 四态 | `test_worktree_merge_check.py` 新用例(全齐 / 缺一 / 空壳 / 互引断) | ok / missing / hollow / broken 四态逐一命中;任一非 ok 即 fail-closed | R-2 / R-3 |
| 指纹排除 | `FINGERPRINT_EXCLUDES` 新用例 | 治理报告变更不影响树指纹;requirements / proposals / test-plans 变更仍影响指纹 | R-4 |
| 收口套件全量 | 全套件(worktree_merge_check 含 docs_triad + check_norms + 守卫) | 全绿(`evidence-4.1.md`,182 passed + check_norms 0 errors) | R-3 / R-4 |
| 门禁两态演练 | 以存量 change 走 qualify 门禁:先缺 test-plans 被拦 → 补齐后过 | fail-closed 与放行两态均有运行证据(`evidence-4.2/`;存量 3 change 被拦留档 `evidence-2.3/`) | R-3 / R-5 |
| 规范条款合规 | `check_norms.py` 对 `AGENTS-docs.md` | 通过;义务条款与 :173 同构、无引擎字段名 | R-1 / R-2 |
| 声明面对账 | `config.yaml` context 清单 vs dev-notes 实际目录 | 一一对应(含 `test-plans/`、`proposals/`) | R-6 |

## 三、外部效度(systest / e2e 层)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 门禁在准出流程端到端行使 | 本分支 qualify 准出即首个全流程样本:门禁对补齐后三方案放行、部署验证层四层取证 | 放行判定与运行证据一致;e2e 全动词链在含本迭代改动的树上全绿 | R-3 / R-5 |
| 双门重判 | admit 准入时刻重判 `docs_triad`(防准出后删文档窗口) | 重判结果与准出时刻一致 | R-5 |

## 四、计划 → 用例映射表

| 计划场景(§二/§三) | 实际用例 / 证据 | 状态 |
|----------------------|----------------|------|
| §二-docs_triad 四态(R-2/R-3) | `test_worktree_merge_check.py`(tasks 2.1) | 已落地 |
| §二-指纹排除(R-4) | FINGERPRINT_EXCLUDES 用例(tasks 2.2) | 已落地 |
| §二-收口套件全量(R-3/R-4) | `evidence-4.1.md`(tasks 4.1) | 已落地 |
| §二-门禁两态演练(R-3/R-5) | `evidence-4.2/` + `evidence-2.3/`(tasks 2.3/4.2) | 已落地 |
| §二-规范条款合规(R-1/R-2) | `check_norms.py` 对 AGENTS-docs.md(tasks 1.1/1.2) | 已落地 |
| §二-声明面对账(R-6) | tasks 3.3 | 已落地 |
| §三-准出流程端到端(R-3/R-5) | 本分支 qualify 运行(本计划所在树) | qualify 执行中 |
| §三-双门重判(R-5) | admit 准入时刻 | and-feature-admit 执行 |

## 五、顺序说明

本计划随三方案文档补齐后先于四层取证提交(计划绑树——证据按 `code_fingerprint` 寻址,树不含计划则证据对不上树;faf43de 教训;本 change 自身三方案即新契约首个正面样本)。
