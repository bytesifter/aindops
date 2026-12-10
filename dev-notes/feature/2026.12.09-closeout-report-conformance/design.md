# 迭代技术方案：closeout-report-conformance

- 分支：feature/closeout-report-conformance
- 批次：2026.12.09

## 背景与约束

- 两条工作线共用同一批触碰面：报告校验器 `check_report_schema.py`、报告正文骨架 `skills/_shared/templates/qualify-report.md`、准出调用点 `verify-standards.md`；执行载体 `deploy/deploy.sh` 与声明面 `deploy/project.yaml`。
- 项目不设 specs（根 `AGENTS.md` §六.9），change 工件为 proposal + design + tasks（`.openspec.yaml` 的 `skip_specs: true`）。
- 冻结口径：报告归档后 [禁止] 回改（`norms/core/report-contract.md` §五/§七），更正走 T2 追加；迭代三件套无冻结明文，但「计划与实际偏离」回改会抹掉事实记录。
- 本仓在途并行批次：`checker-consistency`（F-146 改 `check_norms.py`、F-177 改 `check_report_schema.py` 模板骨架 ↔ schema 表头对比）；本迭代与其在 `check_report_schema.py` 上共用文件，需按函数区机械解。
- 既有红：`check_skill_contracts` 在 master 上 `rc=1`（2 处退役词 `roadmap` 的命名史注记，`3657e8bb` 引入、未登记台账），阻塞「声明即硬门禁」的六检查器落位。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 合并为两个 change：`closeout-report-conformance`（报告面）+ `bind-evidence-root-to-plan`（证据面） | 每条线的改动都集中在一份校验器 / 一份入口脚本，按面收拢省两套工件 | 按台账拟立名拆 5 个 change → 否决：F-45/F-06 同 change、F-166 与 F-06 同校验器、F-167/F-168 同 deploy.sh，拆开只是复制工件 |
| D2 | 报告断言集中在新函数 `check_report_body()`，仅接 `--report` 分支 | 模板骨架模式与真实报告模式判据对象不同；`check()` 是通用比对核 | 塞进 `check()` → 否决：污染 schema↔骨架比对语义 |
| D3 | 计数对拍用固定语法（C 形态），不新增节 | 历史报告本就写 `unit/andops 29 pass`；固定事实写法零模板结构变更 | 新增「证据面计数」必填节 → 否决：模板 + schema + 存量三面联动；纯正则不约束写法 → 否决：不写就漏检 |
| D4 | 六检查器走既有 `static_checks` 通道 | 证据自带代码指纹、门禁四态可判、与测试层分工（`AGENTS-test-flow.md` §2.4）一致 | 扩 `systest/summary.json` → 否决：造第二套检查器口径、污染 counts 五桶；新增报告类型 → 否决：超主题 |
| D5 | 既有红按 A1 改写注记指到 `retired-names.yaml` | 保住守卫强度（整词扫描面不变）；台账本就是旧名唯一合法落点 | `allow` + reason → 否决：文件级开口会关掉整份 glossary 检测；守卫加「反引号提及豁免」→ 否决：弱化守卫且属另一主题 |
| D6 | e2e 补 `timing` + `steps`，不新增日志类原始件 | `steps` 是机器读面、可复算；runs 留档闭集已确立「仅机器可消费原始件」 | 落原始日志 → 否决：零消费者，违反证据面闭集 |
| D7 | 冻结文档两分法：内部矛盾就地改 + 注记；计划与实际偏离只加注记 | 前者是笔误（修复不改变事实）；后者回改会抹掉「当时怎么计划的」 | 一律就地改 → 否决：改写历史；一律只注记 → 否决：F-45 的表格会长期自相矛盾 |
| D8 | F-170 只做复核销账，不建 change | 归档 change `2026-11-28-diagnose-cli-runner-spawn-flaky` 已交付全部修复 | 重做 → 否决：与已归档交付重复，且会翻新指纹使旧证据失效 |

## 关键取舍

- **工件数量换台账口径**：收拢为两个 change 后，F-166 / F-167 / F-168 三行派发时记的拟立名不会逐字兑现，关闭时按实际 change 名写入。承接三段不变，`dispatch-plan` 的在途派生按承接走，影响限于状态列文字。
- **判据强度换灵活性**：固定计数语法与 profile 闭集会让写作摩擦上升，换来的是可机械对拍；新增档位 / token 必须同批改校验器与模板（有意摩擦）。
- **门禁前置换全局影响**：六检查器声明后所有在途 worktree 继承硬门禁；换来的是「检查器红不再靠 apply 期人工自查」。
- **放弃「重跑历史」**：存量报告与存量 e2e 证据不回改、不重跑；新判据从本轮起生效。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 使用 AINDops 的下游项目 | 准出报告须满足新增体例断言与固定证据行语法 | 是（随 `aind update` 生效） | 无（随分发生效） |
| 使用 AINDops 的下游项目 | 迭代 `test-plan.md` 的通过标准须以证据根判据陈述 | 是（规范新增义务） | 无（随规范分发生效） |
