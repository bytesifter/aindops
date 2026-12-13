# Proposal：add-skill-lifecycle-doc-mapping（映射表补 skill 增删行）

## Why

变更-文档映射表（`norms/flow/AGENTS-docs-flow.md` §二，:57-68 十行）无「skill 增删」行——skill 新增 / 退役 / 重命名的文档同步（`docs/reference/skill-map.md` 与 `docs/reference/mode-matrix.md` 投影 + `norms/core/retired-names.yaml` 登记）只能靠 tasks 人工列项，映射表兜底为零；漏列时 propose / archive 两阶段的映射校验均不命中，投影漂移只能靠下一轮审计发现。实例：迭代 add-project-audit-system（审计 skill 9→2：skill-map / mode-matrix 更新靠 tasks 显式列项、映射表零触发）。台账锚 D-53（已立项本 change）。

## What Changes

- **映射表（唯一涉改文件 `norms/flow/AGENTS-docs-flow.md` §二）**：新增一行——变更类型「skill 新增/退役/重命名」；判断关键词 `"skill""新增""退役""重命名""SKILL.md"`；必须修改的文档 `docs/reference/skill-map.md`（§3 加删行 + §5 计数）+ `docs/reference/mode-matrix.md`（§2 对应行）；退役/重命名另登记 `norms/core/retired-names.yaml`（old→new，一行多新名允许）
- **说明区配套句（§二 规则说明区）**：skill 行的 mode 清单投影以 `norms/core/AGENTS-skill.md:104` 唯一投影条款为准（mode 行只进 mode-matrix）；不改 skill 集合的纯内部调整（mode 行修正、references 小改）按 :74 既有豁免声明处理，映射行不新设豁免通道；退役 / 重命名的 retired-names 登记为硬义务、不在豁免范围
- **元数据**：`AGENTS-docs-flow.md` 「最后更新 / 版本」bump
- **明确不做（边界）**：不改 `skills/`、不改 `docs/` 投影文件与 `norms/core/retired-names.yaml` 本体、不改 checker——本 change 只补映射规则行（规则面兜底声明，非机械校验器）

## Capabilities

skip_specs: true（`.openspec.yaml` 已声明）——规范内容变更 + 无 spec 级行为面，本仓不设 specs（AGENTS.md §六.9）。

- New Capabilities：无
- Modified Capabilities：无

## Impact

- **规范面**：`norms/flow/AGENTS-docs-flow.md`（§二 映射表 + 说明区，版本 bump）——唯一涉改文件
- **联动**：台账 D-53 由本 change 承接（已立项，承接 open-ledger-sweep）；skill 增删类迭代的文档映射从「零触发」→「映射行命中」，propose 阶段文档任务生成与 archive 阶段映射校验均可对投影漂移兜底
- **上游锚**：`norms/core/AGENTS-skill.md:104`（mode-matrix 唯一投影条款，分工衔接见 design）；`docs/reference/skill-map.md` §3/§5、`docs/reference/mode-matrix.md` §2（投影落点）；`norms/core/retired-names.yaml`（旧名台账，一行多新名先例 :113-125）
- **验证**：check_norms rc=0

## 触碰路径

```
norms/flow/AGENTS-docs-flow.md
```
