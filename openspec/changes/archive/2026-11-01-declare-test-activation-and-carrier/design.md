# Design

## Context

义务面已声明化（`deploy/project.yaml` 的 `test_units`，门禁 `test_units_of` 受限解析 fail-closed），激活面仍是 `skills/_shared/worktree_merge_check.py` 的 `extract_declared_layers` 关键词命中器（L62-66 `LAYER_KEYWORDS`，极性盲），载体面全体系无落点。既有可复用资产：受限解析器范式（两空格缩进平铺 + `#` 注释 + fail-closed 带行号，`test_units_of` 与入口 `test_units_for` 双侧实现）、`plan_text_of` 已按 feature 目录收集计划全文（fence 解析的输入现成）、`_SEVERITY` 四态（pass / not_executed / stale / fail）。见 proposal.md 的 Why 与 What Changes。

## Goals / Non-Goals

**Goals:**

- 门禁三个输入（义务 / 激活 / 载体）全部来自机器可读声明，读取器统一为受限解析范式。
- 显式表态成为唯一合法豁免通道，「沉默免费」废除。
- 执行载体（执行环境）落 `test_units.carrier` 声明，证据携带 carrier、门禁可对账。
- 指引面与门禁行为零矛盾（L42 / G3 表格 / 两路并置 / AI 门禁检查项）。

**Non-Goals:**

- carrier 与就绪读面对账（动 `AGENTS-deploy.md` §三 契约，属部署域扩展）——后续 change。
- 历史计划回改——未合并分支补 stances 段即可（migration 写明）。
- 单位粒度表态解析——义务清单已消解（不在该层义务单位内的被测单位不会被要证据）。
- 就绪三态、部署契约、镜像清单——一概不动。

## Decisions

### 决策 1 · 激活面 = 计划内嵌 fence 块 `test-stances`（三态，沉默从严）

格式（写死进 `norms/AGENTS-test.md` §1.3/§3.1）：

````markdown
<!-- 测试计划 README.md 内 -->
```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: not_needed
    reason: "本迭代无环境行为改动；系统内义务由例行 systest Job 覆盖"
  - layer: e2e
    stance: needed
```
````

- 三态语义：`needed`（激活，逐「层 × 义务单位」对账）/ `not_needed`（豁免，[必须] `reason` 非空，空则视同 needed）/ 段或层缺失视同 needed（未表态 = 未豁免）。
- **为何 fence 内嵌而非独立文件**：表态留计划内，§1.3「计划表态」概念不断裂；表态理由是散文，天然属 md；独立文件会造出第二个事前声明落点（对账找文件的复杂度换不来收益）。
- **为何沉默从严**：旧口径「计划未提及 = 未声明需要」（`extract_declared_layers` L135-139 注释自认）让省略表态占便宜——§1.3 L51「[禁止] 省略义务声明」在门禁侧反向惩罚诚实，是下游激励扭曲的根源。改后显式表态是唯一豁免通道，与计划缺失从严（`integration-standards.md` L46）同向。
- **为何层粒度不做单位粒度**：门禁只对「激活层 × 义务单位」要证据，cli 不在 systest 义务单位内，层粒度表态已完整表达意图，解析器不做单位级否定匹配。
- 替代方案（已否决）：保留关键词器加否定词典——「不需要 / 不涉及 / 暂不」等极性词的枚举永远不全，fail-open 本质不变。

### 决策 2 · 载体面 = `test_units` 每单位增 `carrier` 字段（枚举写死）

- `norms/AGENTS-deploy.md` §10.1 键段改述：每项含 `name`、`layers` 与 `carrier`；受限解析合法输入域同步扩展。
- **carrier 只管执行环境**，被测形态仍归 `AGENTS-test.md` §4.3 硬约束（跑构建产物），声明面不重复管——两维混淆是本决策最大风险，写死边界。
- **枚举定死三个执行环境原型**（与 `AGENTS-test.md` §五既有词汇「共享 runner 镜像栈」对齐）：
  - `local`——入口所在目标机本机直接执行（无容器隔离）
  - `in-image`——被测应用镜像内执行
  - `shared-runner`——共享 runner 镜像栈执行
- **为何枚举写死在 §10.1 而非 `agents-defaults.yaml`**：性质同 `layers` 取值域（`unit` / `systest`）——是 schema 合法输入域（fail-closed 的判定依据），不是可迭代默认值（§六.5 管「工具版本 / 默认目录」类）；既有范式即如此。
- **为何不另立 `test_carriers` 键**：一张清单完整表达「谁、欠什么层、怎么跑」，两键会产生单位对不齐的新对账面。
- 决策理由（为什么某单位选某 carrier）仍在技术方案文档（细化链 `AGENTS-docs.md` §6.3 既有义务），规范不重复建（§六.10 引用化）。

### 决策 3 · 门禁与入口消费深度 = 声明-执行一致性

