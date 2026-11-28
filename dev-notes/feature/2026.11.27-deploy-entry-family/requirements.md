# 迭代需求：deploy-entry-family

- 分支：feature/deploy-entry-family
- 批次：2026.11.27

## 需求清单

- R-1 入口迭代解析可显式指认：`test --iteration <目录名>` 钉住证据根，使分支名与迭代目录名不一致（多段分支归一有损 / 重命名 / detached 检出）时仍能落证据，不再靠补页脚 `**分支**` 行或改分支名临时对齐。
- R-2 显式迭代按名精确解析：目录名 [必须] 符合单段 `<YYYY.MM.DD>-<feat_dir>` 且实际存在，页脚声明了与当前分支不符的 `**分支**` 行即拒绝；[禁止] 模糊匹配与发明目录。
- R-3 契约测试 ns 零新增泄漏：一轮契约测试派生的每条分支（`BRANCH` / `GUARD` / `D6D` / `D6M` / `ITER`）的 ns 在退出时都被回收，空分支不发回收。
- R-4 契约 ns 存量可经入口收敛：`prune --scope ns` 按契约派生形态 + 年龄门筛候选，存在活动对象（`Running`/`Pending` pod 或 `active>0` Job）即跳过，`--dry-run` 与 `--yes` 分档。
- R-5 应用制品清理判据落地：`prune --scope images` 的候选由调用方显式指认，保留集 = 引用快照 ∪ 镜像清单全集 ∪ 显式 `--keep`，删除以 digest 为单位并事后复验，产出四态。
- R-6 看管侧按四态记账：治理报告 [必须] 逐态计数（已回收 / 已不存在 / 仍被引用 / 删除失败），入口返回 `not_applicable` 记「候选空集（事实）」。
- R-7 dev-notes 迭代身份口径与声明制一致：`dev-notes/README.md` 不再把页脚 `**分支**` 当身份权威，并删除「worktree = 分支 = feature」恒等式。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 F-02 评分 55 [4,2,1,3,4]：入口每次解析若靠临时对齐，声明制不可复核；解锁 detached / 多段分支两类场景 |
| R-2 | P1 | 与 R-1 同一条链路的前置判据；错误解析会把证据写进别的迭代目录（不可逆的落点污染） |
| R-3 | P1 | 台账 F-33 评分 56 [3,5,1,1,3]：存量已累积 30 个 ns，且每轮契约测试仍在新增 |
| R-4 | P1 | 同 F-33：存量收敛是「可机械收敛」的另一半；不做则 R-3 只能止血不能清账 |
| R-5 | P1 | 台账 F-53 评分 52 [3,4,1,2,2]：看管标准 :67 的清理义务长期落成「记原因跳过」 |
| R-6 | P2 | 与 R-5 同链的记账形态，避免 `not_applicable` 与「跳过原因」混同；代价低 |
| R-7 | P1 | 台账 F-10 评分 50 [2,4,1,2,4]：新建迭代按旧 README 抄页脚必写出规范外字段（本轮已有实证） |

## 判据摘要

- R-1：`deploy.sh test --layer static --branch <无关分支> --iteration <本迭代目录>` 证据落该迭代 `test-reports/`，且 `ns` 仍由 `--branch` 派生；`--iteration` 与双段 `EV_ROOT`/`EV_LATEST` 同时给时以 `--iteration` 为准并输出忽略提示。
- R-2：契约组 (22) 五场景全绿——形态非法 / 多段路径 / 空值 / 不存在 / 页脚分支冲突各自非零退出，声明制页脚放行。
- R-3：契约组 (23) 断言五条分支各发起一次回收、均走显式 `--ns`、空分支零调用。
- R-4：契约组 (24) 六场景全绿——契约形态且过年龄门才入选；活动 pod 跳过；`--yes` 后 `delete ns` 实际发出且记「已回收」。
- R-5：契约组 (25) 八条断言全绿——空候选 `not_applicable`、未命中保留集报待删且不发 DELETE、快照/`--keep` veto、`--yes` 后 DELETE + 复验、快照采集失败一律「不应删」。
- R-6：`norms/flow/governance-standards.md` 该条含「四态」「`not_applicable`」字样；`check_norms.py .` rc=0。
- R-7：`Select-String -Path dev-notes/README.md -Pattern "worktree = 分支"` 零命中；文件含 `**批次**` 与 `**change 清单**` 示例；`check_norms.py .` rc=0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 下游项目（经 `and update` 继承） | `norms/agents-defaults.yaml` 新增 `deploy.contract_ns_reclaim_age_days`（缺键时入口兜底 7，无迁移义务）；入口 `test` 增 `--iteration`（增量参数，旧调用形态不变） | 否 | 无 |
