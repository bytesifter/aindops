# 目标机游离工作树面实测（F-85 / change `enumerate-target-detached-worktrees`）

- 执行时点：2026-11-24
- 执行面：本机 -> 目标机 101（`worktree_inventory.py --project dsh --master-dir D:/code/andops --json`）

## 修复前口径

`target_branches` 只按 `refs/heads` 投影：`worktree list --porcelain` 面板仅用于建立 `branch → path` 映射，
无 `branch` 行的 detached 记录与 `~/.andops/worktrees/<project>/` 下的非注册目录**整段被丢弃**，
治理报告「已合并载体残留」因此只列分支承载树（F-85 实测漏 3 棵 detached + 2 个目录）。

## 修复后实跑结果

`target_worktrees_source` = `observed`
`target_worktree_summary` = `{"attached": 1, "detached": 0, "unregistered": 2, "undecidable": 0}`

| registered | detached | prunable | path |
|---|---|---|---|
| true | false | false | `/root/.andops/worktrees/andops/master` |
| false | false | false | `/root/.andops/worktrees/andops/dev-notes` |
| false | false | false | `/root/.andops/worktrees/andops/feature` |

两个非注册目录（`dev-notes` / `feature`）首次进入盘点输出——与 F-85 登记的两个对象逐条一致；
本轮 detached 计数为 0（F-85 登记的 3 棵 detached 树已在此前治理轮回收，属对象已不在现场，
非漏扫；若仍在场即计入 `detached`）。

路径前缀已对齐：非注册目录与注册树共用同一实际前缀（不再出现 `~` 与绝对路径混用）。

## 三态与记因

| 场景 | 输出 |
|---|---|
| 机器声明不可得 | `source = unobserved:active-missing`、`target_worktrees = null`（[禁止] 空集冒充） |
| ssh 失败 | `source = unobserved:ssh-failed:<尾部>`、`null` |
| `ls` 面板缺失 / 失败 | 行集保留 porcelain 记录；`summary.unregistered = null` + 一条 `undecidable: ls-unavailable` 记因 |

## C 表闭集回归

- 单测 `test_target_worktree_detached_identity_passes`：A 表 `identity_pattern` 泛化为
  `~/.andops/worktrees/<project>/<worktree-name>` 后，detached 路径实例通过 `validate_instance`（rc=0 语义）。
- 仓级 `check_lifecycle_object_list.py .` 仍报 17 处红——全部来自存量
  `dev-notes/feature/2026.11.22-docs-restructure/lifecycle.json`（F-159 在册：`next_action` 破折号占位），
  与本 change 无关，非本轮引入。

**最后更新**：2026-11-24
**版本**：0.1.0
