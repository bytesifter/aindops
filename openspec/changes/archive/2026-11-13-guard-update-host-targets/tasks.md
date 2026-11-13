# Tasks

## 0. 开工前置

- [x] 0.1 把 `guard-update-host-targets` 加进本迭代 README 的 `**change 清单**`（当前清单只有 `closeout-chain-gaps`，不加会被门禁判「孤儿 change」）；验证：`python skills/_shared/worktree_merge_check.py --dir . --change guard-update-host-targets` 的 `iteration_binding.status=ok`
- [x] 0.2 跑基线 `cd cli && npm test`（预期 112 pass），确认起点无回归

## 1. 目标集收敛（D1/D5）

- [x] 1.1 写用例：缺省 update 在「manifest 记两个 target、只有 dsh 面」的项目上只产出 dsh 计划，且 warning 含「已卸载宿主 opencode」；验证 `node --test test/update-targets.test.mjs`
- [x] 1.2 实现 `effectiveUpdateTargets(targetDir, args)`（faces 探测 + 交集 + warning），单项目路径接入；验证 1.1 转绿
- [x] 1.3 把 `--all` 批量路径改走同一函数（[禁止] 两处各写一份）；验证 `--all` 用例（多项目，其中一项为 dsh-only）行为一致

## 2. 显式 target 守卫（D2）

- [x] 2.1 写用例：`update --target opencode` 在 dsh-only 项目上非零退出、stderr 含「update [禁止] 安装新宿主」、且**零写入**（`.opencode/` 不出现）；验证用例转绿
- [x] 2.2 实现该守卫（在任何 plan/write 之前抛错）；验证 2.1 转绿 + 既有 `update --target dsh` 正常更新用例不回归

## 3. 双面态守卫（D3）

- [x] 3.1 写用例：`.opencode/andops.yaml` 与 `.dsh/andops.yaml` 并存时 `and update` 非零退出、文案与 init 的「声明面分裂」一致；验证用例转绿
- [x] 3.2 实现 faces>1 前置拒绝（复用与 init 相同的文案常量）；验证 3.1 转绿

## 4. `--prune-targets`（D4）

- [x] 4.1 写用例：manifest `targets:["opencode","dsh"]` + 只有 dsh 面 → prune 后 `targets:["dsh"]`，faces/agentsMdSha256 不变；二次运行 changed=false（幂等）
- [x] 4.2 实现 `pruneManifestTargets(targetDir, keep)` + `--prune-targets` 参数与命令分支；验证 4.1 转绿
- [x] 4.3 写用例：无任何声明面时 prune 拒绝（非零退出，零写入）；验证转绿

## 5. 测试反转与文档

- [x] 5.1 反转旧用例：`dsh 装配后叠加 opencode：manifest 记两个 target` → 改为「被拒绝（update 不装宿主）」；验证 `npm test` 全绿
- [x] 5.2 `cli/README.md` update 语义补三句（只更已装面 / 装宿主只走 init / `--prune-targets` 收敛）；验证 README 与实际行为一致

## 6. 集成验证

- [x] 6.1 在 worktree 内用临时项目跑真实 CLI：dsh-only 项目 `and update`（只更 dsh、warning 正确）、`and update --target opencode`（拒绝）、`and update --prune-targets`（targets 收敛）；三条命令输出留档到迭代 `test-reports/`
- [x] 6.2 `npm test`（含新增用例）全绿 + `check_norms.py .` 0 errors + `check_skill_contracts.py` 0 命中
