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

（T2 后填）

**最后更新**：2026-11-12
