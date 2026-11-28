# Proposal

## Why

BOM 在 Windows 侧的写入路径上会静默产生，并让下游工具链以两种互不相同的方式失配：

- **硬失败**：`skills/_shared/scripts/ledger/ledger.py:1658` 用 `read_text(encoding="utf-8")` 读事件 JSON，带 BOM 即抛 `Unexpected UTF-8 BOM`。2026-11-27 本仓派发现场复现一次（`Set-Content -Encoding utf8` 写出的事件文件被直接拒读）；同日在 `openspec status --json | python` 管道上又复现一次（PowerShell `>` 重定向产出 UTF-16，Python 侧报 `can't decode byte 0xff`）。
- **静默失效（更危险）**：`skills/_shared/tests/check_skill_contracts.py:162` 以 `read_text(...).split("---", 2)` 解析 `SKILL.md` frontmatter；首字节若为 BOM，首行变成 `\ufeff---`，切分失败、`header[1]` 取空，**版本锚与契约校验静默不生效**——正撞 F-123（28 份 `version` 畸变）的脆弱点。

台账 F-97 原记 `norms/AGENTS-docs.md` 首字节带 BOM；复核（2026-11-27，本树）该实例已消失（`norms/` 全量 BOM = 0）。但同族残余仍在**分发面**：`skills/_shared/tests/check_declaration_keys.py` 与 `test_worktree_value_fields.py` 两个活跃引擎文件带 BOM（`.dsh/skills/` 镜像同病），随 `and update` 复制到下游。

全仓 BOM 实测 45 件：归档 change 工件 24 + 治理证据 10 + 迭代 test-reports 9 + 分发面 2。前 43 件属冻结面，改写即撞「[禁止] 历史重写」与「冻结报告不回改」。

因此本 change 收窄为**守卫 + 分发面清洗**：不再修 `norms/` 首字节（已干净），只补机械守卫、清分发面残余、并把守卫接进收口门禁。

## What Changes

- **新增独立检查器**：对受管面按字节读首 3 字节，命中 `EF BB BF` 即 finding（error，阻断）。
- **受管面与排除面常量内建**（本 change 定义）：受管面 = `norms/`、`skills/`、`cli/`、`deploy/`、`docs/`、`articles/`、`scripts/`；排除面 = `openspec/changes/archive/`（归档冻结工件）与 `dev-notes/`（治理证据与冻结迭代报告）。
- **清洗分发面 2 件**（`check_declaration_keys.py`、`test_worktree_value_fields.py`）并刷新 `.dsh/skills/` 镜像。
- **夹具用例双向可证伪**：临时目录构造带 BOM 文件 → 断言守卫报红；同目录去 BOM → 断言绿。
- **接线进收口门禁**：`skills/and-feature-qualify/references/verify-standards.md` §三 前置门禁表增一行（准出侧 fail-closed）。此为本 change 的硬要求——仅交付工具不接线即重演 F-179（工具落地无消费点）。
- [禁止] 修改 `openspec/changes/archive/` 下 24 件与 `dev-notes/` 下 19 件。
- [禁止] 在本 change 内改 `ledger.py` 等消费端的 BOM 宽容策略（另一对象，另行登记：仓内口径不一致——`worktree_classify.py:514` 用 `lstrip("\ufeff")` 容错，`ledger.py` 拒读）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/tests/`（新增检查器 + 夹具用例）
- `skills/_shared/tests/check_declaration_keys.py`、`test_worktree_value_fields.py`（首字节）
- `.dsh/skills/`（镜像刷新）
- `skills/and-feature-qualify/references/verify-standards.md`（§三 门禁表一行）
- 台账承接：F-97（消费端 BOM 宽容另登记）

## 上游引用

- 证据面冻结与不回写：`skills/_shared/references/raw-evidence-contract.md`
- 收口门禁编排：`skills/_shared/references/closeout-orchestration.md` §一
- 准出门禁表的编排事实：`skills/and-feature-qualify/references/verify-standards.md` §三
- 反 F-179（工具必须接线）：台账 F-179 与 `skills/and-feature-qualify/SKILL.md` 义务段
- 台账承接：F-97
