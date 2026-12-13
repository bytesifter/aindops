# conformance-face.md 跨对象义务簇判定细则（X1–X7）

本文件是维度②（符合 norms 定义，`norms/core/AGENTS-audit.md` §3.3.2）跨对象义务簇 X1–X7 的判定细则。义务来源 = 行表条款锚（指针），本文件 [禁止] 复述义务正文，只写取数、检查项与判定映射。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、适用性与取数（两形态）

- **自查形态**：规范基址 = 本仓 `norms/`；**指针形态**：经根 `AGENTS.md` 指针声明解析 AINDops 规范源（判据 `norms/core/norm-ownership-contract.md` 基址条款），解析失败 → 停本维并记「未检查面」，[禁止] 假红（把取数失败当不合规）。
- 机械行 checker 以仓库根为参运行；checker 前提不满足（如声明面文件全缺）→ 该行判 `不适用` 并记因，[禁止] 当 `不通过`。
- **证据纪律**（指针 `audit-run-standards.md` §二，不复述）：AI 判定 [必须] 落证据指针；T4 事实与 T1 判断分列；无复现命令的意见不算 finding。
- **三态映射**（指针 `norms/core/AGENTS-audit.md` §2.2 + `audit-run-standards.md` §四）：满足 → `通过`；违反 → `不通过`（带证据指针）；条件未命中 / 前提不满足 → `不适用`（记因）；存疑 → `待确认`。

## 二、逐簇细则

### X1 工作台形态（语义）

**依据**：根 `AGENTS.md` §六.9；`./norms/flow/AGENTS-workbench.md` §4.1。

**检查项**：
- 机械事实：`openspec/specs/` 目录在场与否；`openspec/config.yaml`（或 `config.yml`）在场与否；`context` 字段非空与否、是否含目录结构描述（顶层目录职责 / 放置规则 / 禁止区三要素）。
- 语义：context 的目录结构描述对 §4.1 三要素的覆盖度。

**判定**：项目使用 openspec 工作台（`openspec/` 在场）而 `specs/` 目录在场 → 不通过（引 §六.9）；`config.yaml` 缺 context 或无目录结构描述 → 不通过（引 §4.1）；项目无 `openspec/` → 不适用。

### X2 台账纪律（机械 + 语义）

**依据**：`AGENTS-docs.md` §1.8 常驻台账页；`ledger-contract.md`。

**检查项**：
- 机械：声明的台账册（`dev-notes/issues.md` / `dev-notes/backlog.md`）在场；`python skills/_shared/tests/check_issue_ledger.py` 与 `python skills/_shared/tests/check_demand_backlog.py` 退出码；`dev-notes/ledger/events/` 事件流在场。
- 语义：台账册集合与项目声明一致（扩展册 milestones / tasks 按声明核对）。

**判定**：册在场而任一 checker rc≠0 → 不通过（引 checker 输出行）；册声明在场而文件缺失 → 不通过（引 §1.8）；项目无台账纪律声明且无台账 → 不适用。

### X3 测试义务锚（语义）

**依据**：`AGENTS-test.md` §1.1；`./norms/flow/AGENTS-deploy.md` §10.1；`./norms/flow/AGENTS-test-flow.md` §1.2。

**检查项**：
- 声明面 `deploy/project.yaml`（或项目声明面等位文件）可受限解析；`test_units` 键缺失 → 按 §1.1 退化规则取整项目一单位（记事实，非不合规）。
- 分层证据目录形态：`test-reports/latest/<层>/<单位>/`（`summary.json` + `report.md`）与声明单位 × 层对应。

**判定**：声明解析畸形 → 不通过（引 §10.1 fail-closed）；声明单位 × 层的 latest 证据目录缺失或结构不符 → 不通过（引 §1.2）；零部署域项目按声明面实际形态记事实或 `不适用`。

### X4 触发面加载健康（机械）

**依据**：根 `AGENTS.md` §2.2；`./norms/agents-defaults.yaml` triggers 段。

**检查项**：`python skills/_shared/tests/check_trigger_load.py --root .` 输出 `error` / `expected` / `declared` / `missing`。

**判定**：`error` 非空（triggers 配置畸形）→ 不通过（引 checker 输出）；`missing` 非空 → 通用项记录（advisory 性质，不判不合规，对齐 norm-face 通用项口径）；`error` 空且 `missing` 空 → 通过。

### X5 声明面自洽（机械）

**依据**：`declaration-contract.md`；`./norms/flow/AGENTS-deploy.md` §10.1。

**检查项**：`python skills/_shared/tests/check_declaration_keys.py` 退出码；`python skills/_shared/tests/check_declaration_uniqueness.py` 退出码；root 判定由 `declaration_root.detect()` 承载（声明面缺失记非零）。

**判定**：任一 rc≠0 → 不通过（引 checker 输出）；声明面文件全缺（项目未装 aindops 声明面）→ 不适用。

### X6 入口指针形态（语义）

**依据**：根 `AGENTS.md` §三。

**检查项**：
- 指向权威源：根 `AGENTS.md` 是否声明规范体系遵循路径与项目权威源（openspec config、文档目录）。
- 不复制：根 `AGENTS.md` 中规范正文段落的复述检测（grep 机械辅助 + 语义裁决）。
- 精简：仅指针与权威源未覆盖的项目特有信息（对照 §三 三条件）。

**判定**：缺权威源指向或复述规范正文 → 不通过（引 §三）；仅精简度存疑 → 待确认（语义·存疑）。

### X7 项目类型判定一致（语义）

**依据**：`AGENTS-project.md` §1.1。

**检查项**：按标志文件（构建配置：`package.json` / `pyproject.toml` / `go.mod` 等；文档项目按 notebook 结构）判型；对照项目根 `AGENTS.md` 与 config 声明的类型及加载面。

**判定**：标志文件判型与声明矛盾 → 不通过（引 §1.1）；混栈项目按项目根 `AGENTS.md` §五 冲突处理原则记待确认。

**最后更新**：2026-12-13
**版本**：1.0
**相关文件**：../SKILL.md、`../../../norms/core/AGENTS-audit.md`（§3.3.2 行表 / §2.2 符合性语义）
