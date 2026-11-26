# 迭代技术方案：closeout-gate-consistency

- 分支：feature/closeout-gate-consistency
- 批次：2026.11.25

## 背景与约束

- 规范体系已改为四层（core / flow / team / project）：核心契约以 `norms/core/` 为权威、skill 侧 `skills/_shared/references/` 是生成快照（`sync_core_snapshot.py` 生成、`check_core_snapshot.py` 对拍，[禁止] 手改）。
- 准出 / 准入门禁的机械面由 `worktree_merge_check.py` 承担；标准面由 `and-feature-qualify/references/verify-standards.md`、`and-feature-admit/references/integration-standards.md` 承担（flow 层，手写维护）。
- 本轮不改 deploy 域、cli 运行时与运行时载体；master 已并入（merge `b5f24dc3`，父 `0e4e2bac` / `690acad9`）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | `check_norms.py` 在跑检查前断言根含 `AGENTS.md`，不成立只报一条用法错误并 rc=2 | 用法错误与判定红必须可分；单条可读错误防误诊 | 让 checker 兼容 `norms/` 作根 —— 否决：同一参数两种语义，且 `norms/` 下无根 `AGENTS.md` |
| D2 | 标准里 T2 复跑命令改为 `check_norms.py .` 并写参数口径 | 根 = 仓库根；与 checker 用法一致 | 只改 checker 不改文档 —— 否决：标准仍不可执行 |
| D3 | 门号 `C 实例存在` 保持 12、`副本同步结果` 改 13 | 12 已被 SKILL 与 lifecycle change 引用，改动面最小 | 整表重排 —— 否决：引用面更大且无收益 |
| D4 | change 清单切分抽到 `dev_notes_layout.split_change_list`，闭集 `,`/`，`/`、`，含 `/`、`|` 即 fail-closed 并给可执行错误 | 两消费方必须同文同集；静默多解是口径漂移根源 | 把 `/`、`|` 纳入闭集 —— 否决：仍无法判定「一个名还是两个」 |
| D5 | `not_needed` 接声明面：三条同时成立（否定声明词 + 层名 + 声明面有义务）才阻断；仅覆盖时记 `notes` | 只挡机械可判的假事实，主观豁免留给语义面 | 给 `not_needed` 增 `basis:` 字段 —— 否决：需改 §1.3 正文 + 解析器 + 全部既有 test-plan，代价大于收益 |
| D6 | 三件套缺件时 `docs_triad.reasons` 追加一条起草方式（`/and-iteration-draft` → 人确认 → 重跑），准出第 5 门补义务 | `reasons` 是执行者唯一可见面，加一眼即接线 | 输出新增 `remedy` 字段 —— 否决：双源，消费方要同步改 |
| D7 | 会话前置拆「未归档 / 会话为执行入口」两支（仍属四态中「不应删」），并写两会话口径；不新增状态 | 执行入口会话不可自归档是宿主物理约束，应按预期态记 | 新增第五态 `expected-keep` —— 否决：破坏四态闭集不变量 |
| D8 | 两处核心语义改动回迁 `norms/core/` 后重生成快照；flow 标准手合时取 master 路径 + 本批内容 | core 契约禁止手改，快照由生成器产出 | 直接手改快照 —— 否决：`check_core_snapshot.py` 红，且违反单一权威 |
| D9 | 第 4 门判定面收窄到当前迭代（`iteration_binding` 传 `iteration`）；第 9 门加 `--iteration` 过滤 | 分支↔迭代是一对一身份链；历史债应记录与统一修复，不阻塞后续迭代 | 只排除 `lifecycle.json` 变更 —— 否决：路径特判会随数据形态复发 |

## 关键取舍

- 只挡「可机械判的假事实」（否定声明 + 声明面覆盖），不判主观理由是否正当；代价是语义面仍需 `and-feature-assess` 的 `waiver` 判据兜底。
- 会话残留按「预期态」保留而非强行回收：换取口径稳定，代价是单会话模式每轮留一个预期工作树（两会话模式可消除）。
- 非法分隔符选择 fail-closed 而非容忍：换取口径唯一，代价是目标项目存量若用 `/`、`|` 需按错误提示迁移。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
