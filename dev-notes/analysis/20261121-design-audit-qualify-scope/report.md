# 设计文档体系审计（qualify 内容面审计 · 指定文档形态）

- 时间：2026-11-21 09:12
- 审计载体：and-design-audit（audit mode：observe→assess，只读不自动修）
- 触发：`and-feature-qualify` 内容面审计路由（closeout-orchestration §三；迭代页脚 `**内容面**：design`）
- 对象（skill 入参「指定文档」形态）：根 `README.md` + `docs/charter.md` + `docs/architecture/system-model.md` + `docs/reference/skill-map.md` + `docs/reference/loops.md` + `docs/README.md`
- 范围收敛声明：全项目文档体系审计是手动触发的独立动作，不在 qualify 内容面审计范围；本轮按 skill 入参收敛到本轮触碰文档。收敛依据：base-definition §三（可逆且可记账 → AI 自主决定手段并留痕）。
- 口径：文档审计报告（模型完备，未命中规范门禁）

## 规范引导发现（Step 0）

- 项目根 `AGENTS.md` → 规范体系 = `norms/`（本仓自指）；项目类型 = 程序项目（`deploy/` + `cli/` 标志）。
- 适用规范集：AGENTS-docs（文档结构 / 元数据 / 豁免）、AGENTS-writing（语言 / 模态）、AGENTS-project §6.3（细化链）、AGENTS-glossary（术语索引）、docs/README §6（文档纪律）。

## 文档模型抽取（Step 1 · 节选本轮相关，必引依据）

| doc_type | location | structure | content | 规范依据 |
|---|---|---|---|---|
| charter | docs/charter.md | 章节体（§一..§九）+ 页脚 | why/what/scope/status；单一模型只在 system-model；事实与判断分离 | docs/README §2 / §6；charter §九 |
| architecture | docs/architecture/ | 枚举分篇 + 导航 | 单一权威（五环 / 对象 / 权限 / 接口 / 扩展缝） | docs/README §2；system-model §1 |
| reference | docs/reference/ | 查表 + 计数口径 | 不叙事；一文件一主题 | docs/README §2 / §6 |
| 根 README | README.md | 简介 / 内容 / 快速开始 / 协作约定 | 项目面描述 | AGENTS-docs §2.3 |
| 元数据 | docs/** + 根 README（本轮惯例） | 页脚 最后更新 + 版本 | 版本 = 生效产品版本 | AGENTS-docs §1.4 |
| 语言 / 模态 | 全部产物 | — | 简体中文；模态一律方括号；禁 SHALL / MUST | AGENTS-writing；AGENTS.md §六.3 |

**自检**：无 doc_type 落点冲突 / 空缺 → 进入三关（规范门禁未命中）。

## 三关判定

| 关 | 文档 | 判断 | 规范依据 | 现状 | 基于规范的修改方向 |
|---|---|---|---|---|---|
| 位置 | 六文件 | 通过 | docs/README §4 目录树；AGENTS-docs §1.8 | 全部在规定落点（docs/charter.md、docs/architecture/、docs/reference/、根 README.md） | 无 |
| 结构 | system-model / skill-map / charter / loops / docs-README / 根 README | 通过 | system-model §1（单一权威）；docs/README §6（元数据 / 一文件一主题）；AGENTS-docs §1.4 | §3 新小节 + 表格；§6 三表 + 计数口径；缺行融入既有列表；六文件页脚齐 | 无 |
| 内容 | 六文件 | 通过（附注 2 条） | AGENTS-writing（语言 / 模态）；AGENTS-glossary（职责节）；AGENTS-docs §1.8 | 中文；模态方括号；链接可达；两部分表述跨文档一致 | 见 findings |

## findings（事实记录，不分级）

1. **内容关 · docs/architecture/system-model.md · 通过（附注）** · 规范依据：AGENTS-glossary（职责 = 体系名词索引）· 现状：新术语「skill 部分 / 机制部分」未入 AGENTS-glossary 索引 · 修改方向：规范未规定新术语即时入索引义务；如需补录走 norms 修宪 change（`norms/` 在本 change 授权面外，归 master 侧裁决）。
2. **内容关 · 迭代 README × worktree_merge_check.py · 通过（附注）** · 规范依据：AGENTS-docs §1.8「迭代身份权威」声明 `**分支**` 行已删除、不再作为判定依据 · 现状：引擎 `iteration_binding` 通过（按声明判定），但身份解析仍依赖 `**分支**` 行（缺失 → mismatch → `plan_source=null` → 表态段被吞、三层视同 needed；本轮已按近期迭代惯例补行后闭合）· 修改方向：规范未规定引擎实现口径；裁决去向 = 实施发现交 master 侧登记。

## 结论

双口径 = **文档审计报告**（本文件）；规范门禁未命中（无 doc_type 冲突 / 空缺）。findings 0 条不合规，2 条事实附注（均给出 master 侧去向）。

**最后更新**：2026-11-21
**版本**：0.1
