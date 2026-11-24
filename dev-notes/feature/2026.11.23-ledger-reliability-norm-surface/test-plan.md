# 迭代测试计划：ledger-reliability-norm-surface

- 批次：2026.11.23

## 覆盖取舍

- 规范文本 / 随包标准文本迭代，零程序面改动：不新增测试对象；验收走既有确定性面（`check_norms.py` / `check_docs.py` / 两本台账 checker / `check_skill_contracts.py`）+ grep 断言 + `openspec validate`。分层测试无对象可测，全部 `not_needed`；取证成本集中于「文本残留 grep + checker 全绿留档」。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "零代码改动，checker 脚本不在本轮触碰面内，无新单元可测"
  - layer: systest
    stance: not_needed
    reason: "改动为规范文本与随包标准文本，系统级行为由既有 checker 与对拍面覆盖，无新集成路径"
  - layer: e2e
    stance: not_needed
    reason: "零程序面改动，端到端部署验证无对象；仓库为零工作负载形态"
```

## 通过标准

- R-1 / R-2 / R-5：`check_norms.py <仓库根>` 与 `check_docs.py <仓库根>` rc=0；§1.8 通读无投影化前措辞、分类学含新类别、枚举含 admit 归口。
- R-3 / R-4 / R-6：残留 grep——norms 全仓 `[可]` = 0；`governance-standards.md` 红线正文三句仅指针形态；随包三文件「必选项 / 存在即必更 / 不因台账缺失阻断」仅指针形态。
- R-7：验证报告逐项对照表三行齐全、证据指针可达（五笔 dispatch 提交 + 现场复核输出）；`ledger.py precommit` / `check_issue_ledger.py` / `check_demand_backlog.py` rc=0。
- 四 change `openspec validate` 通过（skip_specs 已声明）；以上输出均留档 `test-reports/`。
