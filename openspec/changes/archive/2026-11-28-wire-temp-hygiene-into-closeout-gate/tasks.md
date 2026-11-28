# Tasks

## 1. 判据接口暴露（先测后实现）

- [x] 1.1 写用例：`skills/_shared/tests/test_check_stray_files.py` 增例——`collect_stray_files(root)` 对「未跟踪且不在排除面」的件返路径清单；对 `temp/` 与 `.gitignore` 覆盖件返空；退出码语义仍由 `__main__` 承担（函数不 `sys.exit`）。验证：实现前红。
- [x] 1.2 实现接口暴露：把 `check_stray_files.py` 的判定主体提为 `collect_stray_files(root) -> list[str]`，`__main__` 改为调用它再决定退出码；`EXCLUDED_PREFIXES` 与「只判 `??`」口径**原样不动**。验证：1.1 转绿；`python skills/_shared/tests/check_stray_files.py .` 行为不变（rc 与输出同前）。

## 2. 引擎机械面接入

- [x] 2.1 引擎 `judge()` 增 `stray_files` 字段（`state` / `paths` / `judged_by`），违规路径进 `reasons`；消费**同一** `collect_stray_files` 函数，[禁止] 复制判据。验证：字段出现在 `--json` 输出；构造违规树时 `reasons` 含违规路径。
- [x] 2.2 `skills/_shared/references/gate-rubric.md` §一 机械面增一行：`stray_files.state == violation` → `fail`（fail-closed），判据点指 `check_stray_files.py`。验证：行落位；`check_norms.py .` rc=0。
- [x] 2.3 写用例：`(a)` 未跟踪散落件 → `fail` + 路径列出；`(b)` 仅 `temp/` 内件 → 不违规；`(c)` `.gitignore` 覆盖件 → 不违规；`(d)` 排除面（`.dsh/` 等）内件 → 不违规。验证：实现前 (a) 红、(b)-(d) 绿，实现后四例全绿。

## 3. 两处消费点接线

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` 增提交前守卫条：提交前跑 `stray_files` 判定（判据引用 rubric §一），违规 → 先处置（`git add` 正式化 / 迁入 `temp/` / 删除）再提交。验证：条文含两处置路径且声明「本判定不删件」。
- [x] 3.2 `skills/and-feature-admit/references/integration-standards.md` 增收口复跑条：收口提交前复跑同一判定，违规 → 停。验证：条文引用同一字段名；既有 T2 序列未被改写。
- [x] 3.3 接线用例：两消费点在生产代码路径中确实调用（grep 断言调用点存在且为同一函数名），防「已落地未接线」复发（F-179 教训）。验证：`test_check_stray_files.py` 或新断言覆盖调用点存在性。

## 4. 分档与边界

- [x] 4.1 确认执行腿分档落文：检测面 [禁止] 删除任何件；处置归人（`git add` / 迁 `temp/` / 删除）；删除仍须走 `safety-redlines.md` §三 授权通道与 `reclaim-contract.md`。验证：`safety-redlines.md` 与 rubric 行口径一致、无「检测即删除」表述。
- [ ] 4.2 记 `check_stray_files.py` 未在 `BOOTSTRAP_RULE_FILES` 的风险点：它现在是门禁行为的组成部分但不在规则文件集内，未来改动它不会触发 bootstrap。产出一条「是否纳入规则文件集」的决策项到实施发现清单，交 master 侧登记。验证：待登记清单含该条。

## 5. 集成与 bootstrap

- [x] 5.1 `python skills/_shared/local_copy_sync.py`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_core_snapshot.py` rc=0。验证：三命令 rc=0。
- [ ] 5.2 bootstrap 双指纹留痕（本 change 触碰 `worktree_merge_check.py` / `gate-rubric.md`）：分支口径 fp / master 口径 fp 两列入准出报告。验证：两列可复算。
- [ ] 5.3 合并后 master 侧复核（[禁止] 以 bootstrap 当层证据豁免）。验证：复核结论入收口报告。
- [x] 5.4 实跑一次违规场景（在本迭代临时构造未跟踪件）确认 `fail` 与路径列出，再处置后复跑转绿；保留两轮输出片段。验证：输出含违规路径与转绿结果。

## 6. 台账与归档

- [x] 6.1 清理本 change 期间产生的临时件（回归 §5.2 自身义务，尤其 `temp/` 外的调试文件）。验证：`git status --porcelain -uall` 无本 change 引入的多余件。
- [ ] 6.2 归档后由 `and-feature-admit` 关闭 F-171。验证：行移入关闭索引且依据指本 change。
