# Tasks

## 1. 迭代需求

- [x] 1.1 创建 `dev-notes/feature/2026.11.16-governance-trust/requirements.md`：按模板骨架填「需求清单」（`R-1`…`R-10`，按可验收行为分组）、「优先级」（沿用台账分带 + 依据）、「判据摘要」（每条可观察判据）、「下游承接项」（本仓零工作负载，写「无」而非留空）；验证：`python -c "import sys;sys.path.insert(0,'skills/_shared');import worktree_merge_check as w;print(w.docs_triad('.','2026.11.16-governance-trust'))"` 中 `requirements` 为 `ok`，且 `grep -c 'R-[0-9]'` 命中 10 条。
- [x] 1.2 补齐需求互引锚：`requirements.md` 的 R 号与两条 change 覆盖的 F 项（F-69 / F-52 / F-28 / F-64 / F-38 / F-65）在「判据摘要」逐条对应；验证：同一自检命令 `cross_refs` 暂仍为 `ok`（test-plan 补齐后复跑见 3.1）。

## 2. 迭代方案

- [x] 2.1 创建 `dev-notes/feature/2026.11.16-governance-trust/design.md`：填「背景与约束」（零工作负载 / 引擎只读 / 入口不持删除权）、「决策摘要」（引擎 D1-D5 + 标准 D1-D4，每条带理由与备选否决）、「关键取舍」（拒判可能让治理轮不动 / 乙档收紧让存量更慢 / 不执行真实删除）、「下游承接项」（无 BREAKING，写「无」）；验证：同一自检命令 `design` 为 `ok`。

## 3. 迭代测试计划

- [x] 3.1 创建 `dev-notes/feature/2026.11.16-governance-trust/test-plan.md`：填「覆盖取舍」（为什么 unit 必跑、systest / e2e 无被测对象）、「分层表态」（`test-stances` 三层：unit `needed`；systest / e2e `not_needed` 各带非空理由）、「通过标准」（入口 `test --layer unit` 口径 + pytest 全绿 + 七守卫 rc=0 + 盘点 `data_plane` 全 ok + 目标机只读复核，并给 R ↔ 用例 / 守卫映射）；验证：同一自检命令 `test-plan` 为 `ok` 且 `cross_refs` 为 `ok`；`python -c "import sys;sys.path.insert(0,'skills/_shared');import worktree_merge_check as w;print(w.extract_declared_stances(open('dev-notes/feature/2026.11.16-governance-trust/test-plan.md',encoding='utf-8').read()))"` 三层齐全且 `error=None`。

## 4. 声明与自检

- [x] 4.1 更新 `dev-notes/feature/2026.11.16-governance-trust/README.md` 的 `**change 清单**`：补 `add-governance-trust-triad`（三项之间用英文逗号）；验证：`python skills/_shared/worktree_branch_changes.py --dir .` 输出的 change 集为三条，且与 README 清单逐项一致。
- [x] 4.2 门禁自检：`docs_triad` 三门（requirements / design / test-plan）与 `cross_refs` 全 `ok`，`python skills/_shared/tests/check_norms.py .` / `check_contracts.py .` / `check_skill_contracts.py` rc=0；验证：自检命令输出与逐条 rc 记入本轮验证报告（qualify 轮引用）。

## Workflow follow-up

- 三件套由 `and-feature-qualify` 消费（分层测试、证据、内容面审计、推送）；本轮不跑测试取证。
- 延伸想法（三件套自动起草）由 master 侧 `and-workitem-ledger` 登记 D 候选；与 D-01 / D-02 的合并与否由台账裁决。
