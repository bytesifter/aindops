# 集成收口报告（and-feature-admit · master）

- 报告：`dev-notes/governance/20261112-170901/report.md`
- 本轮对象：`feature/fix-recycle-snapshot`（close-reclaim-chain）、`feature/declare-priority-rules`（declare-priority-rules）
- 档位：`delivery`

## 总览（动手前落盘）

- 待合并对象与门禁：两对象合并门禁均 `allowed=true`（delivery：unit / systest / e2e / static 全 pass；任务 23/23 与 10/10；三件套 ok；迭代绑定 ok、无孤儿），证据见本目录 `evidence/gate-*.json`。
- 执行入口门禁（G1）：dsh 宿主会话面不可得（N/A），人工核验——cwd=`D:\code\andops`、`git branch --show-current`=master，判定为 master worktree，放行（与本仓 20261112 两轮 admit 同口径留痕）。
- 计划：并 1 → 并 2（`norms/agents-defaults.yaml` 预判机械冲突，两段并集解）→ 删两远端分支（SHA 留痕）→ 归档两 change → 台账关闭 F-15/21/23/24/29 + F-22 收窄 + 新登 F-33/34/35 → 回收分支派生（本地 worktree / 分支、目标机工作树、ns）→ T1 收口提交与发布 → T2 master 集成验证（delivery）。
- 语义对齐（AI 准入时刻重判）：
  - close-reclaim-chain：R（契约 / 入口止血 / 拉回设计 / 归零）→ D（判据解耦、持有期、乙档批量、只读化）→ test-plan needed 层（unit / systest / e2e 全执行）链覆盖成立；四态账与 `reclaim-contract.md` 判据一致。
  - declare-priority-rules：R（判据缺失 / AI-native 成本观）→ D（五维加权 + 保底分带 + 排序协议）→ needed 层（norm / 入口文档面，静态自检 + 四层取证）链覆盖成立；校准表 29 行落在 design.md §D9。
- 内容面审计路由：fix-recycle-snapshot 页脚 `code`（无审计 skill 调用，确定性检查器覆盖，注记见迭代 README）；declare-priority-rules 页脚 `norm` → `and-norm-audit` 已在准出轮执行（八维度 8/8 通过、0 待确认，报告 `dev-notes/feature/2026.11.12-declare-priority-rules/test-reports/norm-audit-report.md`），准入时刻复核证据指纹绑定、树冻结无漂移，结论 pass。

## 结果（动手后补落）

### 合并与归档（T1）

| 动作 | 结果 | 证据 |
|---|---|---|
| merge fix-recycle-snapshot | `c99aba2a`（--no-ff，零冲突） | git log |
| merge declare-priority-rules | `d6f05276`（--no-ff；`agents-defaults.yaml` 两段自动并集，机械冲突零手工解） | git log |
| 远端分支删除 | `feature/fix-recycle-snapshot`（尖端 `ef9d785d`）、`feature/declare-priority-rules`（尖端 `fbe2715f`）均已 `push origin --delete` | push 输出；SHA 为唯一还原线索 |
| 归档 | `archive/2026-11-12-close-reclaim-chain`、`archive/2026-11-12-declare-priority-rules`（openspec archive，均 complete） | openspec list |
| T1 收口提交 + 发布 | `32c6cfbe` 已推送（含本地先行 F-32 登记，合计 18 提交） | origin/master |

### 台账（单写者 · admit）

- 关闭：F-15 / F-21 / F-23 / F-24 / F-29（依据 close-reclaim-chain 与治理报告 `20261112-142700` 四态账）。
- 收窄：F-22 本地载体一半随 3.6 收口（载体句改 git 原生），余下读面改派 `add-dsh-state-reader`（已派发）。
- 新登：F-33（契约 ns 泄漏，承接 `prune-contract-ns` 拟立）、F-34 / F-35（优先级判据接线两件，承接 `wire-priority-contract-consumers` 拟立）。
- 自纠：F-24 关闭依据初稿误写「P4 归零目标机工作树」，实测 P4 仅归零本地（4→0），已更正为判据落地 + 存量交 discard 乙档。
- 新登：F-36（recycle 对含 Running pod 的 ns 回收时，共享 runner 基础镜像被判无引用删除；本轮实测 `runner-node:26` 被 contract 场景回收链删除，经节点 containerd 缓存同 digest 回灌恢复）。
- 版本 1.2 → 1.4；`check_issue_ledger.py` rc=0。

