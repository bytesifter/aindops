# 迭代测试计划：naming-term-convergence

- 分支：feature/naming-term-convergence
- 批次：2026.12.09

## 覆盖取舍

- 本迭代性质 = **规范 / 契约文本收敛 + 内部标识符重命名**，不引入新运行时行为；风险集中在两处：①「键名改了而消费面未同步」（`carrier_state` / `behavior_surface` / `iterations` 三类机器读面键）；②「散文限定漏改」（术语面裸用残留）。
- **unit 层承载主体回归**：`skills/_shared/tests` 889 条，内含台账引擎、并行判据、度量、合并门禁、契约守卫与结构 checker 的行为回归，正好覆盖 ① 类风险（改键即红）。
- **systest 层承载一致性判别**：六检查器逐个 exit 0，对应「文本一致性」这一本迭代的主风险面（快照对拍 / 副本同步 / 规范一致性 / 契约守卫 / 四册台账）。
- **e2e 层判别力低**：本迭代不动部署面、不动镜像清单、不动工作负载，端到端演练（`build → up → check → smoke → recycle`）**不增加**对本迭代风险的判别力，成本却需目标机 + 集群。
- 取舍依据「验证成本 x 风险」：unit + systest 已覆盖全部可机械判别面；e2e 属高成本低边际收益。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
  - layer: systest
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
  - layer: e2e
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
```

## 通过标准

- **unit**（R-1…R-8 全量回归承载）：`python -m pytest skills/_shared/tests -q` → **889 passed**、rc=0；相对改动前基线新增失败数 = 0。
- **systest**（R-1…R-4、R-8 的文本一致性）：
  - `check_norms.py .` → errors 0（warnings 与 master 基线同数）；
  - `check_core_snapshot.py .` → 权威对拍 OK（19 件）；
  - `check_skill_copy_sync.py .` → 0 处不一致；
  - `check_skill_contracts.py` → 无新增命中（既有 `roadmap` 旧名 2 处为基线）；
  - 四册台账 checker（`check_issue_ledger` / `check_demand_backlog` / `check_milestone_ledger`）rc=0；
  - 三条 grep 断言（R-1 / R-2 / R-3）按 requirements 判据摘要逐条留痕。
- **e2e**（若激活）：`deploy/deploy.sh` 全动词链路 `build → up → check → smoke → recycle` rc=0，证据落本轮 `test-reports/`。
