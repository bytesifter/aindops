# 单元测试报告 relocate-app-artifacts-out-of-machine

- 时间：2026-10-09 23:01:47
- 应用：andops
- 分支：feature/relocate-app-artifacts-out-of-machine
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.5

## 摘要

- 用例数：42
- 通过：42
- 失败：0
- 覆盖率：未统计（本次为规范 / skill 文本与脚本变更）
- 结论：pass

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| pytest `skills/_shared/tests`（42 项） | pass | `python -m pytest skills/_shared/tests -q` → 42 passed |
| 规范一致性检查器 `check_norms.py` | pass | 退出码 0，errors 0 / warnings 0 |
| 副本同步检查 `check_skill_copy_sync.py` | pass | `skills/` vs `.opencode/skills/` 0 处不一致 |
| 机器 skill `bash -n`（7 个脚本） | pass | baseline.env / machine.sh / provision.sh / configure-runtime.sh / prepare-runtime.sh / purge.sh / orphans.sh |
| 精确 grep：`BASE_IMAGES` / `基础镜像` in `skills/and-machine` | pass | 命中 0（移动项无残留） |
| 101 只读校验 5.4：`machine.sh --help` 无「基础镜像」；`check.sh` 全 PASS | pass | check 退出码 0 |

## 关键风险

- 本次变更以规范 / skill 行为标准文本 + 机器脚本为主，无 Python 逻辑改动；原 42 项共享模块单测全绿，未见回归。
- `.opencode/` 副本随源同步后经 `check_skill_copy_sync.py` 校验一致。
