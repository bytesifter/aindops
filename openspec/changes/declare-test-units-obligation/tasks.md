# Tasks

## 1. 规范改写（义务锚点与声明面 schema）

- [x] 1.1 改写 `norms/AGENTS-test.md` §1.1：义务单位立「被测单位」（全集由 `deploy/project.yaml` 的 `test_units` 声明，引用 `./norms/AGENTS-deploy.md` §10.1）、义务公式改为「每被测单位按层标志各一份 + e2e 项目一份」、未声明退化规则（整项目一个单位，[禁止] 免除义务）；§1.2 系统内测试行替身边界改述为「单个被测单位的外沿（有部署的项目中即应用外沿）」；§3.2 证据目录与字段语义改「被测单位」并修正末行断链（「三层执行时机见 §1.2」→ 指向 §4.3）；版本 2.3 → 2.4、更新「最后更新」。验证：`python skills/_shared/tests/check_norms.py .` errors=0，且 §1.1 通读无义务语境的「应用数」残留
- [x] 1.2 `norms/AGENTS-glossary.md` 补「被测单位」条目（指针式：术语 → `./norms/AGENTS-test.md` §1.1 + `./norms/AGENTS-deploy.md` §10.1，不复述定义）。验证：条目存在且两个 §锚可达、check_norms errors=0
- [x] 1.3 `norms/AGENTS-deploy.md` §10.1 增 `test_units` 键段：形状（`name` + `layers: [unit|systest]` 平铺列表、`e2e` 不进清单）、受限形状声明（[禁止] 锚点 / 流式 / 多行折叠——门禁受限解析器的合法输入域）、消费者（入口派生 spec_apps、门禁对账）；版本 3.6 → 3.7、更新「最后更新」。验证：check_norms errors=0，且未在 §10.1 另立归属规则（归属仍指 §九）

## 2. 声明面落地与入口消费

- [x] 2.1 `deploy/project.yaml` 落本仓声明：`test_units: [{name: andops, layers: [unit, systest]}, {name: cli, layers: [unit]}]`，附注释指向 §10.1 schema。验证：YAML 语法有效（python yaml 或入口既有解析路径可读），义务算式 = 4 份（2 unit + 1 systest + 1 e2e）
- [x] 2.2 `deploy/deploy.sh` `verb_test` 改为读 `project.yaml` 的 `test_units` 派生各层 spec_apps（沿用入口既有 project.yaml 读取机制；`--app` 过滤为声明清单子集，未声明值快速失败报「未声明的被测单位」）。验证：`bash -n deploy/deploy.sh` 通过；`--app cli`、`--app andops`、`--app 不存在` 三种取值的派生结果符合预期（本地可 dry 核对派生逻辑）
- [x] 2.3 `deploy/deploy.sh` `evidence_emit` 与 summary/report 渲染的键 `app` → `unit`（语义 = 被测单位；e2e 仍写 null；证据目录布局 `<层>/<单位>/` 不变）。验证：`bash -n` 通过；grep 入口内无 `app` 键残留于 summary.json 产出路径；`deploy/README.md` 载体/证据段同步一行（键名与声明驱动的 spec_apps 派生）

## 3. 门禁对账升级

- [x] 3.1 `skills/_shared/worktree_merge_check.py` 增受限 `test_units` 解析器：仅支持 §10.1 形状（两空格缩进平铺列表、`#` 注释）；解析失败 / 形状不符 → fail-closed 报「声明不可解析」含文件路径与行号。验证：`skills/_shared/tests` 新增单测覆盖三输入——合法平铺、含注释、畸形（锚点/错误缩进）均得预期判定
- [x] 3.2 对账粒度升级：激活层 x 负有该层义务的被测单位 [必须] 证据齐备——缺一份即该层 `fail`（fail-closed）；证据多于声明放行；`project.yaml` 无 `test_units` 时按退化单位（整项目 = 一个单位）对账；激活层解析（计划关键词）不变。验证：单测扩展三场景——声明单位证据缺失判 fail、多出证据放行、无声明走退化路径
- [x] 3.3 下游措辞同步：`skills/_shared/templates/test-report.md`（`app` 键 → `unit`、字段说明改被测单位、版本与日期更新）；`skills/_shared/references/verification-pipeline.md` §四两行「应用口径」→「被测单位口径（声明面，`AGENTS-test.md` §1.1）」；`skills/and-feature-qualify/references/verify-standards.md` 两处「2N+1（N = 应用数）」改为声明面口径措辞。验证：三文件 grep 无义务语境「应用口径 / 每应用」残留；模板 `summary.json` 形状与 `evidence_emit` 产出逐字段一致

## 4. 一致性守卫

- [x] 4.1 术语迁移守卫：全仓 grep `norms/` 与 `skills/` 的义务语境字样（「应用数」「每应用」「应用口径」）清零；`AGENTS-deploy.md` §2.1 部署域语境的「应用 / 工作负载」保留。验证：grep 输出仅剩部署域语境命中清单，逐条核对归位正确
- [x] 4.2 体系守卫全绿：`python skills/_shared/tests/check_norms.py .` 与 `python skills/_shared/tests/check_skill_contracts.py` errors=0（warnings 不劣于改动前基线）。验证：两条命令退出码 0

## Workflow follow-up

- 经标准入口跑 qualify 全链验证（unit -> build -> up -> systest -> e2e），产出三层证据；重点自证：`latest/unit/{andops,cli}/` + `latest/systest/andops/` + `latest/e2e/` 四份证据与 `test_units` 声明对账通过（G3 门禁新粒度首次实跑）。
- 人判复核首份按新口径书写的测试计划（分层映射按 `test_units` 声明展开，不再手算 N）。
- Archive the change after the project's review requirements are satisfied.
