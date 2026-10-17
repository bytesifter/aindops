# OpenCode 缺陷报告：worktree 记录的删除/回收路径

> 本文件为 `fix-worktree-orphan-residue` change 的产出（上游反馈文本）。可翻译为英文后提交至 OpenCode 仓库。

## 环境

- OpenCode v2.0.18（channel=latest，`opencode --version`）
- Windows 11（win32），git 2.55.0.windows.5
- 数据目录：`%LOCALAPPDATA%`→`C:\Users\<u>\.local\share\opencode\`（`opencode.db`、`worktree\<projectid-prefix>\<name>\`）

## 摘要

当一条「已保存 worktree 记录」失去其 git worktree 支撑时（例如外部执行了 `git worktree remove`），OpenCode 无法删除该记录，也不会回收它；同时该记录派生的 loaded location 会**锁住目录**，使目录也无法删除。结果形成**不可自愈的残留**（本项目累积 33 条空目录 + 记录）。

## 缺陷 1：`DELETE /api/worktree` 对 orphan 记录返回 400，`force` 无效

复现：

```
# 1) 取完整 projectID（注意：不是路径里的 6 位前缀）
GET /api/project                -> [{id: "<40-hex>", canonical: "D:\\code\\andops"}, ...]

# 2) 记录在、git 无（外部先执行了 git worktree remove，admin 已注销、目录留空）
GET /api/worktree?projectID=<40-hex>   -> 含 "...\338194\glowing-circuit"（0 文件的空目录）

# 3) 删除
DELETE /api/worktree
  { "projectID":"<40-hex>",
    "directory":"C:\\...\\338194\\glowing-circuit",
    "force": false }
-> HTTP 400
   {"_tag":"WorktreeError","data":{
     "message":"Worktree directory unavailable: C:\\...\\338194\\glowing-circuit",
     "forceRequired": null}}
# force:true 返回完全相同的错误
```

预期：可删除该记录（并清理目录），或至少 `force:true` 生效。
实际：`force` 被忽略，`forceRequired` 恒为 `null`。

对照（**正常路径工作良好**）：对一个**仍可用**的 worktree，`DELETE` 会连同记录 + 目录 + git worktree 一起清干净：

```
POST   /api/worktree  { "projectID":"<40-hex>", "name":"p4-probe" }
   -> 200 {"directory":"...\\338194\\p4-probe"}
DELETE /api/worktree  { "projectID":"<40-hex>", "directory":"...\\p4-probe", "force":false }
   -> 200（记录 / 目录 / git worktree 全部消失）
```

## 缺陷 2：记录 / loaded location 不随 git worktree 回收

- 外部 `git worktree remove` 后，`GET /api/worktree` 仍列出该目录（记录残留）。
- `GET /api/debug/location` 显示 OpenCode 为每条记录加载了一个 location：

```
[
 {"directory":"...\\338194\\glowing-circuit"},
 {"directory":"...\\338194\\silent-circuit"}, ...
]
```

该 loaded location 持有目录句柄：对空目录执行 `rmdir` / `Directory.Delete` 返回
`WinError 32（另一个程序正在使用此文件）`；换另一个 orphan（`calm-forest`）同样失败。
（对照：对非 OpenCode 管理的临时空目录 `rmdir` 成功。）

预期：git worktree 不存在时，记录与 location 应被回收（或提供显式回收路径）。
实际：二者长期残留，且锁住目录，形成「记录删不掉 ⇄ 目录删不掉」的死锁。

## 缺陷 3：`POST /api/worktree/refresh` 对 orphan 空操作

```
POST /api/worktree/refresh { "projectID":"<40-hex>" }  -> 204（无输出）
# 复验：GET /api/worktree 记录数不变、orphan 集合不变
```

预期：refresh 作为「刷新/对账」应回收 orphan 记录。
实际：无任何变化。

## 影响

- 用户与 UI 均无法清理残留（UI 走同一 `DELETE` 路径，同样 400），列表被污染、命名漂移（出现 `quiet-squid-2` 这类后缀）。
- 依赖 OpenCode 工作树的外部自动化（如本仓 AndOps 收口三件套）若用 `git worktree remove` 删除，**每次都会制造一条不可删记录**。

## 建议

1. `DELETE /api/worktree` 允许删除「记录在、worktree 不在」的孤儿记录（`force` 应能覆盖「目录不可用」），或
2. 记录 / location 生命周期绑定 git worktree（git 侧消失即自动回收），或
3. `POST /api/worktree/refresh` 真正执行对账，回收 orphan 记录与 location。
