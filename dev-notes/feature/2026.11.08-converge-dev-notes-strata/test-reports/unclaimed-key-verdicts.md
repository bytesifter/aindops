# 20 未认领键考古判定表（三源法）

- 迭代：converge-dev-notes-strata（2026.11.08）
- 方法：源 A（全历史新增提交 → 最早包含第一父链 merge）× 源 B（提交信息 change 线索）× 源 C（openspec 归档精确匹配）；证据类目录以证据主体内容的提交链为准做内容考古修正
- 前提事实：14 个 change 名均无独立第一父链 merge（`git log --first-parent --merges --grep` 零命中）——文件经邻居迭代 merge 或 master 直提交 + 下游邻居 merge 进入主干，源 A 拓扑边界即唯一迭代边界（D4 归位单位 = 迭代）

## 判定表（20/20 全部归位，无回落收容 / 待考）

| 未认领键 | 归属迭代目录 | 判定态 | 三源依据 |
|---|---|---|---|
| proposals/pin-host-baseline-and-gate-provision | 2026-11-07-recast-worktree-audit-report-for-human-reading | 归位 | A: e236b33(11-07)→4c939ed；B: 实现提交 5e07a7c 宿主基线门禁；C: archive/2026-11-07-pin-host-baseline-and-gate-provision |
| requirements/pin-host-baseline-and-gate-provision | 同上 | 归位 | 同上 |
| test-plans/pin-host-baseline-and-gate-provision | 同上 | 归位 | 同上 |
| test-reports/pin-host-baseline-and-gate-provision | 同上 | 归位 | 同上 |
| requirements/add-discard-skill | 2026-10-08-decouple-openspec-charter-andops | 归位 | A: 678ab9e(10-08)→36bee68；B: 提交信息「master 工作区历史滞留实现经授权随本次 and-admit 收口纳入」；C: archive/2026-10-08-add-discard-skill |
| requirements/harden-ops-skill-flow | 2026-10-06-cleanup-skill-asset-residue | 归位 | A: 26506a8(10-05)→e2416dd(10-06)；C: archive/2026-10-05-harden-ops-skill-flow |
| requirements/restructure-ops-skills | 2026-10-06-cleanup-skill-asset-residue | 归位 | A: 317fddb(10-04)→e2416dd；C: archive/2026-10-06-restructure-ops-skills |
| test-plans/add-host-clean-file-sweep | 2026-11-02-retire-gate-tier-residue | 归位 | A: 83f48c5(11-01)→3bb9317(11-02)；B: 提交信息「补 add-host 三 change 测试计划」；C: archive/2026-11-02-add-host-clean-file-sweep |
| test-plans/add-host-govern-skill | 同上 | 归位 | 同上 |
| test-plans/tune-host-govern-thresholds | 同上 | 归位 | 同上 |
| test-plans/align-machine-component-image-names | 2026-10-17-restore-agents-md-index | 归位 | A: 1662d7d(10-16)→99ff2e7(10-17)；C: archive/2026-10-17（归档与 merge 同日闭环） |
| test-reports/align-machine-component-image-names | 同上 | 归位 | 同上；目录为 3 份散报告（无 summary.json），提交考古归属 |
| test-plans/recast-and-machine-into-ai-native-capability | 2026-10-17-restore-agents-md-index | 归位 | A: 1662d7d→99ff2e7；C: archive/2026-10-21（工作台文档 10-16 先行建，主体 10-21 收口） |
| test-reports/recast-and-machine-into-ai-native-capability | 同上 | 归位 | 同上；散报告，提交考古归属 |
| test-plans/recast-worktree-audit-into-inflight-discovery | 2026-11-07-recast-worktree-audit-report-for-human-reading | 归位 | A: aeef5ac(11-07)→4c939ed；B: 提交信息明示 change 名；C: archive/2026-11-07 |
| test-reports/recast-worktree-audit-into-inflight-discovery | 同上 | 归位 | 同上 |
| test-reports/add-guard-test-norms | 2026-10-07-converge-ops-deploy-contract | 归位 | A: d613303(10-06)→db027bf(10-07)；C: archive/2026-10-07-add-guard-test-norms |
| test-reports/restructure-closeout-skills | 2026-10-07-converge-ops-deploy-contract | 归位 | A: f818d21(10-07)→db027bf；C: archive/2026-10-07-restructure-closeout-skills |
| test-reports/add-owner-gate-for-environment-destructive-ops | 2026-11-03-add-localenv-app-reclaim | 归位（内容考古修正） | 目录壳 486a00f(10-26) 经 9b344ed(10-27)；证据主体 68bfee5/ce9ba5d(11-02, fp=2c8524d, ts=11-02) 经 **65a9e52(11-03)**——按证据主体提交链归位，与 C: archive/2026-11-03-add-owner-gate 同日闭环 |
| test-reports/clean-101-orphan-pvc-host-dirs | 2026-10-27-add-testing-lead-article-series | 归位 | A: 486a00f(10-26)→9b344ed(10-27)；C: archive/2026-10-25（收口 10-25、后补散报告 cleanup-report.md） |

## 裁量说明

- **owner-gate 内容修正**：源 A 最初取「最早新增提交」得 9b344ed(10-27)；内容考古发现证据主体（latest/ 全部 summary.json，fp=2c8524d，ts=2026-11-02）经 65a9e52(2026-11-03, feature/add-localenv-app-reclaim) 进入主干——按 D8 证据归属优先内容提交链的口径修正归 65a9e52；目录壳随迁（目录不可拆，一个目录一个归位目标）。
- **散报告目录**（align-machine / recast-and-machine / clean-101）：无入口证据结构（无 summary.json），属旧工作流散装报告，但 change 归属三源确凿——按 D4 归迭代，不进 D3 回落收容。
- **拓扑边界 vs openspec 归档日时差**：recast-and-machine（merge 10-17 / 归档 10-21）、owner-gate（merge 11-03 / 归档 11-03 同日）——工作台文档先行或 master 直提交工作流所致，README 身份锚互引失效注记承担。

**最后更新**：2026-11-08

## 判定修正（2026-11-08，6.4 前置核查）

- 初版判定表把归属迭代目录误写为**点分日期**形态（如 `2026.10.08-…`），迁移执行据此落位——产生 8 个点分还原目录，与同迭代机器认领键的连字符目录**分裂**（违反 D4 归位单位 = 迭代 / D7 历史目录连字符形态），且点分形态可被 `resolve_iteration` 命中，破坏「历史目录天然不进门禁解析」的目录级自证。
- 修正：20 键 leaf 级 `git mv` 并入同迭代**连字符**目录（还原目录收敛为 81 个，与任务 4.1/4.2 的 `<merge日期>-<feat_dir>/` 口径精确对齐），8 个点分目录拆除；81 个 README 身份锚重生成（版本 1.1，认领键清单合一）。非 README 内容守恒（1769 文件 / 11578963 字节零增减，纯搬移）。
- 本表「归属迭代目录」列已更正为连字符形态。
