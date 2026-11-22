# Tasks

## 1. 计数与示例校正（F-106）

- [x] 1.1 `docs/reference/mode-matrix.md` 导语「17 个」改为「28 个」；验证：该文件矩阵行数（`^\| and-`）为 28，与导语数字一致
- [x] 1.2 `norms/AGENTS-skill.md` §二 命名示例中 `and-machine-provision` 的动作段 `manage` 改为 `provision`；验证：该行与 `mode-matrix.md` 的 `and-machine-provision | provision` 一致
- [x] 1.3 `skills/_shared/tests/check_norms.py` 增「文档声明的 skill 计数 = `skills/and-*/` 目录数」断言，失败信息打印两侧实测值；验证：`check_norms.py <仓库根>` rc=0，且把导语数字临时改回 17 时该断言报红

## 2. 入参表规则上移与路径基准统一（F-126 + F-124）

- [x] 2.1 `norms/AGENTS-skill.md` §三 新增「入参表形态」子条，本地完整表述：六列清单与顺序、每列取值闭集（`必填`/`可选`；`—`；`停止并报原因`/`取声明默认`）、两种引擎绑定形态（开关参数 / 动词族）、「参数解析段」判据（`add_argument` / `case "$1"` / `getopts`，注释与文档串里的 `--x` 不算）、脚本路径基准；验证：六列与三项闭集在 norms 内可逐条读到，且 `check_norms.py <仓库根>` rc=0
- [x] 2.2 `skills/_shared/references/skill-input-contract.md` 删除 §二–§三 的规则正文，首段加「规则正文见 `../../norms/AGENTS-skill.md` §三，本文件只留操作面」指针，保留 §一 / §四 / §五 / §六；验证：该文件不再含「表形态（六列，固定顺序）」规则表，`check_skill_contracts.py` 仍全绿
- [x] 2.3 同文件 §3.1 路径基准统一为「相对仓库根、一律 `skills/...` 全路径」，删除 `../_shared/worktree_inventory.py` 示例并补禁止语与守卫拼接理由；验证：文件内不再出现 `../_shared/` 形式的绑定示例，28 份入参表的 I6c 判定保持绿
- [x] 2.4 `norms/AGENTS-skill.md` 结尾「最后更新」改为 2026-11-22、「版本」由 3.1 提升为 3.2；验证：文件尾两行可读且无重复行

## 3. 说明行断言补位（F-127）

- [x] 3.1 `skills/_shared/tests/check_skill_contracts.py` 实现 `I6d`：定位「入参」二级标题 → 该章第一张表 → 向上回溯最近非空行，必须含「加载面零参数」，否则报 `入参表上方缺说明行（I6d）：<skill>`；验证：28 份 `SKILL.md` 全绿
- [x] 3.2 同文件头 I6 说明补 I6d 一行；`skill-input-contract.md` 守护清单由 `I6a / I6b / I6c` 改为 `I6a / I6b / I6c / I6d`；验证：两处文字与实现一致
- [x] 3.3 负例回归：临时删除任一 `SKILL.md` 的说明行，`check_skill_contracts.py` 必须报 I6d 红；验证：红后恢复该行再跑必须全绿

## 4. 复述降指针（F-122）

- [x] 4.1 `skills/and-article-validate/SKILL.md` 删除复述句「判定只作提示，改稿终审在人」，同句末改为 `（判据见 ../../norms/AGENTS-article.md §3.5）`；验证：`grep '改稿终审在人'` 零命中，且该文件仍通过 `check_skill_contracts.py` 的 I4–I7

## 5. 集成复核与副本同步

- [x] 5.1 `docs/reference/skill-map.md` 审计门行的退役术语「两件套」改为 `（机器读面 + 人读面，双文件实现）`；验证：`check_skill_contracts.py` 的旧名命中归零
- [x] 5.2 三个守卫同轮复核：`check_skill_contracts.py`、`check_norms.py <仓库根>`、`check_docs.py` 全部 rc=0；验证：三条命令分别跑，输出无红项
- [x] 5.3 本 worktree 副本自举：`python skills/_shared/local_copy_sync.py` 后 `python skills/_shared/tests/check_skill_copy_sync.py` rc=0；验证：副本面与源面一致，无「0 处不一致」之外的红字

## 6. 迭代层产物（准出门禁输入）

- [x] 6.1 建迭代目录 `dev-notes/feature/2026.11.22-align-skill-capability-surface/`，写 `README.md` 页脚身份锚（`**批次**` = `2026.11.22-align-skill-capability-surface`；`**change 清单**` 含 `align-skill-capability-surface`）；验证：目录存在、页脚两字段可读、change 名精确匹配
- [x] 6.2 写 `requirements.md`：本轮 6 项改动各一条（F-106 / F-124 / F-126 / F-127 / F-122 / skill-map 旧名），每条带台账编号与一句话验收；验证：6 条齐备且与本 change「What Changes」逐项对应
- [x] 6.3 写 `design.md`：只做决策索引（指向本 change `design.md` 的 D1–D6），不复制规则正文；验证：无规范正文复述（`check_norms.py` 的复述检查不新增命中）
- [x] 6.4 写 `test-plan.md`：unit / systest / e2e 三层各一行表态（`needed` / `waived` + 理由）；验证：三层各一行、字段齐全（表态值交人填，不代选）
