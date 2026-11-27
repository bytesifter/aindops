# Tasks

## 1. checker 前置断言（先测后实现）

- [x] 1.1 写用例：`skills/_shared/tests/test_check_norms.py` 增「传入 `norms/` 子目录」用例——断言 rc=2 且 findings 恰 1 条（issue 含「根 AGENTS.md」）；「传入仓库根」用例断言 rc=0。验证：实现前 `norms` 用例红（当前 rc=1 / findings=23），`. ` 用例绿。
- [x] 1.2 实现：`skills/_shared/tests/check_norms.py` 的 `main()` 在 `norm_files()` 之前断言 `(root/"AGENTS.md").is_file()`；不成立 → 单条 finding + `return 2`（stderr 同句用法提示）。验证：1.1 两用例转绿，且 `python skills/_shared/tests/check_norms.py .` rc=0。

## 2. 标准文档修正

- [x] 2.1 `skills/and-feature-admit/references/integration-standards.md` §8.4 命令改 `python skills/_shared/tests/check_norms.py .`，并补「参数 = 仓库根（含根 `AGENTS.md`），不是 `norms/`」。验证：按该行字面执行 rc=0。
- [x] 2.2 `skills/and-feature-qualify/references/verify-standards.md` §三门表去重：`C 实例存在` 保持 12、`副本同步结果` 改 13，并同步门表内对「第 12 门」的引用。验证：`Select-String '^\| 1[23] \|'` 无重复门号；仓内「第 12 门」引用均指向 C 实例存在。

## 3. 同步与集成复核

- [x] 3.1 运行 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills` 运行期副本；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。验证：两命令 rc=0，副本与源面一致。
- [x] 3.2 复跑两形态并记录：`check_norms.py .` → rc=0 / errors=0；`check_norms.py norms` → rc=2 / findings=1；结论写入本迭代验证报告证据。验证：数值与 1.1 断言一致。

## Workflow follow-up

- 归档后由 `and-feature-admit` 关闭台账 F-63 与 F-163（依据 = 本 change 名 + merge SHA + 归档路径）。
