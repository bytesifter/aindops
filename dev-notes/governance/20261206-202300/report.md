# 迁移报告：目标机 home 根收敛（D-47 / unify-andops-home-root）

> 状态：**已验收**（2026-12-06）。本报告记录迁移基线与逐项执行结果。

## 入口指纹

- branch：`feature/converge-inventory-engine`
- worktree：`D:\code\andops\.agents\worktrees\converge-inventory-engine`
- host：`dsh`（Web GUI `127.0.0.1:2350`）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`
- 目标机：`10.126.126.1`（`~/.dsh/machines/active = 115`）

## 机主授权

2026-12-06 用户裁决：完整迁移到 `10.126.126.1`（115）；冻结窗口、基准树重建与 tmp 清理按 change `tasks.md` 3.1 / 3.5 逐项确认。

## 迁移前置重盘（3.1，2026-12-06 执行时点）

| 项 | 旧根 `~/.andops` | 新根 `~/.aindops` |
|---|---|---|
| 体积 | 994M | 195M（12-05 基线 19M，新增两棵 feature 树） |
| repos | `andops.git` / `myagent.git` / `mynewapi.git` | 仅 `andops.git` |
| worktrees | `andops/master`（dirty 6506）、`myagent/master`（dirty 6）、`mynewapi/master`（clean） | `andops/feature/converge-ledger-delivery-chain`、`andops/feature/converge-session-lifecycle`（均 clean，**不迁**） |
| 用户级文件 | 仅 repos / tmp / worktrees；无 `installs.json` / `evidence` / `backup` | 仅 repos / tmp / worktrees |
| tmp | `tmp/andops` 896K：3 个 evidence 目录 + `cleanup-tmp.sh` | `tmp/aindops` 不存在 |
| evidence | 无 | `~/.aindops/evidence` 不存在 |
| 磁盘 | `/` 217G，已用 153G，可用 55G（≥ 两根总和 + 20%） | 同左 |

### 分支与尖端

- old `andops.git` master：`1c31ea87`；new `andops.git` master：`84723148`；`1c31ea87` 是 `84723148` 的祖先（**新根更新**，保留新根，不反向覆盖）。
- old `andops.git` 独有 heads：`feature/converge-article-docs`、`feature/norm-gate-hygiene`、`feature/relocate-workbench-norm`；tags `1.0.0` / `1.1.0` / `1.2.0` / `v1.0` / `v1.1`。new 已有 `1.0.0` / `1.1.0` / `1.2.0`，缺 `v1.0` / `v1.1`。
- `myagent.git` master `27497a27`（+`feature/close-declaration-materialization-loop`）；`mynewapi.git` master `5bc6c6ec`；两仓新根均无。
- 目标机无 Running Job；一个已完成 Job `myagent-master/myagent-mem0-seed`（142m 前 Complete）；无 `deploy.sh` / `kubectl` 活动进程。

### 偏差记录（相对 12-05 基线）

- 新根 19M → 195M：新增两棵其他迭代的 feature worktree（`converge-ledger-delivery-chain` / `converge-session-lifecycle`），**保持原处、不迁不删**；迁移只处理旧根存量。
- `myagent/master` dirty 6 行：随树迁移并保留，不 `clean` / 不 `restore`。
- old `andops/master` dirty 6506 行：按 design D3 备份后在新根按 `origin/master` 重建，不原样搬运。

## 执行记录

（以下逐项追加）

### 3.1 前置重盘

- [x] 完成；以上表格即基线。

### 3.2 全量备份

- [x] 完成：`/root/aindops-home-backup-20261206-202300/`
  - `old-root.tar` 842M / 75,487 个条目；`new-root.tar` 149M / 27,948 个条目；
  - `sha256sum -c SHA256SUMS` 两件均 OK；
  - 磁盘可用 55G，满足「两根总和 + 20%」。

### 3.3 预清理与 tmp

- [x] 冻结/重盘：无 Running Job（仅已完成 `myagent-master/myagent-mem0-seed`），无 `deploy.sh` / `kubectl` 活动进程；入口写动作无在跑实例。
- [x] 旧根 `tmp/andops` 归档到 `~/.aindops/evidence/andops/tmp-andops-20261206.tar`（13,820 个条目，63M）并删除旧目录。
- [x] 旧根 `tmp/myagent`（87M）随旧根空壳移入备份 `old-remnants/tmp/`，不迁入新根。
- [x] 旧根无在用 feature 树（仅 `andops/master` 脏树、myagent/master、mynewapi/master）；新根两棵其他迭代 feature 树 clean，保持原处。
- [x] 新根 `tmp/andops` 原有 24K（旧入口写入的一次性域件）先备份到 `new-tmp-andops-before-alias/`，再并入 `tmp/aindops`，随后建立别名（见 3.6）。

### 3.4 并仓

- [x] `andops`：旧根 master `1c31ea87` 是新的祖先，保留新根 `84723148`；旧根独有 heads（`feature/converge-article-docs` / `norm-gate-hygiene` / `relocate-workbench-norm`）与 tags `v1.0` / `v1.1` fetch 入新 bare；旧 bare 整仓移入 `old-remnants/repos-andops.git`。
- [x] `myagent` / `mynewapi`：bare 仓移入 `~/.aindops/repos/`；worktree 目录移入 `~/.aindops/worktrees/` 后 `git worktree repair`；myagent 的 6 行 dirty 原样保留，mynewapi clean。
- [x] `andops` 新 bare 现有 heads：master + 两棵其他迭代 feature + 三支旧 feature；tags 1.0.0 / 1.1.0 / 1.2.0 / v1.0 / v1.1。

### 3.5 迁树与基准重建

- [x] 脏的旧 `andops/master`（6506 行）整树移入 `old-remnants/worktrees-andops`（备份内），不在新根原样搬运。
- [x] 新根按 `master` (`84723148`) 重建 `~/.aindops/worktrees/andops/master`，`status --porcelain -uall` = 0。
- [x] `myagent` / `mynewapi` worktree 路径全部以 `/root/.aindops/` 开头；`git worktree list` 复核通过。

### 3.6 切别名

- [x] 旧根空壳移入 `old-remnants` 后删除，`ln -s /root/.aindops /root/.andops`；
- [x] `~/.aindops/tmp/aindops` 存在，`ln -s aindops /root/.aindops/tmp/andops`，`readlink -f` 解析到 `~/.aindops/tmp/aindops`；
- [x] `readlink -f /root/.andops` = `/root/.aindops`；`ls -ld` 显示 symlink；旧路径下无新物理对象。

### 3.7 迁移验收

- [x] 新根基准树 `bash deploy/deploy.sh check --json`：`{"overall":"pass"}`。
- [x] 一次性烟测：`up --env test --branch migrate-smoke-20261206` + `recycle ...` 均 rc=0；ns `aindops-migrate-smoke-20261206` 已删除（`kubectl get ns` NotFound）。
- [x] 三仓 `worktree list` 路径全部新根；tags 5 个；`du -sh /root/.andops` = 0（symlink 不跟随），`du -sh /root/.aindops` = 1.3G。
- [x] 备份 `sha256sum -c` OK；`myagent/master` dirty 6 行、`mynewapi/master` 0 行、`andops/master` 0 行，迁移前后一致。

## 回滚锚

- 备份目录：`/root/aindops-home-backup-20261206-202300/`（`old-root.tar` / `new-root.tar` / `SHA256SUMS` / `old-remnants/` / `new-tmp-andops-before-alias/`）。
- 回滚顺序：停入口 → 删 `/root/.andops` symlink → 按 tar 还原两根 → `AINDOPS_HOME=/root/.andops` 旧入口烟测；代码 revert 与数据回滚独立。
- 回滚记录（若触发）[必须] 追加到本节，[禁止] 在未验证还原前删除备份。

**最后更新**：2026-12-06
**版本**：0.2
