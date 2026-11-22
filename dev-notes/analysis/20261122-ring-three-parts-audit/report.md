# 设计文档体系审计（ring 三部分 · 指定文档）

## 报告说明

- **触发**：`adopt-ring-three-parts` 的 apply 任务 4.3；审计对象为**指定文档** `docs/architecture/system-model.md` 与 `docs/charter.md`。
- **方式**：`and-design-audit` 三关（位置 / 结构 / 内容）；模型从 `norms/AGENTS-docs.md` 运行时抽取，每条必引规范依据。
- **边界**：未审计全量 `docs/`；契约族落点、`reference/` 类型、业务 / 数据架构缺位属 B `converge-docs-taxonomy` 裁决范围，本报告只记事实。
- **只读**：本报告不改文档、不改规范。

## 抽取的文档模型（指定文档）

| 文档 | 类型 | 落点（规范依据） | 结构 / 内容（规范依据） |
|---|---|---|---|
| `docs/architecture/system-model.md` | 架构文档·应用 | `docs/architecture/`（`AGENTS-docs.md` §1.2 架构文档类型枚举、§1.8 层 2 architecture） | 应用类覆盖系统组件 / 模块 / 组合根（§1.2）；格式见 §1.4 |
| `docs/charter.md` | charter | `docs/charter.md`（`AGENTS-docs.md` §1.8 层 2 charter） | 规范未定义 charter 的结构 / 内容条款；内容以文档自述 why / what / status 为准 |

## 文档审计报告

| 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|---|---|---|---|---|---|
| 位置 | `docs/architecture/system-model.md` | 通过 | `AGENTS-docs.md` §1.2 架构类型枚举 / §1.8 层 2 | 落 `docs/architecture/`，系统模型属应用架构 | — |
| 结构 | `docs/architecture/system-model.md` | 通过 | `AGENTS-docs.md` §1.4 格式要点 | 含定位 / 读者 / 不覆盖；标题层级连续；两处 fence 标 `text` | — |
| 内容 | `docs/architecture/system-model.md` | 通过 | `AGENTS-docs.md` §1.2 应用类「系统组件、模块、编排、组合根」 | 五环、对象登记、6 权限、环间接口、扩展缝、环三部分齐；无 SHALL / MUST、无 `---` 分割线 | — |
| 位置 | `docs/charter.md` | 通过 | `AGENTS-docs.md` §1.8 层 2 charter | 落 `docs/charter.md` | — |
| 结构 | `docs/charter.md` | 通过（规范未给结构条款） | `AGENTS-docs.md` §1.8 层 2（仅落点枚举） | 规范未定义 charter 结构；项目文档纪律 `docs/README.md` §6 要求定位 / 读者 / 不覆盖，charter 缺读者 / 不覆盖 | 按 `docs/README.md` §6 必须补读者 / 不覆盖（B 待办，不阻断本 change） |
| 内容 | `docs/charter.md` | 通过 | `AGENTS-docs.md` §1.8 层 2；内容以文档自述为准 | 产品身份、五环、权限、按环现状、范围齐 | — |

**结论**：指定两文档在 norms 模型下 6/6 通过；无规范冲突 / 空缺命中（门禁未触发）。`charter` 缺读者 / 不覆盖属**项目文档纪律**欠账（`docs/README.md` §6），非 norms finding，交 B 处理。

## 存量 finding 收口

| finding | 来源 | 处置 | 去向 |
|---|---|---|---|
| 机制载体词汇超出 §2 载体集合（entry / 引擎 / 台账 / 声明面自称「载体」） | 准入内容面审计 `dev-notes/governance/20261121-104500/report.md:215` | **已修**：§3 列名改「承载形态」，并声明「载体」只指 §2 的 skill / entry / CLI | 随本 change 收口报告记「已修」；台账补登与否由 C / master 侧裁决 |
| 「两部分缺一，环不闭环」构成第二套闭环判据 | 同上 | **已修**：§3 导语改「三部分是负责 / 门 / 证据的载体展开，闭环仍按 charter §五」；charter §五 补唯一判据句、§九 对齐 | 同上 |

两份 finding 当时报告称「台账登记」，但 `dev-notes/issues.md` 未检出对应行；本 change 不静默丢，交 qualify 的「实施发现 + 待登记清单」与 master 侧裁决。

**最后更新**：2026-11-22
**版本**：1.3.0
