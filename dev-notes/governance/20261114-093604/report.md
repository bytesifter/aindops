# 集成收口报告 20261114-093604

- 时间：2026-11-14 09:36:04
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md 3.0

## 要点（先看这里）

- 对象：`feature/machine-pinning-guard`（承载 add-machine-pinning-guard + align-machine-active-format），已由并发收口 20261114-092523 完成合并、归档与 T2
- 本轮补课：前轮 T1 `acfef2ef` 只提交了归档副本，源目录残留在 HEAD；本轮删除源目录（bc39f747）并按新树复跑 T2（unit/static/systest 全绿，指纹 8e0f98f0）
- 需要你处理 / 异常：目标机工作树回收被未跟踪证据挡（交 and-feature-discard 乙档）；本地 DSH 会话工作树与本地分支随会话生命周期（交 discard 对账）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/machine-pinning-guard | 2026.11.13-machine-pinning-guard | add-machine-pinning-guard + align-machine-active-format | unit=needed / systest=needed / e2e=not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 已合并（前轮，形态 `already_merged`，merge_sha=fc618ab5） | 已合并（前轮 `--no-ff` fc618ab5） | 远端分支已删除（尖端 f0a24373） |

- 本对象在 2026-11-14 09:24 由并发会话 712307ae 完成合并；本轮入口复核 `worktree_merge_form` 为 `already_merged`（merge_sha=fc618ab5），不重复合并。
- 门禁机械面沿用前轮判定（`docs_triad` 全 ok、迭代绑定 ok、证据指纹 c3db35a9）；本轮不重跑门禁，改动仅结构清理。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-machine-pinning-guard | 全覆盖：R 项 → 技术决策（三态口径 / 指针注释格式）→ unit 通过标准（advisory + 解析测试） | 对齐 | 前轮 20261114-092523 已逐项判过；本轮复核文档未变 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-machine-pinning-guard | 过（unit/systest needed；e2e 豁免） | 已归档（archive/2026-11-14-add-machine-pinning-guard） | 不适用（skip_specs: true） | 是（前轮 acfef2ef；本轮补删源目录 bc39f747） |
| align-machine-active-format | 过（同上，同树） | 已归档（archive/2026-11-14-align-machine-active-format） | 不适用（skip_specs: true） | 是（前轮 acfef2ef；本轮补删源目录 bc39f747） |

- 前轮 `acfef2ef` 把归档副本复制入库，但未移除 `openspec/changes/` 源目录（工作区残留 10 个 D、HEAD 双份）；本轮以 bc39f747 删除源目录，恢复「change 已移入 archive/」的单份语义。
- 归档任务完成度：add-machine-pinning-guard 6/6、align-machine-active-format 4/4；归档副本 `tasks.md` 内容完整。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `fix(openspec): 补移除已归档 change 源目录（acfef2ef 遗漏，归档副本已入库）` | 成功 | 结构补课提交（bc39f747）：删除源目录 10 件 |
| M | `docs(admit): 集成收口报告骨架 20261114-093604` | 成功 | T1 骨架提交：本报告 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261114-093604` | 成功 | T2 证据提交：evidence/ 回传 + 本报告填空（8e0f98f0） |

- 提交仅限本次运行产物（源目录删除 + 本报告）；CLI 生成物 `.dsh/.andops-manifest.json` / `norms/business/.andops-norms.json` 不纳入。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check` pass + `build` 幂等 + `up` 建 ns `andops-master`；T2 用隔离 detached worktree `master-t2-20261114-093604`（F-38 回避），收尾已 recycle 并移除该 worktree |
| unit | 已执行 | unit/andops 424/424 pass + unit/cli 115/117（2 skipped、0 failed）pass；static `shell-syntax` rc=0；指纹 `8e0f98f0` |
| integration（系统内） | 已执行 | systest/andops 29/29 pass；指纹 `8e0f98f0` |
| e2e | 未执行(记账) | F-46 未修（contract 步继承显式 EV_ROOT 致挂起），沿用前轮不重蹈决定，最终树无 e2e 证据 |

- 本轮 T2 在**新树**上复跑：删除源目录使指纹由前轮 `3c1fbfe2` 变为 `8e0f98f0`，前轮 T2 证据按「指纹过期」作废；本轮证据落 `dev-notes/governance/20261114-093604/evidence/`（unit / static / systest / runs）。

## 未合并（原因）

（本轮范围 only=feature/machine-pinning-guard，无未合并对象；`feature/retire-fallback-evidence-face` 不在本轮范围。）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-machine-pinning-guard | mixed（norm + code） | and-norm-audit | 通过（前轮判定：确定性 errors=0；八维度语义通过；本轮树未改 norms 文件） | 前轮报告 20261114-092523 内容面审计小节 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 归档结构 | 前轮 acfef2ef 遗留源目录双份（HEAD 同时含 `openspec/changes/` 与 `archive/`）；本轮删除源目录后 `openspec list` 仅剩 add-dsh-state-reader |
| 目标机工作树 | `~/.andops/worktrees/andops/feature/machine-pinning-guard` 有修改态 / 未跟踪证据（`test-reports/latest/*`、`.handle`），`git worktree remove` 退出 128 拒绝；[禁止] `--force`，交 and-feature-discard 乙档 |
| 本地工作树与分支 | 分支 feature/machine-pinning-guard 仍被 DSH 会话工作树 `dsh-712307ae-1487` checkout；载体生命周期归宿主，交 discard 对账 |
| 工具产物 | `.dsh/.andops-manifest.json` 已由前轮 cf583398 收敛为 dsh；`norms/business/.andops-norms.json` 为空锁，均非本 run 产物 |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
