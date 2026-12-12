# Design：harden-audit-capability

## Context

15 项问题清单与实证见 proposal.md（#12「trigger_load 输出带 BOM」已经字节级证伪——脚本 stdout 首字节为 `{\r\n`，BOM 系 pwsh 管道编码伪影，**撤下不修**）。约束：全部修复落规范正文 / checker / 引擎 / 编排标准（无独立技术方案篇）；C7 白名单内容属人裁（本 change 只产建议稿 + 确认任务）；引擎改动必须过既有 11 项单测 + 新增用例。

## Goals / Non-Goals

**Goals:**

- 规范自洽：§3.1/§3.2 承认树词族坐标；§2.1 三处判据细化（映射条件目标 / BC1 分界 / 占位闭集③）
- check_norms 锚归属可信（双候选兜底）→ F-210 死锚显形并修复
- tree_view 引擎二轮：白名单消费、C5 降噪、五源闭集兑现、C3 对拍段、偏离对拍
- 流程闭环：rollup 细化、悬空提醒、复审机械预检、增量选格档

**Non-Goals:**

- 台账修复五件（F-205 / F-206 / F-211 / D-53 台账行本体 + C6 口径）——泳道派发
- C9（blocked_by=F-206 不变）；语义判定自动化（重叠/偏离判定仍语义格）

## Decisions

### D1 单 change 打包 + 分支复用

15 项同属「审计能力面」，单主题单 change（先例：add-project-audit-system 的体量）。沿用 `feature/iterate-audit-capability` 分支（`AGENTS-workbench.md` §六：分支与 change 无绑定，一条分支承载 0..N 个 change）——不新建树；迭代页脚 change 清单在 qualify 前扩为两项。备选（每包一 change）否决：人裁、引擎、checker 的验证互为输入（白名单→引擎→实跑降噪），拆开徒增 admit 轮次。

### D2 C7 白名单建议稿（人裁确认制 → 2026-12-12 裁决推迟）

机械豁免只给**孤立**（结构性质确定性高）；候选对池不机械豁免，语义格判定时引本清单为参照。建议稿（人裁可逐条修订）：

> **裁决记录（2026-12-12）**：用户裁定四组候选为引擎标定数据、非缺陷——白名单落库**推迟**，留待后议（触发 = 噪音税再议）。任务 3.1/3.2 转 follow-up；引擎白名单消费实现为机制就绪（段缺省 = 无豁免现状行为）。

```yaml
whitelist:
  orphan_categories:
    - { pattern: "cli/templates/**", reason: "分发模板唯一根，随 CLI 发版渲染，仓内无引用是设计使然" }
    - { pattern: "skills/_shared/templates/**", reason: "skill 产物/报告模板唯一根，AI 运行时装载非链接引用" }
    - { pattern: "skills/_shared/references/**", reason: "核心契约同名快照（sync_core_snapshot 生成件）" }
baseline:
  date: "2026-12-10"   # BC1 存量分界：归档早于分界的叶缺默认记历史债段（点名复核例外）
```

映射行条件目标语义（入 §2.1）：`AGENTS-docs-flow.md` §二 规则说明已定义「目标不存在时文档任务应包含创建」——映射行目标缺失 = 候选而非断层，语义格按「权威面声称存在而缺失」收紧；占位模式行（含 `<`）不判定。

### D3 check_norms 锚归属双候选兜底

`check_anchor_resolves` 的候选集改为：同句最近 .md 引用 + **本文件** + 根 AGENTS.md（现状缺本文件）；任一候选含锚即通过；报错信息列全部候选（「§x 在 <最近.md> 与本文件均不存在」）。收益：§2.1 式裸自指不再误报 README.md；F-210 死锚（同句无 .md → 本文件兜底）**显形为 error**——联动任务 2.2 修文本后守卫转绿。加单测覆盖三种锚形态。

### D4 C3 解阻形态：checker_map 前向对拍

check_norms `CHECKS` 表自述（checker id ↔ 依据条款）由 tree_view 新增 `checker_map` 段提取对拍：每条 checker 的依据锚可达、依据条款在场。反向（条款 → checker 覆盖矩阵）为语义格辅助，不机械穷举。C3 断言改写为该前向形态，状态改「就绪」。

### D5 skill-map 源提取

skill-map §3/§4 表格行内 `aind-<name>` token 提取为成员集，与 `skills/aind-*` 目录互检（第五源兑现）。远期占位（§4 标注「未实现」）不计入实存对拍——与 skill-map 自身口径一致。

### D6 占位闭集③细化

retired-names 豁免从「节点路径出现在文本中」改为「节点所属 skill 基名 ∈ `old` 键集合」（按 `old:` 行解析）——`aind-project-audit` 是 new 值不再误豁免。

### D7 偏离 V1：快照对拍出候选

`tree_view.py --baseline <上轮快照 json>`：节点增删、入度漂移超阈值、候选对池变化 → 偏离候选段。只出候选不判定（§2.1 偏离词族「语义格判定」不变）。基线 = `verify-apply.md` 同目录 tree-view.json（已落盘）。

### D8 流程三项编排

- rollup 细化（run-standards §四）：候选格首跑未跑 → `未验证`；半沉淀格 → `已沉淀` 且注明语义面复审保留。
- 悬空提醒（SKILL.md 义务 + run-standards §五）：报告产出步骤 [必须] 比对上轮待登记清单 ↔ 台账登记行，悬空项写入本轮「上轮清单悬空」小节（先例：2026.12.11 全量轮对 F-211 的重申）。
- 复审机械预检（run-standards 复审规则段）：复审 [必须] 先机械预检（关闭依据 commit 可达 / 归档目录在场），通过后方入语义核对。
- 增量选格档（run-standards §一）：`增量档 = 台账挂账行所属格子 ∪ 窗口 diff 触碰面格子`，与点名 / 全量并列为第三选格形态。

## Risks / Trade-offs

- [人裁会阻塞（用户不在场）] → 任务 3.1 为人机协作任务：AI 呈现材料与建议稿，人逐类确认/修订；未裁决则白名单段不落库、引擎白名单消费任务顺延（4.x 标注依赖）。
- [check_norms 改动影响全仓扫描] → 锚归属仅放宽判定（加候选不减候选），既有全绿状态不变；加三形态单测回归。
- [白名单过宽漏报] → 豁免逐类带 reason 入取值面（可复议）；语义格仍见全量候选对池（不作机械豁免）。
- [偏离对拍依赖报告附录规范落盘] → 报告义务已入本轮 run-standards 修订；缺基线时记 degraded。

## Migration Plan

单 change 单回滚单元（规范 + checker + 引擎 + 取值面同 revert）。落地序列：规范先行（判据入文）→ checker（锚归属 + F-210 文本）→ 白名单人裁落库 → 引擎二轮（TDD）→ 编排 → 全套守卫 + 实跑二轮（孤立降噪数字 + 偏离对拍首跑）。收口后下轮审计复审清单：#1 自洽验证、C3 首跑、降噪验证。

## Open Questions

- skill-map §3 表格行格式以实现时勘察为准（D5 提取正则可能需按实际列调整）——不影响任务拆分。
