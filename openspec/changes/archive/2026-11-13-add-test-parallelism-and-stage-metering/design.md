# Design：add-test-parallelism-and-stage-metering

## Context

异步动词族（`add-async-test-verbs`，D1-D9）已落地：提交/等待/收证三段分离、burst 等待、事件脉搏。驱动侧已异步化，**执行侧串行原样保留**：

- systest 单 Job 内 `for t in skills/*/tests/*.test.sh` 逐套件串行（`deploy/deploy.sh` SYSTEST_SCRIPT，无 per-suite 超时，卡死烧满 `activeDeadlineSeconds=3600`）；
- systest 与 unit 重复跑 `skills/_shared/tests`（322 例同树双跑；systest 计数被套件口径覆盖，pytest 在 systest 证据中不可见，仅贡献一个 rc 门）；
- static 检查走同步 `job_run`，规范定义的 `test --async --layer <unit|systest|static>` 中 static 形态实现缺失且静默降级；
- `summary.json` 无耗时字段，墙钟不可归因。

约束：规范「只约束缝、不约束机制」（AGENTS-deploy.md §二）与「不设 specs」（AGENTS.md §六.9）；可迭代默认值归 `norms/agents-defaults.yaml`（§六.5）；目标机目录仅有 base clone / worktree / 一次性域三约定（§五），无持久状态存储位置；共享目标机存在高负载时段（实测 load≈18）。

## Goals / Non-Goals

**Goals:**

- systest 阶段墙钟 ÷3~4（Job 内套件并行）并消除 pytest 重复；
- 规范-实现对齐：static `--async` 补齐、wait NotFound 拒绝语义；
- 并行逻辑跨项目显式化（义务 + 不变量 + 括号示例），其他项目（myagent 等）可直接遵循；
- 阶段耗时可归因（summary 三点耗时 + 套件时长 + parallelism 留痕）；
- worker 数随历史证据自适应迭代（入口内自含闭环，git 历史即账本）。

**Non-Goals:**

- e2e 提速与异步形态（内容量问题 + 规范明令同步，另案）；
- 轴2（声明面 systest 分片）的 andops 落地（只落规范条款，见 D1）；
- CLI Job npm 缓存挂载（另行 change）；
- myagent 侧任何改动（另案复用本次规范条款）；
- 阶段 SLO 硬门禁（只对照与建议，不阻断、不进规范）；
- 自动进化写入库文件 / 契约面 / 声明面（闭环只调入口内部机制旋钮）。

## Decisions

| # | 决策 | 摘要 |
|---|------|------|
| D1 | 并行双轴模型：轴1 落实现，轴2 只落规范 | 轴1 = Job 内 worker 池（机制，规范不管）；轴2 = 声明面拆多 systest 单位（身份），本仓不落地、仅规范显式「多 systest 单位合法 + 载体未覆盖 fail-closed」。拒绝轴2 本仓落地：义务份数翻倍、共享机同一批核下跨 Pod 排队无增益、失败隔离收益 < 证据袋翻倍成本 |
| D2 | systest 套件 Job 内 worker 并行 + per-suite timeout | bash 后台 worker 池（N 并发）+ 每套件 `timeout` 包裹（超时 rc=124 进 suites.rc 按失败计）；suites.log 逐套件追加段分隔保持可读；前置 spike：28 套件并发安全逐套件审计（抽查：临时状态几乎全 mktemp 隔离，固定路径套件唯一，预计修 1-2 处） |
| D3 | systest 去 pytest + `derive_verdict` 层感知 | systest 内容 = shell 套件（AGENTS-test.md §1.2 替身边界修正：pytest 纯函数内容归 unit）；systest 判定 = rc.txt + suites.rc，junit 门不再适用 systest；unit 脚本与判定不动。suites.rc 行格式增时长尾列（`suite <path> rc=<n> elapsed=<s>`），`derive_verdict` 的 awk 解析与证据归档同轮同步改；旧格式（无 elapsed）读取兼容 |
| D4 | static `--async` 补实现（对齐规范既有形态） | 句柄 `andops-static-<检查名>-<fp8>`（身份段 = 检查名，证据按 `checks/<name>.json` 寻址的同名身份）；认领锚 `latest/checks/.handle`（逐行句柄集合，恰好命中现有孤儿清扫 glob `*/latest/*/*/.handle` 的既有模式，零清扫改动）；collect 增 static 分支：句柄校验 → 终态确认 → fp8 校验 → `evidence_emit_check` 复用 → 移除认领行 → 清域 → 删 Job；`--app` 过滤按检查的绑定单位。拒绝「修规范删 static 异步」（用户裁决：异步形态不能改） |
| D5 | `job_poll` 失败三分类 + wait NotFound 拒绝 | 失败分类：终态（Complete/Failed）/ NotFound（kubectl 查无对象）/ 观测中断（连接类失败）。wait：首轮 NotFound 显式拒绝（调用方错误，履行规范「拒绝句柄与派生 ns 不符」）；轮中 NotFound 提前失败（对象已消失，等不出终态）；连接类失败维持「中断续报至 --timeout」。collect 语义对齐。规范 §三 补一句分类语义 |
| D6 | 阶段计量字段（可选字段，向后兼容） | `summary.json` 增 `timing`（submit_at / terminal_at / collected_at + 各段 elapsed）与 `parallelism`（本轮 worker 数 + 控制律输入摘要）；字段缺失合法（存量证据兼容）；门禁寻址只按指纹 + 层×单位，不受影响。suites.rc 时长列见 D3 |
| D7 | 自适应并行度闭环（入口内自含，git 历史即账本） | 提交时入口读本 worktree 已提交证据（governance 袋 + 迭代袋）中最近 K 轮同层同单位的 terminal 耗时与上轮 N；控制律：K 轮**中位数**对目标值比值缩放，pending 异常轮剔除（Job pending 远超常值 = 机器忙非并行度问题），N 钳位 [1, N_max]，最长套件时长≈总耗时时停止加 N（收益递减下界）；e2e 不入环；无历史用 `agents-defaults.yaml` 缺省值。本轮 N 与输入摘要写入 `summary.parallelism` 留痕（可审计可回滚）。拒绝：skill 侧传参（契约面增长 + AI 临场不确定性）；目标机持久状态文件（§五 无归属位置，游离物风险） |
| D8 | `fingerprint` 动词调用级复用 | 同一次动词执行内进程内缓存一次全仓哈希结果（现句柄 fp8、run_root、evidence_emit 各算一遍） |
| D9 | 报告目标对照小节 | `qualify-report` 模板增「阶段耗时与目标」表：本轮 / 目标 / 偏差 / 建议（AI 自动填，建议不自动执行）；目标值初设 4 分钟/阶段（入口常量或 defaults 键），跑两轮真实数据后修订；SLO 不阻断、不进规范（每机容量属性） |

