# 迭代需求：docs-restructure

- 批次：2026.11.22

## 需求清单

- R-1 环三部分：`system-model` §2 / §3 由两部分改三部分（调用面 / 执行面 / 判据面），删除「两部分缺一，环不闭环」，补模型边界与「载体」术语归位；`skill-map` 新增 §7 判据层清单。
- R-2 文档类型收敛：`AGENTS-docs` §1.2 / §1.8 纳入 `reference/` 并明确契约类文档落 `reference/contracts/`；`docs/README` 改类型投影表；契约族从 `architecture/` 迁 `reference/`；`technical/` 改 `<topic>/README.md`；windows 手册迁 host 证据。
- R-3 契约投影补齐：`evidence.md` 补 `fingerprint_scheme` 与指纹四态指针；`report.md` 补 `check_report_schema` 执行点。
- R-4 存量欠账：`charter` 补读者 / 不覆盖；`skill-map` 4 处 fence 标 `text`；§6.3 补「意图入口 (缺)」。
- R-5 产品理念与身份：新增 `docs/concepts/product-philosophy/README.md`（坐标会换、判据不变）；根 README 标题改「可判定的产研活动闭环」；CLI 两处旧身份文案清理。
- R-6 收口验证：`check_docs` / `check_norms` / `test_check_docs` 全绿；unit（andops / cli）与 static 取证；design / norm 内容面审计留痕。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 模型声明是其余投影的前提 |
| R-2 | P1 | docs 类型 / 落点收敛，涉及规范与迁移 |
| R-3 | P2 | 投影补齐，事实性同步 |
| R-4 | P2 | 存量欠账，不改变行为 |
| R-5 | P1 | 产品身份与理念定稿，影响入口文案 |
| R-6 | P2 | 收口验证，由流程产出 |

## 判据摘要

- R-1：`system-model` 内「两个部分」零命中、「三部分」可检索；`skill-map` §7 三已建环各一行。
- R-2：`AGENTS-docs` 层 2 含 `reference`；`docs/reference/contracts/` 9 文件存在；5 个 `technical/<topic>/README.md` 存在；`docs/` 无 windows 手册。
- R-3：`evidence.md` 含 `fingerprint_scheme`；`report.md` 含 `check_report_schema`。
- R-4：`charter` §一 含读者 / 不覆盖；`skill-map` 裸 fence 零；§6.3 两行「回收动词 / 意图入口」。
- R-5：概念文档含 `真值锚：精确端` 与五条不变量；README H1 为新标题；`cli/` 检索旧身份标签零命中。
- R-6：三条检查 rc=0；unit 两单位 summary `pass` 且指纹一致；static `pass`。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

**最后更新**：2026-11-22
**版本**：0.1
