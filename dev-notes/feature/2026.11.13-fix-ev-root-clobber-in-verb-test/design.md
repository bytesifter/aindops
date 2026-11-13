# 迭代技术方案：fix-ev-root-clobber-in-verb-test

- 分支：feature/fix-integration-evidence-integrity
- 批次：2026.11.13

## 背景与约束

- 最小复现（目标机 bash 5.3.9）：`DIRECT_GLOBAL`（环境直读）钉住 / `VIA_LOCAL_BARE`（裸 local 声明）现造 / `VIA_LOCAL_INHERIT`（显式 `${EV_ROOT:-}`）钉住。
- `verb_test`（deploy.sh）为裸声明形态——`evidence_root` 的环境值优先层被 local-shadow 隔断；契约 (14) 组直测 `evidence_root` 未覆盖该层。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | verb_test 的 local 改显式继承（`local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"`） | 保留函数级封装，环境值穿透 | 删 local 用全局：破坏封装、污染调用方风险，否 |
| D2 | 契约双层守卫：(14-g) 链路行为断言 + (14-h) 源码形态守卫 | 行为与形态双钉；直测 ≠ 链路的盲区由形态守卫补 | 仅行为断言：无法拦截「未来重构把 local 改裸」的形态回潮，否 |

## 关键取舍

- 显式继承把环境 EV_ROOT 透进 verb_test 后续全部证据路径——接受：这正是契约意图；fallback 全缺省行为由 (14-e)/(14-f) 守卫不动。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
