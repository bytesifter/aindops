# add-skill-lifecycle-doc-mapping 守卫与形态证据（apply 阶段）

> 迭代：2026.12.13-open-ledger-sweep · change：add-skill-lifecycle-doc-mapping（台账 D-53）
> 执行日期：2026-12-13 · 执行入口：`D:\code\andops\.agents\worktrees\open-ledger-sweep`
> 涉改面：仅 `norms/flow/AGENTS-docs-flow.md`（映射表加行 + 说明区三条配套句 + 元数据 bump）

## 1. 守卫回归（tasks 2.1）

| 检查器 | 命令 | rc | 结果 |
|---|---|---|---|
| 规范一致性 `check_norms.py` | `python skills/_shared/tests/check_norms.py . --format text`（参数 = 仓库根，integration-standards §8.4 / F-63 口径） | **0** | **errors=0 / warnings=12**：12 条均为 `norm-ref-direction`「跨层承载引用嫌疑」存量 advisory（v1 清单，供 AI 复核），与 master 最近基线同数（2026-12-13 audit 同为 12），**零新增**；无一条涉及本 change 改动的 `norms/flow/AGENTS-docs-flow.md` |

check_norms 完整输出（2026-12-13，apply 后留痕）：

```text
  [warning] AGENTS.md:152: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/core/AGENTS-norm-authoring.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/AGENTS-test.md:15: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-test-flow.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/closeout-orchestration.md:16: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-workbench.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/safety-redlines.md:48: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/verification-pipeline.md:48: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/verification-pipeline.md:54: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-test-flow.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/verification-pipeline.md:60: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-test-flow.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/verification-pipeline.md:64: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/core/verification-pipeline.md:65: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/flow/discard-standards.md:116: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/flow/governance-standards.md:81: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [warning] norms/flow/governance-standards.md:137: 跨层承载引用嫌疑（v1 清单，供 AI 复核）：norms/flow/AGENTS-deploy.md（触发型加载文件，未加载时义务断链；若义务已本地完整表述，请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）  (根 AGENTS.md §六.4 引用格式（引用方向条件）)
  [note] norms/core/norm-ownership-contract.md:49: 退役层名仍在引用（仅允许作迁移记录）：norms/business/  (根 AGENTS.md §六.6 规范事实纪律 + §六.4 引用格式)
  [note] norms/core/norm-ownership-contract.md:49: 退役层名仍在引用（仅允许作迁移记录）：norms/defaults/  (根 AGENTS.md §六.6 规范事实纪律 + §六.4 引用格式)
规范一致性：errors=0 warnings=12
```

触碰面为零的检查器按 tasks 2.1 口径记录为「不适用」（本 change 触碰面仅 norms/ 一文件纯 Markdown 规则行，无 skills/ 声明面与规范地图成员增删）：

| 检查器 | 状态 | 理由 |
|---|---|---|
| `check_skill_contracts.py` | 不适用 | 未触碰 `skills/`（无 SKILL.md / 快照 / 旧名面改动） |
| `check_norm_map.py` | 不适用 | 未新增 / 删除 / 改名任何 norms 成员文件（49 件成员集不变） |
| `check_core_snapshot.py` | 不适用 | 未触碰 core 契约快照源（`norms/core/**` 零改动） |
| `check_skill_copy_sync.py` | 不适用 | 未触碰 `skills/**`（副本同步面为零） |

## 2. 行文形态核对（tasks 2.2，逐项比对 design D2 清单）

| D2 项 | 判据 | 落点 | 结果 |
|---|---|---|---|
| 关键词列为引号词列表形态 | 对齐 :59「"接口""API""端点""路由"」 | `AGENTS-docs-flow.md:69` 判断关键词列 = `"skill""新增""退役""重命名""SKILL.md"`（五词、引号紧连词列表，无形态描述句） | ✓ 通过 |
| 目标列单行多目标串接 | 对齐 :65（`CHANGELOG.md` + 所有受影响文档）/:66 先例 | :69 目标列 = skill-map（§3 加删行 + §5 计数）+ mode-matrix（§2 对应行）；retired-names 以分号并入；路径反引号包裹、括号补充说明，形态与先例一致 | ✓ 通过 |
| retired-names 措辞含「old→new，一行多新名允许」 | 对齐 `norms/core/retired-names.yaml:113-125` 先例（「一行对应多个新 name」） | :69 目标列含「（old→new，一行多新名允许）」原措辞 | ✓ 通过 |
| 3 列结构不变 | 新行与既有十行同为 3 列 | 机械核对 `AGENTS-docs-flow.md:57-69` 全部 13 行（表头 + 分隔 + 11 条数据）cells=3 | ✓ 通过 |

## 3. 文档影响分析与豁免声明（tasks 2.3）

本 change 不改 skill 集合（纯映射规则行），`docs/reference/skill-map.md` / `docs/reference/mode-matrix.md` 投影与 `norms/core/retired-names.yaml` 本体**零触碰**（触碰路径仅 `norms/flow/AGENTS-docs-flow.md`，见 proposal「触碰路径」）——映射表对本 change 触碰面零命中。

> 本文档变更无需更新：本 change 仅在映射表补规则行并同步说明区口径，未改 skill 集合、未改任何投影文件与旧名台账本体，skill 行触发的同步义务（skill-map §3/§5、mode-matrix §2、retired-names 登记）对本 change 不产生实际修改对象。
