# Proposal：iterate-audit-capability（审计矩阵二轮演进）

## Why

两轮项目审计（2026.12.11 冒烟 + 2026.12.11 全量）实证暴露审计能力的结构性问题：25 个可跑格中约四分之一（N1/N2/N6/N7 机械面）在复读 `check_norms` 的既有结论；矩阵五个 blocked 格（C4 / C5 / C7 / C11 / BC1）缺的是**同一个东西**——全仓树视图与四类结构缺陷的判定标准（C4 的阻塞条件「孤儿判定标准」、C5/C11 的盘点基准、C7 的合法重叠形态、BC1 的立废依据）；「跑偏」与 I4 断言正词「偏离」一词双写；`AGENTS-audit.md` §五 沉淀退役规则自交付以来零实装（两轮报告「已沉淀」态恒为 0）。审计需要从「checker 复读机」收敛到它不可替代的核——盲区发现、闭环复审、覆盖率增长。

## What Changes

- **`norms/core/AGENTS-audit.md` 修订（判定标准入文）**：
  - 新增树结构缺陷判定词族：**孤立**（节点入度为零且无占位 / 未建 / 已退役声明）、**重叠**（两节点同域双占，语义判据锚 `./norms/core/AGENTS-docs.md` §1.3 同主题切分条款）、**断层**（父声明存在而子缺失，路径断裂）、**偏离**（边在、子在、但子节点与父矛盾）；判定核心判据 = **无父必声明，声明必可指认**（与体系声明制哲学同构）
  - I4 括注口语词「跑偏」退役（正词「偏离」已在其断言中）；`retired-names.yaml` 不动（非能力名）
  - C4 断言改写解阻：对象域从 norms/ 权威正文扩到全仓活跃面，孤儿判定 = 入度零且无占位声明
  - C5 / C11 断言改写解阻：多源成员互检（N 源两两同值即通过，**不建基准索引**——与 `AGENTS-skill.md` §二「唯一投影」纪律相容）；映射恰一 = 边表父唯一
  - BC1 候选格转正为常设格：叶在位核对（归档 change 声称产物 ↔ HEAD 实存）
  - N1 / N2 / N6 / N7 标记「机械面已沉淀（引擎 = `check_norms`）」，语义面保留——`§五` 沉淀规则首批实装，报告「已沉淀」态自此可用
- **`skills/aind-project-audit/scripts/tree_view.py`（新增引擎）+ `tests/test_tree_view.py`**：树视图动态构建（六种既有边形态统一识别：markdown 链接 / §锚 / 上游引用条款 / 映射表行 / 迭代页脚 change 清单 / config context 目录）→ 四类缺陷扫描（入度扫描 / 多源互检 / 叶在位 / 同域候选对池）+ `--json` 机读面
- **`norms/agents-defaults.yaml`**：树视图候选池取值段（shingle 预筛阈值、扫描范围、排除面）——按 §六.5 默认值分离
- **明确不做（边界）**：C7 白名单内容裁决（引擎只出候选，豁免面人裁独立进行）；checker 自指检测（F-210 线，check_norms 域）；C6 主干同步免核口径修订（独立小 change）；C9（blocked_by=F-206，台账线）

## Capabilities

skip_specs: true（`.openspec.yaml` 已声明）——本 change 为规范内容变更（`AGENTS-workbench.md` §一：规范内容变更 [必须] 走 skip_specs，不建 spec delta；`openspec/` 不承载 specs），无 spec 级行为变更面。

- New Capabilities：无
- Modified Capabilities：无

## Impact

- **规范面**：`norms/core/AGENTS-audit.md`（主修订：词族 + 判据 + 格断言改写 + 沉淀标记，元数据版本 bump）；`docs/reference/norm-map.md`（AGENTS-audit.md 主题行同步，`check_norm_map` 把关）
- **取值面**：`norms/agents-defaults.yaml`（树视图阈值段）
- **skill 面**：`skills/aind-project-audit/scripts/` + `tests/`（引擎 + 单测）；`.dsh/` 镜像同步（`local_copy_sync` 把关）
- **下游消费**：`aind-project-audit` 每轮跑格消费新断言与引擎（机械格扩容：C4/C5/C11/BC1 从未检查面转为可跑格）；`check_norms` 不变（树视图引擎是审计时跑的机械格，不作 per-commit 全局守卫——全量扫描成本不匹配提交节奏）
- **上游锚**：`docs/charter.md` §六（活动闭环）、`norms/core/AGENTS-audit.md` §二/§三/§五（既有谓词/矩阵/沉淀规则）、`norms/core/AGENTS-docs.md` §1.3（重叠语义判据锚）、`docs/reference/skill-map.md`（交付树成员投影）；技术方案层该层不存在——树四缺陷判定标准属跨项目通用规范（Q1 归属 norms），随本 change 入规范正文，不另立 `docs/technical/` 篇（先例：add-project-audit-system 同构处理）

## 触碰路径

```
norms/core/AGENTS-audit.md
norms/agents-defaults.yaml
skills/aind-project-audit/scripts/
skills/aind-project-audit/tests/
docs/reference/norm-map.md
.dsh/
```
