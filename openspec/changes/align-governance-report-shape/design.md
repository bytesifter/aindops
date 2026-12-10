# Design

## Context

- `skills/_shared/templates/reports/governance.md`（schema，v2.0 / 2026-11-13）：必填 8 节扁平；三张表含「尖端 SHA」列；`source_template` 指骨架。
- `skills/_shared/templates/governance-report.md`（骨架）：14 个 H2 + 8 个 H3；三张交接表在文内明文标注「**契约小节**（`aind-feature-discard` 候选来源）…[禁止] 随人读层重排改名或改列语义」。
- 校验器：`check()` 将 schema 的表列名列表与骨架**整表列名列表**精确比对（不是按首列），必填节做顺序强校验；`sections（可选…` 段仅登记、不校验（`parse_schema` `:74-79`）。
- `report-contract.md` §五：`overview-then-result` 报告「结果节非空是完成前置」；完成前须跑 `check_report_schema --type governance --report <本报告>`。
- 现状：`--type governance` 稳定 11 条（7 节缺失 + 1 顺序 + 3 表列名不符）；骨架无 `## 结果` 节。

## Goals / Non-Goals

**Goals:**

- 模板模式 `rc=0`，且不再因骨架增节复发。
- 三张交接表的名称与列语义稳定为机械契约。
- 骨架具备 `## 结果` 节，满足 `report-contract.md` §五。

**Non-Goals:**

- 治理报告与 integration 报告的类型 / 落点分离（`dev-notes/governance/` 混放另立）。
- 冻结历史报告回改；报告渲染器 / 正文生成器。

## Decisions

**D1 权威 = 现行骨架，schema 重写为交接契约。**

- 理由：候选表含会话对象（`ses_…`，无 SHA），schema 的「尖端 SHA」列对会话行**不可填**；骨架三小节已自带「契约小节 + [禁止] 改列语义」标注，是现行契约声明位。
- 备选：schema 权威（压回 8 节，砍掉 5 轮演进出的长尾节）；誊写式对齐（schema 变骨架影子，下轮增节复发）。

**D2 必填收敛为 6 节，长尾节转可选。**

- 必填（按骨架实际顺序）：要点 / 总览 / 候选对象（未合并）/ 派生残留（无主）/ 已合并载体残留（无主）/ 结果。
- 可选：残区 / 目标机分支残留 / 已归档会话 / 幽灵会话 / 目标机游离工作树 / stash 残留 / 生命周期对象清单 / 体积预算 / 动作结果。
- 理由：必填只保留「人读结论 + 交接面」；长尾节每轮 tidy 都可能增删，是漂移源。
- 备选：保留 8 节必填——会迫使骨架改名 / 合并，与 D1 冲突。

**D3 `## 结果` 补在骨架「动作结果（证据）」之后、「填写规则」之前。**

- 理由：满足 `overview-then-result` 的完成前置；不放在文末是为了让「动作结果 + 结论」相邻可读。
- 备选：把「动作结果（证据）」改名 `结果`——否决：动作台账与结论语义不同，改名丢信息。

**D4 校验口径：模板模式只校活跃骨架；`--report` 只对活跃面新报告。**

- 冻结报告不回改、也不进模板模式（模板模式本就不扫历史报告），故无需新增 `--archive` 参数。
- 备选：给 checker 加冻结目录豁免参数——否决：增加参数面却无消费场景。

## Risks / Trade-offs

- [必填顺序脆弱] → required 顺序与骨架实际顺序一致，并由模板结构测试守卫。
- [节名归一歧义] → `_norm` 会去括号：`总览（一行一会话）` 归一为 `总览`，schema 写归一后同名；新增括号修饰时须确认归一后唯一。
- [三表首列都是「对象」] → 匹配按整表列名列表，不同列组合可区分，无歧义。
- [删长尾节必填会降低体例约束] → 长尾节由 `aind-env-tidy` 内部标准（`governance-standards.md`）约束，不靠 schema 强推。

## Migration Plan

1) 重写 schema（2.0 → 2.1）；2) 骨架补 `## 结果` + 版本记录；3) 更新模板结构测试；4) `check_report_schema --type governance` `rc=0` 验收。
回滚：两份模板文件单笔 revert；schema 与骨架需成对回退。
