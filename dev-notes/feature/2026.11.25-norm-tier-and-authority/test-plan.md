# 迭代测试计划：norm-tier-and-authority

- 分支：feature/norm-tier-and-authority
- 批次：2026.11.25

## 覆盖取舍

- **unit（建议 needed）**：覆盖 R-1…R-11 的机械面——四套 Python checker、快照生成脚本、CLI 默认值分发（node `--test`）。这些都能在 pytest / node 测试内机械断言，且失败定位到具体规则；`cli` 侧已有 118 项用例可直接回归。
- **systest（建议 needed）**：覆盖 R-3 / R-4 / R-5 / R-11 的跨文件一致性（全仓引用可达、快照双向对拍、契约守卫九面、旧名扫描面）与 R-6 的入口契约面，需要命令级 rc 判定；部署入口契约测试（`deploy/tests/entry-contract.test.sh`）覆盖 `deploy/deploy.sh` 注释与 reason 文案改动的最小回归。
- **e2e（建议 not_needed，需人裁）**：R-6 不改变部署域的运行时行为（仅注释 / 文案 / 路径引用），全动词演练（build / up / smoke / recycle）可作可选回归；若不跑，理由需写明「行为面未变，入口契约测试已覆盖」。
- 不跑测试、不写证据由准出阶段 `and-feature-qualify` 执行；本文件只锁定范围与通过标准，逐层对应关系见「通过标准」。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <needed / not_needed>
    reason: "待确认（建议 needed）：四套 checker + 快照生成 + CLI 默认值分发均可在 pytest / node --test 内机械断言"
  - layer: systest
    stance: <needed / not_needed>
    reason: "待确认（建议 needed）：全仓引用可达与快照对拍需命令级 rc；入口契约测试覆盖 deploy.sh 文案改动"
  - layer: e2e
    stance: <needed / not_needed>
    reason: "待确认（建议 not_needed）：部署域运行时行为未变；若选 needed 需写明演练范围与目标机就绪前提"
```

## 通过标准

- unit：`python skills/_shared/tests/check_norms.py .` rc=0；`python skills/_shared/tests/check_core_snapshot.py` rc=0；`python skills/_shared/tests/check_skill_contracts.py` rc=0；`python skills/_shared/tests/check_docs.py .` rc=0；`cd cli && npm test` 全绿（含新增默认值分发用例）。
- systest：`bash deploy/tests/entry-contract.test.sh` rc=0；`python skills/_shared/tests/check_issue_ledger.py` 与 `check_pending` 面按收口套件口径复跑（台账面本轮无写入，记「不适用」或 rc=0）。
- e2e（若 needed）：目标机就绪后 `deploy/deploy.sh` 按 `build` → `up` → `smoke` → `recycle` 演练，逐动词退出码 0 且证据落 `dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/`。

**最后更新**：2026-11-25
**版本**：0.1
