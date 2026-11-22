# Proposal

## Why

1.3 的环模型只声明了**两部分**：skill 部分（调用面）与机制部分（执行面）。规范与契约——规则、判据、证据形状——在环外，靠各 skill 的指针零散引用。后果是环说不清「凭什么算对、证据长什么样、门为什么可判定」。

上一轮「拆两部分」的准入内容面审计已确证两点：机制载体词汇超出同文 §2 载体集合；「两部分缺一，环不闭环」构成第二套闭环判据（`dev-notes/governance/20261121-104500/report.md:215`）。该 finding 仍未入台账。本轮 docs 重构在途，先把模型补成三部分，B / C 才能在其上做结构投影与理念叙事。

## What Changes

- **docs/architecture/system-model.md**：§2 注记改「环的三个部分」；§3 表由 2 行扩为 3 行（skill / 机制 / 判据）；判据部分只放规范与契约指针，`承载形态` 列替代超出 §2 的「载体」用法；删除「两部分缺一，环不闭环」，改为「三部分是八项判据中负责 / 门 / 证据的载体展开，闭环仍按 charter §五」；末段补模型边界——三部分不外推到对象登记、6 权限、环间接口、扩展缝、分发载体与台账。
- **docs/reference/skill-map.md**：§1 定位扩为「skill 层 + 机制层 + 判据层」；§6 导语由两部分改三部分；新增 §7 判据层清单（三已建环 × 规范指针 / 契约指针），判据层不并入 skill 计数。
- **docs/reference/loops.md**：§1 加一条「载体结构见 system-model §3」的指针；八字段契约不动。
- **docs/charter.md**：§五 补一句「三部分载体是负责 / 门 / 证据的展开，不另立闭环判据」；§九 闭环红线措辞对齐。
- **docs/README.md**：§6 单一模型清单补「环三部分」。
- **README.md**：首段「两部分」改「三部分」；整篇重写归 B。
- **BREAKING**（对本仓文档读者）：`环的两个部分` 表述退役，旧表述由 git 历史保留；不并存两套活文档。

## Capabilities

无（`skip_specs: true`）。本仓 openspec 不设 specs（`AGENTS.md` §六.9）；本 change 只改模型声明与投影文档，无 spec 级行为变化，不新造需求以过校验。

## Impact

- **改动面**：6 个文档——`docs/architecture/system-model.md`、`docs/reference/skill-map.md`、`docs/reference/loops.md`、`docs/charter.md`、`docs/README.md`、根 `README.md`。
- **不触碰**：`norms/`、`skills/`、`deploy/`、机制脚本；对象登记、权限、环间接口、扩展缝均不动。
- **验证**：`python skills/_shared/tests/check_docs.py .`、`python skills/_shared/tests/check_norms.py .`；`and-design-audit` 对 system-model 与 charter 跑三关。
- **交接**：B `converge-docs-taxonomy` 消费本 change 的三部分措辞；C `add-product-philosophy` 消费本 change 的模型边界。
- **未入账 finding**：本轮在 proposal / design 内显式收口上述第二套闭环判据 finding；是否补登台账交 C 或 master 侧裁决。
