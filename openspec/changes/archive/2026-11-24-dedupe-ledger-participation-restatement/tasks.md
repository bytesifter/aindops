# Tasks

## 1. 三处复述降指针（F-116）

- [x] 1.1 `skills/and-feature-admit/references/integration-standards.md` :148 删复述句，替换为 `AGENTS-docs.md` §1.8 指针（带 §锚），保留 admit 私有执行面（归档阶段按承接反查的触发时机与步骤）。验证：grep 该行段不再含「不参与准出 / 准入门禁」整句复述，且含 §1.8 指针。实测：复述 False / 指针 True。
- [x] 1.2 `skills/and-feature-qualify/references/verify-standards.md` :174 同款处理，保留 qualify 私有执行面（承接行进展更新的触发时机）。验证：同 1.1 口径。实测：复述 False / 指针 True（段现位 :185，F-116 证据行号已漂移，按内容定位）。
- [x] 1.3 `skills/_shared/references/ledger-contract.md` :36-39 复述句降指针；事件面操作契约（append 命令 / schema 指引）保留不动。验证：grep 该文件台账口径复述句消除、`ledger.py append` 操作段完整。实测：§三 两处复述点（定级门禁 / 关闭归口）降指针，§二/§四 操作契约（唯一写入口 / append 落库义务）原样保留。
- [x] 1.4 每处改后跑 `check_skill_contracts.py` 确认 skill 契约面不红。验证：rc=0。实测：契约守卫 0 处命中。四个改动文件元数据 bump（integration 3.1→3.2 / verify 2.9→2.10 / governance 2.6→2.7 / ledger-contract 2.2→2.3，判据根 AGENTS.md §六.2）。

## 2. 集成复核

- [x] 2.1 全量守卫复跑：`check_skill_contracts.py`、`check_norms.py .` 全绿；确认前置 change（converge）已落，指针指向的权威句已存在。验证：§1.8 含「关闭归口 admit」新句。实测：权威句在位 True、双守卫 rc=0（2026-11-23）。
- [x] 2.2 F-116 关闭材料留痕（关闭行引用本 change 与三处指针锚）。
  - 关闭材料预置（admit 归档按承接消费）：F-116 一句话「三处随包标准台账口径复述降 `AGENTS-docs.md` §1.8 指针（integration / verify / ledger-contract），随包只留私有执行面」；关闭依据 = change `dedupe-ledger-participation-restatement` + 三处指针锚（integration-standards §「实施发现必带去向」条 / verify-standards §「台账参与」条 / ledger-contract §三）+ 本 tasks.md 1.1-1.4 实测记录；关闭日由 close 事件落库时刻定。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
