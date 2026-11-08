# 测试计划:add-reclaim-reference-and-evidence

> 本文件是本迭代的测试计划(迭代层权威,`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三);openspec change `add-reclaim-reference-and-evidence` 与合并门禁(表态段解析)引用本文档。
> 需求文档:`../requirements/add-reclaim-reference-and-evidence/README.md`(R-1-R-6);技术方案:`../proposals/add-reclaim-reference-and-evidence/README.md`。
> 最后更新:2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 规范检查器全量(check_norms / check_skill_contracts)与一致性走查是本迭代核心验证面
  - layer: systest
    stance: needed
    reason: 分支整树取证覆盖——§3.2 判据的真集群外部效度由 recycle 对齐实现(true recycle 四态)在该层行使
  - layer: e2e
    stance: needed
    reason: 分支整树取证覆盖——入口全动词链含新契约 recycle 的端到端行使
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`(andops: unit+systest / cli: unit / e2e 恒项目一份,共 4 份);证据按 `code_fingerprint` 寻址(`norms/AGENTS-test.md` §3.2)。本迭代无运行时产物改动(仅规范文档),systest / e2e 表态激活的理由是分支整树共享同一份四层证据(树指纹含本迭代改动),非本迭代新增环境层场景。

## 二、场景矩阵(unit 层,本地离线)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 规范表述合规 | `check_norms.py` 对 norms 全量 | 退出 0;元数据 / 模态标记 / 引用格式全绿 | R-1 / R-4 |
| skill 引用点不回退 | `check_skill_contracts.py` 全量 + 逐 skill 引用点核对 | 退出 0;无「按旧口径成立、按新口径不成立」残留 | R-1 / R-5 |
| 概念正文唯一性 | grep「引用快照」「镜像清单全集」 | 规则正文定义点唯一,其余为指针;锚点可解析 | R-1 / R-5 |
| 反例可判定性 | 四条反例逐条对照 §3.2(快照含目标自身 / tag 级判定 / 仅运行态保留集 / 快照失败静默降级) | 每条被某条 [必须] / [禁止] 明确拒绝,无需额外解释 | R-2 / R-3 / R-5 |
| 元数据与版本 | 文件尾检查 | 无重复元数据行;版本 3.9 → 4.0 | R-4 |

## 三、外部效度(systest / e2e 层,真集群)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| §3.2 判据真集群行使 | 部署验证层对测试环境真集群执行真实 `recycle`(幂等重入 + 空候选),由 change `align-recycle-entry-contract` 的对齐实现承载 | rc=0,四态报告结构完整;结论出自事后可观测事实而非「请求已发出」 | R-1 / R-2 / R-3 / R-4 |
| 判据约束下的全动词链 | e2e 全动词链演练,recycle 走新契约 | 全链绿;删除失败 / 快照全停路径非零退出语义保持 | R-4 |

## 四、计划 → 用例映射表

> 实际证据集:unit 场景落 change `add-reclaim-reference-and-evidence` / `align-skill-norm-pointer` 各自证据文件与收口套件输出;真集群场景落 `dev-notes/test-reports/add-reclaim-reference-and-evidence/latest/`(systest / e2e)与 change `align-recycle-entry-contract` 契约测试。本表逐行对账,无缺行。

| 计划场景(§二/§三) | 实际用例 / 证据 | 状态 |
|----------------------|----------------|------|
| §二-规范表述合规(R-1/R-4) | `check_norms.py` 全量(tasks 4.2;后续 align-skill-norm-pointer 扩展后复跑) | 已落地 |
| §二-skill 引用点不回退(R-1/R-5) | `check_skill_contracts.py` 全量 + tasks 4.3 逐 skill 核对 | 已落地 |
| §二-概念正文唯一性(R-1/R-5) | tasks 6.1 grep 走查记录 | 已落地 |
| §二-反例可判定性(R-2/R-3/R-5) | tasks 6.2 四条反例逐条判定记录 | 已落地 |
| §二-元数据与版本(R-4) | tasks 4.1 | 已落地 |
| §三-真集群行使(R-1/R-2/R-3/R-4) | systest 证据(latest/systest/andops)+ 真集群 recycle 契约场景 (5r) | qualify 部署验证层执行 |
| §三-全动词链(R-4) | e2e 证据(latest/e2e) | qualify 部署验证层执行 |

## 五、顺序说明

本计划随三方案文档补齐后先于四层取证提交(计划绑树——证据按 `code_fingerprint` 寻址,树不含计划则证据对不上树;faf43de 教训)。
