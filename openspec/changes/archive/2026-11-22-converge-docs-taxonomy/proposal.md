# Proposal

## Why

`docs/` 的类型与落点目前三套分类并存：`norms/AGENTS-docs.md` §1.3 的文档类型、§1.8 层 2 的目录枚举、`docs/README.md` §2 自立的六类模型。结果是一批落点与规范枚举不符的存量：

- `docs/reference/` 不在 §1.8 层 2 枚举内（F-128），而规范自身又引用它；
- `docs/architecture/contracts/` 是接口契约投影，按 §1.2 不属架构类型（F-41）；
- `docs/technical/` 五篇平铺，未按 §1.7 落 `<topic>/`（F-41②）；
- `docs/user-guide/windows-nginx-frontdoor.md` 含主机名 / 内网 IP / 个人绝对路径，违反 §1.4 环境无关（F-41①）；
- `docs/charter.md` 缺读者 / 不覆盖（F-129①）；`skill-map` 4 处 fence 无语言标注（F-129②）；根 README 缺「特性」且含本地绝对路径（F-129③）；
- 契约权威已升到 evidence 2.2 / report 2.1，`docs/architecture/contracts/` 的投影未跟上。

A `adopt-ring-three-parts` 落定三部分后，docs 若继续按三套分类漂移，B / C 都会踩在不一致的地基上。本 change 一次收敛类型、落点、契约投影与根 README 结构。

## What Changes

- **`norms/AGENTS-docs.md`**：§1.2 的按有无目录清单加 `reference/`，并新增「契约类文档落 `docs/reference/contracts/`，不属架构枚举」一条；§1.8 层 2 目录枚举加 `reference`。
- **`docs/README.md`**：§2 保留六行类型（`check_docs.py` 依赖）并增「规范类型（§1.3）」列；§3 改名「阅读路径」并声明与 §1.8 四层正交；§4 目标树按新结构；§5 状态表改口径并增 `reference/contracts`；§6 增「类型模型不在本文维护」。
- **`docs/architecture/README.md`**：契约族从架构阅读顺序与目录树移除，改指 `../reference/contracts/`；边界段同步。
- **契约族迁移**：`docs/architecture/contracts/` → `docs/reference/contracts/`（9 文件，`git mv`）；页内相对链接按新深度重算。
- **technical topic 化**：`docs/technical/<name>.md` → `docs/technical/<name>/README.md`（5 文件，`git mv`）；页内与外部引用链接重算。
- **windows-nginx 迁出**：`docs/user-guide/windows-nginx-frontdoor.md` → `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`（主机运行证据；host 标签待补）。
- **存量文档欠账**：`charter` 补读者 / 不覆盖；`skill-map` 4 处 fence 标 `text`；`§6.3` 废弃行补「意图入口」缺口行（F-130）。
- **契约投影补齐**：`reference/contracts/evidence.md` 补 `fingerprint_scheme` 与四态指针；`report.md` 补 `check_report_schema` 执行点。
- **根 `README.md`**：重写为 简介 / 特性 / 工作方式 / 仓库内容 / 快速开始 / 文档导航 / 协作约定；`--repo` 改占位符；标题暂保留（身份与标题归 C `add-product-philosophy`）。
- **BREAKING**（对本仓文档读者）：契约族与 technical 文档路径变更，旧链接失效；旧路径由 git 历史保留。

## Capabilities

无（`skip_specs: true`）。本仓 openspec 不设 specs（`AGENTS.md` §六.9）；本 change 只改文档类型 / 落点 / 投影与 README，无 spec 级行为变化。

## Impact

- **改动面**：`norms/AGENTS-docs.md`（1 文件）；`docs/`（README、architecture/README、9 个契约页、5 个 technical 页、charter、skill-map）；根 `README.md`；`dev-notes/host/windows-frontdoor/` 新增 1 文件。
- **不触碰**：`skills/` 行为、`deploy/`、`openspec/` 机制、`docs/architecture/system-model.md` 与 `reference/` 其余查表页。
- **验证**：`check_docs.py .`、`check_norms.py .`、`test_check_docs.py`；`and-design-audit`（design 面）与 `and-norm-audit`（norms 改动）在收口侧实跑。
- **自举**：本 change 改 norms，按 `charter` §九 自举纪律走「旧基线检查 + 新规则检查 + 独立审计」；不改变任何 skill 行为契约。
