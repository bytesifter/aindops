# 迭代需求：add-demand-backlog

受众面声明（`norms/AGENTS-writing.md` §11.1）：机器读面 = 骨架各节（门禁机械读取）；人读面 = 正文；交接面 = 无。

- 分支：feature/add-demand-backlog
- 批次：2026.11.13

## 需求清单

- R-1 需求台账落地：`dev-notes/backlog.md` 单文件常驻（开放表 `D-xx` 八列含评分列 + 已交付 / 已拒绝索引段），登记 `D-01..D-05` 初始库存（取数立项材料 §六「半建 / 未建」），台账结构经 checker 校验（评分列原子记法断言）
- R-2 立项材料归位：`docs/roadmap.md` 改名 `docs/charter.md`（`git mv` 保历史），定位改写为「立项材料（项目章程）」+ 双指针防回流，§七 未完成清单迁出改指针
- R-3 引用面一致性：活跃面 `roadmap` 残留归零——规范五文件（project §6.3 / docs / glossary / defaults / retired-names）、外围引用面（config.yaml、lint.py、docs 互引、根 README、issues.md 指针、`.dsh/` 副本同步）
- R-4 优先级判据扩展：`norms/AGENTS-priority.md` 适用对象加 `D-xx`，档位语义三种（问题 / 台账需求 / 迭代需求）∪ F-34 裁决行并存，台账需求行评分列口径（design D9 融合，wire `c8fdeaef` 裁决承接）
- R-5 旧名防回流：`norms/retired-names.yaml` 登记 `roadmap → charter`，守卫扫描活跃面

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 本轮核心交付物；台账不落地则 R-2 的迁出无承接 |
| R-2 | P0 | 改名与迁出是需求台账成立的上游（立项材料与运营期条目分离） |
| R-3 | P1 | 悬挂引用使改名不可交付；机械改指但面广 |
| R-4 | P1 | 判据扩展决定 D 行可用性；改动小 |
| R-5 | P2 | 防回流守卫，check_skill_contracts 确定性覆盖 |

## 判据摘要

- R-1：`python skills/_shared/tests/check_demand_backlog.py` 退出 0（评分列 `SCORE_RE` 断言在案）；pytest `test_check_demand_backlog.py` 全绿；`D-01..D-05` 五行齐且评分为独立列原子记法
- R-2：`Test-Path docs/roadmap.md` 为 False、`docs/charter.md` 存在；`git log --follow` 显示改名保留历史；charter §七无条目表、双指针存在
- R-3：`git grep roadmap`（排除 openspec/changes、dev-notes 历史快照、retired-names 登记行、issues.md F-27 事实记录）零命中
- R-4：`check_norms.py .` 退出 0；AGENTS-priority 适用对象含 `D-xx`、三种语义与 F-34 裁决并存、台账需求行评分列口径、版本 0.3
- R-5：`check_skill_contracts.py` 退出 0（旧名扫描零违规）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（backlog.md 与 charter.md 均为本仓工作台 / 参照系文件，不分发为规则；AGENTS-priority 语义为纯扩展，经 and update 传导） | 否 | 无 |
