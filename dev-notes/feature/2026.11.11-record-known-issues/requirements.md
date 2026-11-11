# 迭代需求：2026.11.11-record-known-issues

- 分支：feature/record-known-issues
- 批次：2026.11.11

## 需求清单

- R-1 给「实施中发现的问题」建立唯一落点：在 `docs/roadmap.md` §七 内新增 `### 7.1 已知问题（状态快照）`，以固定列（编号 / 问题 / 证据短指针 / 影响 / 状态 / 去向）登记当代待处置问题。
- R-2 把「发现即登记」落成可执行义务：验证收尾与准入收口时，本轮发现的缺陷 [必须] 入表或标 `暂缓` + 复议触发点，[禁止] 仅在报告中留「实施中发现」而不给去向。
- R-3 表自身定位写死并可判：状态快照、状态与关闭以「去向」列为准、不参与门禁与验收；`docs/roadmap.md` 元数据（`版本` / `最后更新`）随改动刷新。
- R-4 本仓自用装配面从 `.opencode` 迁到 `.dsh`：声明面（`andops.yaml`）与机器面（`machines/`）随迁，重复技能镜像与死命令面删除。
- R-5 去掉 4 处 `.opencode` 硬编码（入口机器指针、引擎 `_machine_pointer`、声明面键校验、声明面注释），并清掉守卫里的三份重复常量。
- R-6 产品侧补「选择 / 切换宿主」流程：`and init` 的 `--target` 缺省不再静默取 `opencode`（无事实即报错要求显式），已装异宿主时 fail-closed 并给指引，[禁止] 产出双声明面。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 缺陷当前无归属，报告随迭代归档即冻结；不先建表，后续一切登记都无处可落 |
| R-2 | P0 | 只有落点没有义务，下次仍只会写在报告里——落点会被绕过 |
| R-3 | P1 | 定位声明缺失会让表被当成验收输入，产生错误的阻断/放行语义 |
| R-4 | P0 | 声明面住在已不存在的宿主壳里，任何依赖声明根的 skill/入口都在读错位置 |
| R-5 | P1 | 硬编码让「声明面根」无法成为唯一解析入口，换宿主必炸 |
| R-6 | P1 | 双声明面会把项目打到 `declaration_root` 分裂态（不可用），且新项目会被静默装错宿主 |

## 判据摘要

- R-1：`docs/roadmap.md` §7.1 存在表格，`F-xx` 行数 = `design.md` D2 行数，且编号唯一、状态取值 ⊆ {待修, 已派发(<change>), 暂缓, 已关闭(...)}。
- R-2：`and-feature-qualify/references/verify-standards.md` 与 `and-feature-admit/references/integration-standards.md` 各含一条「实施中发现必带去向」义务，且 `check_skill_contracts.py` 退出 0。
- R-3：roadmap §十 含「§7.1 问题表定位」一条；文件尾 `最后更新` / `版本` 与本次改动一致；`check_norms.py .` 退出 0。
- R-4：`declaration_root.py .` 输出 `.dsh`；`.opencode/` 不存在；`.dsh/{andops.yaml,machines/active,.andops-manifest.json}` 齐备；`and-env-ready` 的 S0 面 PASS。
- R-5：`deploy.sh` 与 `worktree_merge_check`/`check_declaration_keys` 内 `.opencode` 硬编码清零；`check_skill_contracts.py` 中 `HOST_DIRS` 与 `host_dirs()` 各 1 份。
- R-6：`and init` 无 `--target` 且无声明面 → 退出非零并提示 `--target`；已装 `.opencode` + `--target dsh` → 拒绝且不生成 `.dsh/andops.yaml`；`node --test cli/test/*.test.mjs` 全绿。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
