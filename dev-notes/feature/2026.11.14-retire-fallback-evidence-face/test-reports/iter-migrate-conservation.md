# 存量迁移守恒记录（retire-fallback-evidence-face 任务 5.1-5.3）

执行时刻：2026-11-14（本机 Asia/Shanghai）。迁移方法沿用 2026.11.08-converge-dev-notes-strata 先例（git mv + 守恒核对 + 映射清单留痕）。

## 守恒核对

| 对象 | 件数 | 字节数 | 守恒结论 |
|------|------|--------|----------|
| 迁移（runs 原件 → 迭代 test-reports/runs/） | 14 | 94784 | 搬移前后件数 / 字节数相等，逐件 MD5 一致（git rename 检测 14/14 为 R），无同名碰撞（源轮次 1fc10f1 × 5 与目标既有轮次 bc643f8 × 6 不相交） |
| 删除（rebind latest/ 可再生快照） | 9 | 3021 | 逐件 MD5 对照表留痕（本目录 iter-migrate-map.tsv 处置=删除行），无独立信息件（判定面只扫 latest/，历史轮次已在 runs/） |
| 清除（master 侧忽略日志 *.log） | 159 | 906220 | git clean -nX 干跑核验恰为 5 批次目录后执行 git clean -fX；清除后根面余 23 件入库件（随本 change 合并消失），git status 该路径零残留 |

## 分布

- 清除对象分布：master/ 152 件 + add-deploy-domain 2 件 + add-owner-gate-for-environment-destructive-ops 2 件 + add-worktree-audit-skill 2 件 + fix-anchor-line-pairing 1 件（合计 159 件 / 906220 字节，与台账 F-32 实测「159 个日志约 900 KB」一致）。
- 迁移去向：dev-notes/feature/2026.11.08-rebind-andops-machine-101-temp/test-reports/runs/（归位即封存）。

## 全量映射

逐件来源 / 去向 / 字节 / MD5 见同目录 iter-migrate-map.tsv（182 行 = 迁移 14 + 删除 9 + 清除 159）。
