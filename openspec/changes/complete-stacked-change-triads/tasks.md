# Tasks

> 文档影响分析（`norms/AGENTS-docs.md` §三）：本 change 的产物本身就是文档簿记（9 个 README），不触发契约面变更，无下游承接项。
> 上游引用完整性（`norms/AGENTS-project.md` §6.3）：上游 = 迭代三方案母本（`dev-notes/{requirements,proposals,test-plans}/add-runner-go-image/`）、①③④落地层契约（`openspec/changes/<change>/`）、`norms/AGENTS-test.md` §3.1（计划口径与等价捷径）、`norms/AGENTS-docs.md` §1.8（三方案齐备与对齐）。无缺层。
> 通用约束（design.md D1 / D5）：①③④ 的 per-change 文件为母本的 scope 提取视图，文件头标注母本权威，[禁止] 引入母本之外的新需求 / 新决策（D1）；⑤ 自身无堆叠母本，为**独立迭代视图**，上游指针指向本 change 的 proposal / design 全文（D5，admit 第三轮拦截后范围扩展）。

## 1. ① add-capability-unit-selection 三方案

- [x] 1.1 新建 `dev-notes/requirements/add-capability-unit-selection/README.md`：从母本 R-1 提取（能力单元选择：`--only` 窄路径、`pre` 闭包展开、risk 门不放宽），带 R-1 序号标识与判据摘要，引用落地契约 `openspec/changes/add-capability-unit-selection/`。验证：文件含至少一个二级标题与 R-1 锚，内容不超出母本 R-1 范围
- [x] 1.2 新建 `dev-notes/proposals/add-capability-unit-selection/README.md`：从母本 D1 提取决策（`capabilities.tsv` 声明驱动、选择集 = 指名单元 ∪ pre 闭包、risk=env 照旧触发确认门）及备选理由；正文含 change 名 `add-capability-unit-selection`（`docs_triad` 硬判据）。验证：正文可检索到 change 名字符串，决策与母本 D1 一致
- [x] 1.3 新建 `dev-notes/test-plans/add-capability-unit-selection/README.md`：`test-stances` 表态段 unit=needed、systest=needed、e2e=not_needed（reason 非空：只改机器域供给选择表达面，无 ns 消费面）；覆盖映射 R-1 → unit（契约守卫）/ systest（`capability-selection.test.sh`）/ 静态检查（shell-syntax）。验证：`extract_declared_stances` 解析无错，三态与 design.md D2 一致

## 2. ③ align-runner-image-ownership 三方案

- [x] 2.1 新建 `dev-notes/requirements/align-runner-image-ownership/README.md`：从母本 R-3 提取（runner 镜像规范层归属：§十 机器半枚举含 runner、§八 平台件口径 + §4.14 指针、§二.2 只读消费依赖登记、glossary 三词条），带 R-3 序号标识，引用落地契约。验证：文件含二级标题与 R-3 锚，内容不超出母本 R-3 范围
- [x] 2.2 新建 `dev-notes/proposals/align-runner-image-ownership/README.md`：从母本 D4 + D5 提取（归属取附着式不动五层模型；跨域依赖登记 §二.2 只读消费）及备选理由；正文含 change 名 `align-runner-image-ownership`。验证：正文可检索到 change 名字符串，决策与母本 D4 / D5 一致
- [x] 2.3 新建 `dev-notes/test-plans/align-runner-image-ownership/README.md`：三层 not_needed 各带非空理由（文档 / 规范型：运行时行为零增量，由 unit 层 norms 检查器在分支级静态守护，不构成本 change 计划义务）；覆盖映射注明 R-3 的守护面。验证：`extract_declared_stances` 解析无错，三层均为 not_needed 且 reason 均非空

## 3. ④ unify-base-image-naming 三方案

- [x] 3.1 新建 `dev-notes/requirements/unify-base-image-naming/README.md`：从母本 R-4 提取（「基础镜像」唯一写法、`base 镜像` 入 `retired-names.yaml` 防回潮），带 R-4 序号标识，引用落地契约。验证：文件含二级标题与 R-4 锚，内容不超出母本 R-4 范围
- [x] 3.2 新建 `dev-notes/proposals/unify-base-image-naming/README.md`：从母本 D6 提取（统一到中文写法的多数决理由 + 词级台账机械拦回潮）及备选理由；正文含 change 名 `unify-base-image-naming`。验证：正文可检索到 change 名字符串，决策与母本 D6 一致
- [x] 3.3 新建 `dev-notes/test-plans/unify-base-image-naming/README.md`：三层 not_needed 各带非空理由（用词变更零行为增量；I2 旧名扫描 0 命中由 `check_skill_contracts.py` 在分支级静态守护）；覆盖映射注明 R-4 的守护面。验证：`extract_declared_stances` 解析无错，三层均为 not_needed 且 reason 均非空

