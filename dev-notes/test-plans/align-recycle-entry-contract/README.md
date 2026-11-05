# 测试计划：align-recycle-entry-contract

> 本文件是本迭代的测试计划（迭代层权威，`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三）；openspec change `align-recycle-entry-contract` 与合并门禁（`worktree_merge_check.py` 表态段解析）引用本文档。
> 需求文档：`../requirements/align-recycle-entry-contract/README.md`（R-1-R-6）；技术方案：`../proposals/align-recycle-entry-contract/README.md`。
> 最后更新：2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 契约测试五场景矩阵（假 kubectl 桩、离线确定性）是本迭代核心验证面
  - layer: systest
    stance: needed
    reason: 真集群外部效度（真实 recycle 幂等重入 + 空候选路径）
  - layer: e2e
    stance: needed
    reason: 入口全动词链演练（契约测试经入口 e2e 末步挂载调用）
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`（andops: unit+systest / cli: unit / e2e 恒项目一份，共 4 份）；证据按 `code_fingerprint` 寻址（`norms/AGENTS-test.md` §3.2）。

## 二、场景矩阵（契约测试，unit 层，离线）

> 桩 = 假 `kubectl`（临时目录 PATH 前置注入），桩行为从真实 `kubectl` 输出样例固化；场景与 design.md D4 矩阵一一对应。

| 场景 | 桩行为 | 期望 | 对应需求 |
|------|--------|------|---------|
| 幂等重入 | delete 幂等、快照空集 | rc=0，报告含「已不存在」 | R-1 / R-2 |
| 正常回收 | ns 存在、候选空 | rc=0，报告含「已回收」 | R-1 |
| 仍被引用 | 快照含候选 digest | rc=0，报告含「仍被引用」+ 引用方 | R-1 / R-3 |
| 删除失败 | delete 非零且对象仍在 | rc=1（旧断言此处反向，须改） | R-3 / R-4 |
| 快照全停 | get 采集非零 | rc=2，零删除 | R-1 / R-3 |
| 快照死引用不阻断 | 快照含 registry 已无 manifest 的引用（404 桩档），候选正常 | rc=0，判据仍建立、候选放行删除 | R-1 / R-3（真集群实施期补：5-h） |
| 候选死引用 → 已不存在 | 候选 digest 解析 404（幂等重入期 registry 已清） | rc=0，报「已不存在」、零删除 | R-1 / R-2（真集群实施期补：5-i） |

矩阵外前置断言：测试内不再依赖 `|| true` 吞错路径（清除既有前置调用的 `|| true`）；`--json` 输出可解析且含逐项状态与聚合退出码（R-5）。

> 实施期补记（真集群验证 2026-11-05 暴露的两个边界缺陷，随本计划入矩阵）：①快照可能含**死引用**（共享 registry 上他项目删镜像未删 Pod 的陈旧声明）——digest 域确定不共享任何候选且不可能再拉起，不阻断判据建立（`5-h`）；②候选在幂等重入期可能已被 registry 清除——按「已不存在」态报告、零删除（`5-i`）。配套桩扩展：curl 桩 404 档（`RC_DEAD_MARK`）+ digest 按 `repo:tag` 派生（同 tag 异 repo 不碰撞）；候选采集限定 Running Pod（Completed 不再发起拉取，不入候选）。

## 三、外部效度（systest 层，真集群）

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 真实 recycle（幂等重入 + 空候选路径） | 部署验证层对测试环境真集群执行（无桩） | rc=0，报告结构完整（四态字段在位） | R-1 / R-2 |

## 四、e2e 层

入口全动词链演练照旧执行（`entry-contract.test.sh` 场景 (1)(2)(3)(6)），末步挂载契约测试覆盖本迭代 recycle 新契约（`AM_CONTRACT_GUARD=1` 防递归）。

## 五、顺序说明（计划先于实现提交）

本计划随三方案文档**先于实现提交**（计划绑树——证据按 `code_fingerprint` 寻址，树不含计划则证据永远对不上树；faf43de 教训）。顺序：三方案提交 → `verb_recycle` 重写 + 桩与矩阵同批落地 → `deploy/README.md` 同步 → 四层测试取证。

## 六、计划 → 用例映射表（任务 3.3 对账）

> 实际用例集 = `deploy/tests/entry-contract.test.sh`（假 kubectl/curl 桩，离线矩阵 5-a~5-i + 集群链）；本表逐行对账，无缺行。

| 计划场景（§一/§二/§三） | 实际用例 | 断言要点 | 状态 |
|--------------------------|----------|----------|------|
| §二-幂等重入（R1/R2） | 5-a ×2 + (5r) 重入 | rc=0；报告含「已不存在」；真集群重入 rc=0 | 已落地 |
| §二-正常回收（R1） | 5-b ×3 | rc=0；「已回收」；DELETE-NS 已发起并复核 | 已落地 |
| §二-仍被引用（R1/R3） | 5-c ×3 + 5-f | rc=0；「仍被引用」+「引用方」；被引用对象零 DELETE；`--json` 逐项 state=referenced | 已落地 |
| §二-删除失败（R3/R4） | 5-d ×2 + 5-g | rc=1 聚合非零；「删除失败」；`--json` state=failed 且 rc 一致 | 已落地 |
| §二-快照全停（R1/R3） | 5-e ×4 | rc=2；「全停」；零镜像 DELETE；ns 不删（禁「只删 ns」降级） | 已落地 |
| §二-快照死引用不阻断（R1/R3） | 5-h ×3 | rc=0；候选放行（DELETE 已发起）；候选被报「已回收」 | 已落地（实施期补） |
| §二-候选死引用 → 已不存在（R1/R2） | 5-i ×3 | rc=0；「已不存在」逐项行；零 DELETE | 已落地（实施期补） |
| §二-矩阵外前置（R4） | 全矩阵 | 测试内 recycle 调用无 `|| true` 吞错路径；五场景数据形态附样例出处注释 | 已落地 |
| §二-矩阵外前置（R5） | 5-f / 5-g | `--json` 可解析 + 逐项状态 + 聚合退出码 | 已落地 |
| §三-外部效度（R1/R2） | (5r) ×2（真集群，systest/部署验证层） | 真实 recycle 首次/重入 rc=0，报告结构完整 | 已落地（集群链） |
| §四-e2e（R4） | (6) | 全动词链 + 契约测试挂载（GUARD 防递归） | 已落地（集群链） |

打红验证（任务 3.2）：对 git HEAD 旧实现跑同一矩阵 → 12 处 FAIL（四态报告缺失 / 全停缺失 / 删除失败恒 rc=0 / `--json` 不存在逐条命中）——断言有效性已证实。
