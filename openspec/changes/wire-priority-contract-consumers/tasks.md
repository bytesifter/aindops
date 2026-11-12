# Tasks

> 五段按依赖排列：判据正文先修订（F-34 裁决先落）→ 台账迁移与 checker 同轮落地（D6 耦合，守卫不可单独红）→ 分发副本 → 消费方指针 → 迭代目录与三件套（`AGENTS-docs.md` §1.8 产出义务：进入实施的迭代 [必须] 随迭代建立，非纯文档不豁免）→ 集成验证。实施在 feature worktree（`AGENTS-project.md` §5.3），实施时 [禁止] 触碰 `.dsh/.andops-manifest.json` 既有未提交改动（design Context）。

## 1. 判据修订（norms/AGENTS-priority.md 0.1 → 0.2）

- [x] 1.1 记法改独立列：§二步骤 4「写行内」改「写评分列」；§七 问题行记法改「新增『评分』列（插『影响』与『优先级』之间），写 `总分 [D1,D2,D3,D4,D5]`，『证据（短指针）』列只放证据指针」；需求行记法同步改「`## 优先级` 表新增『评分』列（插『序号』与『优先级』之间）」。验证：`grep "追加\|写行内"` 于该文件 0 命中，新措辞含原子格式示例
- [x] 1.2 §六 落 F-34 裁决（问题侧 P0 语义 = 阻断；在途与否由状态表达，只影响取数不影响档位，`P0 + 暂缓` 非法）；§十「P0 行状态必须为待修」句随裁决同步（改「待修 ∨ 已派发；暂缓非法」）；§九 执行入口括注「（后续 change 接线）」随本 change 落地更新；文件尾版本 0.1 → 0.2。验证：`check_norms.py .` 退出 0，且版本字段为 0.2

## 2. 台账迁移与 checker 同步（同轮落地）

- [x] 2.1 `check_issue_ledger.py`（源面）：`OPEN_HEADER` 增「评分」列至 9 列、位置解包 9 变量、docstring「开放 9 列」；新增断言——评分列匹配 `^\d{1,3} \[\d,\d,\d,\d,\d\]$`、P0 行状态 ∈ {待修, 已派发(<change>)}、`P0 + 暂缓` 报错。验证：单测对新夹具全绿
- [x] 2.2 `test_check_issue_ledger.py`：夹具 `VALID` 改 9 列（评分列填合法记法）；新增坏样例——评分格式非法、`P0 + 暂缓`、以及 `P0 + 已派发` 合法正例。验证：`pytest skills/_shared/tests/test_check_issue_ledger.py` 退出 0
- [x] 2.3 台账迁移（`dev-notes/issues.md`）：脚本化——开放表头与分隔行加「评分」列、22 行分数自证据列尾迁入评分列（裸记法）、三行「（首评：…）」注记撤销、证据列恢复纯指针、表头定级行改双锚点指向（§D9 校准锚 + 本 change design 校准补遗）、版本 1.5 → 1.6。验证：迁移脚本机械断言全过——9 列、评分列格式、证据列无 `；<总分> [` 残留、22 行总分按权重复算一致
- [x] 2.4 同轮验证守卫闭合：`check_issue_ledger.py` 对真实台账 rc=0。验证：命令输出含 `[issue-ledger] OK`，且此步与 2.1–2.3 在同一提交内（中间态守卫不单独红）

## 3. 双分发面同步

- [x] 3.1 `.dsh/skills/_shared/tests/check_issue_ledger.py` 与 `test_check_issue_ledger.py` 自源面复制同步，提交圈定文件清单（不含 `.andops-manifest.json`）。验证：两副本 `git diff --no-index` 为空，`git status` 无清单外文件混入

## 4. 四 skill 指针接线（消费方义务）

- [x] 4.1 `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 的 `references/` 标准各加一行「登记与定级按 `norms/AGENTS-priority.md` §七记法执行」指针，[禁止] 复述判据正文；四处源面改动的 `.dsh/` 部署副本同轮同步（D6）。验证：四源文件 grep 指针各命中 1 处且不含判据维度 / 权重 / 标签表内容，八文件（源 + 副本）逐一 `git diff --no-index` 为空

## 5. 迭代目录与三件套（`AGENTS-docs.md` §1.8 产出义务）

- [x] 5.1 建 `dev-notes/feature/2026.11.12-wire-priority-contract-consumers/`：README.md（页脚 `**批次**：2026.11.12` + `**change 清单**：wire-priority-contract-consumers` + `**内容面**：norm`）+ 三件套（requirements.md 需求优先级表按判据 §七 v0.2 首用「评分」列；design.md 迭代技术方案；test-plan.md）。验证：三件套结构与 `skills/_shared/templates/dev-notes/` 模板骨架一致，需求表评分列记法合法且逐行带依据

## 6. 集成验证

- [ ] 6.1 全量守卫：pytest 全量 + `check_norms.py .` + `check_issue_ledger.py`（真实台账）三项退出 0。验证：三项命令输出留痕于迭代 `test-reports/`，`P0 ⇒ 待修` 与评分格式断言各有一次真实命中路径

## Workflow follow-up

- 实施与验证在 feature worktree 进行，经 `and-feature-qualify` 准出、`and-feature-admit` 准入收口（master 侧）。
- 准入收口时关闭 F-34（裁决落判 + 断言上线），关闭依据记本 change；F-22 的 `P0 + 已派发` 读法自此由 checker 断言背书。
- 判据 §六 的 tie-break 空白（并列总分取数顺序）如需机械化，另立 change，不在本轮。
