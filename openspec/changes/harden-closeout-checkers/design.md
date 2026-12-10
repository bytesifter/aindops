# Design

## Context

两个检查器都在收口套件里被调用：`check_report_schema.py` 校验报告体例（模板骨架与真实报告两态），`check_lifecycle_object_list.py` 校验 C 实例对 A / B 表的引用闭包。前者把 qualify 专有体例硬编码进 `check_report_body` 且对全部 `--type` 生效；后者按 B 表动作闭集做精确匹配，没有给「冻结快照里的历史动作名」留解析通道。两者的共同根因：**规则强度按「当前定义」施加，但没有区分「当前实例」与「历史冻结实例 / 其他报告类型」。**

约束：

- 契约 §4.3 明定归档后的 C 实例是冻结快照，[禁止] 回改——因此不能靠改 `lifecycle.json` 消红。
- 报告 schema 的节 / 表声明在 `skills/_shared/templates/reports/<type>.md`，是既有单源；检查器应消费该声明而不是另建类型名单。
- 本 change 不新增报告类型、不改报告 schema、不改 C 对象 / 动作定义。

## Goals / Non-Goals

**Goals:**

- 非 qualify 报告体例校验只做通用断言（头部档位、必填节齐备 / 唯一、节结构），不再套用「验证闭环步骤」「要点证据行」。
- qualify 报告的体例断言强度不降（现有 11 行步骤表、结局三态、步骤 4 CRITICAL 数、要点证据语法全部保留）。
- 冻结 C 实例的终态行可用 B 表历史动作名（首例 `recycle` → `reclaim`）解析；新写实例 / 非终态行仍按闭集判红。
- 真实素材回归：integration 报告与全仓 lifecycle 全查均为 rc=0；qualify 正负样例与既有单测全绿。

**Non-Goals:**

- 不修 integration 报告本身，不改任何历史报告 / 历史 `lifecycle.json`。
- 不为其他报告类型新增体例规则；未来若某类型需要步骤表，由该 schema 先声明、检查器再按声明生效。
- 不重命名 B 表动作，不在 `retired-names.yaml` 增条目（动作别名不是规范术语）。

## Decisions

### D1 报告体例按 schema 声明与报告类型分派

`check_report_body` 增加 `report_type` 入参，并只保留通用断言（D2 头部档位、D3 必填节唯一）；专项断言按下列条件生效：

- 「验证闭环步骤」表断言：仅当 `schema["required"]` 含该节标题时执行（当前只有 `qualify.md` 声明）。
- 要点区 `- 证据：` 行断言：仅当 `report_type == "qualify"` 时执行。理由：该行语法（`unit/<unit> <n> pass` 等）是 qualify 验证闭环的产物语法，其他报告没有对应证据面；schema 目前没有承载该语法的声明位，先按类型收紧，未来需要时再上移为 schema 声明。

调用点 `main()` 把 `type_name` 传入。这样 integration / governance / audit / discard / machine / readiness / test 类型都不会再触发 qualify 体例断言。

**备选**：在每份 schema 增加 `body_rules` 机器块（如 `steps-table` / `evidence-line`），检查器完全由声明驱动。放弃原因：本 change 只需修「错配」，新增 schema 声明位会扩大改动面（8 份 schema + 解析器），留待确有第二类型需要体例断言时再立。

### D2 生命周期历史动作名按「终态 + 显式别名表」解析

`check_lifecycle_object_list.py` 增 `ACTION_ALIASES = {"recycle": "reclaim"}` 与终态集合 `FROZEN_STATES = {"reclaimed", "deleted", "archived", "kept", "not_applicable"}`：

- `last_action` / `next_action` 不在 B 表时，若值命中别名表且该行 `state ∈ FROZEN_STATES`，按别名归一后通过（不报 finding）。
- 值不在别名表、或行非终态，仍按既有规则报红。
- 别名表首项 `recycle → reclaim` 来自 2026-11.30 历史实例（`k8s-ns`，`state=reclaimed`）；后续新增别名 [必须] 附历史实例证据与契约注记。

**备选 A**：按路径白名单跳过整个实例文件。放弃原因：白名单是第二份「冻结实例清单」，与 §六.5 默认值单源相悖，且会连带跳过对象类型 / 状态闭集等真正该查的面。
**备选 B**：终态行跳过全部动作闭包校验。放弃原因：过宽，终态行写错对象类型 / 状态仍应判红。
**备选 C**：回改历史 `lifecycle.json`。违反契约 §4.3 冻结红线，直接排除。

### D3 契约补注「冻结面按别名解析」

在核心层权威 `norms/core/lifecycle-object-contract.md` §4.3「归档后的 C 实例是冻结快照」条下补一句：冻结实例的 `last_action` / `next_action` 可含 B 表历史名，按检查器别名表归一后视为合法；别名表只收有历史实例证据的映射，[禁止] 用于新写实例。`skills/_shared/references/` 同名文件是生成快照（[禁止] 手改），经 `sync_core_snapshot.py` 再生；`.dsh/` 镜像经 `local_copy_sync.py` 同步。理由：让「契约禁止回改」与「checker 要求闭集」不再两说并存，避免下一轮重复裁决。

## Risks / Trade-offs

- **别名掩盖新错误**：别名表只含 `recycle` 一个历史名，且仅终态行生效；新增实例若误用 `recycle` 仍会因 state 非终态判红。风险可控；契约注记要求新增别名附证据。
- **qualify 强度回退**：把证据行断言收窄到 `report_type == "qualify"`，若未来有类型复用该语法会漏检；以 Non-Goals 明确记录，届时由 schema 声明驱动补齐。
- **测试依赖真实报告**：回归用例引用 `dev-notes/governance/20261210-094842/report.md` 会随历史报告迁移失效；单测主体用合成文本，真实素材只作为一次性手工回归，不写进断言。
