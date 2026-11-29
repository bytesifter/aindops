# Proposal

## Why

norms 里混进了本仓自己的布局换代记录，并把「迁移产物」写成与活迭代并列的常驻领域概念。已实际付代价：门禁据此把迁移产物当迭代判定，本轮已因此立项过一条错误方向的 change 并废弃（台账 F-108 证据）。

具体位置（2026-11-29 本树实测）：

- `norms/core/AGENTS-docs.md:141`「历史迭代目录（考古收敛产物，2026-11-08）」——一次搬移的产物形态被写成常驻目录类型，还带还原方法与互引失效注记口径。
- `norms/core/AGENTS-docs.md:155`「存量地层考古收敛（2026-11-08）」+「回落收容退役（2026-11-13）」——两次一次性搬移的旧树路径、守恒核对、映射清单留痕全写在规范正文。
- `norms/core/AGENTS-docs.md:140`「月粒度批次目录零采纳——解析不再命中，无迁移规则」——一次性换代裁决。
- `norms/agents-defaults.yaml:153` 的 `layout.dev_notes` 注释同样带「考古收敛产物，2026-11-08」。
- `norms/core/norm-ownership-contract.md:14` / `:49`——退役层名与 3.x BREAKING 一次性迁移。

`norms/` 随 `and update` 分发到下游：本仓专属的搬移叙述对下游既是噪音又被当规则读。而 norms 的收录范围（根 `AGENTS.md` §六.6）只有「约定性规则」与「已核实事实」两类，从没有为「一次性迁移记录」定过判据——这是判据缺口，不是个别措辞走样。

## What Changes

- **补判据**：根 `AGENTS.md` §六.6 增「一次性迁移记录」的判定与处置：区分**动作方法**（怎么搬 / 守恒核对 / 映射清单 → 迁出）、**约定后果**（旧形态视为 BREAKING、迁移归属哪个入口 → 常驻，可加指针）、**文件修订记录**（版本记录 / 变更记录段 → 元数据，合法保留）。
- **出清单**：清点 norms 全量（`core/` 25 件、`flow/` 8 件、`team/` 14 件、`agents-defaults.yaml`、`core/retired-names.yaml`），逐条记「位置 / 现文摘要 / 判类 / 处置」，清单落 `design.md` 附录（change 工件随归档冻结，不另造常驻文档）。
- **按清单改写**：一次性叙述删除（本仓搬移史已在历史迭代 `test-reports/` 与归档 change 留痕）；由迁移派生的类型（历史迭代目录）改写为**冻结形态**定义——保留可判定性、去时点叙事与方法细节；拆 `:155` 段，把其中「无主文档处置」常驻规则抽出独立成条。
- [禁止] 改动版本记录段（`classify-contract.md` §版本记录、`gate-contract.md` §版本记录、`reclaim-contract.md` §变更记录、`host-boundary.md` §变更记录）——文件修订记录属元数据，不属迁移记录。
- [禁止] 动 `openspec/changes/archive/` 与 `dev-notes/` 历史面（冻结证据不回改）。
- [禁止] 借本 change 改 F-96 的实现面（引擎如何识别迭代形态）——本 change 只给判据与规范落点，F-96 依此裁决后再动实现。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `AGENTS.md` §六.6（新增「一次性迁移记录」判定与处置）
- `norms/core/AGENTS-docs.md` §1.8（三处改写 + 一段拆分）
- `norms/agents-defaults.yaml`（`layout.dev_notes` 注释去时点）
- `norms/core/norm-ownership-contract.md`（两处理由复核：判定为常驻则不动，只补指针）
- `openspec/config.yaml`（`context` 里历史迭代目录的措辞如与新判据冲突则同步）
- 台账承接：F-108（同源 F-96 = 实现面，依赖本条裁决）

## 上游引用

- 愿景 / 立项定位：`docs/charter.md`
- 系统架构（dev-notes 分层与迭代层定位）：`docs/architecture/system-model.md`
- 技术方案（规范归属与分发）：`docs/technical/norm-ownership/`
- 规范准入与事实纪律（本 change 的判据母条款）：根 `AGENTS.md` §六.6、§六.8
- 迭代身份权威（被改写条目的现行权威）：`norms/core/AGENTS-docs.md` §1.8
- 台账：F-108；同源实现面：F-96

## 触碰路径

```text
norms/
openspec/config.yaml
AGENTS.md
```
