# 迭代测试计划：retire-fallback-evidence-face

- 分支：feature/retire-fallback-evidence-face
- 批次：2026.11.14

## 覆盖取舍

- 修复面横跨规范表述（norms / 随包 / 模板）、入口 bash（`evidence_root` 双模 / runs 白名单）、门禁 python（证据根收窄）与存量数据迁移四层：unit 层判 checker 单测（含反转用例），systest 层判契约套件反转断言（(6)/(6d)/(11-g)/(14-d)/(14-f)），e2e 层守入口全动词零回归（默认拒跑不得误伤合法动词）。迁移面（R-3）以守恒核对与映射清单判定，不进测试层义务。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "checker 证据根收窄与 _feature_label 简化是本 change 的 python 判定面，收窄单测（根面不寻址 / 标签双向）与全量回归必须过"
  - layer: systest
    stance: needed
    reason: "契约 (6)/(6d-a)/(6d-b) 拒跑反转、(11-g) runs 留档闭集、(14-d)/(14-f) 双模语义是入口行为的直接判定面"
  - layer: e2e
    stance: needed
    reason: "deploy.sh 行为变更（默认拒跑）须过全动词演练零回归，确认合法路径不受影响"
```

## 通过标准

- R-1（unit + systest）：pytest `skills/_shared` 全绿（含「根面证据不再被寻址」用例）；契约套件 `fail=0`——(6)/(6d-a)/(6d-b) 在目标机跑出拒跑语义（rc≠0 + 报「缺迭代目录」+ 根面不落盘）。
- R-2（systest）：契约 (11-g) PASS——runs 归档不含 `*.log` 且含 `junit.xml` / `rc.txt` / `suites.rc` / `summary.json`。
- R-3（迁移核对）：搬移前后 14 件文件数 / 字节数守恒、逐件哈希一致；清除件对照表留痕；`dev-notes/test-reports/` 目录消失。
- e2e：全动词演练 rc=0（集群段目标机跑）。
