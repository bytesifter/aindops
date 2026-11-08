# Proposal: allow-verification-mutations

## Why

myagent 准出实跑（2026-11-08）暴露验证闭环的一个无通道缺口：change 任务 5.2 要求「周期内持久化：删除 PG pod 后数据仍可读」——这是一类**故障注入式验证动作**，当前三条通道全部走不通：

- **入口动词承载不了**：入口动词集（`build / up / down / reset / recycle / clean / smoke / status / migrate / rollback / go / check / test / env / warm / prune`）没有「不携归零语义的组件级故障注入」动词——`up` / `rollback` / `reset` 全部先清数据卷，恰好销毁被验证对象；
- **AI 直连被禁**：`safety-redlines.md` §二 L17 `[禁止] 直连 kubectl / helm / 集群 API 执行变更动作` 一刀切，L19 只豁免**只读**访问（读状态 / 探针 / 日志）；
- **人工代执行无协议**：没有判据、没有标注要求、没有证据入库口径——准出轮只能停下等规范。

红线的立意（写权收敛：runtime 归入口、机器供给归 and-machine-manage、动作可审计）必须保全。要修的不是松禁令，而是给**验证类受控变更动作**开一条带门槛的窄通道，并把绕不开时的「人工代执行」确立为有判据的兜底协议。

## What Changes

- **safety-redlines.md §二 新增「测试验证类受控变更动作」豁免**（紧跟 L19 只读豁免条）：五门槛全部满足才可直连——①**依据在先**（change tasks / test-plans 明文记载动作与判定口径，[禁止] 执行时临时发明）②**目标锚定**（对象限当前被测分支派生的 ns，动作前经只读探针确认归属）③**自愈可逆**（被作用对象由控制器自动重建；[禁止] 触碰数据载体本体（PVC / 宿主数据目录）与 release 级对象（uninstall / scale 至 0 / 对象规格改写））④**探针取证**（动作前后只读探针取证入证据）⑤**执行留痕**（命令 + 时间戳 + 依据指针入验证报告）。任一不满足即回落人工代执行通道。
- **verify-standards.md 补「人工代执行通道」**：受红线阻且不满足豁免门槛的验证动作 → AI 提供精确命令与判定口径 → 人执行并回传输出 → AI 核对后证据照常入库并标注「人工代执行」（执行人 + 时间）。[禁止] 以该通道替代应经入口执行的动作；[禁止] 绕过豁免门槛自行执行变更动作。
- 红线其余条款零改动：机器供给禁令（L16）、变更动作总禁令（L17）、git 自守（L18）、跨域只读（L20）原文保留。

## Capabilities

> 本仓 openspec 不设 specs（AGENTS.md §六.9：能力行为归 `skills/` 随包文件），已设 `skip_specs: true`。

### New Capabilities

- 无（本仓禁止重建能力 spec 目录）。

### Modified Capabilities

- 无（豁免条款落 `skills/_shared/references/safety-redlines.md` 单一权威；人工代执行落 `and-feature-qualify` 随包标准，均不落 openspec specs）。

## Impact

- `skills/_shared/references/safety-redlines.md`：§二 L19 后新增受控豁免条目；版本 1.9 → 2.0、最后更新 2026-11-08。四个消费 skill（qualify / admit / tidy / discard）经既有指针自动生效，SKILL.md 零改动。
- `skills/and-feature-qualify/references/verify-standards.md`：受阻处置语义段补「人工代执行通道」小节（标注要求 + 两条 [禁止]）；版本 2.4 → 2.5。
- `skills/_shared/tests/`：不新增检查器（五门槛属语义判据，机械守卫只保结构与指针一致性）；现有守卫（check_norms / check_skill_contracts / check_skill_copy_sync / check_verification_pipeline / check_no_action_verbs）预期 0 错。
- `.opencode/skills/` 装配面副本：两份同步（check_skill_copy_sync 守卫）。
- 下游项目（myagent 等）：经 `and update` 分发后生效；myagent 本轮 qualify 的 5.2 验证动作（delete PG pod）即首个消费案例——其任务文本已预先记载动作与判定口径（门槛①在先满足）。
- 长期方向（不在本轮实施）：故障注入验证「测试即用例」化——由 `test --layer` 装配的 Job 以窄 RBAC 驱动，红线零改动；记入 design 备忘（D6）。
- 上游引用：细化链上游 = `AGENTS.md` §六（体系宪法：模态标记 / 规范准入）与 `AGENTS-deploy.md` §三 / §七（入口契约 / 就绪三态——本变更不改正文，豁免与其「[禁止] 消费方替入口拍板其 runtime 破坏性操作」的边界在门槛③划清：release 级对象仍在禁令面内）。愿景 / 架构层显式标注：规范体系自身变更，`docs/roadmap.md` / `docs/architecture/` 无命中主题，缺层不阻塞。
