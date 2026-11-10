# 地层考古收敛·全量验证留痕（组 6）

- 迭代：converge-dev-notes-strata（2026.11.08）
- 分支：feature/converge-dev-notes-strata
- 性质：本文件为 6.1-6.5 验证执行留痕（对应 tasks.md 组 6），数字为执行时刻实测值

## 1. 迁移守恒（4.1 / 4.3 / 纠偏）

| 阶段 | 搬移 | git status | 守恒 |
|---|---|---|---|
| 4.1 三树 + 证据 201 目录 | 201 条 `git mv` | R 1180 / 非 R 0 | 文件数 1778 / 字节数 11589389 前后相等 |
| 4.3 master runs/latest/顶层报告 | 92 runs + latest 四段 + 3 报告 | R 1515 / 非 R 0 | 同上；master/ 残余文件 0 |
| 纠偏（未认领键形态 D4/D7） | 20 键 leaf 并入连字符目录 | R 108 / D 8 / M 82 | 非 README 1769 文件 / 11578963 字节零增减 |

- Windows 路径超长 8 条（RD）：仓库级 `core.longpaths true`（系统 LongPathsEnabled=1 已启用）+ `git restore` 恢复后重迁
- git 对组 4 提交（1605 files）的 rename 检测输出 `100%` 相似度——纯搬移的直接佐证

## 2. README 身份锚（4.2）

- 连字符还原目录 **81/81** README 齐备（版本 1.1：认领键清单合一 + 自引用路径 `../` 修正）
- 抽样 3 个与 `git log --merges --grep` 精确命中：`36bee68`（decouple-openspec-charter-andops）、`4c939ed`（recast-worktree-audit-report-for-human-reading）、`99ff2e7`（restore-agents-md-index）

## 3. 测试层（6.1 / 6.2）

- **6.1 unit**：`python -m pytest skills/_shared/tests/ -q` → `288 passed in 40.57s`（= 288 基线，全绿）
- **6.2 systest**：`bash deploy/tests/entry-contract.test.sh` → `pass=93 fail=0 skip=7`（集群段按文件约定 SKIP）

## 4. 活跃面残留检索（6.3，五类全 0）

| # | 检索面 | 命中 |
|---|---|---|
| 1 | `dev-notes/archive/` 引用（norms/skills/deploy/docs/dev-notes README/config.yaml，排除本期留痕） | 0 |
| 2 | `test-reports/master/` 引用 | 0 |
| 3 | 旧平铺三树顶层路径 `dev-notes/(proposals\|requirements\|test-plans)/` | 0 |
| 4 | governance 语境 `latest/` 指针残留 | 0 |
| 5 | 根 `test-reports/<执行单元>` 旧语义表述 | 0 |

- 修复的 4 处真漏网：`docs/architecture/data.md`（存储落点表 + archive 句）、`norms/AGENTS-test.md`（§二 + §4.4）、引擎 `FINGERPRINT_EXCLUDES` 注释、测试 fixture 与契约测试注释（`master` → `contract-sandbox` 中性名 / `<收容批次>`）

## 5. 七分支解析抽查 + 负例（6.4）

**正例（基点 2dce50a 的 7 个当期分支，`worktree_merge_check.py --dir <worktree> --branch <分支>`）**：

| 分支 | iteration_status |
|---|---|
| feature/add-async-test-verbs | ok |
| feature/windows-nginx-frontdoor | ok |
| feature/align-deploy-data-lifecycle | ok |
| feature/align-machine-dashboard-catalog | ok |
| feature/allow-verification-mutations | ok |
| feature/converge-dev-notes-action-taxonomy | ok |
| feature/restore-executor-quota-and-dash-idle-semantics | ok |

**负例（按预期拒绝）**：

| 负例 | 结果 |
|---|---|
| 历史分支 `feature/decouple-openspec-charter-andops`（仅连字符还原目录） | `missing`（未找到 `<YYYY.MM.DD>-` 目录——连字符历史目录不进门禁解析） |
| 历史分支 `feature/add-localenv-app-reclaim` | `missing`（同上） |
| legacy/ 指纹归属：`code_fingerprint` 缺省 vs 额外排除 `legacy` | 两指纹不同——**legacy 计入指纹树**（D5：历史文档是被测代码树一部分） |
| archive 段排除（真实 git 提交树上验证）：只提交 `openspec/changes/archive/` 变更 | 指纹不变；改 `src/a.py` 并提交 → 指纹变（`code_fingerprint` 绑 `git ls-tree HEAD`，排除语义在提交树成立） |

## 6. 判定修正记录（6.4 前置核查产物）

- 发现：初版判定表把 20 个未认领键的归属迭代目录误写为点分日期形态并据此落位——8 个点分还原目录与同迭代机器认领键的连字符目录分裂（违反 D4/D7），且点分形态可被 `resolve_iteration` 命中（破坏「历史目录不进门禁解析」自证，本表负例 1 即验证该性质）
- 修正：20 键 leaf 级 `git mv` 并入同迭代连字符目录、8 个点分目录拆除、81 个 README 重生成（v1.1）；详见 `unclaimed-key-verdicts.md` §判定修正
- 终态：`dev-notes/feature/` = 连字符 81（历史还原）+ 点分 8（当期 = 基点 7 分支 + 本迭代）——与 `norms/AGENTS-docs.md` §1.8 分类学一致

**最后更新**：2026-11-08
