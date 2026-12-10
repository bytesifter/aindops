# 迭代测试计划：checker-consistency

- 分支：feature/checker-consistency
- 批次：2026.12.09

## 覆盖取舍

本轮改动面 51 文件：规范正文（`AGENTS.md`、`norms/core/AGENTS-skill.md`、`norms/flow/AGENTS-deploy.md`、`docs/reference/*`）、三个 checker（`check_norms` / `check_report_schema` 消费面 / `worktree_merge_check`）、两份报告模板、`audit-standards` 与四个 `SKILL.md` 口径，以及随包分发的 `.dsh/skills` 副本。**无 `deploy/` 与应用镜像清单改动**（零工作负载项目）。

- unit 层承载：checker 与 guard 的行为断言（新 `norm-path-existence` 的白名单 / 退役层 / 示例三档、计数断言降级两态、报告 schema 报告模式、机器 guard 的 specs / 声明 / 名字兜底路径）。
- systest 层承载：六个守卫在本仓真实规范体系上跑通 + 四个 change 的 `openspec validate`；这是「规范 ↔ 守卫」契约的唯一系统内锁。
- e2e 层不承载：本轮不触及集群部署、入口动词与端到端用户场景；部署域回归由准入侧 master 集成验证兜底。

需求覆盖映射：unit 覆盖 R-2 / R-3 / R-4 / R-6 的行为断言；systest 覆盖 R-1 / R-2 / R-3 / R-4 / R-6 的真实体系回归，并以 `audit-standards` grep 与样例报告覆盖 R-5；e2e 无承载项。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮三个 checker 与两份模板都有行为变更（新规则 / 降级语义 / 报告模式 / 机器 guard 三路径），须以单测锁零回归；本轮新增 test_check_norms_fact_claims.py（9 用例）与 machine guard 3 用例"
  - layer: systest
    stance: needed
    reason: "改动面是规范体系与随包守卫本身，只有在真实 norms 根上跑六个守卫 + openspec validate 才能证明「规范 ↔ 守卫」契约成立；这是本迭代唯一的系统内集成锁"
  - layer: e2e
    stance: not_needed
    reason: "diff 面不含 deploy/ 与应用镜像清单（零工作负载项目），本轮不触及集群部署与端到端用户场景；部署域回归由准入侧 master 集成验证承载（人确认：2026-12-09，建议理由采纳）"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests/test_check_norms_fact_claims.py skills/_shared/tests/test_check_report_schema.py skills/_shared/tests/test_governance_report_template.py -q` 退出码 0（27 passed 基线）；`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 退出码 0（176 passed 基线）
- systest：`check_norms.py .`、`check_docs.py .`、`check_contracts.py`、`check_core_snapshot.py`、`check_skill_copy_sync.py`、`check_report_schema.py --type governance` 各自退出码 0；`openspec validate <4 change> --type change` 全部 valid；`check_skill_contracts.py` 记存量红（2 处旧名命中，master 基线同红），不新增命中为通过
- e2e：不适用（`not_needed`），无运行标准；准入侧 master 集成验证覆盖部署面
