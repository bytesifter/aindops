# 迭代测试计划：converge-dev-notes-action-taxonomy

- 分支：feature/converge-dev-notes-action-taxonomy
- 批次：2026.11.08

## 覆盖取舍

本轮改引擎判定逻辑（豁免 / 解析基路径 / 排除集合）、部署入口路径解析、六个 skill 文本与四份模板、规范两文件——运行时行为面全部有机器判定面。unit 锁引擎行为（含新增豁免三例），systest 锁入口契约（`entry-contract.test.sh` 在 feature/ 新布局上全绿），e2e 交 admit master 集成验证（零工作负载项目，无新增用户场景面）。静态 shell-syntax 独立于表态强制执行。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎判定逻辑实质变更（resolve_iteration 基路径、docs_triad exempt 取值、G3 not_applicable、形态声明复核、FINGERPRINT_EXCLUDES），必须以单测锁定新行为与未声明从严的回归"
  - layer: systest
    stance: needed
    reason: "部署入口 deploy.sh 的迭代目录反查与证据落点路径实质变更，入口契约测试（entry-contract.test.sh）是本仓系统内集成行为的唯一契约锁，须在新布局上全绿"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目，本轮不触及集群部署与端到端用户场景（改动集中在文档布局与门禁/入口解析），端到端风险面无新增；集成回归锁由 admit master 集成验证（三层全跑）承载"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests/ -q` 退出码 0，含新增豁免三例（未声明从严 / 声明且白名单内 / 声明但越界）
- systest：`bash deploy/tests/entry-contract.test.sh` 退出码 0，含「迭代目录在 feature/ 下时证据落迭代内」新断言
- 静态（独立于表态）：`test --layer static` 执行 shell-syntax，rc = 0，证据 `code_fingerprint` 与本轮被测树一致
- 端到端复核留痕：六迭代目录新基路径下 `docs_triad` 复测全 `ok`；活跃面旧路径检索清零输出留痕

## 覆盖映射（需求项 → 验证面）

- R-1、R-5：落地层文档判据（README 总账 + §1.8 交叉核对）+ 全仓检索清零（任务 8.2）
- R-2：unit（解析基路径用例）+ systest（入口契约）+ 端到端复核（任务 8.3 六分支解析全 ok）
- R-3：unit 豁免三例（任务 2.3）
- R-4：落地层 grep 验证 + governance/analysis 目录形状检查（任务 7.3）
- R-6：git status 干净 + 抽查 3 个迁移子目录（任务 7.1–7.3）
- R-7：全量验证任务 8.1–8.3
