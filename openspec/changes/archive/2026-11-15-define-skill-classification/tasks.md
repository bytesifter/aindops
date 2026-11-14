# Tasks

## 1. 规范：载体 / 包 / mode 类型

- [x] 1.1 重写 `norms/AGENTS-skill.md` 的「skill 类型（流程类 / 能力类 / 入口层）」为「载体与 mode 类型」：skill = 包；mode = 类型单位；flow = 状态 + 终态 + 门；capability = 输出/判定 + 无门/终态 + 可带方法；entry/CLI 是载体不是类型；删除「一个 skill 只承担一种类型」；验证：`check_norms.py` rc=0，文件无「流程类 / 能力类 / 入口层」类型表
- [x] 1.2 把 `AGENTS-skill.md` 的「本仓归类（14 个）」清单改为指针 `docs/reference/mode-matrix.md`（唯一 skill × mode 投影），不再维护第二份清单；验证：文件含 mode-matrix 指针，无 `14 个` / `16 个` 计数清单
- [x] 1.3 改 `skills/_shared/references/mode-schema.md`：明确 capability 可带方法；flow 判据 = 状态 + 终态 + 门；补 checker 规则（`line` / `path` / `contracts` / 禁 skill 级类型标签）；验证：`check_contracts.py` rc=0，文件含方法 / 三校验
- [x] 1.4 在 `AGENTS-skill.md` 或 `mode-schema.md` 写「mode 数量 ≠ 类型错误」：mode 由权限路径 / 终态 / 门决定；`machine-manage` 5 mode 是对象生命周期；不写「所有 skill 必须单 mode」；验证：两文件含该边界句，无“必须单 mode”硬规则
- [x] 1.5 F-40 Q2/Q4：在重写 `AGENTS-skill.md` 时删除死引用 `ops-skills-manual.md`、补齐章号；验证：死链 grep 0，`check_norms.py` rc=0，Q2/Q4「已修」证据留痕
- [x] 1.6 F-40 Q5：删除 skill 级清单后，`AGENTS-skill` 无 14/16/17 计数；W3/W4/W6 的计数任务由本 change 取代；验证：文件无计数清单，Q5「已修」证据留痕

## 2. docs 同步

- [x] 2.1 改 `docs/technical/mode-system.md`：补「capability 可带方法；步骤不等于 flow」；验证：`check_docs.py` rc=0，文件含方法句
- [x] 2.2 改 `docs/reference/mode-matrix.md`：明确它是唯一 skill × mode 清单；验证：文件含“唯一”句，`check_docs.py` rc=0
- [x] 2.3 校验 `docs/architecture/system-model.md` 的 skill / mode / 类型段与新定义一致；不一致则改；验证：`check_docs.py` rc=0，三处术语一致

## 3. 描述（SKILL.md description）

- [x] 3.1 审计本 worktree 16 个 `SKILL.md` 的 frontmatter `description`（W6 落地后 17）：找「流程类 / 能力类 / 入口层」类型标签与 mode 表矛盾；列冲突清单；验证：清单落 change 报告或 tasks 备注，覆盖 16 个
- [x] 3.2 只改冲突项：改为「做什么 / 输入 / 输出 / 反触发」；需要说类型时写「本 skill 的 `<mode>` 是 `<flow|capability>`」；验证：`grep -c "流程类\|能力类\|入口层" skills/**/SKILL.md` 为 0（历史 changelog 除外）
- [x] 3.3 在 `AGENTS-skill.md` §三 或 `mode-schema.md` 补 description 规则：类型不进 description，只进 mode 表；验证：norm 文件含该句
- [x] 3.4 description 范围守门：审计后若需重写 >5 个，停止并另立文案 change，不硬改 16 个；验证：审计清单计数留痕

## 4. 检查器

- [x] 4.1 改 `skills/_shared/tests/check_skill_contracts.py` 的 `mode_issues()`：`line` ∈ 5 线；`path` token ⊆ 6 权限；capability 路径不含 `gate`；`contracts` ∈ 契约族或 `—`；验证：本 worktree 16 skill（W6 落地后 17）rc=0
- [x] 4.2 增加「禁 skill 级类型标签」断言：SKILL.md / description 出现「流程类 / 能力类 / 入口层」即报；验证：负样例被拒，正样例通过
- [x] 4.3 更新 `skills/_shared/tests/test_check_skill_contracts.py`：正 / 负样例覆盖 line / path / contracts / skill 级标签；验证：`pytest skills/_shared/tests/test_check_skill_contracts.py -q` 全绿
- [x] 4.4 跑本 worktree 16 skill：列出不合规项并修正；占位 release 显式豁免；验证：`check_skill_contracts.py` rc=0

## 5. 边界与记录（本 worktree 内）

- [x] 5.1 D-06 边界：不实施「所有 skill 单 mode 化」；D-06 记录仍归 W6，W7 只引用；验证：本 change 不新增 skill、不拆 skill，proposal/design 含“不实施 / 记录归 W6”句
- [x] 5.2 F-40 已修证据：记录 Q2/Q4/Q5 已修；Q1 归 W4、Q3 归 F-37；F-40 保持「待修」；本 change 不写 `issues.md`；验证：证据留痕，`git diff -- dev-notes/issues.md` 为空
- [x] 5.3 Q1/Q3 边界：W4 管 F-40 Q1，F-37 管 Q3；本 change 不改根 `AGENTS.md` 的 business 层、不改 priority 规范；验证：本 change 不触碰 `AGENTS.md` / `AGENTS-priority.md`
- [x] 5.4 隔离确认：本 worktree 的 `openspec list` 只有 W7，没有 W3/W4/W6；跨 change 更新不在本 worktree 执行；验证：`openspec list --json` 只含 `define-skill-classification`

## 6. 集成与收口套件

- [x] 6.1 跑 `check_norms.py` / `check_contracts.py` / `check_docs.py` / `check_skill_contracts.py`：全部 rc=0；验证：四条命令 rc=0
- [x] 6.2 跑 `pytest skills/_shared/tests -q`：全绿；验证：0 failed
- [x] 6.3 同步运行期副本 `local_copy_sync.py` 后 `check_skill_copy_sync.py` rc=0；验证：副本一致
- [x] 6.4 用 `and-machine-manage` 做样例复核：5 mode（3 flow + 2 capability）按“对象生命周期”解释；W6 不在本 worktree，不与 `and-requirement-harvest` 联检；验证：其 mode 表与 `mode-schema` 一致

## Workflow follow-up

- 本 change 现在在独立 worktree / 分支 `feature/define-skill-classification`（基于 master）；与 W1-W6 的 `feature/closeout-refactor` 分开。
- W7 先 apply / qualify / admit 并入 master；之后原 `feature/closeout-refactor` worktree 同步 master，再做 W3/W4/W6 的 `update-change`：
  - W4：Q2/Q4 任务移出（本 change 已修）；
  - W3/W4/W6：计数任务改为校验 `mode-matrix`；
  - W6：五轮从义务改为推荐方法。
- F-40 保持「待修」；Q2/Q4/Q5 已修记录随 W7 报告；Q1 交 W4、Q3 交 F-37；全部子项关闭后 master 侧 `and-workitem-ledger` 整条关闭。
- W7 独立后需要自己的迭代三件套：`dev-notes/feature/2026.11.14-define-skill-classification/`（README / requirements / design / test-plan），否则 qualify 会判无迭代。
- 归档前 `openspec validate` 通过；`skip_specs: true`，不创建 specs。
