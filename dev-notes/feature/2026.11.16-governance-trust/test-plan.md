# 迭代测试计划：2026.11.16-governance-trust

- 分支：feature/governance-trust
- 批次：2026.11.16

## 覆盖取舍

本迭代改的是**规则层与共享引擎**（`skills/_shared/**` 引擎与测试、`skills/**/references/**` 标准文本、`docs/technical/shared-engine.md`），**未触及** `deploy/` 与入口动词，也没有运行时服务行为变化。按「验证成本 × 风险」取舍：

- **unit 必跑**：改动主体是数据面判定与契约断言，`skills/_shared/tests` 是唯一能在执行机闭环的机械守卫（本迭代新增 `test_data_plane`，并补 classify / inventory / dsh / branch-changes 用例；全量现值 487 passed）。
- **systest 不跑**：零工作负载项目，systest 的载体是 ns 内 Job + 共享 runner；本迭代没有服务端行为可被替身边界切开（数据面引擎是本地纯函数）。**理由是非「无对象」，不是省事**。
- **e2e 不跑**：未改 `deploy.sh`、未改入口动词、未动集群对象；R-10 的通道演练是**只读判据**，真实删除归准入后 `and-feature-discard`，不构成入口 e2e。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改动主体是 _shared 引擎与契约断言；unit 是唯一能在执行机闭环的机械守卫（含新增 data_plane 与 fail-closed 用例）"
  - layer: systest
    stance: not_needed
    reason: "零工作负载项目，无服务端行为变化；数据面引擎为本地纯函数，无 ns / Job 可切"
  - layer: e2e
    stance: not_needed
    reason: "未触及 deploy 与入口动词；通道演练是只读判据 + 准入后 discard 执行，不是入口 e2e"
```

## 通过标准

**先于实现锁定**，逐层可判定：

- **unit（覆盖 R-1 … R-10）**：经入口取证，[禁止] 用本地 pytest 冒充层证据——

  ```
  bash deploy/deploy.sh test --layer unit --branch feature/governance-trust
  ```

  判据：`dev-notes/feature/2026.11.16-governance-trust/test-reports/latest/unit/` 下 `summary.json` 与 `report.md` 存在，且 `summary.json` 的失败数为 0（用例数按现值核对，[禁止] 写死条数；本轮开发自测现值为 487 passed，开发自测不作证据）。

- **守卫（跨层，机械可判）**：以下逐条 rc=0（命令全路径按仓库根）：

  ```
  python skills/_shared/tests/check_norms.py .
  python skills/_shared/tests/check_contracts.py .
  python skills/_shared/tests/check_skill_contracts.py .
  python skills/_shared/tests/check_lifecycle_object_list.py
  python skills/_shared/tests/check_docs.py
  python skills/_shared/tests/check_skill_copy_sync.py   # 先跑 local_copy_sync.py
  python skills/_shared/tests/test_governance_report_template.py -q
  ```

- **数据面自证（R-1 / R-2 / R-3）**：在仓库根实跑一次盘点，`data_plane` 六源全 `ok`、`changes` 非空（现值 3，含本迭代三条 change）、`attribution` 无 `partial`：

  ```
  python skills/_shared/worktree_inventory.py --project andops --master-dir <仓库根> --json
  ```

- **回收判据复核（R-7 / R-8 / R-10）**：对目标机工作树做**只读**复核（`git status --porcelain --ignored=matching -uall`），逐棵记录「命中例外的忽略件 / 仍不可还原件」；结论落本轮验证报告，[禁止] 在本轮删除任何对象。本轮实测基准：23 棵 / 例外 84 件 / 仍不可还原 537 件。

- **systest / e2e**：声明 `not_needed`（理由见上）→ 不计证据义务、不记 `not_executed`。

- **R ↔ 判据映射**：

  | 需求 | 判据载体 |
  |------|----------|
  | R-1 | `test_worktree_inventory`（resolve_executable / fetch_changes unresolved） |
  | R-2 | `test_dsh_source`（project_session_dirs）/ `test_dsh_sessions`（归属与 mismatch） |
  | R-3 | `test_worktree_inventory`（data_plane）/ `test_data_plane`（三态映射） |
  | R-4 | `test_worktree_classify`（拒判矩阵 5 例 + legacy） |
  | R-5 | `test_data_plane`（门禁与 change 三态同原因码） |
  | R-6 | `check_contracts` / `check_skill_contracts` / `check_docs` |
  | R-7 / R-8 | `test_closeout_standards`（判据① 例外与乙档可还原前置） |
  | R-9 | `check_skill_contracts`（admit 交接条款） |
  | R-10 | `test_closeout_standards`（演练节闭集断言） |

- **跨层共同判据**：`git status --porcelain -uall` 在本迭代分支工作树为空（验证产物全部提交，不留未跟踪件）。
