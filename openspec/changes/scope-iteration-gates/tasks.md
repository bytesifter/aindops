# Tasks

## 1. 引擎：绑定只判当前迭代（先测后实现）

- [x] 1.1 写用例：`test_worktree_merge_check.py` 增「历史迭代被触碰」场景——当前迭代 + 另一历史迭代（README 声明未携带的历史 change）→ `iteration_binding.iterations == [当前迭代]` 且 `status=ok`。验证：实现前旧行为下 `status=violated`（红）。
- [x] 1.2 实现：`iteration_binding()` 增 `iteration` 参数（给定即只判该迭代）；`judge()` 传入已解析的迭代名。验证：1.1 转绿；既有 binding 用例不回归。

## 2. checker：`--iteration` 过滤（先测后实现）

- [x] 2.1 写用例：根内放「当前合规 / 历史不合规」两份实例——缺省全仓 rc=1；`--iteration <当前>` rc=0。验证：实现前 `--iteration` 参数不存在（用例红）。
- [x] 2.2 实现：`iter_json_files(root, iteration=None)` 支持过滤；`main()` 解析 `--iteration`（缺省全仓保持）。验证：2.1 两态转绿。

## 3. 标准：第 9 门口径

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` §三 第 9 门命令改为 `check_lifecycle_object_list.py <仓库根> --iteration <迭代>`，并补口径句「历史实例由审计 / 治理面统一修复，不阻塞本轮门禁」。验证：门表该行含 `--iteration` 与口径句。
## 4. 同步与集成

- [x] 4.1 `python skills/_shared/local_copy_sync.py` + `check_skill_copy_sync.py` + `check_norms.py .` 全绿。
- [x] 4.2 本迭代重跑门禁：`iteration_binding.status=ok`；按新命令跑第 9 门 rc=0。验证：两项结论入验证报告。

## Workflow follow-up

- 历史实例债务：由 master 侧 `and-workitem-register` 统一登记（本轮回填台账另行触发）。
