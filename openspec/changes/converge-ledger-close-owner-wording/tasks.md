# Tasks

## 1. §1.8 关闭归口收敛（F-114）

- [x] 1.1 改 `norms/AGENTS-docs.md` §1.8 常驻台账页条：写动作枚举补「关闭归口 admit（归档阶段批量按承接反查 + `and-workitem-close` 单件通道）」，关闭细则留指针 `ledger-standards.md` §五；不触碰同句 committer / 投影语义点。验证：`check_norms.py .` rc=0，该句 grep 含「admit」与「and-workitem-close」。
- [x] 1.2 交叉核对随包三处（integration-standards :148 / verify-standards :174 / ledger-contract :39）现措辞与新权威句语义一致（内容改动归 `dedupe-ledger-participation-restatement`）。验证：三处「关闭归口 admit」语义与 §1.8 新句无矛盾，核对结论写进证据列。
  - 核对结论（2026-11-23）：① integration-standards.md:148「台账关闭归口本 skill…归档后按承接反查…`and-workitem-close` 保留为单件 / 手工通道」= 一致；② verify-standards.md 台账参与段现位 :185（F-116 证据 :174 行号已漂移，内容定位为准）「登记与关闭由 master 侧（`and-workitem-register` / `and-feature-admit`）执行」= 一致；③ ledger-contract.md:39「关闭归口到 `and-feature-admit`…`and-workitem-close` 保留为单件 / 手工通道」= 一致。三处与新权威句「关闭归口 admit——归档阶段按承接反查批量关闭，单件补关走 `and-workitem-close`」均无矛盾。

## 2. 集成复核

- [x] 2.1 全量守卫复跑 `check_norms.py .` 全绿；F-114 关闭材料留痕（关闭行引用本 change 与 §1.8 新句锚）。
  - 守卫实测：`check_norms.py .` rc=0（errors 0 / warnings 0，2026-11-23）。
  - F-114 关闭材料预置（admit 归档按承接消费）：关闭一句话「§1.8 关闭归口显式化：admit 批量（按承接反查）+ `and-workitem-close` 单件通道，四 skill 枚举与随包标准两说收敛」；关闭依据 = change `converge-ledger-close-owner-wording` + `norms/AGENTS-docs.md:142`「关闭归口 admit」句 + 本 tasks.md 1.1/1.2 验证记录；关闭日由 close 事件落库时刻定。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
