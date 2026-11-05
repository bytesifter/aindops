# 测试计划:align-skill-norm-pointer

> 本文件是本迭代的测试计划(迭代层权威,`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三);openspec change `align-skill-norm-pointer` 与合并门禁(表态段解析)引用本文档。
> 需求文档:`../requirements/align-skill-norm-pointer/README.md`(R-1-R-7);技术方案:`../proposals/align-skill-norm-pointer/README.md`。
> 最后更新:2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 解析器测试、守卫自测、check_norms 扩展用例与收口套件全量是本迭代核心验证面
  - layer: systest
    stance: needed
    reason: 分支整树取证覆盖——部署验证层行使的 skill 副本即为对齐后的指针契约(树指纹含本迭代改动)
  - layer: e2e
    stance: needed
    reason: 分支整树取证覆盖——入口全动词链在指针契约对齐后的副本上行使
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`(andops: unit+systest / cli: unit / e2e 恒项目一份,共 4 份);证据按 `code_fingerprint` 寻址(`norms/AGENTS-test.md` §3.2)。本迭代无运行时产物改动(skills/norms 文档与守卫脚本),systest / e2e 表态激活的理由是分支整树共享同一份四层证据,非本迭代新增环境层场景。

## 二、场景矩阵(unit 层,本地离线)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 解析器三步 + fail-closed | `test_norms_resolver.py`(本地命中 / 根指针两跳 / 指针悬空 / 文件缺失) | 三步各一例通过;不可达抛 `NormUnreachableError` | R-5 |
| 守卫三检查命中/豁免 | 守卫自测(四件套 / 复述回潮 / 指针链健康各命中 + 豁免两例) | 全绿;对达标样本 `machine-standards.md` 零误报 | R-1 / R-3 / R-4 |
| 复述点清零 | 扩展后 `check_norms.py` 对存量全 skill | 全量零红项;L1 范围复述点清单清零 | R-3 |
| 收口套件全量 | 全套件(含扩展 check_norms + 解析器测试 + 守卫自测) | 全绿,证据指纹入库(`evidence-6.1.md`) | R-1 / R-3 / R-4 / R-5 |
| 漂移修正核对 | 已测 4 处漂移逐条对照 norms 准绳 | 修正提交逐条标注,无反向迁移 | R-2 |

## 三、外部效度(systest / e2e 层)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 指针链目标项目实测 | 在目标项目(如 myagent)根上跑解析器 | 返回正确规范文件路径(远引链两跳可达) | R-7 |
| 部署验证层行使 | 分支四层取证(systest / e2e 落 `dev-notes/test-reports/add-reclaim-reference-and-evidence/latest/`) | 部署与全动词链在含本迭代改动的树上全绿 | R-1(副本契约随树生效) |

## 四、计划 → 用例映射表

| 计划场景(§二/§三) | 实际用例 / 证据 | 状态 |
|----------------------|----------------|------|
| §二-解析器(R-5) | `skills/_shared/tests/test_norms_resolver.py`(tasks 1.1/1.2) | 已落地 |
| §二-守卫自测(R-1/R-3/R-4) | 守卫自测用例(tasks 2.3) | 已落地 |
| §二-复述点清零(R-3) | `check_norms.py` 全量(tasks 2.2/3.3/4.x) | 已落地 |
| §二-收口套件全量(R-1/R-3/R-4/R-5) | `evidence-6.1.md`(tasks 6.1,176 passed + 26 文件指纹) | 已落地 |
| §二-漂移修正核对(R-2) | tasks 4.3 漂移清单逐条销账 | 已落地 |
| §三-指针链实测(R-7) | tasks 6.2 myagent 实测记录 | 已落地 |
| §三-部署验证层行使 | systest / e2e 证据 | qualify 部署验证层执行 |

## 五、顺序说明

本计划随三方案文档补齐后先于四层取证提交(计划绑树——证据按 `code_fingerprint` 寻址,树不含计划则证据对不上树;faf43de 教训)。
