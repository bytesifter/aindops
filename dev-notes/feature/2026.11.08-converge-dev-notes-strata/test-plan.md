# 迭代测试计划：converge-dev-notes-strata

- 分支：feature/converge-dev-notes-strata
- 批次：2026.11.08

## 覆盖取舍

本轮 deploy.sh 证据落点实质改造（evidence_root 两行输出 + 消费点 EV_LATEST 化）+ 引擎 docstring 文本适配 + 规范四文件改版 + 大量纯 git mv 迁移。unit 锁引擎行为无回归（288 基线全绿），systest 锁入口契约（entry-contract.test.sh 在平铺改造后全绿）；迁移正确性由 D9 三层守恒核对与映射清单复核承载（非测试层义务，属任务验证条款）。e2e 交 admit master 集成验证（零工作负载项目，无新增用户场景面）。静态 shell-syntax 独立于表态强制执行。

需求覆盖映射：unit 锁 R-3（引擎零改动核对下的零回归）；systest 锁 R-2（`evidence_root()` 平铺契约）并覆盖 R-1 / R-7 的规范与检索面（check_norms + 五类旧路径检索）；R-4 / R-5 / R-6 的迁移正确性由守恒核对与映射清单复核条款承载（非测试层义务）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎虽判定逻辑零改动（D5 核对制），但 docstring 适配 + 指纹树形态变化（legacy/ 计入）须以全量单测锁零回归；迁移后 FINGERPRINT_EXCLUDES 覆盖面变化亦由此守护"
  - layer: systest
    stance: needed
    reason: "deploy.sh evidence_root 两行输出与 9 处消费点 EV_LATEST 化是入口实质改造，entry-contract.test.sh 是本仓系统内集成行为的唯一契约锁，须全绿"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮不触及集群部署与端到端用户场景（改动集中在文档迁移与证据落点解析）；集成回归锁由 admit master 集成验证承载"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests/ -q` 退出码 0（288 基线，迁移后重跑）
- systest：`bash deploy/tests/entry-contract.test.sh` 退出码 0（93 pass 基线，集群段 SKIP 属约定）
- 静态（独立于表态）：`test --layer static` 执行 shell-syntax，rc = 0，证据 `code_fingerprint` 与本轮被测树一致
- 迁移守恒（任务验证条款，非测试层）：git mv 前后文件数 / 字节数 / git status 三层守恒核对通过；映射清单 201/201 覆盖、181 键零冲突；活跃面旧路径检索清零
