# Design: allow-verification-mutations

## Context

- 缺口实证：myagent qualify 轮（2026-11-08）change 任务 5.2「周期内持久化：删除 PG pod 后数据仍可读」。处置时发现三条通道全断：入口动词不覆盖故障注入（`up` / `rollback` / `reset` 的归零语义恰好销毁被验证对象）、AI 直连被 `safety-redlines.md` L17 禁止（L19 只豁免只读）、人工代执行无协议。
- 红线意图（L13 节标题）：写权按操作类型分域——runtime 归入口、机器供给归 and-machine-manage、git 归 skill；直连集群变更动作被禁是为了防「测试验证动作悄悄变成绕过入口的部署面操作」。
- 消费面结构：四个收口 / 看管 / 废弃 skill 经 `verification-pipeline.md` §10 表与各自标准指针共享 `safety-redlines.md`；其页脚自述为「安全红线单一权威」。

## Goals / Non-Goals

- **Goals**：五门槛豁免进入安全地板（单一权威文件单点修改）；人工代执行协议进入 verify-standards；现有守卫全绿；myagent 5.2 场景可依新条款合法执行。
- **Non-Goals**：不改 `AGENTS-deploy.md`（入口契约与机器域正文零改动）；不做「验证即用例」化改造（D6 记长期方向）；不给 admit / tidy / discard 补人工代执行节（YAGNI，命中时另立 change）。

## Decisions

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 豁免条款落 `safety-redlines.md` §二（L19 后），五门槛内联 | 目标机写权主题的单一权威在此文件（`verification-pipeline.md` 权威表已指认）；门槛与禁令同文件同段，读面完整 | 落 `AGENTS-deploy.md` §七——否决：跨主题（入口契约 vs skill 行为），且消费 skill 的指针不指向它 |
| D2 | 五门槛：依据在先 / 目标锚定 / 自愈可逆 / 探针取证 / 执行留痕 | 逐条对应红线立意：①防临时起意（审计前置）②防越环境写权（域收敛）③保不可逆动作禁令面（数据载体 / release 级仍禁）④证据可复核 ⑤与准出证据链对接 | 更宽豁免（任意验证动作直连）——否决：撕开绕过入口的口子；更窄（全交人工）——否决：自动化目标受损，myagent 实跑已证人肉不可持续 |
| D3 | 「自愈可逆」用控制器重建语义，不写死动作白名单 | 平台无关（k8s StatefulSet / Deployment 重建、compose restart 皆可表达）；白名单随载体演进腐化 | 动作白名单（如只许 delete pod）——否决：规范写死工具动词，且挡 compose 等其他载体 |
| D4 | 人工代执行落 `verify-standards.md`（qualify 随包） | 作者集判定（AGENTS.md §六.8 Q1）：当前仅验证场景消费（单一能力产出 → 规则随包） | 落共享块——否决：操作协议混进禁止面权威；admit / tidy / discard 暂无此需求 |
| D5 | 不新增机械检查器，复用现有守卫 | 五门槛是语义判据（AI 逐条判定 + 留痕）；机械检查器只能验文本存在性，假绿风险大于收益 | 新增 check_verification_mutations.py——否决：验不了「依据在先 / 自愈」语义 |
| D6 | 方案 B（验证即用例：`test --layer` 装配的 Job 以窄 RBAC 驱动故障注入）记长期方向，本轮不实施 | 工程量大（RBAC + 测试镜像 + 用例），当前缺口已被 D1 + D4 覆盖 | 本轮一并实施——否决：scope 膨胀，阻塞 myagent qualify 主线 |

## Risks / Trade-offs

- **豁免被滥用为「绕过入口的借口」**：门槛①要求动作预先记载于验证依据（临时起意不满足）；门槛③把 release 级对象挡在豁免外；L17 对非验证动作原样生效。滥用案例由准出 / 准入的 AI 判定环节拦截（报告留痕可复核）。
- **「自愈」误判**（把有状态对象当可重建）：门槛③点名数据载体本体与 release 级对象两道硬禁；剩余灰色地带回落人工代执行通道兜底。
- **标注纪律弱化**（人工代执行结果无人核对）：verify-standards 条文明确 AI 核对义务与标注要求（执行人 + 时间入证据）。

## Migration Plan

新增条款随红线文件即时生效；下游项目经 `and update` 分发新文本。无存量行为迁移——此前该类动作本就无法规执行通道（属「无通道」而非「有旧通道」）。

## Open Questions

- admit 的 master 集成验证是否同样需要人工代执行节——待首次命中再立 change（YAGNI，见 Non-Goals）。
