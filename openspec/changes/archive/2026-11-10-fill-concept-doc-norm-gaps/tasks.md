# Tasks

## 1. 迭代三件套（实施准备）

- [x] 1.1 建立 `dev-notes/feature/2026.11.08-fill-concept-doc-norm-gaps/` 三件套与 README：requirements.md 含 `R-<n>` 序号需求项与下游承接项（固化第三篇实物 → mynewapi 删 spec → 第三篇复检 → refocus 对齐，均记为承接非本 change 任务）；design.md 指引读本 change design.md；test-plan.md 按模板机器读表态段表态；README 页脚含 **分支** `feature/fill-concept-doc-norm-gaps` 与 **批次** `2026.11.08`；验证：三件套齐备且二级标题覆盖模板骨架，互引可检（R 项被 test-plan 引用）

## 2. 概念文档立法（norms/AGENTS-docs.md §1.3）

- [x] 2.1 M1 骨架收编：「写什么（骨架）」改为类型骨架条目——保留解释型四段，收编对比型（场景 → 维度 → 对比表 → 判定结论）与机制型（结构性矛盾 → 必要形态 → 代价 → 边界），附「先识别主题类型再选骨架 + 混合型按主类型、辅类型补充」规则；同步更新 §2.3 检查清单概念文档行为「按类型选骨架」；验证：三种骨架与「是什么 / 何时写」声明职责并读自洽，check_norms 0 错
- [x] 2.2 M2 定量正面判据：不朽端纪律新增「机制论证 [必须] 由可复算关系承载（恒等式、量纲、单调性、序关系、上下界）；自造术语仅可作命名助记，首次出现 [必须] 随文解释」（自含表述，不引用 AGENTS-article.md §3.3）；验证：与端别判据、四项质量线并读无冲突
- [x] 2.3 M4 + M5 同主题与溯源：新增同主题多篇三条（每篇声明终点、点名交界概念、[禁止] 复述已论证链，复述 = 重复论证链、指认引用不算）与溯源锚条款（submodule / 上游只读子树以符号名为锚、行号仅辅助，泛化精确端「符号 > 行号 > 取值」）；验证：与精确端纪律失效顺序并读一致，无强度不一重复
- [x] 2.4 M7 案例根治：案例路径改 `docs/concepts/stateful-inference/`，B 篇实违描述改「历史样本」措辞，删除「清偿归 mynewapi、本规范体系不清偿」记账句，显式声明「规范不记账，下游状态以下游对齐记录为准」；验证：案例全文无 as-of 绑定的下游状态断言，端别判定演示链可复演

## 3. 图表与环境无关（norms/AGENTS-docs.md §1.4）

- [x] 3.1 M3 图表二选一：「[推荐] 用 Mermaid 绘制流程图、时序图」改为「Mermaid 或纯 ASCII 二选一」，ASCII 字符集 `+ - | > < ^ v * x` 并附理由注记（等宽不漂移、可 diff、可 grep）；验证：新字符集与现行 explore 工作流画图规约一致（含 `^`）
- [x] 3.2 M6 环境无关：§1.4 新增 docs 全域条款——[禁止] 主机名、内网地址、真实会话标识、个人目录绝对路径、凭据入文档，示例同类取值 [必须] 用占位符；验证：条款措辞为 docs 全域适用而非概念文档专属

## 4. article 分工与下游边界（AGENTS-article.md、AGENTS-openspec.md）

- [x] 4.1 M1 分工修正：article 头注「docs 管格式 / article 管内容质量」改为按产物分工表述（概念文档骨架权威在 docs §1.3，文章骨架权威在本文 §3.2），§3.2 补分工注记一行、条目正文不动；验证：§3.2 对比型条目仍保留「选型建议」终点段，头注不再有二分旧表述
- [x] 4.2 M8 下游边界：AGENTS-openspec.md §一 新增条目——说破 §六.9「openspec/ 不承载 specs」经关系继承对下游项目适用；去重三条（规范已覆盖条文 [禁止] 复制为本地 spec、本地增量 [必须] 标注所补缺口、规范补齐后复制条文 [必须] 删除）；回收钩子（规范补齐缺口的变更 [必须] 在下游承接项中声明随之失效的下游条文）；验证：与 §六.9 及关系继承条款并读无强度不一重复

## 5. 引用方向元规则与检查器（TDD）

- [x] 5.1 M9 元规则正文：AGENTS.md §六.4 内补引用方向条件——承载义务 / 判据的引用 [必须] 满足「A 加载 ⇒ B 加载」，不满足时义务 [必须] 本地完整表述（先例指出处闸门），纯导航注记豁免；验证：谓词式表述可覆盖「文档项目里 article 命中而 docs 不加载」反例，归表述规范族不新增孤立条目
- [x] 5.2 编写测试：`skills/_shared/tests/check_norms.py` 新增引用方向检查用例三态——①「本地完整表述 + 分工注记」形态判合规 ②非触发层文件承载式引用触发层文件判违规 ③纯导航「见 X」判豁免；验证：pytest 单跑新用例三态齐
- [x] 5.3 实现代码：check_norms.py 实现跨层承载引用清单化检查（v1 半机械：输出清单供 AI 复核，不硬阻断；「本地完整表述 + 权威注记」列入合规样式）；验证：pytest 全绿且对现行 norms 输出零误报

## 6. 元数据与整体验证

- [x] 6.1 元数据升位：`norms/AGENTS-docs.md`、`norms/AGENTS-article.md`、`norms/AGENTS-openspec.md`、`AGENTS.md` 四文件「最后更新」（2026-11-09）与「版本」各升一位，确认无重复行；验证：四文件尾部元数据行唯一且格式合规
- [x] 6.2 整体验证：跑 `skills/_shared/tests/check_norms.py`（0 错）与 `skills/_shared/tests/` 全量 pytest（全绿），`openspec validate fill-concept-doc-norm-gaps --type change --strict` 通过；验证：三命令退出码均为 0

## Workflow follow-up

- 实施完成后经 /and-feature-qualify 固化为可合并分支、推送（准出）；经 /and-feature-admit 合入 master 并收口（归档在 master 执行）。
- 归档后分发面随 `and update` 生效，目标项目无本地动作即继承新判据。
- 下游承接项由 mynewapi 自建 change 执行（change 限单项目）：固化第三篇实物（kind-mountain 游离态，先落分支）→ 删 `openspec/specs/explainer-docs/`（Q1 残量转 config.yaml context）→ 第三篇按收编骨架复检 → refocus-stateful-inference-docs 对齐。
- P9「题目契约保真」收编另行立项，不在本 change 范围。
