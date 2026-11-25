# 会话面守恒复验（F-157 / change `fix-dsh-scan-miss-reason`）

- 执行时点：2026-11-24
- 执行面：本机 master 树 `D:/code/andops`（`worktree_inventory.py --project dsh --master-dir D:/code/andops --json`）
- 必然口径：`source_reasons.sessions` 原值引用，见下。

## 磁盘侧

| 项 | 值 |
|---|---|
| `~/.dsh/sessions/` 下本项目前缀目录 | 3（master + 2 个孤儿目录，后者对应已回收工作树） |
| 前缀目录内会话目录（含 `session.v4.jsonl.zstd`） | 96 |

## 引擎侧

| 项 | 值 |
|---|---|
| `sessions`（活跃面） | 70 |
| `archived_sessions`（归档候选面，仅 top-level） | 19 |
| `skipped=subagent-archived:7` | 7（子会话随父归档，不进活跃面也不进归档候选面） |

## 守恒等式

```
96（磁盘会话目录） = 70（活跃） + 19（归档候选） + 7（子会话随父归档）
差值 = 0，全部被记因解释
```

`source_reasons.sessions` 原值：

```
attribution=ok; orphan-dirs=2; skipped=subagent-archived:7; source=dsh-projcache
```

`data_plane.sessions` = `{status: ok, reason: dsh}`。

## 修复前对照（F-157 登记时）

| 项 | 修复前 | 修复后 |
|---|---|---|
| 磁盘会话目录 | 68（原登记口径） | 96（本轮实测，含两个孤儿目录） |
| 引擎 `sessions` | 63 | 70 |
| 漏扫记因 | 无（静默缺行） | `orphan-dirs=2` + 逐类 `skipped` 计数 |

结论：孤儿目录（已回收工作树）进入枚举面，漏扫不再静默、可从记因面反推。

**最后更新**：2026-11-24
**版本**：0.1.0
