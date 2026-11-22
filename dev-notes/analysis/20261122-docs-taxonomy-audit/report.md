# 文档体系与规范审计（docs 收敛 · B）

## 报告说明

- **触发**：`converge-docs-taxonomy` 的 apply 任务 9.3。
- **范围**：`docs/` 全量（design 面）+ `norms/AGENTS-docs.md` 改动面（norm 面）。
- **方式**：`and-design-audit` 三关（位置 / 结构 / 内容），模型从 `AGENTS-docs` 运行时抽取；`and-norm-audit` 的确定性检查器（`check_norms.py`）+ 八维语义复核（仅本轮改动面）。
- **只读**：本报告不改文档、不改规范。

## 一、设计文档审计报告

| 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|---|---|---|---|---|---|
| 位置 | `docs/README.md` | 通过 | `AGENTS-docs` §1.8 层 2 | 文档地图在 docs 根 | — |
| 结构 | `docs/README.md` | 通过 | `AGENTS-docs` §1.8 层 2 + §1.2 类型枚举 | 六类行保留 + 规范类型列；§3 阅读路径与四层分层已正交标注 | — |
| 内容 | `docs/README.md` | 通过 | `AGENTS-docs` §1.2 / §1.8 | 类型 / 落点 / 状态齐；类型权威指回 norms | — |
| 位置 | `docs/charter.md` | 通过 | `AGENTS-docs` §1.8 层 2 charter | 落 docs/charter.md | — |
| 结构 | `docs/charter.md` | 通过 | `AGENTS-docs` §1.8 层 2（规范未给结构条款）；`docs/README` §6 项目纪律 | 定位 / 读者 / 不覆盖已补 | — |
| 位置 | `docs/reference/contracts/` | 通过 | `AGENTS-docs` §1.2 契约类文档落点（本轮新增） | 9 文件在 reference/contracts/，不属 architecture | — |
| 结构 | `docs/reference/contracts/` | 通过 | `AGENTS-docs` §1.4 格式 + 契约页体例 | 页内链接重算后可达到；页脚齐 | — |
| 位置 | `docs/technical/<topic>/` | 通过 | `AGENTS-docs` §1.7 | 5 主题各含 README；平铺文件已清除 | — |
| 内容 | `docs/technical/<topic>/` | 通过 | `AGENTS-docs` §1.7（每篇引上游架构章节） | 页内链接与外部引用已改路；`check_docs.py` 全绿 | — |
| 位置 | `dev-notes/host/windows-frontdoor/` | 通过 | `AGENTS-docs` §1.8 `dev-notes/host/` | 主机运行证据迁出 docs；文件头注明身份 | host 标签收敛为实际 `<hostname>`（follow-up） |
| 未定义类型 | `charter` | 待裁决 | `AGENTS-docs` §1.3 未列 charter；§1.8 只给落点 | `docs/README` §5 已标「待裁决」 | 需人裁：新增类型或归入架构 / 产品层 |
| 未建 | `concepts/` | 待建 | `AGENTS-docs` §1.8 concepts | C `add-product-philosophy` 落第一篇 | 不属于本 change 不合规 |

**design 结论**：本轮改动面（README / charter / contracts / technical / host 迁移）三关通过；无规范冲突 / 空缺命中门禁。`charter` 类型归属与 `concepts` 未建为**已知待裁 / 待建**，不阻断。

## 二、规范审计（`AGENTS-docs.md` 改动面）

确定性：`python skills/_shared/tests/check_norms.py .` → `errors=0 / warnings=0`，rc=0。

八维语义复核（仅本改动面）：

| 维度 | 结论 | 依据 |
|---|---|---|
| ① 归属与加载 | 通过 | `reference/` 同时加入 §1.2 按有无清单与 §1.8 层 2，归属一致；触发层未变 |
| ② 交叉引用 | 通过 | 未新增引用；`docs/README` 与 §1.2 / §1.8 的路径表述一致 |
| ③ 边界与重复 | 通过 | 契约落点条只声明落点，未复述 §1.2 枚举表正文 |
| ④ 内部一致性 | 通过 | §1.2 与 §1.8 对 `reference/` 的两处表述一致；契约落点句与 §1.2「枚举外不属架构」一致 |
| ⑤ 可执行性 | 通过 | 无新增无守卫义务；`reference/` 落点由 `check_docs.py` 链接检查间接覆盖 |
| ⑥ 元数据 | 通过 | 最后更新 2026-11-22、版本 3.9，无重复字段 |
| ⑦ 语言政策 | 通过 | 简体中文；无 SHALL / MUST；模态方括号 |
| ⑧ 时效性 | 通过 | 改动与当日一致；未留过期计数 / 旧路径 |

**norm 结论**：改动面八维通过，无新增 finding。

## 三、存量去向

| 项 | 去向 |
|---|---|
| `charter` 是否为 §1.3 独立类型 | 人裁；`docs/README` §5 已标「待裁决」；不阻断 |
| `concepts/` 未建 | C `add-product-philosophy` 落第一篇 |
| `windows-frontdoor` host 标签 | follow-up：收敛为实际 `<hostname>` |
| F-128 / F-129 / F-130 / F-41（文档项） | 本 change 修复或给出落点；收口报告引用本报告作为证据 |

**最后更新**：2026-11-22
**版本**：1.3.0
