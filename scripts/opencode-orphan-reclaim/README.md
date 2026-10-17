# opencode-orphan-reclaim —— OpenCode 孤儿工作树记录清理

## 背景（why）

本地工作树由 **OpenCode** 创建/管理（记录 + 目录 + git worktree）。若外部用
`git worktree remove` 先删，OpenCode 记录会变成「不可用」，此后：

- `DELETE /api/worktree` 永久 `400 WorktreeError`（`force` 无效）；
- `POST /api/worktree/refresh` 空操作；
- 记录派生的 **loaded location** 锁住目录 → `rmdir` 也失败。

本工具执行**受控一次性清理**。（预防已由 `fix-worktree-orphan-residue` 落地：删除改走
OpenCode API，不再制造新孤儿。）

## 机制（实测，决定工具形态）

```
   目录：服务加载 location 时被锁  →  必须 `opencode service stop` 后才能 rmdir
   记录：OpenCode 自愈             →  服务启动/对账时回收「目录已不存在」的记录
                                    ⇒ 本工具**不改 DB、不备份**
```

所以正解 = `停服务 → 删空目录 → 起服务`，记录随后被 OpenCode 自动回收。

## 触发场景（when）

`and-env-tidy` 治理报告出现 `orphan_records`（记录在、`git_worktrees` 无）且
`disposal=purge`；或 `GET /api/worktree` 列出已不在盘/空目录的历史条目。

## 前置（[必须]）

- **服务停窗口**：`apply` 需先 `opencode service stop`（释放目录句柄）。
- **窗口内 [禁止] 调用任何 opencode 命令**：`opencode api` 会**按需拉起**后台服务。
  `apply` 因此**不调用 opencode**：`state/service.json` 路径由 `plan` 捕获，服务状态用
  **读 `service.json` + TCP 判活**。
- **只删空目录**：非空目录、被活跃/当前会话落点引用的目录一律保留。
- **不改 DB**：记录由 OpenCode 回收；本工具不写 `opencode.db`。

## 用法（三步）

```bash
# 1) 服务在线时：算出可处置集
python scripts/opencode-orphan-reclaim/reclaim.py plan \
  --repo . --idle-days 2 --out plan.json

# 2) 停服务 → 执行（破坏性，需 --yes）
opencode service stop
python scripts/opencode-orphan-reclaim/reclaim.py apply --plan plan.json --repo . --yes
#    -> 只删空目录 → 写报告 dev-notes/governance/<ts>-opencode-orphan-reclaim.md

# 3) 重启 → 复验（会自动等记录对账稳定）
opencode service start
python scripts/opencode-orphan-reclaim/reclaim.py verify --repo . --idle-days 2
```

## 安全不变量

| 不变量 | 说明 |
|--------|------|
| 只删空目录 | 非空目录跳过 |
| 只删本判据集 | purge 集由 `skills/_shared/worktree_classify.py` 判定（缺失或空 + 非活跃/当前会话落点） |
| 服务未停不执行 | `apply` 读 `state/service.json` 做 TCP 判活；连通即拒绝（不调 opencode） |
| 不写 DB | 只 `rmdir`；记录由 OpenCode 回收 |
| 失败可重跑 | 目录被占用 → 记失败、继续；重跑 apply 即可 |

## 局限（limitations）

- 属**一次性运维**手段：依赖「停服务」窗口；**不是**技能常规链路。
- 上游 OpenCode 修复（`DELETE` 支持孤儿 / `refresh` 生效）后，本工具即废弃。
- 能力归属（是否纳入 `and-env-tidy`）与是否需要 spec delta **尚未裁定**；在此之前本工具是
  **中立的一次性工件**，不并入任何 skill 声明面。
