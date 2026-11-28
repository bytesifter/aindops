# Tasks

## 1. 契约归属回退（规范面）

- [x] 1.1 `skills/_shared/references/lifecycle-object-contract.md` §三 B 表 `delete-session` 行：`phase` 收窄为 `discard`、`executor` 收窄为 `and-feature-discard`（单值），`requires` 追加「闲置 ≥ `idle_days`」；§六 变更履历记「归属回退（原 F-94 扩权 tidy）」。验证：该行 `executor` 不含 `and-env-tidy`；`requires` 含闲置门表述；履历含归属回退条目。
- [x] 1.2 同文件 §二 A 表 `session` 行与 §三 对拍：`close_disposition` 为归属唯一声明位，B 表 `executor` 与之同值。验证：两处口径一致（`Select-String 'delete（discard'` 与 `delete-session` 行同时命中且无第三口径）。

## 2. 治理标准：tidy 义务改三件

- [x] 2.1 `norms/flow/governance-standards.md` §五「会话闲置回收」段：tidy 侧义务改为「归档（可恢复）+ 出候选批清单（按 `idle_days` 过滤）+ 显式交接 `and-feature-discard`」，删除执行不在 tidy 侧。验证：该节含三件表述且检索「tidy 删除」0 命中。

## 3. 废弃标准：删除前置与通道分流

- [x] 3.1 `norms/flow/discard-standards.md` §四：删除前置追加闲置复核门——入批须 `idle ≥ idle_days`，删除时刻逐条**复验实时 idle**，未过线者拒收并记 `blocked-human`（保留、交人判、不计异常）；`idle_days` 解析链指针指 `governance-standards.md` §五（不复述阈值）。验证：§四 含「复验实时 idle」与 `blocked-human` 拒收记法。
- [x] 3.2 同文件 §九 通道分流表：会话行 owner 由「本 skill / `and-env-tidy`」改为本 skill 单值；保留批清单形态与 `dry_run` 序列。验证：§九 会话行不含 `and-env-tidy`，且 `dry_run` 序列文本未删。

## 4. skill 面口径

- [x] 4.1 `skills/and-feature-discard/SKILL.md`：入口处的「受控废弃的唯一入口」改为「受控废弃的**实删**唯一入口」，并加指针句「tidy 只归档与出清单，交接见 `./norms/flow/governance-standards.md` §五」。验证：该句含「实删」限定，且指针行存在。
- [x] 4.2 `skills/and-env-tidy/SKILL.md` 义务段：删除 `delete_session` 授权相关表述，改为「出候选批清单 + 显式交接 discard」；保留「会话删除不可逆」的安全提醒（作为下游约束陈述）。验证：义务段 `delete_session` 0 命中，含「交接」表述。

## 5. 安全地板一行同步

- [x] 5.1 `skills/_shared/references/safety-redlines.md` §三「宿主会话删除只经宿主工具」句：owner 列举 `admit / tidy / discard` → `admit / discard`。验证：该句不含 `tidy`，且通道语义（唯一合法通道、前置、授权形态指针）其余部分未改。

## 6. 机械守卫（TDD 对）

- [x] 6.1 编写测试 `skills/_shared/tests/test_check_lifecycle_object_list.py`：新增两用例——① B 表 `delete-session` 的 `executor` 含 `and-env-tidy`（与 A 表 `close_disposition` 不一致）→ 判红；② 单值一致 → 绿。验证：两用例先红后绿（红因断言未实现）。
- [x] 6.2 实现代码 `skills/_shared/tests/check_lifecycle_object_list.py`：增「B 表 `delete-session` executor 与 A 表 `session` 行 `close_disposition` 归属一致」断言。验证：6.1 两用例转绿；存量 `lifecycle.json` 全部仍通过该断言（无新增假红）。
- [x] 6.3 同步与守卫：`python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0；`python skills/_shared/tests/check_lifecycle_object_list.py .` rc=0。验证：四条命令 rc=0（第 4 条原被同批 F-159 的存量 24 处红拦住，待 `fix-legacy-lifecycle-instances` 归一后复跑转绿——[禁止] 以豁免掩盖）。

## 7. 文档影响

- [x] 7.1 文档影响分析：本 change 只改 `norms/flow/` 与 `skills/` 面；实测 `docs/` 仅 1 处 `delete-session` 引用——`docs/reference/contracts/reclaim.md:11`，其表述（「discard 经逐对象授权后执行 `delete-session`」「tidy 不删除会话」）与本 change **一致**，无需改动；故**不外溢文档任务**，豁免声明落本节。验证：该处复核结论记入本行（原「0 命中」断言按实测更正为「1 处且与 change 一致」）。

## 8. 接线用例随契约更新（apply 期补课，准出首轮 unit 暴露）

- [x] 8.1 `skills/_shared/tests/test_session_ops_wiring.py`：两条 F-94 期断言（`test_lifecycle_delete_session_action_row` / `test_tidy_archives_and_deletes_archived_sessions_via_tool`）改写为新契约——前者断言 `phase == discard`、executor 不含 `and-env-tidy`、`requires` 含 `idle_days`；后者改名为 `test_tidy_archives_and_hands_off_sessions_via_tool`，断言 tidy 侧 `delete_session` 0 命中 + 含「不执行实删」「出候选批清单」「交接」，并断言实删落 `discard-standards.md`（含 `idle_days`）。验证：该文件 12 passed；全套 `skills/_shared/tests` + `skills/and-article-validate/tests` 原 2 failed（760 中）转 0 failed。

## Workflow follow-up

- 本 change 的会话删除归属重裁属 F-172；准出 / 准入 / 台账关闭按上层状态驱动，[禁止] 在本 tasks 写收口动作。
- 与在途批 `closeout-gate-shortcut`（F-132 声明 `safety-redlines.md`）同文件异小节：合并阶段若产生冲突，按 design D5 人工复核该一行。
- 触发面缺口（回收时机）不在本 change：D-19 另立 change。
