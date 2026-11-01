# Proposal

## Why

上一 change（`declare-test-units-obligation`，11/11）把测试门禁三输入中的**义务面**完成声明化（`deploy/project.yaml` 的 `test_units`），但**激活面**与**载体面**仍是上一代范式：激活面靠 `skills/_shared/worktree_merge_check.py` 的 `extract_declared_layers` 纯关键词命中——极性盲，读不懂「不需要」，而 `integration-standards.md` G3 表格（L34-38）承诺了「计划声明不需要 → 通过 / 按需豁免」，文档承诺的能力解析器给不了，`AGENTS-test.md` §1.3 的「[禁止] 省略义务声明」在门禁侧反向惩罚诚实（写了 not_executed 反被拦），这是下游「学会别写 not_executed」激励扭曲的根源；载体面（§1.4「项目 topology 声明」、§五「执行载体声明」）全体系无落点无最小内容；且 L42「门禁只判存在的证据，不猜缺席的应用」与新门禁的逐单位对账直接矛盾——这是上一 change 任务 3.3 措辞同步的漏网文件，手册说 A、脚本做 B 且随同一次 update 分发。根因：测试体系三个声明面只建成一个半，门禁两个「读取器」（结构化受限解析 vs 关键词猜测）两种范式，矛盾必然发生在范式交界处。

## What Changes

- **激活面声明化（规范）**：`norms/AGENTS-test.md` §1.3/§3.1 定死计划表态机器读面——计划 README 内嵌自定义 fence 块 ` ```test-stances `（复用 `test_units_of` 受限解析范式），逐层三态：`needed` / `not_needed`（[必须] `reason` 非空，空则视同 needed）/ 段或层缺失视同 needed（未表态 = 未豁免，从严延伸 §1.3 计划缺失从严）。「沉默免费」（未提层名 = 豁免）的旧行为废除，显式表态成为唯一合法豁免通道。
- **载体面声明化（规范）**：`norms/AGENTS-deploy.md` §10.1 `test_units` 每被测单位增 `carrier` 字段（只管执行环境，枚举写死为执行环境原型；被测形态仍归 `AGENTS-test.md` §4.3 硬约束，声明面不重复管）；`norms/AGENTS-test.md` §1.4「项目 topology 声明」与 §五「执行载体声明」落点修复——声明落 §10.1，决策理由留技术方案文档（细化链 §6.3 既有义务，规范不重复建）。
- **门禁与入口消费（实现）**：`skills/_shared/worktree_merge_check.py` 的 `extract_declared_layers` 升级为 stances 三态解析（逐行扫描 + 畸形 fail-closed 带行号），并增 carrier 一致性对账——声明 carrier 与证据 carrier 不符判 `stale`（同「指纹不符」范式），证据无 carrier 字段放行（存量兼容）；`deploy/deploy.sh` `verb_test` 按 carrier 装配执行、`evidence_emit` 产出增 `carrier` 字段（取自声明）。
- **指引面对齐（随 skill 分发）**：`skills/and-feature-admit/references/integration-standards.md` G3 段重述——L42「不猜缺席的应用」改写为逐义务单位对账口径、G3 表格三行「计划声明不需要」按 stance 语义重述、AI 门禁层（L118 附近）补「非手写证据」语义检查项；`skills/and-feature-qualify/references/verify-standards.md`「不需要 + not_executed」两路并置措辞分清；`skills/_shared/references/verification-pipeline.md` §四证据产出点措辞同步；`skills/_shared/templates/test-report.md` 增 `carrier` 字段说明。
- **本仓落值**：`deploy/project.yaml` 的 `test_units` 各单位落 `carrier` 值（声明值，非机制）。
- **单测扩展**：`skills/_shared/tests/test_worktree_merge_check.py` 增 stance 三态解析、沉默从严、显式豁免通道、carrier 不符判 stale、fence 畸形 fail-closed 用例。

**承接声明**：integration-standards.md L42 属 `declare-test-units-obligation` 任务 3.3 措辞同步漏网；该 change 已 11/11 complete，不回加任务，并入本 change 指引面组。

**显式认账（本 change 不做）**：① carrier 与就绪读面对账——动 `AGENTS-deploy.md` §三 契约，属部署域扩展，留后续 change；② 历史计划不回改——update 后未合并分支补 stances 段即可（migration 写明，成本一行）；③ 单位粒度表态解析——已被义务清单消解（不在该层义务单位内的被测单位不会被要证据，层粒度表态已够）。

## Capabilities

### New Capabilities

无。本 change 为规范文本改写与声明面 / 门禁 / 入口实现，不引入系统行为；spec 机制已由 remove-specs 退役（`../AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

无（同上）。

## Impact

- **规范**：`norms/AGENTS-test.md`（§1.3 表态机器读面、§1.4/§五 落点修复、§3.1 格式定死，版本 2.4 → 2.5）、`norms/AGENTS-deploy.md`（§10.1 `carrier` 键段，版本 3.7 → 3.8）。
- **声明面**：`deploy/project.yaml`（`test_units` 各单位增 `carrier` 落值）。
- **实现**：`deploy/deploy.sh`（`verb_test` 按 carrier 装配、`evidence_emit` 增 `carrier` 字段）；`skills/_shared/worktree_merge_check.py`（`extract_declared_layers` → stances 三态解析、carrier 一致性对账；纯标准库零第三方依赖不变）。
- **指引面（随 skill 分发）**：`skills/and-feature-admit/references/integration-standards.md`（G3 段重述 + AI 门禁检查项）、`skills/and-feature-qualify/references/verify-standards.md`、`skills/_shared/references/verification-pipeline.md`、`skills/_shared/templates/test-report.md`。
- **测试**：`skills/_shared/tests/test_worktree_merge_check.py`（现 30 个测试，增 stance / carrier 用例组）。
- **兼容性**：两处行为变化均为显式声明——① 沉默从严打破「未提及 = 豁免」旧行为（`integration-standards.md` L46 计划缺失从严的同向延伸），进行中未合并分支补 stances 段即可；② `summary.json` 增 `carrier` 字段为 additive，无 carrier 字段的历史证据放行。carrier 枚举为执行环境原型（通用 schema，不含任何项目特有内容），本仓 `project.yaml` 仅落自己的声明值。
- **项目无关性**：全部机制修复落在 andops 通用件（随 update 分发的指引面、纯标准库门禁、通用 schema、AI 门禁通用检查项），下游 update 后落自己的声明与 stances 段即生效。
- **Migration 顺序**：规范先行 → 本仓声明 + 入口 + 门禁原子切换 → 指引面对齐 → 守卫；本仓在途 feature 计划首批加 stances 段实跑自证。
- **一致性校验**：`skills/_shared/tests/check_norms.py` 须 errors=0；`check_skill_contracts.py` 须通过；模态标记只用 `[必须]` / `[禁止]` / `[推荐]`；全文简体中文；引用一律相对路径 + §锚。
