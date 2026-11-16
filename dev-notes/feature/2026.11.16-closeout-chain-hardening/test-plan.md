# 迭代测试计划：2026.11.16-closeout-chain-hardening

- 分支：feature/closeout-chain-hardening
- 批次：2026.11.16

## 覆盖取舍

本迭代改的是**规则层**（`skills/**` 标准与 SKILL、`_shared/**` 引擎与测试、`norms/AGENTS-test.md`、`docs/**`）和**入口脚本**（`deploy/deploy.sh` + 契约套件），没有运行时服务行为变化。按「验证成本 × 风险」取舍：

- **unit 必跑**：改动的主体是判据文本与检查器——`skills/_shared/tests` 既有 465 个用例正是这些契约的机械守卫（含本迭代新增 4 个测试文件：`test_governance_report_template` / `test_closeout_gate_rubric` / `test_closeout_standards` / `test_t2_standards`）。这是**唯一能在执行机闭环的层**，故按 highest 强度跑。
- **systest 不跑**：本仓为零工作负载项目，systest 的载体是 ns 内 Job + 共享 runner；本迭代没有服务端行为可被替身边界切开（改动全部在「谁来判、判什么、写哪个目录」这一层）。其风险已被 unit 的契约断言与 e2e 的全动词演练覆盖，重复挂一轮 Job 只增加目标机负载。**理由明确：无新增运行时行为，非「省事豁免」。**
- **e2e 要跑但本轮受限**：`deploy.sh` 改了三处（`prune` 动词、`recycle` 两条防护、e2e 契约步 `env -u`），全动词演练是唯一能验证「入口仍自洽」的面。但执行机无 POSIX bash（`bash` 为 WSL 桩 → 就绪三态③），本轮只做**目标机 stdin 语法校验**与 `env -u` 机制自证；运行级 e2e 须待推送后由目标机轮次执行，届时按 `norms/AGENTS-test.md` §3.2 记 `not_executed` + 原因。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改动主体是 L3 契约与检查器，单元用例即其机械守卫；新增 4 个测试文件直接断言本迭代的判据"
  - layer: systest
    stance: not_needed
    reason: "零工作负载项目，本迭代无服务端行为变化；被 unittest 的契约断言与 e2e 全动词演练覆盖"
  - layer: e2e
    stance: needed
    reason: "deploy.sh 改了 prune / recycle 防护 / 契约步证据面隔离三处，只有全动词演练能验入口仍自洽；执行机无 POSIX bash，本轮记 not_executed 待目标机轮"
```

## 通过标准

先于实现锁定，逐层可判定：

- **unit（R-1 … R-13 全域）**：`python -m pytest skills/_shared/tests -q` 输出 `0 failed`，用例数按现值核对（[禁止] 写死条数）；且七个守卫逐个 rc=0：

  ```
  check_norms.py .                      # 注意：参数是仓库根，不是 norms 目录
  check_skill_contracts.py              # 含 I6 章结构 / I9 收口链断言
  check_contracts.py
  check_docs.py
  check_no_action_verbs.py              # L3 契约不得出现危险动作字面
  check_lifecycle_object_list.py
  check_skill_copy_sync.py
  ```

  覆盖映射（用例 ↔ 需求）：R-1/R-3 → `test_worktree_inventory` / `test_dsh_sessions`；R-2 → `test_governance_report_template`；R-4/R-5 → `test_closeout_standards` / `test_closeout_gate_rubric`；R-6 → `test_t2_standards`；R-7/R-8/R-9 → `check_no_action_verbs` / `check_lifecycle_object_list` / `check_skill_contracts`；R-11/R-12 → 两标准的「收证回传」条断言 + `entry-contract.test.sh` 的 `(15-a)/(15-b)`；R-13 → `test_report_contract`。

- **systest**：不适用（声明 `not_needed`，理由见上）；不计证据义务、不记 `not_executed`。

- **e2e（R-10 / R-12 的运行级）**：目标机 base clone 的 worktree 内 `bash deploy/deploy.sh --help` 含 `prune` 且 `bash deploy/tests/entry-contract.test.sh` 整体 rc=0；调用方显式导出 `EV_ROOT` / `EV_LATEST` 时契约步仍 pass（`(15-a)` 机制 + `(15-b)` 形态守卫均在套件内）。**本轮记 `not_executed`（执行机无 POSIX bash），待推送后目标机轮补证。**

- **跨层的共同判据**：`git status --porcelain -uall` 在本迭代分支工作树为空（「证据不入工作树」对**执行机侧**同样成立——本迭代的全部验证产物必须已提交，不留未跟踪件）。

**最后更新**：2026-11-16
**版本**：0.1
