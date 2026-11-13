# 迭代需求：add-test-parallelism-and-stage-metering

- 分支：feature/add-test-parallelism-and-stage-metering
- 批次：2026.11.12

## 需求清单

- R-1 测试执行层内并行化：systest 套件在单 Job 内以 worker 池并行执行（每套件限时包裹），层内并行提交义务与并行不变量在规范显式化，其他项目可依同一规则实现
- R-2 合规收口：`test --async --layer static` 异步形态补齐实现（句柄 `andops-static-<检查名>-<fp8>`、认领锚 `latest/checks/.handle`）；wait 对句柄 NotFound 显式拒绝（首轮拒绝 / 轮中提前失败），不再烧满超时
- R-3 替身边界修正：systest 内容 = shell 套件（与 unit 重复的 pytest 移除），`derive_verdict` 层感知（systest 判定 = rc.txt + suites.rc）
- R-4 阶段计量与自适应并行度：summary 证据带 timing / parallelism 字段、suites.rc 带套件时长；入口提交时读已提交证据历史自适应迭代 systest worker 数（建议自动、留痕可审计）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 验证链墙钟 30 分钟级且 systest 单 Job 串行为最大时间坑（治理报告实测 23 分钟段）；并行化直接压缩收口回路 |
| R-2 | P0 | 实现与规范偏离（static 异步静默降级 / 坏句柄烧超时），规范-实现一致是契约域底线 |
| R-3 | P1 | 每轮省一次 322 例同树重跑；属替身边界语义修正非纯性能 |
| R-4 | P1 | 「30 分钟里谁占多少」不可归因则优化不可验证；自适应闭环为慢热持续优化器 |

## 判据摘要

- R-1：契约测试 (13) 组全绿（worker 池 env 注入 / 并行提交义务 / 不变量守护）；本地沙箱实测 worker 池（并发 / 超时 rc=124 / 失败隔离 / 确定性组装）通过；规范 §三「层内并行执行语义」三条款落地
- R-2：契约测试 (13-a/b/c/d) 全绿（句柄格式 / 认领锚 / 防重收 / NotFound 三分类 / wait 四态）
- R-3：契约测试 (13-e/f) 全绿（systest 装配体无 pytest 调用、unit 保留；新旧 suites.rc 格式判定一致；无 junit 全过套件判 pass）
- R-4：契约测试 (13-g/h) 全绿（控制律三场景 / 指纹缓存一次计算）；沙箱实测 summary.json 含 timing / parallelism 字段

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent | unit 层按规范层内并行提交义务改造为 submit-all + wait-all；异步动词族对齐 §三 契约动词表 | 否 | 另案（复用本 change 规范条款与 andops 机制骨架范本） |
| 无 | 无 | 否 | 无 |
