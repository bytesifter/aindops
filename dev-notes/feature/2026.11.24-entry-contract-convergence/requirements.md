# 迭代需求：entry-contract-convergence

- 分支：feature/entry-contract-convergence
- 批次：2026.11.24

## 需求清单

- R-1 测试 Job 的执行树在提交时刻固定：Job 真正执行的内容 = 提交时的 HEAD 树，运行期不被并发 git 动作（`fetch` / `checkout` / `reset --hard`）替换。
- R-2 执行树身份可机械校验：句柄 `fp8`、快照身份记录、当前树指纹三处可比对；树漂移时给出可操作信号而非静默卡死。
- R-3 脏树不得提交测试：按指纹排除面过滤后仍有未提交 / 未跟踪改动时拒提交，杜绝「证据标 HEAD 指纹、实际跑未提交内容」。
- R-4 共享执行树快照不成为新的长期残留：无认领行引用即清、随 ns 回收，且不新增生命周期对象类型。
- R-5 契约测试的沙箱基座在目标机链之后仍然有效：主 shell 不再破坏 `EV_ROOT` / `EV_LATEST`，其后离线组自持沙箱。
- R-6 组 (17) 的假绿不得被当作通过：入口拒跑不得使「非零退出」类断言侥幸通过，守卫须先在缺陷树上判红。
- R-7 17 系断言可判定化：17-a / 17-b / 17-d / 17-e 由「单看退出码」改为「非零退出 + 具体文案」配对断言，17-c 补「提交路径被调用」。
- R-8 异步族动词在帮助面可见：`--help` 同时列出 `wait` 与 `test --collect`，且项目文档写明 `--branch` 缺省派生与 detached 后果。
- R-9 detached 树的失败现场自解释：`wait` 与 `test --collect` 的 NotFound 报错点名「当前树为 detached」并给出显式 `--branch` 处置。
- R-10 deploy port 动词面在架构与参考文档层与跨项目权威一致：改为「权威指针 + 必备/可选计数 + 本 adapter 暴露差异」，不再以五动词闭集表述。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | master 集成验证（T2）的证据可信度依赖它；G1 实测一次卡死 46 分钟且无信号 |
| R-2 | P1 | 无三合一判据时「运行时撕裂」不可发现，属证据诚实性缺陷 |
| R-3 | P1 | 与 R-1/R-2 同源；不拒脏树则 R-1 的「执行树 = 指纹树」立即失守 |
| R-4 | P2 | 回收面；不新增对象类型，风险可控 |
| R-5 | P1 | 组 (17) 7 条红的根因；不修则其后离线组持续失供 |
| R-6 | P1 | 假绿直接污染 T2 结论（每轮需人工判红） |
| R-7 | P1 | 同组另一侧；与 R-5/R-6 同一测试文件、同一轮落地 |
| R-8 | P2 | 可发现性；每轮 admit 需补参数才能用 `wait` |
| R-9 | P2 | 同 R-8 的现场面；提示为建议性、不改判定 |
| R-10 | P2 | 文档口径；影响新 adapter 评估与审计取数，不阻断闭环 |

## 判据摘要

- R-1：apply 体含只读 `/src` 卷与 `emptyDir` `/work`；`_tree/<fp8>/tree.meta` 四键（`source` / `sha` / `fp8` / `created_at`）齐；容器 args 以 `cp -a /src/. /work/` 起首；G1 复现时 Job 正常到终态。
- R-2：`tree.meta` 缺失 / 与句柄不符 / 当前树漂移三档均拒收且文案点名两侧指纹与快照 `sha`；三档失败后快照、一次性域与认领行仍在。
- R-3：排除面外存在未提交改动时默认档 `die` 并点名首个路径；`ANDOPS_ALLOW_DIRTY=1` 下同一脏树可提交（测试缝生效）；排除面内（证据件）不触发。
- R-4：collect 摘完认领行后若无其他认领行引用该 `fp8` 则快照目录消失；有在途引用则不清理；`sweep_orphans` 只清年龄 ≥ `JOB_TTL` 且无引用的目录。
- R-5：`grep -nE '^\s+unset EV_ROOT EV_LATEST' deploy/tests/entry-contract.test.sh` 零命中；`env -u EV_ROOT -u EV_LATEST` 命中 ≥ 5 处（四条目标机链 + (6n) 既有正例）。
- R-6：破树（未修且 kubectl 可用）时新增 7 条守卫全红（汇总 `pass=230 fail=14`）；修复后全绿；若守卫在缺陷树上不能判红则该守卫不成立。
- R-7：17-a / 17-b / 17-d / 17-e 每条含「非零退出 + 文案」配对；在临时入口副本上删改对应文案后该断言判红（副本不落仓库）。
- R-8：`--help` 输出含 `wait` 与 `--collect`；`deploy/README.md` 含 `detached-` 与「HEAD 短 SHA」；`usage` 动词行数为 8。
- R-9：以 `--branch detached-<hex>` 触发 NotFound 桩时 `stderr` 含「detached」与「显式传 `--branch」；`不在预期 ns` 仍恰好命中 2 处。
- R-10：`docs/architecture/system-model.md:133` 与 `compatibility.md:26` 含 `./norms/AGENTS-deploy.md` §三 指针与「必备 7 / 可选 2」计数；adapter 暴露计数 = 分发分支数（8）；`grep -rn "build / up / check / smoke / recycle" docs/` 零命中。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

> 说明：本迭代对 `./norms/AGENTS-deploy.md` §三 / §五 / §八 的修订随 `and update` 分发，属规则同步而非下游项目手工改造；下游无需承接动作。
