# Proposal

## Why

AndOps 是团队级规范与 skill 的**供货方**（`docs/process-vision.md`：团队愿景由本规范体系治理），其契约变更会给**消费方项目**（如 `myagent`）留下必须由对方自行落地的改动（「外仓承接项」）。这类「欠账」当前只有**涌现写法**、没有标准形态：

- 位置：写在 `dev-notes/requirements/<迭代>/README.md` 里，而该 README 的规范定义（`norms/AGENTS-docs.md` §1.8）只有「需求清单 + 优先级 + 判据摘要」，**根本没有「下游承接项」这一节**。
- 形状不一：有的叫 `## 一、外仓承接项（myagent）`，有的叫 `## 三、参照实现（myagent，外仓）`，还有的写成表格行 `参照实现 | myagent（外仓）`。
- 覆盖不全：`dev-notes/requirements/` 仅 7 个迭代有 README，同期围绕 deploy / machine 契约的归档 change 有十余个。

结果：下游易漏、无据对账。注意本 change **不建立任何跨项目 change**（change 限定单项目）；它只把 andops 侧「欠条」的形态收成标准。

> 契约的版本 / changelog / 迁移史（让下游对账的另一条路）属另一主题，**不在本 change**。

## What Changes

- **C1 `norms/AGENTS-docs.md` §1.8**：为 `dev-notes/requirements/<feature>/README.md` 的必备内容增加**「下游承接项」小节**（统一名称与形状）——记录本次迭代对下游项目产生的契约义务；无下游影响时显式写「无」。
- **C2 `norms/AGENTS-docs.md` §三 变更-文档映射规则**：新增一行——「契约 / 破坏性变更影响下游项目」→「迭代 README 的『下游承接项』」。
- 更新 `norms/AGENTS-docs.md` 的「最后更新 / 版本」元数据。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更，无 spec 级行为契约变化；按 `AGENTS.md` §六.9 本 change 在 `.openspec.yaml` 声明 `skip_specs: true`）

## Impact

- **修改规范文件**：`norms/AGENTS-docs.md`
- **明确不改**：任何 skill / CLI 代码；不建立任何跨项目 change；不引入契约版本 / changelog 机制
- **下游**：`myagent` 等消费方项目后续按其迭代 README 记录承接项（本 change 只定 andops 侧形态）
- **spec**：无 delta（`skip_specs: true`）
- **校验**：运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate standardize-downstream-obligations`
