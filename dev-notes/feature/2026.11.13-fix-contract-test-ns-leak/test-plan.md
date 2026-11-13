# 迭代测试计划：fix-contract-test-ns-leak

- 分支：feature/fix-contract-test-ns-leak
- 批次：2026.11.13

## 覆盖取舍

- 本迭代改动 = 规范文本 1 条 + 测试脚本 2 行，验证重心在「真机一轮套件的现场零残留」而非广度覆盖：unit/静态层抓语法与规范合规，e2e 层（契约套件所在层）抓行为；systest 按项目既有义务照跑（shared-runner，零工作负载项目的脚本层系统内验证）。
- 101 真机验证嵌入 and-feature-qualify 部署验证段执行（机器 worktree 内跑契约套件），前后数 contract ns 计数——这是 R-1 的核心判据。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "check_norms.py（规范合规）与 bash -n（shell 语法，static_checks 声明范围）在本层可完全判定本地改动"
  - layer: systest
    stance: needed
    reason: "项目 test_units 声明 andops unit+systest（shared-runner），脚本层系统内验证为既有义务，随轮照跑"
  - layer: e2e
    stance: needed
    reason: "契约套件（entry-contract.test.sh）属 e2e 演练链（deploy.sh e2e 末步反向调用），R-1 的 ns 计数差判据只能在本层真机产出"
```

## 通过标准

- unit：`python skills/_shared/tests/check_norms.py --skip-skill-checks <仓根>` rc=0 且 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` rc=0
- systest：入口 `test --layer systest` Job 终态 complete 且域内 runner_rc=0（summary.json 判定）
- e2e：契约套件 `pass>0, fail=0`，且执行前后 101 `kubectl get ns | grep -c contract` 计数差 = 0（R-1 判据）