- **stances 解析**：`extract_declared_layers` 重写为 fence 解析——逐行扫描定位 ` ```test-stances ` 围栏（自定义标记防误匹配普通 yaml 块），沿用受限解析范式（`utf-8-sig` 容 BOM、fail-closed 带行号、畸形即异常）；无 fence 段 = 未表态 = 全层视同 needed（计划缺失从严的既有 D3 行为延伸）。
- **carrier 对账**：`summary.json` 增 `carrier` 字段（`evidence_emit` 取自声明写入）；证据 carrier 与声明不符 → `stale`（同「指纹不符」范式：跑的与声明的不一致 = 证据过期，重跑即愈，故 stale 而非 fail）；证据无 carrier 字段 → 放行（存量兼容，additive）；退化单位与 e2e 不对账 carrier（e2e 不进 `test_units` 清单，无 carrier 声明可对）。
- **入口装配**：`deploy/deploy.sh` `verb_test` 读声明 carrier 分派执行装配——本仓实现 `shared-runner` 分支（现状 `job_run` 路径：ns 内 Job + 共享 runner 镜像栈；实现期核实于 `verification-pipeline.md` §四「目标机 ns 内 Job 产出」），其余原型 die fail-closed（提示该 carrier 装配未实现，[禁止] 静默回退）；`evidence_emit` 签名增 carrier 参数。入口契约（`AGENTS-deploy.md` §三 L83）措辞同步：`--layer unit` 行的「执行载体由项目 topology 声明」改指 §10.1 `carrier`。
- 替代方案（已否决）：门禁只管激活、carrier 对账留给就绪读面 change——carrier 一致性检查与 stances 解析同文件同范式，拆开反而两次动门禁；且「跑的载体和声明的不一致」与「指纹过期」是同类证据失真，机制上没有理由只防后者。

### 决策 4 · 指引面对齐（承接声明 + 语义权威）

- `integration-standards.md` L42 改写口径：「门禁按声明逐义务单位对账，缺席的义务单位即缺证据」——旧句「不猜缺席的应用」是义务声明化之前的口径，属 `declare-test-units-obligation` 任务 3.3 漏网（该 change 已 11/11，不回加任务，在此承接）。
- G3 表格（L34-38）按 stance 语义重述：`needed` 列保持现有对账行为，`not_needed` 列「证据缺失 / not_executed / fail 均放行（显式豁免）」。
- **两路并置分清**（`verify-standards.md` L117 / L165、L58）：「计划声明不需要」（stance 豁免，该层不产生证据义务）≠「证据记 `not_executed`」（承诺需要但未执行的事实记录）——现文把两路捏在一句里，是 L42 之外第二处旧口径残留。
- AI 门禁层（`integration-standards.md` L118 附近）补语义检查项：证据须由收集方派生（`verify-standards.md` L118「[禁止] 手写 / 手抄 summary.json」已有原则），AI 层职责清单列举该项——机械门禁读不了正文（L40 [禁止] 解析 report.md），手写证据只能靠语义层拦截。
- `topology` 悬空引用清点（全三处，一律改指 §10.1 `carrier`）：`AGENTS-test.md` §1.4（L56）、`AGENTS-deploy.md` §三动词表（L83）、`verify-standards.md` §五.2（L86）。
- **语义权威**：机器读面（stances fence）权威于计划散文，与 §3.2「summary.json 判定唯一输入」同范式；两者矛盾交 AI 门禁层 / 人判，门禁不猜。
- `verification-pipeline.md` §四证据产出点措辞与 `test-report.md`（summary.json 形状增 `carrier` 字段 + 「无字段放行」说明）同步。

## Risks / Trade-offs

- [fence 在 md 中定位出错或畸形] → 自定义标记 `test-stances` + 逐行扫描 + fail-closed 带行号（沿用 `test_units_of` 已验证范式，单测覆盖畸形用例）。
- [沉默从严打破进行中分支] → migration 写明：update 后未合并分支补 stances 段即可，成本一行；历史已合并计划不回改。
- [stances 与计划散文矛盾] → 机器读面权威（决策 4），矛盾交 AI 门禁 / 人判；门禁行为确定可预期。
- [carrier 两维混淆（执行环境 vs 被测形态）] → §4.3 不动 + §10.1 枚举定义写死「只管执行环境」；指引面（test-report.md 字段说明）同口径。
- [e2e / 退化单位无 carrier 声明] → 边界写明：不对账 carrier，证据字段可空；不为边角扩 schema。
- [carrier 装配分派] → 本仓已实现 `shared-runner` 分支（ns 内 Job + 共享 runner 镜像栈，见决策 3 入口装配），其余原型 die fail-closed、[禁止] 静默回退（deploy.sh 属项目实现，不分发）。〔勘误：本行旧稿「本仓 deploy.sh 只实现 local 装配」与决策 3 矛盾，系实现期修正后残留——由 change `fix-test-contract-audit-findings` 勘误〕
- [关键词器退役后行为面变大] → 单测矩阵扩容（三态解析 / 沉默从严 / 豁免通道 / carrier 不符 / fence 畸形），现有 30 测试全量保留为回归。

## Migration Plan

1. **规范先行**：`AGENTS-test.md`（§1.3/§1.4/§3.1/§五，2.4 → 2.5）与 `AGENTS-deploy.md`（§10.1，3.7 → 3.8）——声明面契约先立。
2. **本仓原子切换**：`deploy/project.yaml` 落 carrier 值 + `deploy.sh`（verb_test 装配 / evidence_emit）+ `worktree_merge_check.py`（stances 解析 + carrier 对账）同一批提交；本仓在途 feature 计划补 stances 段实跑自证。
3. **指引面对齐**：integration-standards / verify-standards / verification-pipeline / test-report 模板。
4. **守卫**：`check_norms.py` errors=0、`check_skill_contracts.py` 通过、pytest 全量。
- **回滚**：单 change 一次收口，git revert 即回；无数据迁移（证据字段 additive）。
- **下游**：update 分发后按新 schema 补声明与 stances 段即生效；未声明项目退化路径行为不劣于现状。
