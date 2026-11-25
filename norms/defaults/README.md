# 默认值层（defaults）

- 定位：AndOps 出默认、**项目可覆盖**的规范层（覆盖公式见根 `AGENTS.md` §二：项目扩展 > 默认值 > 流程层 > 核心层）。
- 成员：`agents-defaults.yaml`（可迭代默认值）、`code-*.md`（语言 / 栈默认，模板源在 `cli/templates/norms/defaults/`）。
- 分发：`and init` / `and update` 从 `cli/templates/norms/` 复制到项目 `norms/<集>/`；未改刷新、已改 `blocked`、`--force-norms` 显式覆盖。
- 基线：每集 `<落点>/.andops-norms.json` 记录上次部署哈希，**[必须] 入库**——不入库时新克隆会把全部默认值判 `blocked`。
- 修改纪律：源头改 `cli/templates/`（分发面）与本目录（仓内权威）保持一致；项目侧改动只在项目仓内生效，[禁止] 回写 AndOps 源仓。

**最后更新**：2026-11-25
**版本**：1.0
**相关文件**：`../core/AGENTS-code.md`（跨语言通用规则）、`../../cli/README.md`（分发行为）、`../../AGENTS.md` §二（归属层与覆盖公式）
