# Proposal

## Why

1.0 到 1.3 换过三次组织坐标：1.0 是规范 + skill + CLI；1.1 是过程环（4 阶段 / 7 环节 / 2 回边）；1.2 是对象线（知识 / 交付 / 环境 / 治理 / 分发）；1.3 是活动环 + 对象登记第二轴。坐标换了，判据没变——规则可加载、动作可调用、产出可判定、对象可回收、能力可自举。

但产品身份一直没有独立载体：`charter` 只给断言，`README` 只给目录，`cli/package.json` 与 `cli/README.md` 仍写着 1.2 时代的「AI 原生产研工具」。结果是「坐标当身份」——每次换轴就要重造一次身份叙事，旧标签还会残留。

需要一篇概念文档，把「坐标会换，判据不变」写成可复核的产品理念，并把身份落到判据上；同时把 README 标题与 CLI 文案对齐到 1.3。

## What Changes

- **新增 `docs/concepts/product-philosophy/README.md`**：概念文档（`真值锚：精确端`，机制型骨架）——结构性矛盾 / 必要形态（五条不变量）/ 跨版本继承 / 代价 / 边界；附录 A 版本线（1.0 → 1.3）、附录 B 证据指针。
- **`docs/README.md`**：§2 增 `concepts` 行（保留六类行）；§4 树 `concepts/` 转已建；§5 状态更新。
- **`docs/architecture/system-model.md`**：§10「与上一代（1.2）的关系」加一句指针，理念论证见 concepts。
- **`docs/charter.md`**：§二 产品身份加一句指针，身份断言不重复论证。
- **根 `README.md`**：标题改 `# AndOps — 可判定的产研活动闭环`；首段加一句理念（坐标随认知迁移，判据不变）。
- **`cli/package.json` / `cli/README.md`**：`AI 原生产研工具` 改为功能性描述（自举安装器做什么），不写身份标签。
- **BREAKING**（对本仓读者）：产品标题与 CLI 描述文案变更；无命令 / 行为变化。

## Capabilities

无（`skip_specs: true`）。本仓 openspec 不设 specs（`AGENTS.md` §六.9）；本 change 只新增概念文档与文案 / 导航，无 spec 级行为变化。

## Impact

- **改动面**：新增 1 篇概念文档；`docs/README`、`system-model`、`charter`、根 `README`、`cli/package.json`、`cli/README`。
- **不触碰**：`skills/` 行为、`deploy/`、`openspec/` 机制、`norms/` 规则正文。
- **验证**：`check_docs.py .`、`check_norms.py .`、`test_check_docs.py`；`and-design-audit` 对 concepts 文档；`grep` 确认 CLI 无旧身份标签。
- **依赖**：消费 A 的三部分边界与 B 的 `concepts/` 落点；标题与身份句在本 change 定稿。
