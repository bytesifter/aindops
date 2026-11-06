# 技术方案：unify-base-image-naming

> 本文件是 change `unify-base-image-naming` 的 per-change 方案视图，
> 提取自迭代技术方案 `../../proposals/add-runner-go-image/README.md`（D6）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的决策。
> 细化契约：`openspec/changes/unify-base-image-naming/design.md`。

## 决策摘要

| # | 决策 | 理由（为什么不是备选） | 服务需求 |
|---|------|------------------------|----------|
| D6 | 「应用构建基座」统一写「基础镜像」，`base 镜像` 入 `norms/retired-names.yaml` 词级旧名台账 | 活跃面多数已是中文写法（skills 五文件）；词级台账有标题级 / 文件名级先例，机械拦回潮而非靠审计记忆 | R-4 |

## 影响面

- 规范：`norms/AGENTS-deploy.md`（5 行）、`norms/AGENTS-glossary.md`（1 行）、`norms/retired-names.yaml`（1 条）；元数据同批升级。
- 检查器：`check_norms.py`（锚 / 引用 / 元数据 / 模态）与 `check_skill_contracts.py`（旧名扫描，新条目生效后活跃面 0 命中）。
- 代码 / 部署无影响；不回填 `dev-notes/` 存档（历史报告与 test-reports 不参与活跃面扫描）。
