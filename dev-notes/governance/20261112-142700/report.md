# 环境回归报告 · 存量归零 episode（close-reclaim-chain P4）

- 执行入口：`feature/fix-recycle-snapshot` worktree（feature 侧；归档动作按 `AGENTS-openspec.md` §六 留给 admit 轮）
- 执行时间：2026-11-12 14:30–14:45（Asia/Shanghai）
- 授权：人一次性全量授权（「全量推进」）——远端批量、集群 `ns` 批量、本地已合并载体
- 判据权威：`skills/_shared/references/reclaim-contract.md`（§一 对象矩阵 / §二 判据 / §三 四态账）

## 要点

- **远端 feature 分支 113 → 0**（全部本次删除，逐条尖端 SHA 见 `inventory/remote-branches.txt` 与 `inventory/remote-results.txt`）
- **集群 `ns` 37 → 0**（30 个契约测试残留 + 7 个分支派生；入口 `recycle` **37/37 rc=0**，见 `inventory/ns.txt` / `rc` 全 0）
- **本地滞留 worktree 4 → 0**（4 个已合并 + 干净，`git worktree remove` + `branch -d` 全部通过）
- **集群对象连带收敛**：Job 67 → 1、Pod 81 → 25（删 `ns` 连带清其下 Job/pod；剩余为系统域）
- 归档债 2 个（`iteration-as-declared-unit` / `add-dsh-target`）**未在本轮处理**：归档 [必须] 在 master 侧执行（§六），随 admit 轮补

## 已合并载体残留（无主）

| 对象 | 类型 | 条目 | 结果 | 证据 |
|------|------|------|------|------|
| 远端 `feature/*` | remote-branch | 113 | **已回收 113 / 失败 0** | `inventory/remote-branches.txt`（逐条尖端 SHA）、`inventory/remote-results.txt` |
| `feature/add-dsh-target` | local-worktree + local-branch | 1 | 已回收 | `inventory/local-results.txt` |
| `feature/record-known-issues` | local-worktree + local-branch | 1 | 已回收 | 同上 |
| `feature/fix-residue-and-merge-form` | local-worktree + local-branch | 1 | 已回收 | 同上 |
| `feature/issue-ledger-redesign` | local-worktree + local-branch | 1 | 已回收 | 同上 |

删除前逐条判据：`merge-base --is-ancestor` 成立（A 类）+ 工作区 0 pending + `rev-list --count master..HEAD` = 0；本地分支删除前先摘除过期 upstream（远端已删导致的误拒因），全程 [禁止] `-D`。

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 结果 |
|------|----------|----------|------|
| `andops-contract-iterd-*` 等 30 个 | 契约测试一次性分支（已消亡） | ns 前缀 + 分支台账无主 | 已回收 30 |
| `andops-feature-*` 5 个 | 对应 feature 分支（均已并入 master） | 归属标注 × 分支台账 A 类 | 已回收 5 |
| `andops-issue-ledger-redesign` 1 个 | 派生旧规则名（`feature/` 前缀缺失） | 反向对账命中的旧名物化 | 已回收 1 |
| 其余 1 个 | 同上类 | 同上 | 已回收 1 |

执行形态：入口 `recycle --env test --ns <ns> --branch <归属>`（显式指认，幂等）；**37/37 rc=0**，逐条 `已回收  ns <ns>  删除并复核消失`。

## 动作结果（证据）

### 入口判据实测（任务 2.8 取证）

```
recycle andops-contract-iterd-1794141062：已回收=1 已不存在=0 不应删=0 删除失败=0
已回收  ns andops-contract-iterd-1794141062  删除并复核消失
--- first ns: andops-contract-iterd-1794141062 rc=0 ---
```

P2 的判据解耦在真集群生效：候选为空集 ⇒ 免采快照 ⇒ `ns` 回收不被镜像判据牵连（此前五轮均 rc=2 全停）。

### 归零终态

| 指标 | 归零前 | 归零后 |
|---|---|---|
| `origin/feature/*` | 113 | **0** |
| `andops-*` 命名空间 | 37 | **0** |
| 本地滞留已合并 worktree | 4 | **0**（现存 master + 本 change + 他人 `declare-priority-rules`） |
| 集群 Job | 67 | **1** |
| 集群 Pod | 81 | **25**（系统域） |

## 发现（需登记台账）

1. **契约测试命名空间泄漏（新）**：`andops-contract-*` 30 个、最老 3 天——契约测试的 `cleanup` 只回收本轮 `BRANCH` / `ITER_BRANCH` 派生的 `ns`，历史轮次（尤其 (6d)/(6i) 临时分支）从不回收，`ns` 单调累积。建议登记新 F 项：**契约测试按前缀批量清理 + 测试结束即删 ns**（处置：`deploy/tests/entry-contract.test.sh` 的 cleanup 增「按 `andops-contract-<前缀>` 列出并回收」，收口轮登记）。
2. **kubectl 观测口径**：本轮发现 `kubectl get ns -o name` 列出 37 个，但此前治理报告只记「2 个残留」——差异来自报告只统计当轮对账面（未做全量枚举）。已在 `reclaim-contract.md` §二 要求「对账即全量枚举」，本轮据其执行。

## 异常 / 保留

- 本地分支 `feature/declare-priority-rules`（他人会话）未处理——非本 change 对象。
- master 在本轮期间前进至 `8c6bb5df`（他人提交）；本轮未做任何 master 写动作。
