# Proposal

## Why

两道门禁把「历史迭代」拖进了当前迭代的门禁面，违反「每迭代只校验自己」：

1. **第 4 门（迭代↔change 双向一致）**：`iteration_binding` 以「本分支触碰的全部迭代目录」为判定面。修复历史迭代的运行期清单（`lifecycle.json`）会把那些迭代算作「被触碰」，于是它们 README 声明的历史 change 被要求由当前分支携带 → 假「声明了没做」（本轮实测：3 份历史清单合法化后多出 10 条 undeclared）。
2. **第 9 门（C 表闭集）**：`check_lifecycle_object_list.py <仓库根>` 全仓扫描，任何历史迭代的清单不合规都会让当前迭代红——历史债变成「不修就永远阻塞后续迭代」。

用户裁决的原则：**每个迭代只关注自己的门禁；历史问题应记录并统一修复，未修复也不影响后续迭代。**

## What Changes

- `iteration_binding()` 增 `iteration` 参数：显式给定时只判**当前迭代**（`judge()` 解析出的迭代），不再汇总 `touched_iterations`。
- `check_lifecycle_object_list.py` 增 `--iteration <名>`：只校验该迭代目录的 `lifecycle.json`；缺省仍全仓（供审计 / 治理面用）。
- `verify-standards.md` §三 第 9 门命令改为带 `--iteration <迭代>`，并写明「历史实例由审计 / 治理面统一修复，不阻塞本轮门禁」。
- 历史债务的记录与统一修复归台账 / 审计面（本 change 不动历史数据、不扩门禁范围）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（`iteration_binding` 判定面 + `judge` 调用）
- `skills/_shared/tests/check_lifecycle_object_list.py`（`--iteration` 过滤）
- `skills/and-feature-qualify/references/verify-standards.md`（第 9 门命令与口径）
- `skills/_shared/tests/test_worktree_merge_check.py`、`skills/_shared/tests/test_check_lifecycle_object_list.py`（回归）
- 台账承接：本轮 iterate 新发现（无预派发行；master 侧登记）

## 上游引用

- 迭代↔change 绑定：`norms/flow/AGENTS-openspec.md` §六
- C 表契约：`norms/core/lifecycle-object-contract.md` §四
- 门禁编排：`norms/core/closeout-orchestration.md` §一
- 先例：本批 `fix-norms-root-arg`（门禁口径收窄同类）
