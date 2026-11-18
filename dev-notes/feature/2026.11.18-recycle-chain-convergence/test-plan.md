# 迭代测试计划：2026.11.18-recycle-chain-convergence

- 批次：2026.11.18

## 覆盖取舍

本迭代改的是**入口实现与契约测试**（`deploy/deploy.sh` 的 `verb_recycle` 判据侧 + `verb_test` 同步臂、`deploy/tests/entry-contract.test.sh`、`deploy/README.md` 契约句），未触及 skills/、norms/、cli/。按「验证成本 × 风险」取舍：

- **unit 必跑**：`test_units` 双单位义务（andops / cli），经入口在目标机取证。
- **static 必跑**：`static_checks` 声明的 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` 直接覆盖本轮两个改动文件——声明驱动义务（声明后证据缺失 / rc≠0 阻断合并）。
- **systest 不跑**：systest 套件面 = `skills/*/tests/*.test.sh`，本迭代 skills/ 零改动、无服务端行为变化。**理由是非「无对象」，是「无被测面」**。
- **e2e 必跑**：本轮正改入口动词（recycle 判据 / test 同步臂）与宿主侧契约测试——e2e 全动词演练（build → up → check → smoke → recycle ×2）+ entry-contract 宿主侧全绿即本轮改动的端到端回归锁。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "test_units 双单位义务；verb_test 同步臂改动经入口在目标机取证（先于构建，失败即停）"
  - layer: systest
    stance: not_needed
    reason: "systest 套件面 = skills/*/tests，本迭代 skills/ 零改动、无服务端行为；入口行为面由 e2e + entry-contract 承载"
  - layer: e2e
    stance: needed
    reason: "本轮正改入口动词与宿主侧契约测试；全动词演练 + entry-contract 全绿是本轮改动的端到端回归锁"
```

## 通过标准

**先于实现锁定**，逐条可判定：

- **unit**：经入口取证，`test-reports/latest/unit/{andops,cli}/summary.json` 存在且失败数为 0（用例数按现值核对，[禁止] 写死条数）。
- **static**：`test --layer static` rc=0，`latest/checks/shell-syntax.json` 的 rc=0。
- **e2e**：`test --layer e2e --env test` rc=0；演练步全过；宿主侧 entry-contract 全绿（含 (5-k)/(5-l)/(7-e)/(13-i) 新场景）。
- **开发自测（非证据）**：本机 Git Bash entry-contract 离线段 pass=198 / fail=0（含新场景 11 断言）；本轮开发自测不作证据。
- **目标机现场复核（R-3 佐证，随 T2 观察）**：同步 static / unit 轮结束后 ns 内无本轮新产 Complete Job 残留（同步收证即删生效）。
- **跨层共同判据**：本迭代分支工作树 `git status --porcelain -uall` 为空（验证产物全部提交，不留未跟踪件）。

## R ↔ 判据映射

| 需求 | 判据载体 |
|------|----------|
| R-1 / R-2 | entry-contract (5-k) / (5-l) / (5-i) 矩阵；宿主侧 e2e 的 recycle ×2 演练步 |
| R-3 | entry-contract (7-e) / (13-i)；T2 轮后 ns 内 Complete Job 现场复核 |
| R-4 | entry-contract 离线段全绿（含新场景） |
| R-5 | README 与实现断言逐句比对（人工核对记录入验证报告） |
