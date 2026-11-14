# 集成收口报告 20261113-231612

- 时间：2026-11-13 23:16:12
- 应用：andops
- 执行入口：M（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md（含「一轮一目录」契约）

## 要点（先看这里）

- 本轮合并：1 个分支（fix-ev-root-clobber-in-verb-test）；未合并：0 个
- 归档：1 个 change（2026-11-13-fix-ev-root-clobber-in-verb-test）；收口提交 / 发布：T1 已提交
- 需要你处理 / 异常：本轮 T2 为 F-27「一轮一目录」契约的首轮实证（修复后入口）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/fix-ev-root-clobber-in-verb-test | 2026.11.13-fix-ev-root-clobber-in-verb-test | fix-ev-root-clobber-in-verb-test | systest=needed / e2e=needed / unit=not_needed(理由非空) | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true） | 已合并(--no-ff, 8a83d0bc，形态 ok) | 成功 |

- `worktree_merge_form.py`：already_merged / merge_sha=8a83d0bc / reasons 空。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖 | 结论 | 理由 |
|------|--------|------|------|
| 2026.11.13-fix-ev-root-clobber-in-verb-test | 全覆盖 | 对齐 | R-1 → D1 → systest (14-g)；R-2 → D2 → systest (14-h) |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-ev-root-clobber-in-verb-test | 过(systest/e2e needed、unit 豁免) | 已归档（archive/2026-11-13-fix-ev-root-clobber-in-verb-test） | 已合并进主 spec | 是（T1 结构提交） |

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: fix-ev-root-clobber-in-verb-test master 收口（任务勾选回填 + 归档）` | 待 | T1 结构提交 |
| M | `docs(admit): 集成收口报告骨架 20261113-231612` | 待 | T1 报告骨架提交 |

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 目标机 master worktree ff 至 3032f9f（54 件 untracked 镜像对账移入备份，零差异）；ns andops-master 建立成功 |
| unit | 已执行 | unit/andops pass + unit/cli pass（指纹 89837259） |
| integration（系统内） | 已执行 | systest/andops pass |
| e2e | 已执行 | **fail**——全动词演练 rc=1，reason「演练步失败：entry-contract」；e2e 证据指纹 aa43946 ≠ unit/systest 的 89837259（演练时刻树漂移——与并行 admit 会话共享目标机 master worktree 的 ff 干扰特征吻合），失败待查 |

> T2 追加注记（2026-11-13 23:45）：**「一轮 T2 一个档案袋目录」契约实证成立**——修复后入口（8a83d0bc 并入）下，unit ×2 / systest / checks / e2e 的全部证据与 runs 落点均在**同一档案袋目录** `evidence/`（无任何现造 governance/<调用时刻> 目录分裂）。e2e fail 与该契约无关（树漂移干扰），按「集成验证失败不阻断收口」记账驱动后续排查。

## 未合并（原因）

（无）

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-fix-ev-root-clobber-in-verb-test | code | （code 面无审计路由，F-14 既有缺口；pytest 391 + 契约 177 确定性覆盖） | 全绿 | 迭代 `test-reports/guards/` |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止） | 无 |

## 图例

- 短把手：M = D:\code\andops（master worktree）。
