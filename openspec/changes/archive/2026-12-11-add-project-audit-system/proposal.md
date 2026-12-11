# Proposal

## Why

本仓迭代已至 449 归档 change / 日均 20+ 提交，单人 + AI 迭代，细节无人全程掌握。现有审计资产两块：①四个合规审计 skill（norm / design / implementation / upstream），拿声明查现实，逐声明或逐新生成粒度；②发现层空白——标准之间的冲突、标准与历史脱节、声明与现实的聚合缝隙、边界模糊无人系统查。首跑实证该层能抓合规层抓不到的问题：F-205（4 篇 docs 页脚落后实质修订 17–20 天）、F-206（台账决策反转记录被 close 压缩删除，权威源自相矛盾），均由对拍 + 历史 replay 引擎发现，有可复现命令，非个人判断。

同时，四个审计 skill 与发现审计共享约 80% 骨架（Step 0 路由表定位、只读纪律、双口径报告、规范驱动运行时抽取），且 A↔A 谓词空间已被 norm-audit 占大半（C7 真重叠、C5/C11 部分重叠）——五个并列审计入口是矩阵化之前的特例堆积，catalog 审计类条目 9 个持续膨胀注入面（D-45：28 个 skill SKILL.md 合计 218KB、description 约 20KB，无预算门）。审计面应收敛：**项目 + 文章两个 skill**。

## What Changes

- **新增规范** `norms/core/AGENTS-audit.md`：审计唯一权威——对象模型（A 架构 / B 迭代 / C 代码 + 规范双重身份 + HEAD 取数原则 + 审计面边界声明）、四谓词（P1 一致 / P2 顺序 / P3 存在 / P4 界）、全量检查矩阵（五组 28+1 格：四家合规面保真翻译为规范面 / 文档面 / 代码面 / change面 组，新发现面 10 格 + BC1 候选格）、循环语义（五态对账 / 复审规则 / 状态复用台账）、域外排除（业界基线）、产出与边界（只发现不修 / 待登记清单 / finding→checker 沉淀规则）
- **新增 skill** `skills/aind-project-audit/`：审计面唯一项目域入口（能力 · 只读发现）——单骨架 + 分域 references（norm-face / docs-face / code-face / change-face）+ 首批机械脚本（footer_freshness.py / tag_closeout.py + 单测）
- **迁移退役四个审计 skill**：aind-norm-audit / aind-design-audit / aind-implementation-audit / aind-upstream-audit 逐个对标翻译为格子组 → 退役删除目录 → `retired-names.yaml` 登记 → 全 catalog「走 5 审计 skill」措辞替换为「走 aind-project-audit / aind-article-validate」
- **登记面**：根 `AGENTS.md` §二.2 审计触发行、`agents-defaults.yaml` triggers 段、`docs/reference/skill-map.md` 与 `mode-matrix.md`（−4 +1，净 −3）、env-diagnose / env-inspect / worktree-audit / feature-assess 描述措辞重分类为「判定 / 盘点能力（流程内嵌，非审计面）」——流程接线不动
- 不实施 F-205 / F-206 修复（去向已登记独立拟立 change）；不修改 worktree_gate / classify / inventory 等引擎与门禁行为

## Capabilities

### New Capabilities

- 不适用：本仓 `openspec/` 仅作变更工作台，不设 specs（AGENTS.md §六.9），`.openspec.yaml` 已声明 `skip_specs: true`

### Modified Capabilities

- 不适用（同上）

## Impact

- `norms/core/AGENTS-audit.md` 新增进 core 层（触发型加载：注入成本按 §六.8 Q2 = 代价中等走触发型规范文件）
- `skills/aind-project-audit/` 新增随包分发面；四个旧 skill 目录删除 + retired-names 登记（活跃面 0 命中纪律）
- catalog 波及面：十余处 SKILL.md 反触发行措辞替换（"走 5 审计 skill"→新指向）；`skill-map` / `mode-matrix` 净 −3 行；env/worktree/assess 四件措辞重分类
- 只读能力：不触碰门禁引擎，不参与准出 / 准入门禁（定位同问题台账，见 `dev-notes/issues.md` 文件头）
- 报告连续性：旧审计报告按归档面读（历史不追溯）；新报告落 `dev-notes/analysis/<日期>-project-audit/`（循环对账表双口径）
- 上游依赖：C9 blocked_by=F-206；C3 / C5 / C7 / C11 blocked_by=原料（checker 自描述清单 / N1 盘点 / 白名单）——均不入本批实现，矩阵内标 `blocked_by`