**规范修订清单**（`norms/AGENTS-deploy.md`，跨项目通用，机制不做约束）：

1. 层内并行提交义务：`test --async` [必须] 对层内全部义务单位逐一提交（`--app` 过滤除外）；
2. 并行不变量：层内并行执行 [必须] 保持——单份证据判定只取本 Job 事实、计数口径与证据形状不变、失败聚合语义不变、证据寻址（层×单位×检查名）不变；执行机制不做约束（括号示例：Job 内 worker 池 / 套件分片 / 框架自带并行能力等价物）；
3. 多 systest 义务单位合法；载体未覆盖多单位时 [必须] fail-closed 拒绝、[禁止] 静默只跑首个；
4. static 异步句柄语法：身份段 = 检查名；collect 静态收证与认领锚位置；
5. wait/collect NotFound 分类语义（D5）。

## Risks / Trade-offs

- [共享机噪声致闭环误调] → K 轮中位数 + pending 异常剔除 + N 钳位；连续超界即停并报告标红交人（不自动追噪声）
- [套件并发副作用] → spike 逐套件审计前置；worker 失败隔离（单套件失败不影响其他套件证据，聚合语义不变）
- [suites.rc 格式漂移破坏既有解析] → 解析器 / 归档 / 契约测试同轮同步改；旧格式读取兼容（无 elapsed 按缺省处理）
- [闭环学坏（反馈回路发散）] → 每轮 N 与输入摘要留痕（`summary.parallelism`），可审计可回滚；N_max 钳位；e2e 与内容性瓶颈不入环
- [契约测试桩与 `add-async-test-verbs` 桩变量同区冲突] → rebase 时按其 design「关键实现约束」的合并界面处理（RC_* 桩变量按档位名人工合并）
- [证据体积增长] → 行级增量（时长列 / 两个可选字段），量级可忽略

## Migration Plan

1. 分支 `feature/add-test-parallelism-and-stage-metering`，实现序：spike（套件并发审计）→ 规范修订 → 入口（D2-D8）→ 契约测试与 README → defaults / 报告模板；
2. 存量迁移义务：无派生规则变更（ns / tag / 句柄语法对既有在途句柄向后兼容——collect 旧句柄 unit|systest 分支保留）；suites.rc 旧格式读取兼容；
3. 回滚：整 change revert 即可（动词形状向后兼容，无一次性域 / 对象形态变更）；闭环缺省关闭路径 = N 固定取 defaults 值。

## Open Questions

- 阶段目标值 4 分钟是否两轮数据后修订（按 D9 预设，数据说话）；
- 控制律参数初值：K（建议 3）与 N_max（建议 8），实现轮按 defaults 键可调，无需先验钉死；
- `qualify-report` 新小节是否需 `verify-standards.md` 同步措辞（任务内指针核对时定，报告结构权威 = 模板）。
