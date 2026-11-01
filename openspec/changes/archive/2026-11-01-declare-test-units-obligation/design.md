# Design

## Context

动机与问题实证见 proposal.md（Why）。现状三块事实决定本设计的形状：

- **门禁已是声明对账器**：`skills/_shared/worktree_merge_check.py` 头部即「计划承诺 → 证据兑现」——从测试计划文本关键词解析激活层（`extract_declared_layers`），对 `latest/<层>/` 下逐份 `summary.json` 核 `status` 与 `code_fingerprint`；但义务来源缺失，只能判「层下存在 >=1 份」，无法发现「声明的单位没跑」（实证：当年 cli Job 缺失而 unit/andops 在，层粒度放行）。
- **入口硬编码单位清单**：`deploy/deploy.sh` `verb_test` L348–349（`unit -> "andops cli"`、`systest -> "andops"`）是义务的唯一事实源，且只活在脚本里。
- **归属判据现成**：`AGENTS-deploy.md` §九第一刀（env 无关 + 项目级 + 非密 → `deploy/project.yaml`）直接命中 `test_units`；§10.1 是该文件形态的唯一权威。shell 消费方 [禁止] 各自解析 YAML、经入口取值的约束已有（§10.1）。

## Goals / Non-Goals

**Goals:**

- N（义务输入）有唯一来源：项目声明面 `deploy/project.yaml` 的 `test_units`；同一声明同时驱动入口产证据与门禁对账——生产方与门禁读同一张清单。
- 义务与激活分离落位（`AGENTS-test.md` §1.3）：声明面持义务（静态）、测试计划持激活（动态），门禁对二者交集对账。
- 门禁升级为 fail-closed 份数对账：缺一份即 `fail`。
- 术语单一权威：「被测单位」进 glossary；「应用」保留在 `AGENTS-deploy.md` §2.1 作部署域概念，测试主题不再引用其作计量锚。

**Non-Goals:**

- 载体进声明（D6，用户已裁不进本次）：单位—载体映射仍留入口脚本与 deploy/README.md；不与就绪读面对账。
- 不改入口动词 / 退出码契约（`AGENTS-deploy.md` §三）、不改 `summary.json` 其余字段与三态语义、不动机器域、不做性能测试与 e2e 场景清单化（既有认账）。
- 不回改历史证据与历史测试计划（留档）。

## Decisions

### D1 一张清单 + 每单位层标志（弃：unit / systest 两张独立清单）

`test_units` 为列表，每项 `{name, layers: [unit|systest]}`；`e2e` 恒为项目一份、不进清单。一张清单直接表达「cli 欠 unit 不欠 systest」这一事实，义务算式（`Σ 层标志 + 1`）机械可算；两张清单会让「单位」出现两个同名条目，必须引入跨清单一致性约束，凭空多一类对账。替代方案被拒原因见 proposal「义务锚点搬家」。

### D2 落点 `deploy/project.yaml`（弃：`.opencode/andops.yaml`）

§九归属判据第一刀无歧义命中（env 无关、项目级、非密）；且消费者含**入口自身**（`verb_test` 按清单装配 Job、`evidence_emit` 按清单落证据）——`andops.yaml` 是 skill 专属声明面，让入口读它违反「配置归属判据（两维：env 相关性 → 消费者）」。§10.1 只增键段，归属规则不另立（§10.1 既有 [禁止] 条款照守）。

### D3 门禁读声明：受限解析器 + 解析失败 fail-closed（弃：引入 YAML 依赖 / 复用入口解析）

`worktree_merge_check.py` 运行于执行机本地（门禁在推送前、不经目标机），须自行读仓内 `project.yaml`。skill 体系零第三方依赖约束排除 PyYAML；「经入口取值」约束针对 shell 消费方且入口不在本机执行路径上，均不适用。故在脚本内实现**受限解析器**：只支持 §10.1 固定形状（两空格缩进的平铺列表 / 键值对、`#` 注释），不支持锚点、流式、多行折叠；解析失败或形状不符 → 判「声明不可解析」并 fail-closed。形状受限是特性：schema 由 §10.1 写死，声明者没有写出不可解析形状的合法途径。

### D4 对账判据：激活层 x 负义务单位 ⊆ 证据；缺 = fail，多 = 放行

与 §3.2 接口清单核对、镜像清单核对同范式（fail-closed 缺口 / 不罚额外）。激活来源维持既有计划关键词解析不变（义务与激活分离：声明面答「欠什么」，计划答「本轮跑什么」）。未声明 `test_units` → 退化单位（整项目 = 一个单位，unit + systest + e2e 各一份），行为不劣于现状。

### D5 `summary.json` 键 `app` → `unit`（弃：保留旧键）

键名跟随术语迁移才完整；门禁只读 `status` / `code_fingerprint`（`_evidence_result` 实证），渲染面由模板与入口同步改，无脚本消费方断裂。历史证据留档不回改——门禁按指纹对账的既有规则本就不追溯旧轮。

### D6 入口改造最小化：只动 `spec_apps` 派生与键名

`verb_test` 从 `project.yaml` 读 `test_units` 派生各层 spec_apps（沿用入口既有的 project.yaml 读取机制，不新增解析器）；`--app` 过滤语义不变（对声明清单做子集过滤，过滤值不在声明内 → 快速失败报「未声明的被测单位」）。Job 装配函数（`job_image_for` / `job_script_for`）按单位名分派的结构不变（载体归 D6 范围，不动）。

## Risks / Trade-offs

- [声明了单位但入口无对应 Job 装配（声明与实现漂移）] -> 双保险：该单位证据缺失被门禁 fail-closed 拦截；e2e 全动词演练（`AM_CONTRACT_GUARD=1`）对 `test` 全层做端到端自证。
- [受限解析器对超出 schema 的写法误判] -> 解析失败即「声明不可解析」fail-closed，报错含文件路径与行号；schema 形状在 §10.1 固定，不提供逃生舱。
- [systest 层标志被无环境项目滥用（声明了又不跑）] -> 激活与 `not_executed` 契约（`AGENTS-test.md` §3.2）兜底：未激活须在计划表态，跑不了须记 `not_executed` + 原因，门禁照旧判。
- [首个受影响轮次因存量证据缺份而 fail] -> 这正是 fail-closed 的目的，非回归；处置走既有通道——补齐证据或在测试计划声明「不需要 + 理由」（§3.1 豁免）。迁移说明写入入口与门禁的文档面。
- [术语迁移遗漏（残留「应用口径 / 每应用」字样）] -> apply 阶段全仓 grep 守卫（norms / skills 范围内义务语境字样清零，deploy §2.1 部署域语境除外），进收口核对单。

## Migration Plan

1. 规范先行（§1.1 / §1.2 / §3.2 / §10.1 / glossary），声明面 schema 与义务算式生效。
2. 本仓同轮落地：`project.yaml` 声明 + 入口消费 + 门禁对账，一次切换（三者分离会造成「门禁要声明而入口没产」的中间态，原子落地最短）。
3. 下游项目随 `and update` 分发新入口与门禁：未声明 `test_units` 走退化单位，行为等价现状；声明后即获机械对账。无回滚需求（回滚 = 还原脚本与声明，历史证据不受影响）。

## Open Questions

无。D1–D5 在探索阶段经用户逐项确认，D6（载体进声明）经用户裁定显式排除。
