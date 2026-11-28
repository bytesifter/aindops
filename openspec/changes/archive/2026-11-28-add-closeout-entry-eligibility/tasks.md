# Tasks

## 1. 资格判定（先测后实现）

- [x] 1.1 写用例：`skills/_shared/tests/test_worktree_merge_check.py` 增五例——`(a)` 空载体（`master..HEAD=0` ∧ 无未提交 ∧ 无远端 ref）→ `no-closeout-object`；`(b)` 仅有 `dev-notes/` 证据改动 → `evidence-refresh`；`(c)` 含 `skills/x.py` 改动 → `eligible`；`(d)` `ls-remote` 不可达 → `eligible`（fail-closed）；`(e)` 携带 1 个活跃 change → `eligible`。验证：实现前 (a)-(e) 红。
- [x] 1.2 实现 `closeout_eligibility(dirpath)`：三条件按 design D1 求值，输出 `eligibility` 对象（`state` / `paths` / `judged_by` / 不可判原因）；`judge()` 输出增该字段。验证：1.1 五例转绿；既有用例不回归。
- [x] 1.3 实现 D2 可减面：复用 `gate.paths` 单一权威（来自同批 `skip-tests-for-non-program`），[禁止] 在本文件另存前缀清单。验证：改 `agents-defaults.yaml` 的 `gate.paths` 后判定随之变化；文件内无第二份前缀常量。

## 2. 三结局落实

- [x] 2.1 `skills/_shared/references/gate-rubric.md` 增 `eligibility` 判据行：`eligible` / `evidence-refresh` / `no-closeout-object` 三态语义 + fail-closed 默认（不可判即 `eligible`）。验证：行内三态齐备且写明「[禁止] 判成不达标」。
- [x] 2.2 `skills/and-feature-admit/SKILL.md` 与 `skills/and-feature-qualify/SKILL.md` 入口义务段接停止条件：`no-closeout-object` → 停 + 记因 + 载体交 `and-env-tidy`（[禁止] 自行删除）。验证：两处条文含该态与交接对象；`check_skill_copy_sync.py` rc=0。

## 3. 证据刷新轻路径

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` 增轻路径条：`evidence-refresh` → 同树重取证（重跑 checker + 内容面），**不重走全层、T2 不重跑**，结论记 `refreshed` + 留痕「原指纹 / 新指纹」。验证：条文含三要素（不重走 / 不重跑 / 双指纹）；`check_norms.py .` rc=0（若该文件属受管面）。
- [x] 3.2 实现硬边界：轻路径仅在 diff ⊆ 证据 / 文书面时启用；出现任一程序面路径 → 作废转 `eligible`。验证：用例——证据面改动 → `refreshed`；混入 `norms/x.md` 语义级改动 → 转 `eligible` 并记原因。

## 4. 台账写产物落点

- [x] 4.1 `skills/and-workitem-register/references/ledger-standards.md` §九 增落点句：register / grade / close / dispatch 产物 [必须] master 侧独立提交，[禁止] 经 feature 分支承载进收口链。验证：条文与 §九「独立提交」条不冲突、无重复规则。
- [x] 4.2 实现冲突检测：feature 分支携带 `dev-notes/issues.md` / `backlog.md` / `milestones.md` 改动 → 输出冲突 finding 并停。验证：用例——携带台账改动 → finding 命中且 `allowed=false` 记录原因；不带 → 不产生噪音。

## 5. 顺序不变量与同批协同

- [x] 5.1 实现 D6 顺序：资格判定先于 `program_surface` 判定；资格非 `eligible` 时 [禁止] 计算 `program_surface`。验证：用例——`no-closeout-object` 时输出中 `program_surface` 为 `null` 或标注「跳过原因」。
- [x] 5.2 `skills/_shared/references/closeout-orchestration.md` §一 编排序列更新为「资格 → 改动性质 → 全跑 / 短路」。验证：序列图与两 skill 义务段一致；`check_skill_copy_sync.py` rc=0。

## 6. 集成与 bootstrap

- [x] 6.1 `python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_core_snapshot.py` rc=0。验证：三命令 rc=0。
- [ ] 6.2 bootstrap 双指纹留痕（本 change 触碰 `worktree_merge_check.py` / `gate-rubric.md` / `verify-standards.md`）：分支口径 fp / master 口径 fp 两列入准出报告。验证：两列可复算。
- [ ] 6.3 合并后 master 侧复核（[禁止] 以 bootstrap 当层证据豁免）。验证：复核结论入收口报告。
- [ ] 6.4 实跑一次 `evidence-refresh` 场景（可用本迭代某轮仅证据改动触发），记录 `refreshed` 落位与双指纹。验证：输出含 `refreshed` 与两指纹。

## 7. 前置与台账

- [ ] 7.1 记 F-108 前置未闭的 follow-up（`gate.paths` 面清单在 F-108 结论落地后需复核一次）到实施发现清单，交 master 侧登记。验证：准出报告「实施发现 + 待登记清单」含该条。
- [ ] 7.2 归档后由 `and-feature-admit` 关闭 F-132。验证：行移入关闭索引且依据指本 change。
