# 测试计划：recast-worktree-audit-report-for-human-reading

## 总览与决策摘要

本轮迭代为 `and-worktree-audit` 盘点报告的**纯口径文本重铸**：实现面仅两个标准文件（`audit-standards.md` §七 重写 + `SKILL.md` 编排指针）+ 装配面镜像副本，`skills/_shared/` 采集面脚本、deploy 入口、声明面、cli、运行时契约全零改动（方案见 `../../proposals/recast-worktree-audit-report-for-human-reading/README.md`，需求见 `../../requirements/recast-worktree-audit-report-for-human-reading/README.md`）。被测对象是「报告产出物本身的形态与纪律遵从」——其天然验证面是实跑：0.5 口径首跑报告已在 master 执行入口产出并提交（`dev-notes/analysis/20261107-worktree-audit-twoface-run.md`，提交 `cc17ee6`），承担 e2e 层判定载体；systest 层激活承载仓内静态守卫与既有测试基线的集成复跑（skill 契约守卫 / 规范一致性检查 / 装配面同步检查 / openspec 严格校验 / pytest 基线回归）；unit 豁免（本轮未触及任何被测代码单元，无新代码行为）。

覆盖映射（需求项 → 验证面）：

- R-1、R-2、R-3、R-4（§七 两面口径 + 身份列 + 排版禁令 + 组装顺序）：**e2e 判定载体** = 0.5 首跑实跑报告——两面结构齐备（结论页头条计数 / 只读声明 / 动词要点 / 残留清单含「它是什么」列；证据附录逐对象判据字段投影 + 复跑命令）、禁令自检通过（对结论页 grep `∧` `¬` `(` 与 7 位短哈希无命中，自检曾抓到并修正一处全角括号违规后方落盘）、每条判定带 `#` 编号回指、头条人工对账一致；突发异常感知未决项已在该报告版本记录收口。
- R-5、R-6（SKILL.md 指针式同步 + 装配面与守卫）：**systest 承载**——`check_skill_contracts.py` 退出 0、`check_norms.py` 通过、`check_skill_copy_sync.py`（或 `local_copy_sync.py --check` 语义）装配副本一致、`openspec validate --strict` 通过、pytest 既有测试基线零回归。
- R-7（实跑验收）：即 e2e 判定载体的验收判据本身（见上）；历史 3 份报告零改动经 `git status dev-notes/analysis/` 核验（仅新增报告文件）。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮未触及被测代码单元：skills/_shared 引擎脚本与 cli 零改动，改动面为口径文本（audit-standards.md §七）+ 编排指针（SKILL.md）+ 装配镜像副本，无新代码行为，无可单测单元"
  - layer: systest
    stance: needed
    reason: "改动命中 skills/ 与工作台结构，须在仓内集成面复跑静态守卫与既有测试基线（check_skill_contracts / check_norms / check_skill_copy_sync / openspec validate --strict / pytest 回归），确认口径重写未破坏技能契约、规范一致性与装配面同步"
  - layer: e2e
    stance: needed
    reason: "被测对象是报告产出物本身的形态与纪律遵从，天然验证面是实跑——0.5 口径首跑报告（dev-notes/analysis/20261107-worktree-audit-twoface-run.md，提交 cc17ee6，已在 master 落盘）即判定载体：两面结构齐备 + 禁令自检通过 + 头条人工对账一致；部署域全动词演练按入口语义在本轮 qualify 取证时一并执行"
```

## 通过标准（先于实现）

- systest：声明面单位 andops 的仓内守卫全绿——`check_skill_contracts.py` 退出 0；`check_norms.py` 通过；装配副本检查一致；`openspec validate --strict` 通过；pytest 全量通过（基线 240 passed 零回归）。qualify @ 115 入口复跑取证，`code_fingerprint` 与本轮被测树（merge 后终态）一致。
- e2e：判定载体 = 0.5 首跑实跑报告（`cc17ee6`）——结论页 ≤ 约 20 行、头条含在途 / 残留 / 待确认计数与 tip、要点为动词行分组不排序、每条判定带 `#` 编号、禁令 grep 自检通过、附录编号与结论页一一对应、历史报告零改动；部署域全动词演练随本轮取证按入口语义执行，产出 e2e 两件套证据。
- static：声明面强制（独立于表态），shell-syntax 按入口 `test --layer static` 语义执行，rc = 0，`code_fingerprint` 与被测树一致。
- 装配面：`local_copy_sync.py` 执行留痕；源树与 `.opencode/skills/and-worktree-audit/` 副本逐文件一致。
- 指纹纪律：三方案（本目录 + requirements + proposals）先于一切取证落盘并提交；证据在 merge master 后的终态树采集。

## 覆盖取舍

按「验证成本 × 风险」：本轮风险面在**报告口径遵从与人读形态**（e2e 强覆盖：实跑产物直接验收 + 禁令可 grep 自检）与**技能契约 / 装配面一致性**（systest 承载：守卫套件 + 基线回归），非运行时行为（deploy / 声明面 / cli / 采集面脚本零改动）——故不为纯文本重铸激活 unit，无可单测的新代码路径。
