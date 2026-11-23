# Design

## Context

F-140 登记于 `ledger-write-chain` 收口之前；其登记时实现（`cmd_append` 无 render 调用）已不存在——现 `commit_event`（`ledger.py:714`）先渲染后同事务提交，失败自动回退事件行（本轮 F-134 首次 append 撞 `index.lock` 的自动回退即实测了回退路径）。原 change 名 `fix-ledger-append-render` 的「fix」对象已消失。探索新发现：`validate_event` :634 的「payload 缺必填键：编号」校验与 §十 表述失配——本轮派发首次 append（F-140 自身）即被拒，补「编号」键后重放成功，漂移实证充分。

依据：proposal.md Why；判据 `ledger-standards.md` §十、引擎 `validate_event`（`ledger.py:610-650`）。

## Goals / Non-Goals

- Goals：§十 payload 口径与引擎校验一致；F-140 以验证性关闭出账（台账行状态闭环）。
- Non-Goals：不改 `ledger.py`；不改 validate_event 校验规则（引擎行为已实测稳定）；不追溯旧事件（历史 dispatch 事件是旧 schema 时期产物，事实面已对拍一致，无重放需求）。

## Decisions

1. **§十 补「编号」键而非引擎放宽校验**：payload 带编号让单条事件自描述（grep 事件流即可读），引擎校验是对的、标准文档滞后；修文档不动引擎。替代方案（去掉必填校验）否决——校验是 ledger-write-chain 的守卫增量，放宽等于拆守卫。
2. **F-140 验证性关闭而非代码修复**：原缺陷已由在先 change 修复，本轮以「派发实测（6 append + precommit 双绿 + index.lock 回退路径）+ §十 补齐」为关闭依据走台账关闭行；change 目录保留本工件作为裁决留痕。关闭动作在本 change 实施阶段经 `ledger.py append`（close 事件）执行——本 change 是台账四 skill 的治理侧消费者，不碰 feature 侧台账。
3. **change 名不改**：名字派生自台账行拟立名，重定 scope 不改派发锚；scope 变化在 proposal / design / 关闭行三处留痕即可。

## Risks / Trade-offs

- [§十 表述更新后旧事件样本（无编号键）与新校验不一致的读感] → 在 §十 注记「历史事件为迁移前形态，以现状校验为准」；不做事件流改写。
- [验证性关闭被认为证据不足] → 关闭行引用三点：ledger-write-chain 归档 merge、本轮 6 条 append 实测、§十 补齐提交。

## Migration Plan

§十 补键注记（单提交）→ 本 change 实施阶段跑一轮 `append` 幂等重放 + `precommit` 复跑 → 关闭材料预置在本 change 内，close 事件由 admit 归档阶段按承接批量执行（close 依据四件套含 merge SHA，归档前不可得）。回滚 = revert 单提交。

## Open Questions

（无——重定 scope 已在 proposal Why 说清，无待决裁决。）
