# Proposal

## Why

qualify/admit 材料链（规范 ↔ 共享引擎 ↔ skill 标准 ↔ 报告模板 ↔ 归档裁定）存在已实证的口径不一致，且没有机制守护「规范语义 ↔ 引擎实现」的一致。本轮根因定位表明，缺口不是「没人做过」而是「做过被合并吃掉」：2026-11-05 `wire-test-plan-gate` 的实现（`a810f6d`）与同日 master 侧 `institute-iteration-doc-triad` 批次（`5a8a8ab`）撞在同一批文件上，宽松模式合并（`4eed2ab`）经确认取 master 侧后，wire 增量仅 `norms/AGENTS-test.md` §3.2 一行幸存。已定位三个种子 finding：

1. **指纹口径三方矛盾**：`norms/AGENTS-test.md` §3.2 说排除测试计划目录；引擎 `FINGERPRINT_EXCLUDES` 不排除（`skills/_shared/worktree_merge_check.py` L118，注释立法「计划在树内」）；归档裁定（`archive-ruling.md` L8）确认的也是「计划在树内」——规范唯一权威语义与引擎、裁定互相矛盾。
2. **表态消费条款悬空**：`skills/and-feature-qualify/references/verify-standards.md` 三处（L58 / L117 / L165）引用「计划表态段」豁免语义，但标准中不存在任何「读取表态段」的步骤定义（读面在合并中被丢弃）；`SKILL.md` 的 `layers` 默认与默认来源链同步回退到旧口径。
3. **裁定书与树不符**：`archive-ruling.md` L7 声称「qualify 侧计划读面」落在 qualify SKILL/verify-standards，与合并后实际树不符（归档冻结，勘误路径本身待裁决）。

修复之前先系统性穷尽同类缺口、把种子连根因一起入册，避免修复 change 打补丁式追逐，也避免修复与残余缺口再次在同一批文件上撞车。

## What Changes

- 新增**只读审计报告**：`dev-notes/analysis/gate-material-alignment/README.md`（体例按 `./norms/AGENTS-docs.md` §1.8：假设 → 数据 → 判决，判决含被证伪项与残留疑点）
- 审计覆盖五个维度：
  1. 规范 ↔ 引擎常量（§3.2 排除面 vs `FINGERPRINT_EXCLUDES`、§1.3 表态语义 vs 引擎表态解析、层清单一致性）
  2. skill 标准 ↔ 引擎行为（G3 判据声明 vs `judge()` 实际输出面、门禁调用面完整性）
  3. 报告模板 ↔ 标准 ↔ 实际产物（`_shared/templates/` 三份模板 vs 对应标准体例 vs 已产出的真实报告）
  4. 消费链完整性（悬空引用扫描：被引用而无定义读点/生产者的条款）
  5. 归档裁定 ↔ 树现状（宽松模式合并类裁定的声称逐条核对实际树）
- 三个种子 finding 连同合并事故链（`a810f6d` → `5a8a8ab` → `4eed2ab`）作为已核证据入审计
- 产出**修复种子清单**（future change 候选，含机器可判定一致性断言的落点建议）；本 change [禁止] 修复任何实现或规范——只读审计，修复由后续 change 认领
- 随迭代产出三方案（requirements / proposals / test-plans，齐备判据 `./norms/AGENTS-docs.md` §1.8）

## Capabilities

### New Capabilities

（无——纯文档审计，无 spec 级行为变化；本仓 `openspec/` 不承载 specs（`../AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- **写入面**：仅新增 `dev-notes/analysis/gate-material-alignment/`（报告）与本 change 自身产物；[禁止] 修改 `skills/`、`norms/`、引擎脚本——审计全程只读
- **上游引用**：愿景（`docs/roadmap.md`）与架构（`docs/architecture/`）存在且不随本变更；技术方案层（`docs/technical/`）对本 change **显式标注「该层不存在」**——本 change 非升级迭代，无能力面变化（判据 `./norms/AGENTS-project.md` §6.3）
- **下游**：修复种子清单即后续 change 的移交清单；无下游项目契约影响（三方案 requirements 的下游承接项显式写「无」）
- **文档映射**：纯内部变更，`./norms/AGENTS-docs.md` §三 映射表无命中行；本 change 的文档产物即分析报告自身
