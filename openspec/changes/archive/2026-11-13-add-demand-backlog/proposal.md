# Proposal

## Why

项目运营期缺「需求管理」：提出但未立项的需求无处常驻——`dev-notes/issues.md` 的领域闭集只收缺陷与债务，`docs/roadmap.md` §七 只留方向不承载条目，需求只活在会话记录里，已交付需求也无跨迭代履历可查。同时 `roadmap.md` 定位漂移：它实际承担的是立项材料（顶层规划），却以「路线图」为名，且 §七 未完成清单事实上充当着粗糙的需求池，运营期每识别一条新方向都要动立项文档。

## What Changes

- **新增需求台账 `dev-notes/backlog.md`**：两段式——开放表（编号 `D-xx` 稳定不复用；状态闭集 `待立项` / `已立项(<change>)` / `暂缓(<复议触发点>)` / `已拒绝(<理由>)`）+ 索引段（`已交付(<change>)`，全生命周期履历）；五维打分与行内记法按 `norms/AGENTS-priority.md`；单写者 = 仅 master worktree 可写（人驱动登记 + master 侧收口 skill 顺手登记）。
- **`docs/roadmap.md` 改名 `docs/charter.md`** **BREAKING**（路径级）：定位收敛为立项材料（项目是什么、要变成什么），不再承载运营期条目；活跃引用面约 10 处同步改（规范 5 处 + config/defaults + docs/ 互引 + README + issues.md 头部指针 + `and-upstream-audit` 愿景层 pattern）。
- **roadmap §七「未完成清单」迁入需求台账**：5 条方向转为 backlog 初始 `D-01..D-05`，§七 改指针（复刻 §7.1 问题台账迁出先例）。
- **`norms/AGENTS-priority.md` 适用对象扩展**：新增台账需求 `D-xx`；档位语义补注——台账需求 P0 =「下次立项优先」，迭代需求 P0 =「本次必达」；五维与数值不动。
- **`norms/AGENTS-docs.md` §1.8 常驻台账页例外扩为两处**：`issues.md` + `backlog.md`，后者规则正文写在文件自身（单一权威），规范只给位置与类型规则。
- **新增最小 checker**：`skills/_shared/tests/check_demand_backlog.py` + 配套测试（先例 `check_issue_ledger.py`），校验编号稳定 / 状态闭集 / 暂缓必带复议触发点。
- **任务台账本 change 不做**：任务与需求的分界判据（是否需要修改立项材料）记录在案，留待将来立项。
- **评分列化联动适配**（design D9，2026-11-13 人拍板）：wire（`c8fdeaef`）落地评分独立列裁决与本分支台账记法矛盾——台账需求行跟随列化：`backlog.md` 开放表 7→8 列（「评分」列原子记法）、checker 对齐、`D-01..D-05` 评分迁移、`AGENTS-priority.md` 融合（三种语义 ∪ F-34 裁决，版本 0.3）。

## Capabilities

### New Capabilities

- 不适用：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），规范内容变更走 skip_specs（`.openspec.yaml` 已声明）。

### Modified Capabilities

- 不适用（同上）。

## Impact

- **规范**：`norms/AGENTS-priority.md`（适用对象 + 语义注记）、`norms/AGENTS-docs.md`（§1.8 台账例外 + §1.2 目录树 + §三 变更-文档映射）、`norms/AGENTS-project.md` §6.3（细化链愿景落点改名）、`norms/AGENTS-glossary.md`（指针批量改 + 新增「需求台账 / 立项材料」词条）、`norms/agents-defaults.yaml`（layout.docs + layout.dev_notes）。
- **文档**：`docs/roadmap.md` → `docs/charter.md`（改名 + §七 迁出 + 版本递增）、`docs/architecture/business.md` 等互引、`docs/getting-started/quick-start.md`、`docs/technical/skill-system/README.md`、`docs/user-guide/ops-skills-manual.md`、根 `README.md`。
- **工作台**：新增 `dev-notes/backlog.md`；`dev-notes/issues.md` 头部 roadmap 指针改 charter。
- **skill / 检查器**：`skills/and-upstream-audit/lint.py`（愿景层 pattern `roadmap` → `charter`）；新增 `skills/_shared/tests/check_demand_backlog.py` + 测试。
- **配置**：`openspec/config.yaml` context 的目录结构行。
- 无代码运行时行为变化、无部署域变化、无下游 BREAKING（backlog.md 与 charter.md 均为本仓工作台 / 参照系文件，不分发为规则；`AGENTS-priority.md` 为单源分发规范，其内容变化经 `and update` 传导，语义为纯扩展）。

**上游引用（细化链）**：愿景 = `docs/roadmap.md` §五（环节语义「需求」行）、§六（半建「需求环节」）、§七（未完成清单——本 change 即其承接载体）；架构 = `docs/architecture/business.md`（文档体系与工作台表述，改名后引用同步）；技术方案 = `docs/technical/` 无工作项台账 topic，属规范体系与文档体系变更，显式标注该层不存在（`norms/AGENTS-project.md` §6.3）。
