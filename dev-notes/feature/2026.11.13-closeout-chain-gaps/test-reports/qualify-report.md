# 准出报告（and-feature-qualify · closeout-chain-gaps + guard-update-host-targets）

> 本分支承载两个 change：`closeout-chain-gaps`（22/22）与 `guard-update-host-targets`（16/16）；同迭代、同树，证据一次复跑覆盖两者。

## 1. 门禁结果

| 门禁 | 结果 |
|---|---|
| 执行入口非 master | ✅ 分支 `closeout-chain-gaps`（worktree `closeout-chain-gaps`） |
| 存在改动 | ✅ 与 master 有 diff（已合入 master `1b2a5dae`） |
| 入口门禁 `worktree_ops_gate` | ✅ `allowed: true` |
| 迭代 ↔ change 双向一致 | ✅ 两 change 均在迭代清单内、`status=ok` |
| 迭代三件套齐备 | ✅ `docs_triad` 全 `ok` |
| 合并门禁 `judge`（两 change 各判） | ✅ `closeout-chain-gaps` allowed、✅ `guard-update-host-targets` allowed，`reasons: []` |

## 2. change 完成度

`closeout-chain-gaps` → **complete（22/22）**；`guard-update-host-targets` → **complete（16/16）**；无 overdue / undecidable。

### 2.1 guard-update-host-targets 的一致性核对（本轮重取）

| 声明 | 证据 |
|---|---|
| `effectiveUpdateTargets`（目标集收敛/双面拒绝/显式缺失拒绝） | `cli/src/commands.ts:397`（拒绝文案 `:408`） |
| `pruneManifestTargets`（targets 收敛，faces/sha 不动） | `cli/src/opencode.ts:332` |
| `--prune-targets` 参数与 `--all` 互斥 | `cli/src/args.ts:22`、`:51`、`:73`、`:193` |
| 测试反转 + 守卫用例 | `cli/test/update-targets.test.mjs`（5 例，`npm test` 117 pass） |

## 3. 一致性与内容面

- **change↔代码一致性核对**（本轮重取）：六项关键声明逐条对到代码证据——

| 声明 | 证据 |
|---|---|
| `iteration_binding` 判定块 | `skills/_shared/worktree_merge_check.py:63` |
| `--ref` 评估对象 | 同文件 `:1622` |
| 分支台账 `branch_ledger` | `skills/_shared/worktree_branch_changes.py:161` |
| 入口 `carrier: local` 派发 | `deploy/deploy.sh:652`（`local_run`） |
| 内容面审计路由 | `skills/and-feature-qualify/SKILL.md:68` |
| 长动作异步义务 | `skills/and-feature-admit/SKILL.md:62` |

无带 `<file>:<lines>` 证据的 CRITICAL → 继续。

- **内容面审计**：迭代页脚 `**内容面**：code` → 按路由不调用审计 skill（N/A）。

## 4. 分层证据（目标机 101，冻结树）

| 层/项 | 状态 | 指纹 |
|---|---|---|
| unit/andops | pass | `557c854…`（合入 master + guard 改动后复跑） |
| unit/cli | pass | 同上 |
| systest/andops | pass | 同上 |
| static/shell-syntax | pass | 同上 |

> 首次取证在合并前树（`473a53d…`）；2026-11-13 合入 master 后树变 → 已对合并后树复跑三层 + 静态检查，新指纹 `ae370e2…`；其后叠加 `guard-update-host-targets` 改动，最终树指纹 `557c854…`（本节表格已更新为该值），与引擎 `code_fingerprint(HEAD)` 一致。证据落 `test-reports/latest/`，已随分支提交。

**`carrier: local` 验证结论**（本迭代 5.2）：派发机制通过（不启容器、同构证据、指纹一致）；但目标机薄基线无 `pytest`/`npm` → `local` 无法产出通过证据。声明已回退 `shared-runner`，失败现场留档 `test-reports/local-carrier-attempt/`。

## 5. 评估器

`and-feature-assess`（`--dir . --ref HEAD --profile delivery`）→ `findings: []`，`recommended_disposition: allow` → 本 skill 计算 `allowed=true` 并留痕。

## 6. 推送

分支 `closeout-chain-gaps` 已推送并跟踪 `origin/closeout-chain-gaps`。