### 生命终点回收（6 件套口径）

| 对象 | 结果 | 备注 |
|---|---|---|
| ns ×2 | **rc=0**：`andops-feature-declare-priority-rules` 已回收（删除并复核消失）；`andops-feature-fix-recycle-snapshot` 已不存在（幂等重入） | **F-21 修复首次实战**：此前 5 轮同场景 rc=2 全停 |
| 目标机工作树 ×2 | 已移除（`git worktree remove`，前置逐文件比对：实质证据全部 ref 可达，DIFF 仅 `*.log`×4 + `.handle`×3 瞬态件） | 目标机历史存量工作树 15 个不在本轮范围，交 `and-feature-discard` 乙档 |
| 目标机分支 ×2 | 已 `branch -d`（尖端 `285100b` / `d1321ef`） | |
| 本地 worktree ×2 + 分支 ×2 | 已移除；本地仅剩 master | |
| 测试过程产物 | 入口持有期生效：收证即清 + TTL=7200s 兜底 + 对账记账（本轮 T2 日志实测） | F-29 修复实证 |

### master 集成验证（T2 · delivery）

- 供给：目标机 master worktree 快进 `e104ca5..32c6cfb`（19 提交，无未跟踪冲突，conflict_flag=0）。
- 结果：**unit/andops、unit/cli、systest/andops、static、e2e 全 pass**，同指纹 `7f8668af`（= master 树 `32c6cfbe`），carrier=shared-runner 与声明面一致。
- 执行形态：unit ×2 `--async` → `wait --job` → `test --collect` 收证；e2e 全动词演练自闭环（build → up → check → smoke → recycle ×2 → entry-contract 155/155）。
- 证据：目标机按动词分 5 目录落 `governance/<ts>/evidence/`（`174216`~`174556`），已回传并入本报告 `evidence/`（F-27 多目录现状，复核按 summary 指纹寻址）。
- 新判据实战观察：`sweep_orphans` 对账「不应删（附因）」、收证即清 Job、TTL 兜底均在 T2 日志留痕。

### 异常（失败轮记账 + 继续）

1. **首轮 T2 失败（本轮自身操作错误，已重跑通过）**：`wait --job` 误传 `--env`（该动词仅接受 `--job/--branch/--max-wait/--timeout/--json`）→ 三个 wait 秒退 rc=1 → collect 全部「未达终态」；随后 e2e 内部 recycle 删除了仍挂有未收证 Job 的 ns `andops-master`，3 个 Job 证据随之丢失。修正 wait 语法后全量重跑通过。
2. **F-36 首次实爆**：失败轮残留态下，contract 场景回收含 Running unit-cli Job 的 ns → 共享镜像 `runner-node:26` 被判无引用删除 → `check --json` fail「本地 registry 缺 runner 镜像」→ entry-contract (6)/(6i) fail。经节点 containerd 缓存同 digest（`891fbca2`）回灌恢复，干净状态复跑 entry-contract 155/155。已登记 F-36，修法归 `guard-shared-runner-images`（拟立）。
3. **F-12 再次实爆**：跨缝 ssh 手拼引号被 PowerShell 先解析（`$'\357\273\277'` / `/dev/null` 重定向炸本地路径），本轮全部远端操作改走「stdin 管道 + `tr -d '\r'` 脚本」绕行。
4. **目标机存量**：15 个历史 feature 工作树 + `origin/update-vision-add-article` 非 feature 远端分支，交 `and-feature-discard` 乙档授权回收；目标机 master 工作树留有 19 个未跟踪治理目录（与来向树零冲突，属历史回传残差，S8 对账）。

**最后更新**：2026-11-12
