# Tasks：add-test-parallelism-and-stage-metering

## 1. spike：套件并发安全审计（D2 前置）

- [x] 1.1 逐套件审计 28 个 `skills/*/tests/*.test.sh` 的临时状态与固定路径（mktemp 隔离 / 唯一路径 / 守卫字面量甄别），产出并发安全清单（逐套件「可直接并行 / 需修 / 需串行」三态）并随迭代留痕；验证方式：清单落 `dev-notes/feature/<迭代>/` 且每套件有结论
- [x] 1.2 修复审计发现的并发不安全套件（预计 1-2 处：改 mktemp 或加互斥说明）；验证方式：被修套件以两实例并发跑通 rc=0（审计结论：0 处需修；并发佐证实测 4 实例交叉全绿，见 `dev-notes/feature/2026.11.12-add-test-parallelism-and-stage-metering/audit-suite-concurrency.md`）

## 2. 规范修订（跨项目并行逻辑显式化）

- [x] 2.1 `norms/AGENTS-deploy.md` §三：增层内并行提交义务（`test --async` [必须] 逐一提交层内全部义务单位，`--app` 过滤除外）；验证方式：条文含 [必须] 标记且与既有动词条目引用一致
- [x] 2.2 `norms/AGENTS-deploy.md` §三：增并行不变量条款（判定只取本 Job 事实 / 计数口径与证据形状不变 / 失败聚合不变 / 证据寻址不变；机制不做约束 + 括号示例）；验证方式：与 §3.2 / AGENTS-test.md §3.2 无主题重复（单一权威指针核对）
- [x] 2.3 `norms/AGENTS-deploy.md` §三：增「多 systest 义务单位合法 + 载体未覆盖 [必须] fail-closed、[禁止] 静默只跑首个」；验证方式：与 AGENTS-test.md §1.1 义务计量口径互引一致
- [x] 2.4 `norms/AGENTS-deploy.md` §三：static 异步句柄语法（身份段 = 检查名）+ collect 静态收证 + 认领锚 `latest/checks/.handle`；wait/collect NotFound 分类语义（首轮拒绝 / 轮中提前失败 / 连接类续报）；验证方式：与既有 `--async` / `wait` / `--collect` 条目合并通读无矛盾
- [x] 2.5 `norms/agents-defaults.yaml` deploy 段新增键：`suite_workers`（缺省 worker 数）、`stage_target_seconds`（阶段目标，初值 240）、控制律参数（K / N_max）；验证方式：`deploy.sh def_deploy_key` 可读取且注释标明消费者

## 3. 入口底座改造（`deploy/deploy.sh`）

- [x] 3.1 `job_poll` 失败三分类（终态 / NotFound / 观测中断）并暴露分类全局变量；wait 首轮 NotFound 显式拒绝、轮中 NotFound 提前失败、连接类维持中断续报；验证方式：契约测试新增三分类场景全绿
- [x] 3.2 collect 语义对齐 NotFound 分类（不在预期 ns 报因不变，进行态报因不变）；验证方式：契约测试既有 (9) 组全绿
- [x] 3.3 `fingerprint` 动词调用级缓存复用（句柄 fp8 / run_root / evidence_emit 共享一次结果）；验证方式：同一动词调用内仅触发一次指纹计算（契约测试以计数桩断言）
- [x] 3.4 suites.rc 行格式增时长尾列（`suite <path> rc=<n> elapsed=<s>`）且 `derive_verdict` 解析同步改、旧格式（无 elapsed）读取兼容；验证方式：新旧行格式混合样本判定一致
- [x] 3.5 `derive_verdict` 层感知：systest 判定 = rc.txt + suites.rc（junit 门不再适用 systest）；验证方式：构造 rc=0 + 套件全过 + 无 junit 的样本判 pass、rc=0 + 套件失败判 fail
- [x] 3.6 SYSTEST_SCRIPT 去除 pytest 段（systest = shell 套件，§1.2 替身边界修正）；UNIT_PY_SCRIPT 不动；验证方式：契约测试 systest Job 装配体不含 pytest、unit 装配体含 pytest
- [x] 3.7 summary 计量字段：`evidence_emit` 写 `timing`（submit/terminal/collected 三点 + elapsed）与 `parallelism`（worker 数 + 控制律输入摘要），字段可选（缺省不写）；验证方式：同步与 collect 路径产出的 summary.json 均含字段、存量形状（无字段）仍被门禁接受

