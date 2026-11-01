# Proposal

## Why

测试义务公式 2N+1 的输入 N（应用数）在本仓没有唯一取值：按 `AGENTS-deploy.md` §2.1 字面读（应用 = 环境内运行的工作负载）本仓零工作负载 → N=0、只欠 1 份 e2e；按测试计划自报读（N=2）→ 欠 5 份；实际产出 4 份。实证：`dev-notes/test-plans/remove-specs/README.md` 一份文档内三种口径并存（散文「2+2+1=5」、表头「systest / e2e 单位 = 项目」、映射表仅 4 行），且 G3 门禁（`skills/_shared/worktree_merge_check.py`）只核对文件存在与代码指纹、从不核对「份数齐不齐」，歧义完全静默。根因：义务锚点借用了部署域的**运行时实体**「应用」，而本仓是被测对象（代码套件 / CLI / 契约脚本）与工作负载两集合不相交的零工作负载项目——测试义务押在运行时实体上，公式在自己作者的仓里给出荒谬或未定义的答案。门禁已按「计划承诺 → 证据兑现」范式工作（层粒度），只缺「该有哪些证据」的义务来源；完备性契约（define-test-completeness-contract）刚落，义务口径是对账地基，现在补齐成本最低。

## What Changes

- **义务锚点搬家（规范）**：`norms/AGENTS-test.md` §1.1 改写——义务单位弃「应用」（运行时实体）改立新术语「**被测单位**」，其全集由项目**声明面**声明；义务公式改为「每个被测单位按其层标志各一份 + 端到端项目一份」；未声明 `test_units` 的项目退化规则：整项目视为一个被测单位（unit + systest 各 1 + e2e 1），[禁止] 因此免除义务；§1.2 系统内测试行的替身边界同步改述（「单个被测单位的外沿」，有部署的项目中即应用外沿）。
- **声明面 schema（规范）**：`norms/AGENTS-deploy.md` §10.1 增补 `test_units` 段（`name` + `layers` 标志；env 无关、项目级、非密，落 `deploy/project.yaml`，归属判据仍由 §九 承载）。
- **本仓落地声明**：`deploy/project.yaml` 声明 `test_units`：`andops`（unit + systest）、`cli`（unit）——义务 = 2 unit + 1 systest + 1 e2e = 4 份，声明即唯一答案，消除「5 vs 4」歧义。
- **入口消费声明**：`deploy/deploy.sh` `verb_test` 的层内 spec_apps 硬编码（`unit -> "andops cli"`、`systest -> "andops"`）改为读 `project.yaml` 的 `test_units` 声明派生（shell 消费方经入口取值的既有约束不变）。
- **门禁对账粒度升级**：`skills/_shared/worktree_merge_check.py` 从「激活层下存在 >=1 份证据」升级为「激活层 x 负有该层义务的被测单位，其证据 [必须] 齐备」——声明 ⊆ 证据，缺一份即 `fail`（fail-closed，与 `AGENTS-test.md` §3.2 接口清单核对、`AGENTS-deploy.md` §三镜像清单核对同范式）；证据多于声明 [禁止] 判失败（额外放行）；未声明 `test_units` 时按退化单位对账。义务与激活分离（§1.3）落位：声明面持义务（静态），测试计划持激活（动态，既有关键词解析不变），门禁对二者交集。
- **术语迁移**：`norms/AGENTS-glossary.md` 补「被测单位」条目（术语 → 权威文件 + §锚）；`skills/_shared/references/verification-pipeline.md` §四两行「应用口径」改「被测单位口径（声明面）」；`skills/and-feature-qualify/references/verify-standards.md` 两处「2N+1（N = 应用数）」措辞同步；`skills/_shared/templates/test-report.md` `summary.json` 的 `app` 键改名为 `unit`（语义 = 被测单位；门禁只读 `status` 与 `code_fingerprint`，无脚本消费方受影响；历史证据为留档不回改）。`deploy/deploy.sh` `evidence_emit` 产出同步改名。
- **顺手修断链**：`norms/AGENTS-test.md` §3.2 末行「三层执行时机见 §1.2」为断链（§1.2 是分层定义，执行时机在 §4.3 与验证流水线契约），随本节改写一并修正指向。

**显式认账（本 change 不做）**：D6「载体进声明」（每被测单位声明执行载体并与就绪读面对账）——其主要风险类（套件掉出链路）已由本 change 门禁粒度升级覆盖，剩余收益属机器域经济性，留待后续 change；性能测试义务、e2e 场景清单化沿用既有认账不变。

## Capabilities

### New Capabilities

无。本 change 为规范文本改写与声明面 / 门禁实现，不引入系统行为；spec 机制已由 remove-specs 退役（`../AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

无（同上）。

## Impact

- **规范**：`norms/AGENTS-test.md`（§1.1 改写、§1.2 一行、§3.2 语义与断链修正，版本 2.3 → 2.4）、`norms/AGENTS-glossary.md`（补条目）、`norms/AGENTS-deploy.md`（§10.1 键段，版本 3.6 → 3.7）。
- **声明面**：`deploy/project.yaml`（增 `test_units` 段并落本仓声明）。
- **实现**：`deploy/deploy.sh`（`verb_test` 读声明派生 spec_apps、`evidence_emit` 键名 `app` → `unit`）；`skills/_shared/worktree_merge_check.py`（对账粒度 + 义务来源读取，含未声明退化路径）。
- **下游措辞**：`skills/_shared/references/verification-pipeline.md`（§四两行）、`skills/and-feature-qualify/references/verify-standards.md`（两处 2N+1 措辞）、`skills/_shared/templates/test-report.md`（键名与字段说明）。
- **兼容性**：`summary.json` 键 `app` → `unit` 为唯一契约面变化；门禁不读该键、无其他脚本消费方，历史证据留档不回改；证据目录布局 `<层>/<单位>/` 不变（目录名仍为 andops / cli）。
- **一致性校验**：`skills/_shared/tests/check_norms.py` 须 errors=0；模态标记只用 `[必须]` / `[禁止]` / `[推荐]`；全文简体中文；引用一律相对路径 + §锚。
- **下游项目**：目标项目按新 schema 声明 `test_units` 后即得机械对账；未声明者走退化规则，行为不劣于现状。新测试计划按声明口径书写（既有 20 份历史计划不回改）。
