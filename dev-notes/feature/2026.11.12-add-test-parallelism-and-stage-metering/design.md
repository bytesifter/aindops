# 迭代技术方案：add-test-parallelism-and-stage-metering

- 分支：feature/add-test-parallelism-and-stage-metering
- 批次：2026.11.12

## 背景与约束

- 异步动词族（`add-async-test-verbs` D1-D9）已落地：提交/等待/收证三段分离；执行侧仍串行——systest 单 Job 内 28 套件 for 循环串行且无超时（卡死烧满 3600s），与 unit 重复跑 `skills/_shared/tests` 322 例，static 无异步形态实现（规范定义了 static 异步，实现静默降级）。
- 约束：规范「只约束缝不约束机制」（AGENTS-deploy.md §二）；`openspec/` 不设 specs（AGENTS.md §六.9）；可迭代默认值归 agents-defaults.yaml（§六.5）；目标机目录约定无持久状态存储位（§五）；共享目标机存在高负载时段（实测 load≈18）；执行机薄基线（bash + kubectl + python3，无 jq）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 并行双轴：轴1（Job 内 worker 池）落 andops 实现，轴2（声明面多 systest 单位分片）只落规范条款 | 义务份数稳定、共享机同一批核下跨 Pod 排队无增益、失败隔离收益 < 证据袋翻倍成本 | 轴2 本仓落地——拒绝：证据袋翻倍而墙钟无额外收益 |
| D2 | systest worker 池 = 轮转分片（序号 % N 认领）+ 每套件 timeout 包裹 | 零 IPC、确定性组装、跨平台稳（fifo 在 MSYS 不可靠且无必要） | 动态队列（fifo/flock）——拒绝：IPC 复杂度无对应收益，套件粒度同质 |
| D3 | systest 去 pytest + derive_verdict 层感知（systest 判定 = rc.txt + suites.rc） | AGENTS-test.md §1.2 替身边界：pytest 纯函数内容归 unit；systest junit 在证据中本不可见（计数被套件覆盖），双跑零语义增益 | 保留双跑——拒绝：同树重跑无隔离价值 |
| D4 | static 异步句柄身份段 = 检查名，认领锚 `latest/checks/.handle` | 检查名才是 static 证据寻址身份；锚恰好命中孤儿清扫既有 glob 形态，零清扫改动 | 修规范删 static 异步——否决：用户裁决异步形态不能改 |
| D5 | job_poll 失败三分类（终态/NotFound/观测中断）；wait 首轮 NotFound 拒绝、轮中提前失败 | NotFound 是对象事实非线索缺失；坏句柄烧满超时是真实浪费且规范已有「拒绝不符等待」义务 | 维持一律续报——拒绝：规范内部语义张力未消解 |
| D6 | summary 增可选 timing / parallelism 字段；suites.rc 增 elapsed 尾列（旧格式兼容） | 计量先行（ai-native-practice §八结论）；字段可选保证存量证据与门禁寻址零影响 | 不加字段——拒绝：无数据则本轮优化效果不可验证 |
| D7 | 自适应并行度：入口提交时读本 worktree 已提交证据历史（K 轮中位数缩放 + 离群剔除 + 钳位 + 收益递减），git 历史即账本 | 零状态存储（消解 §五游离物风险）、确定性、可审计（每轮 N 留痕 summary.parallelism） | 目标机状态文件——拒绝：无合法归属位；skill 侧传参——拒绝：契约面增长 + AI 临场不确定性 |
| D8 | fingerprint 调用级缓存（`_fingerprint_compute` 可覆写内层） | 同一动词执行内多次全仓哈希纯浪费；可覆写内层供计数桩断言 | 无 |
| D9 | qualify-report 增「阶段耗时与目标」小节（建议自动、执行经人） | 目标对照可读 + 建议不自动执行（建议箱先例）；目标值项目本地（defaults 键），不进规范 | 自动调参入库——拒绝：绕过 change 流程 + git 噪音 |

## 关键取舍

- 放弃 e2e 提速与异步形态（内容量问题 + 规范明令同步）——本轮墙钟收益集中在 systest（÷3~4 预期）与去重。
- 放弃跨阶段并行（unit ∥ systest）——myagent 的 systest 对 build 产物有真实数据依赖，为 andops 零工作负载特例改偏序契约不值。
- 控制律 v1 从简（中位数缩放 + 钳位 + 递减下界），震荡防护靠中位数与 N_max；首两轮数据出来后再调参（defaults 可调不写死）。
- 代价：systest 证据计数维持套件口径但 junit 归档缺省为空（systest 不再产 junit）——runs 归档形状按层差异，门禁寻址不受影响。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent | unit 层 submit-all + wait-all；异步动词族与 static 句柄语法对齐；systest 多单位载体能力按需扩展 | 否 | 另案 |
| 无 | 无 | 否 | 无 |
