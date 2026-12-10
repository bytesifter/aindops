# Tasks

## 1. 勘察（改动前置）

- [x] 1.1 全仓 grep 内容面五面字面量（`code` / `article` / `norm` / `design` / `mixed`）的硬编码消费点，产出「闭集引用清单」（SKILL / 引擎 / 检查器 / 文档逐条列出）；验证：清单覆盖每一处字面量命中，无遗漏
- [x] 1.2 读 `skills/_shared/sync_core_snapshot.py` 的用法，确认重生成命令与对拍方式；验证：命令可在本树复现、对拍口径明确

## 2. 源文件改动（`norms/core/closeout-orchestration.md`）

- [x] 2.1 §三 路由表纳入 `implementation` / `upstream` 两面，各绑定既有审计 skill；验证：闭集为七项，新增两面各有唯一 skill 名，`mixed` 的按面调用语义不变
- [x] 2.2 §三 增「排除留痕」义务句（不纳入须写理由 + 复议触发点）；验证：可判定句式、无固定条数、无 `SHALL`/`MUST`
- [x] 2.3 `norms/core/AGENTS-docs.md` §1.8 与 `skills/_shared/references/gate-rubric.md` 的无审计面口径改为**指针引用 §三**；验证：两处不再自行列取值闭集，改为指针形态

## 3. 快照重生成与校验

- [x] 3.1 跑 `sync_core_snapshot.py` 重生成 `skills/_shared/references/closeout-orchestration.md`；验证：快照首行 snapshot 标记更新、内容与源一致、未手改
- [x] 3.2 跑 `check_norms.py` + `check_skill_contracts.py`；验证：`check_norms` rc=0，`check_skill_contracts` **无新增命中**（基线既有 2 处旧名 `roadmap` 命中在 master 同样出现，非本 change 引入）
- [x] 3.3 核对 `aind-feature-qualify` / `aind-feature-admit` 的 SKILL 无硬编码闭集；验证：两文件 grep 五面字面量 0 命中（若命中则改为指针）
