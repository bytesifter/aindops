# Tasks

## 1. §十 口径补齐（F-140 重定 scope）

- [x] 1.1 `skills/and-workitem-register/references/ledger-standards.md` §十 事件映射表：payload 要点列补「编号」键（dispatch / close / reject 三行补齐；register 全行字段与 grade / update 变更列按 `validate_event` 核对已在闭集内），加注记「payload 必含 `编号` 键（引擎 `validate_event` 必填校验）；历史事件为迁移前形态，以现状校验为准，[禁止] 改写事件流」。验证：grep §十 含「编号」，与 `ledger.py validate_event` 必填清单逐键核对一致。实测：注记在位、与 `validate_event`（payload 必含编号 + 变更列任一）逐键一致；标准版本 bump 0.5.0→0.6.0。
- [x] 1.2 幂等重放验证：以带「编号」键的合法事件跑一轮 `ledger.py append`（duplicate 路径）+ `precommit` 双绿，留证据指针。验证：append 返回 duplicate 不落新行、precommit rc=0。实测：本地 clone 沙箱（feature 树零台账写动作，守单写者红线）重放 F-140 派发事件 → `status: duplicate`（幂等命中 :256 同键）、事件流行数 268→268 不变、无新提交；本树 `precommit` ok、`check_norms` rc=0（2026-11-23）。

## 2. F-140 关闭材料预置（admit 归档按承接消费）

- [x] 2.1 预置 F-140 关闭材料（close 事件由 `and-feature-admit` 归档阶段按承接批量执行——close 依据四件套含 merge SHA，归档前不可得；单件通道 `and-workitem-close` 供无承接行与补关，本行有承接不占用）。材料 = 一句话 + 关闭依据三点（ledger-write-chain merge + 本迭代 6 条 append 实测 + §十 补齐提交）+ 日期占位由落库时刻定。验证：材料完整写在本文档内，不产生台账写动作。
  - F-140 关闭材料预置：一句话「append 不渲染投影缺陷已由 ledger-write-chain 修复并实测（先渲染后同事务提交 + 失败自动回退）；残留漂移（§十 payload 未列编号键 vs validate_event 必填）已由本 change 补齐」；关闭依据三点 = ① change `ledger-write-chain`（archive 2026-11-22，commit_event :714 先 render_to_files 后一次 add+commit）② 本迭代派发实测（6 条 append 全链路成功，含 F-134 index.lock 失败→自动回退→重放成功回路；沙箱 duplicate 重放 268→268 不变）③ §十 补「编号」键提交（本 change，ledger-standards 0.6.0）；关闭日由 admit close 事件落库时刻定。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
