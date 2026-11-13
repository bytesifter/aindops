# Design：fix-ev-root-clobber-in-verb-test

## Context

最小复现（目标机 bash 5.3.9）：`DIRECT_GLOBAL=[/tmp/pin-test]`（环境直读钉住）、`VIA_LOCAL_BARE=[现造目录]`（裸 `local EV_ROOT EV_LATEST` 清空继承）、`VIA_LOCAL_INHERIT=[/tmp/pin-test]`（显式 `${EV_ROOT:-}` 继承钉住）。`verb_test`（deploy.sh:1059）为裸声明形态——`evidence_root` 的环境值优先层被 local-shadow 隔断。

## Goals / Non-Goals

**Goals:** 环境值穿透 verb_test 到达 evidence_root；契约补链路级断言。

**Non-Goals:** 不改 evidence_root 判定逻辑（已正确）；不动其它 `local` 声明（全库仅 verb_test 一处 local EV_ROOT）；不重做 T2 已收证据。

## Decisions

- **D1 显式继承而非移除 local**：`local EV_ROOT="${EV_ROOT:-}" EV_LATEST="${EV_LATEST:-}"`——保留函数级封装（后续维护者在函数内赋值不外泄）；备选「删 local 用全局」被否：破坏封装、有污染调用方风险。
- **D2 契约断言放 (14) 组链路形态**：复现 verb_test 的 local 声明形态后调 `evidence_root`——断言「链路级钉目录」，直测与链路双层覆盖；备选「跑真 verb_test」被否：需集群与完整参数，离线不可达。

## Risks / Trade-offs

- [显式继承把环境 EV_ROOT 透进 verb_test 后续所有证据路径] → 这正是契约意图（F-27 半 a）；fallback 全缺省行为不变（契约 (14-e)/(14-f) 守卫）。

## Migration Plan

契约断言先红（裸 local 复现现造）→ 一行修复转绿 → 全量守卫 → qualify/admit 轮 T2 实证钉目录。回滚：单 merge revert。
