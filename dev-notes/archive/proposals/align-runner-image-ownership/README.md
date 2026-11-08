# 技术方案：align-runner-image-ownership

> 本文件是 change `align-runner-image-ownership` 的 per-change 方案视图，
> 提取自迭代技术方案 `../../proposals/add-runner-go-image/README.md`（D4 + D5）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的决策。
> 细化契约：`openspec/changes/align-runner-image-ownership/design.md`。

## 决策摘要

| # | 决策 | 理由（为什么不是备选） | 服务需求 |
|---|------|------------------------|----------|
| D4 | 规范层归属取**附着式**：runner = 平台服务层的平台件，不动 §2.1 五层模型；规则正文留在 `machine-standards.md` §4.14，规范层只落归属 + 指针 | 只有一个非服务平台件时改模型属过度设计（§六.8 Q2 代价判据）；备选「二分改三分」弃，待第二个平台件出现再评估 | R-3 |
| D5 | 跨域依赖登记在 §二.2（写权域）：入口测试 Job 对机器域平台件为**只读消费**，缺失处置归机器域、入口只报不就绪 | 依赖关系属「域与域之间」，与 §八 制品分类正交；写进 §三 会把机器域责任混进入口契约，弃 | R-3 |

## 影响面

- 规范：`norms/AGENTS-deploy.md`（§二.2 / §八 / §十）、`norms/AGENTS-glossary.md`（三词条）。
- 检查器：`check_norms.py`（引用目标与锚可达、元数据齐全）改动后复跑；代码 / 部署无影响。
