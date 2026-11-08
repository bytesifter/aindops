# 迭代技术方案：allow-verification-mutations

- 分支：feature/allow-verification-mutations
- 批次：2026.11

## 背景与约束

- 红线立意不可动：写权按操作类型分域收敛（runtime 归入口 `deploy/deploy.sh`、机器供给归 `and-machine-manage`、git 归 skill）+ 动作可审计；L16 / L17 / L18 / L20 原文保留。
- 消费面结构：四个收口 / 看管 / 废弃 skill 经指针共享 `safety-redlines.md`；`verification-pipeline.md` 权威表把「不可逆动作 / 目标机写权」指认给该文件。
- 缺口实证：myagent 准出 5.2（删 PG pod 验持久化）——入口动词不覆盖故障注入（`up` / `rollback` / `reset` 的归零语义恰好销毁被验证对象）、直连被 L17 禁、人工无协议。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 豁免条款落 `safety-redlines.md` §二（L19 后），五门槛内联 | 目标机写权主题的单一权威在此；门槛与禁令同文件同段，读面完整 | 落 `AGENTS-deploy.md` §七——否决：跨主题且消费 skill 指针不指向它 |
| D2 | 「自愈可逆」用控制器重建语义，不写死动作白名单 | 平台无关（k8s StatefulSet / Deployment、compose restart 皆可表达） | 动作白名单（只许 delete pod）——否决：规范写死工具动词、挡其他载体，违反默认值分离精神 |
| D3 | 人工代执行落 `verify-standards.md`（qualify 随包） | 作者集判定：当前仅验证场景消费（单一能力产出 → 规则随包，AGENTS.md §六.8 Q1） | 落共享块——否决：操作协议混进禁止面权威；admit / tidy / discard 暂无此需求 |
| D4 | 不新增机械检查器，复用现有守卫 | 五门槛是语义判据（AI 逐条判定 + 留痕）；机械检查器只能验文本存在性，假绿风险大于收益 | 新增检查器——否决 |
| D5 | 方案 B（验证即用例：`test --layer` 装配的 Job 以窄 RBAC 驱动故障注入）记长期方向不实施 | 工程量大（RBAC + 测试镜像 + 用例），当前缺口已被 D1 + D3 覆盖 | 本轮实施——否决：scope 膨胀阻塞 myagent qualify 主线 |

## 关键取舍

- 放弃「全量豁免验证类动作」：换取红线立意保全（门槛③把数据载体本体 / release 级对象挡在豁免外）；代价是五门槛判定需 AI 逐条留痕。
- 放弃本轮把 admit / tidy / discard 的人工代执行节一并落地：换取最小改动面；代价是其他 skill 首次命中时需另立 change（YAGNI）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent | 经 `and update` 分发后按新豁免执行 5.2（与 requirements.md 同名节口径一致） | 否 | 无 |
