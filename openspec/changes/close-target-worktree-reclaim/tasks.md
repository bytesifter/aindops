# Tasks

## 1. 判据①「工具生成忽略物」例外（F-64）

- [ ] 1.1 编写测试：`skills/_shared/tests/test_closeout_standards.py` 增断言——`safety-redlines.md` §三 判据① 含「工具生成且不承载人工改动的忽略物」条目、三条前提（`.gitignore` 覆盖 / 目录内无受跟踪文件 / 报告逐目录列明）；白名单含 `node_modules/`、`__pycache__/`、`.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/`，且**不含** `temp/`、`runs/`、`build/`、`dist/`；验证：`python -m pytest skills/_shared/tests/test_closeout_standards.py -q` 先红。
- [ ] 1.2 标准更新：`skills/_shared/references/safety-redlines.md` §三 判据① 落例外条目（白名单 + 三条前提 + 报告列明），保留「逐件展开 / 忽略件并入判定 / [禁止] `clean -x`」原文；验证：同一命令转绿，`python skills/_shared/tests/check_contracts.py` rc=0。
- [ ] 1.3 文档更新：`skills/_shared/templates/governance-report.md` 的 `## 已合并载体残留（无主）` 第四列补「忽略物例外（目录数 / 件数）」写法，并在 `skills/and-env-tidy/references/governance-standards.md` 以指针引用判据（[禁止] 复述正文）；验证：`python -m pytest skills/_shared/tests/test_governance_report_template.py -q` rc=0。

## 2. 乙档收紧与判据树出口（F-38）

- [ ] 2.1 编写测试：`test_closeout_standards.py` 增断言——`reclaim-contract.md` §一 乙档定义含「全部内容可还原」限定、§五 判据树第③支含「不可还原 → 逐对象授权 / 通道 3」出口；`discard-standards.md` §二 / §三 / §五 与契约同强度（[禁止] 两处强度不一）；验证：`python -m pytest skills/_shared/tests/test_closeout_standards.py -q` 先红。
- [ ] 2.2 标准更新：改 `skills/_shared/references/reclaim-contract.md` §一 乙档定义与 §五 判据树第③支；同步 `skills/and-feature-discard/references/discard-standards.md` §二 / §三 / §五（乙档·不可还原 → 逐对象授权、`path=authorized` + 丢失清单）；验证：同命令转绿，`python skills/_shared/tests/check_contracts.py` rc=0。
- [ ] 2.3 标准更新（准入侧）：`skills/and-feature-admit/references/integration-standards.md` 回收义务补「已合并载体带不可还原件 → `blocked-human` + 「不可还原（N 件）」标注 + 交 discard 逐对象」，[禁止] 记「乙档无损」；验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0，且 `test_closeout_standards.py` rc=0。

## 3. 通道分流演练判据（F-65 / 9.2）

- [ ] 3.1 标准更新：`skills/and-feature-discard/references/discard-standards.md` 增「通道分流演练」节——对象选择（通道 1 / 2 / 3 各 ≥1，取自最近治理报告稳定小节）、逐条四态、`path`（`clean` / `whitelist` / `authorized`）与 `proof`（`same-path-equal` / `blob-reachable` / `null`）、失败纪律（git 拒绝即该对象停）、证据落点（`dev-notes/governance/<ts>/report.md`）；验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0。
- [ ] 3.2 编写测试：断言演练节的四态与 `path` / `proof` 取值闭集与 `reclaim-contract.md` §三 一致（防两处漂移），并断言演练节声明「真实删除归准入后 discard、feature 侧不持删除权」；验证：`python -m pytest skills/_shared/tests/test_closeout_standards.py -q` 先红后绿。
- [ ] 3.3 文档更新：`docs/architecture/contracts/reclaim.md` 与 `docs/architecture/lines/governance.md` 按本节结论同步指针（只指判据与字段名，不复述正文）；验证：`python skills/_shared/tests/check_docs.py` rc=0。

## 4. 集成与守卫

- [ ] 4.1 全量守卫：`python -m pytest skills/_shared/tests -q` rc=0；`check_norms.py` / `check_contracts.py` / `check_skill_contracts.py` / `check_lifecycle_object_list.py` / `check_skill_copy_sync.py` 逐条 rc=0；验证：逐条命令与 rc 记入本轮验证报告，失败项逐条列明。
- [ ] 4.2 镜像同步：`python skills/_shared/local_copy_sync.py` 后 `check_skill_copy_sync.py` rc=0；并对最近治理报告 `dev-notes/governance/20261116-211500/report.md` 的 20 棵目标机工作树做一次**只读**复核（判据① 例外后是否仍有不可还原未跟踪件），结论落本轮验证报告；验证：复核清单与结论入报告，未实际删除任何对象。

## Workflow follow-up

- 按 `and-feature-qualify` 收口、`and-feature-admit` 合入 master 并归档。
- 准入轮：关闭 F-65、更新 F-38 / F-64 状态；为 F-65 的 9.2 登记执行触发点（下一轮 `and-feature-discard` 按本 change 的演练判据跑一轮，证据落治理报告）。
