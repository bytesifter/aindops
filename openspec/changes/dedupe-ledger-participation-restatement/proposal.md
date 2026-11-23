# Proposal

## Why

F-116：三份随包标准整句复述 `AGENTS-docs.md` §1.8 的台账门禁 / 参与口径（不参与准出准入门禁、承接行更新义务、关闭归口），违反 `AGENTS-skill.md` §四「norms 规则正文 [禁止] 复述进 skill 产物，判据一律指针 / 活读引用」与根 `AGENTS.md` §六.7。同一口径四处副本随改而漂移——本轮复述措辞不一致已实际产出 F-114（关闭归口主体冲突），是漂移代价的实证。

## What Changes

- 三处复述句降为 `AGENTS-docs.md` §1.8 指针（带 §锚），只留 skill 私有执行面（该 skill 在台账动作里的具体职责步骤）：
  - `skills/and-feature-admit/references/integration-standards.md:148`
  - `skills/and-feature-qualify/references/verify-standards.md:174`
  - `skills/_shared/references/ledger-contract.md:36-39`
- 前置依赖：`converge-ledger-close-owner-wording` 先落（权威面关闭归口自洽后，指针才指向唯一权威）。

## Capabilities

### New Capabilities

（无——纯 skill 产物去重，`.openspec.yaml` 已声明 `skip_specs: true`）

### Modified Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9）

## Impact

- skill 产物三文件（见上）；随包标准语义零变化（去复述、留指针与私有执行面）
- 一致性依赖：`converge-ledger-close-owner-wording`（先行）
- 守卫面：`check_skill_contracts.py`、`check_norms.py .` 复跑
- 台账承接：F-116

## change 清单（本批迭代 2026.11.23-ledger-reliability-norm-surface）

- `align-norm-surface-with-ledger-projection`（承接 F-134 / F-135 / F-136）
- `converge-ledger-close-owner-wording`（承接 F-114）
- `dedupe-ledger-participation-restatement`（本 change，承接 F-116）
- `fix-ledger-append-render`（承接 F-140）
- 承接三段：`2026.11.23-ledger-reliability-norm-surface/ledger-reliability-norm-surface/feature/ledger-reliability-norm-surface`
