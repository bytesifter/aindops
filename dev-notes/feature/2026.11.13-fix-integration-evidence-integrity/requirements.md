# 迭代需求：fix-integration-evidence-integrity

- 分支：feature/fix-integration-evidence-integrity
- 批次：2026.11.13

## 需求清单

- R-1 admit 轮内的交付内容变更（`docs/**`、`articles/**`）不再使 master 集成验证证据指纹过期——T2 证据与最终树同指纹成立（F-27 失配场景消失）。
- R-2 一轮 admit T2 的全部层验证证据落**同一个**档案袋目录（本轮 `governance/<ts>/evidence/`），不再按入口调用时刻分裂多目录。
- R-3 指纹算法单一权威不破：排除面只在一处（`worktree_merge_check.FINGERPRINT_EXCLUDES`）扩展，入口继续委托；三件套（requirements / design / test-plan）仍覆盖在指纹树内。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 台账 F-27（68 [4,4,1,4,4]）：证据指纹失配使「一次 admit 一个目录 / 证据与最终树同指纹」不成立，每轮 admit 复核需人工拼装；且指纹失配会让准入门禁对 master 侧证据误判过期 |
| R-2 | P0 | 与 R-1 同轮实测（20261111-172951 / 173225 分目录）；不修则 R-1 的指纹闭合仍缺「同目录」半边 |
| R-3 | P1 | 机制护栏：入口另行实现排除算法会致证据永不对上门禁寻址（漂移即坏），以既有 [禁止] 条款背书 |

## 判据摘要

- R-1：checker 单测——仅改 `docs/**` 或 `articles/**` 文件后 `code_fingerprint` 不变；同轮改代码指纹变；改 `test-plan.md`（三件套）指纹仍变（覆盖面回归）。
- R-2：契约测试 (14) 组——环境显式 `EV_ROOT` / `EV_LATEST` 时 `evidence_root` 完全采用环境值（不现造 `governance/<调用时刻>`）；全缺省时 fallback 语义不变；integration-standards §九 写入一轮一目录义务。
- R-3：`python -m pytest skills/_shared/tests -q` 全绿（391 用例），无第二处排除实现。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（`and update` 分发的 norms / skill 随包同步生效；下游 dev-notes 布局无涉） | 否 | 无 |
