# 安全红线（收口与看管共享权威）

本文件是收口与看管三件套（`and-qualify` / `and-admit` / `and-tidy`）的**安全红线单一权威**：以下约束**永久生效，[禁止] 随档位（`profile`）放宽**。三 skill 以指针引用本文件，不复述正文。

## 一、执行入口

- `and-qualify`：仅**非 master** 的当前会话 worktree（`feature/<change>` 或游离态）。
- `and-admit` / `and-tidy`：仅 **master worktree**。
- [禁止] 在错误入口执行；入口不符即停。

## 二、集群 / 部署变更

- [必须] 经**标准入口 `deploy/deploy.sh`**（识别与就绪判定见 `./deploy-contract.md`）。
- [禁止] 直连 `kubectl` / `helm` / 集群 API 执行变更动作。
- 测试验证类只读访问（读状态 / 探针 / 日志）可直连，不受本约束。

## 三、不可逆动作

- 删会话 / 删分支 / push master 等不可逆动作：失败即停；[禁止] `--force` / `branch -D` / `worktree remove --force`。
- 会话删除前 [必须] 保证其代码工作已入 git（纯会话回收豁免该前提）。

## 四、只写自己目标域

- `and-qualify` 不写 master；`and-admit` 不碰他人脏工作；`and-tidy` 不碰 feature 态、不做合并 / 归档。

**最后更新**：2026-10-07
**版本**：1.1
**相关文件**：`./deploy-contract.md`、`../../and-qualify/references/verify-standards.md`、`../../and-admit/references/integration-standards.md`、`../../and-tidy/references/governance-standards.md`
