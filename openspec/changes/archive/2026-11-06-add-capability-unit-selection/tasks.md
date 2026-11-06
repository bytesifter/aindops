# Tasks

> 文档影响分析（`norms/AGENTS-docs.md` §三）：本 change 命中「能力契约变更」行 → 契约面 = `skills/and-machine-manage/SKILL.md`（入参表）与 `references/machine-standards.md`（§4.1 规则正文），见任务 4.1。技能 `metadata.distribute: false`（仅 andops），无下游项目承接项、无 `dev-notes/requirements/` 产物。
> 更正（2026-11-06，qualify 门禁补课）：上句「无 `dev-notes/requirements/` 产物」系映射行误读——§三「契约影响下游项目」行仅豁免下游承接项（无影响 = 承接项显式写「无」）；迭代三方案义务（`norms/AGENTS-docs.md` §1.8，逐迭代无条件）不受影响，三方案已补齐（见 `dev-notes/requirements|proposals|test-plans/add-capability-unit-selection/`）。
> 上游引用完整性（`norms/AGENTS-project.md` §6.3）：上游 = `docs/architecture/application.md`（机器域制品准备缝）、`skills/and-machine-manage/references/machine-standards.md` §4.1 / §五.2、`norms/AGENTS-skill.md`（分层边界）。无缺层。

## 1. 选择集与 `pre` 闭包

- [x] 1.1 编写测试 `skills/and-machine-manage/tests/capability-selection.test.sh`：`--only ensure-runner-images --plan` 的选择集 [必须] 含 `ensure-network` / `ensure-artifacts` / `ensure-buildkit`，[必须] 不含 `ensure-k8s`、`ensure-monitor`；未建单元名 → 非零退出；`--only` 空值 → 非零退出。验证：注入面齐备（`DNS_SERVERS` + defaults 键）后离线跑，三条断言全绿，且不连目标机
- [x] 1.2 实现 `scripts/provision/provision.sh` 的 `--only` 解析与闭包：选择集 = 指名单元 + `pre` 传递闭包；拓扑序取全集序的**过滤**结果（不对新集合重排）。验证：1.1 全绿；不带 `--only` 时 `--plan` 输出与改动前逐字一致

## 2. 闸门判定输入收窄

- [x] 2.1 编写测试（同文件续）：`--only` 闭包**不含** `risk=env` 时桩 `ssh` 干跑 [必须] 不出现确认单、单元被执行；`--only ensure-kubelet-autostart`（闭包含 `ensure-k8s`）[必须] HOLD `rc=3` 且零写流量。验证：两条用例分别覆盖「窄路径可行」与「窄路径不得绕过闸门」
- [x] 2.2 实现：`ENV_UNITS` 取值域由整集改为选择集（闭包保证环境级单元无法被规避）。验证：2.1 两条用例通过；`owner-gate.test.sh` 的整集五态不放行行为不变

## 3. 唯一入口转发

- [x] 3.1 编写测试（同文件续）：`machine.sh repair --plan` [必须] 退出 0 并打印拓扑序（现状为「未知参数」）；`machine.sh repair --only <单元> --plan` [必须] 同上且选择集生效。验证：两条用例在改动前红、改动后绿
- [x] 3.2 实现 `scripts/machine.sh`：参数解析转发 `--plan` 与 `--only`，usage 同步。验证：3.1 全绿

## 4. 标准与契约登记

- [x] 4.1 文档：`SKILL.md` 入参表登记 `--only` 与 `--plan`；`references/machine-standards.md` §4.1 增补「供给选择粒度」段（选择只能缩小 / 闸门按选择集判 / 缺省整集不变），并更新元数据。验证：`machine-standards.md` 内无与 §五.2 强度不一的重复规则正文；`check_norms.py` 对该文件全绿
- [x] 4.2 文档：`.opencode/skills/and-machine-manage/` 副本同步（`SKILL.md` / `references/` / `scripts/` / 新增测试），保持与 `skills/` 逐字一致。验证：`diff -rq` 两份目录无差异

## 5. 回归

- [x] 5.1 跑 `skills/and-machine-manage/tests/` 全套（含 `provision-dag` / `owner-gate` / `capability-selection` / `floor` / `invariants` 等）与 `skills/_shared/tests/check_skill_contracts.py`。验证：全部退出 0；整集缺省路径用例零变更
