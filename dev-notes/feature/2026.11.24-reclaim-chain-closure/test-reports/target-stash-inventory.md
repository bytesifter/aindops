# 目标机 stash 面实测（F-158 / change `scan-target-stash-inventory`）

- 执行时点：2026-11-24
- 执行面：本机 -> 目标机 101（`worktree_inventory.py --project dsh --master-dir D:/code/andops --json`）
- 必然口径：`stashes_source` / `data_plane.stashes` 原值引用，见下。

## 取数口径变更（实施发现）

| 原设计 | 实测结论 | 修正 |
|---|---|---|
| `git -C <bare> stash list` | bare 仓报 `fatal: this operation must be run in a work tree` | 改 `log -g --format='%gd\|%H\|%gs' refs/stash` 取条目 |
| `git show --name-status <ref>` 取改动面 | 对 merge 形态的 stash commit 返空；只含未跟踪件的 stash 因此 0 文件 → 误判「可还原」 | tracked 面改 `diff A^ A`；untracked 面取第三父 `^3` 的 `ls-tree -r` |
| `rev-list --objects --all` 判 `restorable` | `--all` 含 `refs/stash` 自身 → 活 stash 恒判可还原（假绿） | 改 `--exclude=refs/stash --all`（`--exclude` 必须在前） |

## 目标机实跑结果

`stashes_source` = `{"local": "git", "target": "observed"}`
`data_plane.stashes` = `{"status": "ok", "reason": "local=git; target=observed"}`

| machine | ref | commit | 改动文件面 | 不可达 | restorable |
|---|---|---|---|---|---|
| 101 | `stash@{0}` | `9fe6d463dd…` | 22 | 3 | **false** |
| 101 | `stash@{1}` | `58fb34eb4e…` | 19 | 0 | true |
| 101 | `stash@{2}` | `cce9e86867…` | 19 | 0 | true |

三行与 F-158 登记证据逐条一致（`9fe6d463` / `58fb34eb` / `cce9e868`），且 `stash@{0}`（admit-T2 供给前快照，含 e2e 分歧件）首次被判「不可还原」——删除前必须逐对象授权并附丢失清单。

## 判据修正的独立证据（临时仓）

```
stash@{0} 唯一内容 blob = 190e7a9d…
rev-list --objects --all                        -> 含 190e7a9d（修正前判 true，假绿）
rev-list --objects --exclude=refs/stash --all   -> 只剩 HEAD 的 df967b96（修正后判 false）
```

结论：目标机 stash 不再假绿；三态与记因可从盘点 JSON 直接反推。

**最后更新**：2026-11-24
**版本**：0.1.0
