# 迭代测试计划：2026.11.12 declare-priority-rules

- 分支：feature/declare-priority-rules
- 批次：2026.11.12

## 覆盖取舍

本迭代改的是「规范判据 + 默认值 + 路由 + 台账指针」，全部为文档 / 声明面，无运行时产物；但 `AGENTS.md` / `norms/` 受 `check_norms.py` 与 `check_skill_contracts.py` 的机械守卫约束，`dev-notes/issues.md` 受 `check_issue_ledger.py` 守卫，且声明面 `deploy/project.yaml` 的 test_units 义务（unit ×2 + systest ×1 + e2e ×1 + static）不因迭代性质豁免——交付按 delivery 全层走：unit / systest 在 101 目标机 ns Job 跑（验证仓脚本与守卫套件在本轮改动树上仍然全绿），e2e 走部署域全动词演练（验证 `ns_derive` 等入口机制在含新迭代目录的树上不受影响），static 验证 shell 语法面。取舍点：不为纯声明面改动另造测试；全部复用既有守卫套件与入口分层动词。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "check_norms / contracts / ledger 与 _shared 套件在本轮改动树上必须全绿（新增规范文件受元数据与锚守卫约束）"
  - layer: systest
    stance: needed
    reason: "delivery 档全层交付；systest 验证部署域契约测试在改动树上不回归（本轮改 AGENTS.md 路由与 norms，属契约面）"
  - layer: e2e
    stance: needed
    reason: "delivery 档全层交付；e2e 全动词演练覆盖入口在含新迭代目录树上的 ns 派生与回收链"
```

## 通过标准

- R-5（静态自检四件，本地留痕）：`check_norms.py .` errors 0；`check_skill_contracts.py` 0 命中；`check_issue_ledger.py .` rc=0；`priority.weights` 和 = 100。
- R-1/R-2/R-3/R-4 的行为面由上述守卫与以下入口分层证据共同覆盖：R-1 由 unit 层 `_shared` 套件（含 check_norms 的锚 / 元数据守卫）背书；R-2 由 unit 层 + static（YAML 被受限解析器读取）背书；R-3/R-4 由 unit 层 `check_norms`（层归属双向一致 + 台账 checker）背书。
- unit（R-1~R-5 行为面）：`test --layer unit` 经入口在 101 执行，`summary.json` status=pass（andops 与 cli 两义务单位全过、failed=0），`code_fingerprint` 与本轮交付树一致。
- systest（R-1~R-5 契约面回归）：`test --layer systest` 经入口执行，`summary.json` status=pass（套件计数 failed=0），指纹一致。
- e2e（部署域在含新迭代目录的树上不回归）：`test --layer e2e --env <活跃环境>` 全动词演练 status=pass（build → up → check → smoke → recycle ×2 → entry-contract）。
- static（R-2 声明面语法）：`test --layer static` 声明的 `shell-syntax` rc=0、`code_fingerprint` 与当前树一致。
- 静态自检四件（本地留痕）：`check_norms.py .` errors 0；`check_skill_contracts.py` 0 命中；`check_issue_ledger.py .` rc=0；`priority.weights` 和 = 100。
