# Proposal

## Why

2.x 文档以“对象线”为第一轴，并用“AI 原生 / L2-L4 / 全链路”做身份叙事。产品本身要改为“活动环”第一性：定义、实现、环境、发布、运营五个环，临时对象回收、成果对象固化。如果 docs 继续沿用旧分类，产品与文档会撕裂。

2.x 尚未发布，是换文档骨架成本最低的窗口。现在不换，之后每加一个环都要在旧分类上打补丁。

## What Changes

- **BREAKING（文档结构）** 顶层从“多篇架构投影”收为三篇：`charter.md`、`system-model.md`、`compatibility.md`。
- `system-model.md` 改为“5 环（X 轴）+ 对象登记（Y 轴）+ 6 权限 + 环间接口 + 扩展缝”一页模型；5 条对象线降为对象登记，不再一线一文件。
- 删除 `loops/`、`lines/` 顶层目录方案；新增 `reference/loops.md`（一文件五节）、`reference/objects.md`（一文件五节），承接五环与对象生命周期的详细契约。
- 新增 `architecture/compatibility.md`：Port / Adapter / 兼容矩阵 / 版本与一致性测试。`deploy.sh` 降为参考 adapter；`machine` 概念改为“基础设施（infra）”，不新增模型层级、不改 skill id。
- 新增 `architecture/contracts/loop.md`、`architecture/contracts/lifecycle-object.md`；其余契约页适配为参考层，只改文档投影，不改 `skills/_shared/references/` 权威正文。
- 重写 `charter.md`：去掉“AI 原生 / AI 驱动 / L2-L4 / 自动驾驶 / 全链路”叙事；闭环改为“目的 + 触发 + 对象 + 负责 + 门 + 处置 + 证据 + 终态”八字段判据；事实与判断分离。
- 重写 `docs/README.md`：3.x 文档地图，按“决策层 / 参考层 / 操作层”组织；更新目录树、状态、链接与单一模型声明。
- 更新根 `README.md`：产品身份改为产研活动闭环系统；修复指向不存在的 `docs/user-guide/ops-skills-manual.md` 的链接。
- 适配投影页：`operator.md`、`project-owner.md`、`maintainer.md`、`quick-start.md`、`mode-matrix.md`、`report-schemas.md`、`deployment.md`、`technology.md`，以及 `architecture/contracts/` 的 report / evidence / declaration / ledger / reclaim / norm-ownership。
- 增加文档纪律：抽象名词必须可指认到对象 / 动作 / 门 / 证据；身份句不用“AI 原生 / AI 驱动 / 全链路”；闭环必须可判定；未验证判断标“假设”；一页一主张，细节下沉参考层。

## Capabilities

### New Capabilities

- 无。本 change 只改 `docs/**` 与根 `README.md`，不改变任何 spec 级行为；`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 仅修改 `docs/**` 与根 `README.md`。
- 不修改 `skills/`、`norms/`、`cli/`、`deploy/`、`openspec/config.yaml`、`articles/`、`dev-notes/`。
- 文档结构变化会破坏旧链接；`docs/README.md` 与各页链接同批修正。
- “环 / 对象 / 基础设施”等术语先在 docs 内定义；`norms/AGENTS-glossary.md` 的同步列为后续 change，不在本次范围。
- 验证：`python skills/_shared/tests/check_docs.py .` 通过；`openspec validate redefine-product-theme --strict` 通过（`skip_specs`）。
