# master 92 次 runs 对齐分析（3.3）

- 迭代：converge-dev-notes-strata（2026.11.08）
- 对象：`dev-notes/test-reports/master/runs/` 92 个执行留档目录
- 目标：`dev-notes/governance/<ts>/evidence/runs/`（D2 档案袋）
- 逐条清单：`master-runs-alignment.tsv`（run / gov_dir / kind / basis / delta_min）

## 对齐规则（D8 时间戳窗口 + 报告内层证据计数交叉验证）

1. **前驱窗口 ≤ 12h**：run ts ≥ 报告目录 ts（报告骨架 / 总览先落盘），取最近前驱，不限报告类型（admit / tidy / discard 都可能承载验证动作）
2. **后继窗口 ≤ 2h**：前驱超窗时查后继——「验证先于报告落盘」的会话形态（治理会话先跑验证再落总览）
3. **仍悬置**：按 D3 回落收容登记（本轮零悬置）

## 结果

- **92/92 全部对齐命中，悬置 0**；目标 governance 目录 36 个（33 admit + 3 tidy）
- 聚合跨度合理：单报告承载 1~5 runs（一次集成验证 unit+cli+systest+e2e 多留档），无超大异常组

## 抽样 5 条人工复核（全部命中）

| # | run | 对齐目标 | basis | 复核证据 |
|---|-----|---------|-------|---------|
| 1 | 20261019-001900-1aa192f | 20261019-001822 (admit) | 前驱 +38 秒 | 报告集成验证节「206 用例 / 206 通过」+ T2b 提交行「master 集成验证证据」——run 在骨架落盘后立即开跑 |
| 2 | 20261022-191703-98da181 | 20261022-192658 (tidy) | **后继** +9 分钟 | 报告明写「253 passed / 0 failed（**19:17:03** ~ 19:26:16；证据 master/latest/unit/andops/）」——时间戳精确命中 run 名 191703（前驱 34h 超窗，后继规则修正归位） |
| 3 | 20261108-144609/144651/144823-7aefc12（3 连） | 20261108-151952 (tidy) | **后继** +33 分钟 | 上期 admit T2 记账确认 14:46-14:48 指纹 7aefc12 属该治理会话（对应合并前 master 906cf5e）；治理报告正文提及同会话 115 worktree 证据残影（df68af9） |
| 4 | 20261102-200537-a8472e4 等 3 连 | 20261102-200153 (admit) | 前驱 +4 分钟 | 报告「andops 173/173 pass、cli 100 例（98 pass / 2 skipped）」计数与 runs 组吻合 |
| 5 | 20261106-110204…111055-e9c1868（5 连） | 20261106-105311 (admit) | 前驱 +5~40 分钟 | 报告三处明写「指纹 `e9c1868`」+「11:05:22」——指纹精确交叉命中 |

## 归位执行注记（供 4.3）

- run 目录按清单 `git mv` 至 `governance/<gov_dir>/evidence/runs/<run名>`（原样搬移，内容零改动）
- `master/latest/` 15 文件（指纹 7aefc12 根证据）随 7aefc12 runs 的对齐目标（20261108-151952）平铺至 `evidence/<层>/<单位>/`（档案袋无 latest 指针层，D1/D2）
- `master/` 顶层 3 份历史报告（unit/integration/e2e-report.md，最近内容 2026-10-18 时代）随 10-18 时代最后对齐组归位至对应 governance 目录 `evidence/`
- master/ 目录本体拆除后 `test-reports/master/` 概念消灭（D2）

**最后更新**：2026-11-08