## 4. systest 套件并行执行

- [x] 4.1 SYSTEST_SCRIPT 改 worker 池（N 并发后台执行 + 每套件 `timeout` 包裹，超时 rc=124 按失败计，suites.log 逐套件段分隔追加）；N 自 defaults 缺省可被控制律覆盖；验证方式：契约测试以桩套件断言并发执行与超时计入 suites.rc（轮转分片实现；本地沙箱实测：3 worker / 4 套件含 30s 睡眠套件 2s 超时封顶、suites.rc rc=124 + elapsed 列、聚合 rc=1）
- [x] 4.2 失败隔离核验：单套件失败 / 超时不影响其他套件证据与 rc.txt 聚合；验证方式：注入一失败一超时样本，其余套件 rc=0 且层判 fail（沙箱实测：s2 超时 rc=124 + s3 失败 rc=3，s1/s4 rc=0 照常落证据，runner 聚合 rc=1）

## 5. static `--async` 全链路（D4）

- [x] 5.1 `test --async --layer static` 提交路径：逐检查装配 Job（检查名 / 命令经 env 注入）→ 写 `latest/checks/.handle` 认领行 → stdout 句柄 `andops-static-<检查名>-<fp8>`；`--app` 按绑定单位过滤；验证方式：契约测试断言句柄格式、认领行、提交即返
- [x] 5.2 collect static 分支：句柄解析（身份段 = 检查名）→ 终态确认 → fp8 校验 → `evidence_emit_check` 复用 → 移除认领行 → 清域 → 删 Job；验证方式：契约测试全流程 + 防重收（二次 collect 显式报错）
- [x] 5.3 wait 对 static 句柄可用（NotFound 分类与脉搏复用）；验证方式：契约测试 wait rc 四态对 static 句柄各一场景

## 6. 自适应并行度闭环（D7）

- [x] 6.1 控制律模块：读本 worktree 已提交证据最近 K 轮同层同单位 terminal 耗时与上轮 N → 中位数缩放 + pending 异常剔除 + 钳位 [1, N_max] + 收益递减下界（最长套件≈总耗时停加）→ 输出本轮 N；验证方式：以构造历史样本单测控制律输出（含冷启动 / 噪声 / 递减三场景）
- [x] 6.2 systest 提交路径接控制律（e2e / static / unit 不入环；测试缝变量可强制覆盖 N）；验证方式：契约测试断言仅 systest 装配体携带控制律 N 且 summary.parallelism 留痕

## 7. 契约面与报告模板

- [x] 7.1 `deploy/tests/entry-contract.test.sh` 新增场景组：并行提交义务、不变量守护（聚合语义）、static 异步全形态、wait NotFound 三分类、suites.rc 新格式、控制律桩场景；验证方式：`bash deploy/tests/entry-contract.test.sh` 全绿（新增 (13) 组 24 场景；全套 168 pass / 0 fail / 7 skip）
- [x] 7.2 `deploy/README.md` 动词表同步（static `--async`、认领锚、NotFound 拒绝、计量字段、worker 并行说明）；验证方式：与 `norms/AGENTS-deploy.md` 条文逐项对照无冲突
- [x] 7.3 `skills/_shared/templates/qualify-report.md` 增「阶段耗时与目标」小节（本轮 / 目标 / 偏差 / 建议，AI 自动填）；`and-feature-qualify/references/verify-standards.md` 指针核对（报告结构权威 = 模板，标准不复述）；验证方式：模板渲染样例含小节且标准无冲突表述（核对结论：标准 §八已声明结构权威 = 模板，无冲突表述，零改动）

## 8. 集成验证

- [x] 8.1 全链路分层验证（unit / systest / static / e2e 经标准入口在目标机全绿，同指纹）；验证方式：四份 summary.json status=pass 且 systest 耗时对比上轮下降留痕（四层同指纹 0361e271：unit 365+114 / systest 28 套件 worker 池 / static rc=0 / e2e 含 entry-contract 169 断言；systest suite_max=10s 首轮 burst 内完成）
- [x] 8.2 闭环首轮留痕核验：systest summary.parallelism 含 N 与控制律输入摘要；验证方式：证据袋内字段可复查（latest/systest/andops/summary.json parallelism.workers=4 + suite_max_elapsed=10 + target_seconds=240 + law=v1）
