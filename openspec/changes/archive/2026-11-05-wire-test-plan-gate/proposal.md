# Proposal

## Why

合并门禁 G3 以测试计划的机器读表态段为唯一激活通道（无计划即阻断），但**计划写作没有任何流程钩子**：openspec apply 不产出、and-feature-qualify 不检查，到 and-feature-admit 的 G3 才第一次发现缺失。同时代码指纹排除面过窄（`FINGERPRINT_EXCLUDES` 仅含 `dev-notes/test-reports/`），事后补计划会使既有全部证据指纹过期、必须重跑三层。两轮收口的实证：`20261103-155048` 两个无计划 change 被迫经用户指令越线放行；`20261104-213930` 两个分支（其一 `add-host-liveness-probe` 证据 4 份全 pass）被正确拦下后滞留——每轮都可能复现「漏写计划 → admit 撞墙 → 补课代价过高 → 越线」的循环。

## What Changes

- **指纹排除面扩展（共享引擎）**：`worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 由仅 `dev-notes/test-reports/` 扩展为追加 `dev-notes/test-plans/` 与 `dev-notes/governance/`——测试计划与集成收口报告不是被测代码，其入库不再使既有证据指纹过期，「补计划必须重跑三层」的死结解除。单元测试与 `norms/AGENTS-test.md` §3.2 指纹语义同步。
- **计划环节前移进 qualify**：`and-feature-qualify` 的 change 完整性前置门禁增加**计划读面**——查 `dev-notes/test-plans/<change>/README.md` 及其 ` ```test-stances ` 表态段：缺失 → [必须] 提示补写并留痕（不阻断，补救成本在重跑前最低）；存在 → [必须] 按表态装配本轮验证层（`needed` 层逐义务单位跑齐，`not_needed` 层按表态豁免），使「计划承诺 → 证据兑现」在准出侧闭环，admit G3 自然通过。
- **skill 标准与规范同步**：`verify-standards.md`（前置门禁节、层装配节）、`SKILL.md`、`norms/AGENTS-test.md`（§3.2 指纹排除语义）、版本号递增。

**非目标**（另立 change）：标准入口对空 `--env` 的 fail-fast 校验；入口 run 目录派生的非确定性（`20261104-213930` 沿用 `20261024` 旧 run 目录 vs `20261103-155048` 派生新目录）；两个已归档 change 的计划缺口（归档冻结，历史债仅留痕）；空壳 worktree 进程占用根因排查。

## Capabilities

### New Capabilities

- `and-feature-qualify`: 准出链路的计划读面——前置门禁消费测试计划表态段，表态驱动本轮验证层的装配；计划缺失时的提示与留痕语义。
- `and-feature-admit`: G3 指纹排除语义——证据树指纹排除测试计划目录与治理报告目录（非被测产物入库不使证据过期）。

### Modified Capabilities

（无——本仓 `openspec/specs/` 主树未建，上述能力为首次声明，均为 ADDED delta。）

## Impact

- `skills/_shared/worktree_merge_check.py`：`FINGERPRINT_EXCLUDES` 常量与注释（指纹目的语义：剔除非被测产物）。
- `skills/_shared/tests/test_worktree_merge_check.py`：`test_code_fingerprint_ignores_evidence_dir` 扩展（计划目录 / 治理报告目录不计指纹的断言）。
- `skills/and-feature-qualify/references/verify-standards.md` + `skills/and-feature-qualify/SKILL.md`：前置门禁加计划读面；层装配改「显式输入 > 计划表态 > skill 默认」的优先级链；版本递增。
- `norms/AGENTS-test.md` §3.2：指纹排除语义一句扩展（「排除证据目录自身」→「排除证据目录自身、测试计划与治理报告等非被测产物」）。
- `.opencode/skills/` 镜像副本随本轮 `local_copy_sync.py` 同步（改动命中 `skills/`）。
- 兼容性：对已持有合格计划的分支零影响（G3 判定逻辑不变）；对无计划分支，qualify 从「静默通过」变「提示补写」，admit G3 行为不变（仍阻断）；既有证据在计划 / 报告入库后由「指纹过期」变「仍有效」——放宽的是证据与**非被测产物**的耦合，证据与代码的耦合不变（`skills/`、`docs/`、`norms/` 仍在指纹面内，docs-consistency 等套件直接断言其内容，不排除）。