## 4. 机械自检与对照复核

- [x] 4.1 `docs_triad` 逐键自检：以①③④ change 名为键各跑一次（`worktree_merge_check.py` 导入调用），三 change 的 requirements / proposals / test-plans 均 ok、cross_refs 均 ok、reasons 为空。验证：任一键无 missing / hollow / broken 输出
- [x] 4.2 表态段批量解析：对三份新 test-plans 跑 `extract_declared_stances`，① 得 `{unit: needed, systest: needed, e2e: not_needed}`，③④ 各得三层 not_needed，error 均 None。验证：解析结果与 design.md D2 逐项一致
- [x] 4.3 检查器回归：`check_norms.py` 与 `check_skill_contracts.py` 复跑，无新增问题；旧名扫描对新增簿记文本 0 新增命中。验证：两检查器退出 0 / errors=0，与改动前基线一致
- [x] 4.4 母本对照复核（门禁 AI 层预演）：逐 change 核对视图内容 ⊆ 母本对应 R / D 项范围，语义对齐链（R 项 → 技术决策 → needed 层通过标准）成立。验证：复核结论留痕于 change 汇报，无视图外内容

## 5. ⑤ 自身三方案（范围扩展：admit 第三轮拦截，design.md D5）

- [x] 5.1 新建 `dev-notes/requirements/complete-stacked-change-triads/README.md`：从本 change proposal「Why」提取（门禁键缝：分支键与 change 键在堆叠分支上分裂、per-change 问责簿记缺失即拦截），独立迭代视图体例（上游指针 = `openspec/changes/complete-stacked-change-triads/proposal.md`），带 R-1 序号标识与判据摘要。验证：文件含至少一个二级标题与 R-1 锚、正文可检索 change 名 `complete-stacked-change-triads`、内容不超出 proposal 范围
- [x] 5.2 新建 `dev-notes/proposals/complete-stacked-change-triads/README.md`：从 proposal「What Changes / 范围排除」与 design D1~D5 提取决策（D1 提取视图单源约束、D2 表态分档、D3 边界收口、D4 指纹后果接受、D5 自身纳入与独立迭代体例）及备选理由；正文含 change 名 `complete-stacked-change-triads`（`docs_triad` 硬判据）。验证：正文可检索 change 名字符串，决策与 design.md 一致
- [x] 5.3 新建 `dev-notes/test-plans/complete-stacked-change-triads/README.md`：`test-stances` 表态段三层 not_needed 各带非空理由（纯文档簿记：运行时行为零增量，unit 层 norms / 契约检查器在分支级静态守护，不构成本 change 计划义务）；覆盖映射注明 R-1 的守护面。验证：`extract_declared_stances` 解析无错，三层均 not_needed 且 reason 均非空，与 design.md D5 一致
- [x] 5.4 机械自检与对照复核（范围扩展部分）：`docs_triad('complete-stacked-change-triads')` 四项全 ok；`extract_declared_stances` 解析⑤ test-plans 得三层 not_needed 且 error 为 None；对照复核视图内容 ⊆ 本 change proposal / design 范围。验证：reasons 为空、解析 error None、复核结论留痕于 change 汇报

## Workflow follow-up（闭环归属，非本 change 任务）

- master 锚解析缺陷修复（`skills/and-feature-qualify/SKILL.md:51` 一行双引用）→ **已落地**：master `24fcb81` 拆行修复，本分支已随 merge `4f913fa` 带入（unit 预期转绿，待重验证取证）。
- merge master 同步（已并入 `4f913fa`）、目标机重验证（unit / systest / e2e / static，指纹已变 `1d6e115`；目标机待 115 载体定案）→ `and-feature-qualify` 闭环。
- admit 重评（拦截解除由用户确认）、① 分支 ref 与工作树删除 → `and-feature-admit` / `and-env-tidy` 闭环。
