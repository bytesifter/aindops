# Design

## Context

动机见 `proposal.md` — Why。约束来自四类规范：

- `AGENTS-docs.md` §1.2 架构类型枚举（接口契约不属架构）、§1.4 文档环境无关、§1.7 `docs/technical/<topic>/`、§1.8 层 2 目录枚举与元数据；
- `AGENTS-skill.md` §三 fences / 元数据（skill-map 是 docs，不走该文件，但 fence 标注按 §1.4）；
- `docs/README.md` §6 项目文档纪律（元数据、单一模型、链接可达）；
- `check_docs.py` 的 `DOC_TYPES = (charter, architecture, technical, guide, reference, getting-started)` 与 `| **<type>** |` 行断言（硬约束）。

A `adopt-ring-three-parts` 已改 system-model / skill-map / loops / charter / docs/README / 根 README；本 change 在 A 之上做结构收敛，不改三部分语义。

## Goals / Non-Goals

**Goals:**

- 类型模型单一投影：`docs/README` 不再维护第二套分类，只做 norms 的投影；
- 关掉 F-128 / F-129 / F-130 / F-41 的文档落点与欠账项；
- 契约投影与权威对齐（evidence 2.2 / report 2.1）；
- 根 README 成为项目入口，而非目录清单。

**Non-Goals:**

- 不改任何 skill 行为、`deploy/`、`openspec/` 机制；
- 不重写 `system-model` / `reference/loops` / `objects` 的模型内容（A 已定三部分）；
- 不做产品身份 / 标题裁决（归 C）；
- 不动 `docs/reference/mode-matrix.md` 路径（F-146 的计数断言写死该路径）。

## Decisions

### D1 `docs/README` §2 保留六行，增「规范类型」列

- **决策**：六个 `| **<type>** |` 行原样保留（charter / architecture / technical / guide / reference / getting-started），新增「规范类型（`AGENTS-docs` §1.3）」列做映射；不删行、不改名。
- **理由**：`check_docs.py` 的 `DOC_TYPES` 与行断言写死六类；保留六行可让 checker 继续守护，分类权威指回 norms。
- **备选**：换成 norms 的六类（入门 / 概念 / 教程 / 参考 / 架构 / 宣传）→ 与 `DOC_TYPES` 冲突，需改 checker + test，扩大连带面；否决。

### D2 `reference` 纳入 §1.8 层 2

- **决策**：`AGENTS-docs` §1.2 按有无清单加 `reference/`；§1.8 层 2 枚举加 `reference`。
- **理由**：五篇查表文档已是自洽类型，规范自身也引用它（F-128）；补齐比迁移便宜，且不引入新目录语义。
- **备选**：并入 `technical/` 或拆散到各类型 → 查表页混入 how 文档，类型语义变糊；否决。

### D3 契约族迁 `docs/reference/contracts/`

- **决策**：9 文件 `git mv` 到 `docs/reference/contracts/`；`AGENTS-docs` §1.2 增「契约类文档落 `reference/contracts/`，不属架构枚举」；`architecture/README` 与全仓链接改路。
- **理由**：§1.2 明写接口契约不属架构；reference 是查表类型，契约正是查表（F-41）。
- **备选**：留在 architecture 并改规范允许 → 反规范扩面，且与「枚举外不属架构」冲突；否决。

### D4 technical topic 化

- **决策**：5 文件 `git mv` 为 `docs/technical/<name>/README.md`；页内相对链接 +1 层，外部引用同步。
- **理由**：§1.7 硬规则；F-41② 直接关闭。
- **备选**：规范放宽允许平铺 → 与 §1.7 冲突且降低可扩展性；否决。

### D5 windows-nginx 迁 host 证据

- **决策**：文件迁 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`，并从 `docs/README` 清单与树移除。
- **理由**：内容是某台 Windows 主机的特定配置（主机名 / 内网 IP / 个人路径），不属产品文档；`dev-notes/host/` 承载主机运行证据。
- **备选**：改占位符留在 user-guide → 失去可执行性且仍占产品文档位；否决。**待办**：`windows-frontdoor` 是 host 标签不是主机名，收敛为实际 `<hostname>` 待定。

### D6 根 README 重写，标题暂留

- **决策**：重写为 简介 / 特性 / 工作方式 / 仓库内容 / 快速开始 / 文档导航 / 协作约定；`--repo <本仓库>` 占位符；标题与身份句保留现状，归 C 裁决。
- **理由**：README 是项目入口（§1.1 要求简介 / 特性 / 快速开始）；F-129③ 欠「特性」与绝对路径。
- **备选**：标题现在就改「可判定的产研活动闭环」→ 身份裁决未定，且 C 会重写该段；否决（避免两次改写）。

### D7 `mode-matrix` 路径不动

- **决策**：不迁、不改名；`docs/README` 仍指 `reference/mode-matrix.md`。
- **理由**：`check_norms.py` 的 skill 计数断言写死该路径与「N 个 `and-*` skill」措辞（F-146）；迁移会假红。
- **备选**：顺手迁到新 reference 结构 → 触发断言，连带改 checker；不在本 change。

### D8 契约投影补齐用指针

- **决策**：`evidence.md` §4 补 `fingerprint_scheme` 行 + 四态指针；`report.md` 补 `check_report_schema` 执行点指针；不复述契约正文。
- **理由**：权威 v2.2 / v2.1 已变，docs 投影落后；投影只加字段 / 指针，正文仍指 `_shared/references/`。
- **备选**：整页重写 → 复述正文，违反单一权威；否决。

## Risks / Trade-offs

- [迁移链接断] → `git mv` 保留历史；全仓 live docs 的 `architecture/contracts` 与 `technical/*.md` 引用逐条改；`check_docs.py` 抓不可达链接。
- [`check_docs` 六类断言] → D1 保留六行；新增 concepts 行不在本 change（C 处理）。
- [`check_norms` 计数断言] → D7 不动 mode-matrix；norms 只加 reference 枚举，不新增 skill。
- [windows-nginx 主机标签不实] → 目标目录用 host 标签并在文件头注明「host 标签待定」；不阻断，记 follow-up。
- [norms 改动触发自举审计] → 收口侧实跑 `and-norm-audit`；本 change 不改变规则语义，只增落点枚举。

## Migration Plan

- 所有移动用 `git mv`（历史可追溯）；移动后立即改全仓链接。
- 顺序：norms 声明先行 → docs/README 结构 → 契约迁移 → technical 迁移 → 存量欠账 → 根 README → 检查器回归。
- 回滚 = revert 本 change 的提交；无数据 / 机器副作用。
