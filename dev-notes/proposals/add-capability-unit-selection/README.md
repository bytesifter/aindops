# 技术方案：add-capability-unit-selection

> 本文件是 change `add-capability-unit-selection` 的 per-change 方案视图，
> 提取自迭代技术方案 `../../proposals/add-runner-go-image/README.md`（D1）。
> 迭代叙事仍为权威：本视图与母本漂移时以母本为准，[禁止] 在此引入母本之外的决策。
> 细化契约：`openspec/changes/add-capability-unit-selection/design.md`。

## 决策摘要

| # | 决策 | 理由（为什么不是备选） | 服务需求 |
|---|------|------------------------|----------|
| D1 | 能力单元选择以 `capabilities.tsv` 声明驱动，选择集 = 指名单元 ∪ `pre` 闭包，risk 档（`env`）保留人工确认门 | 101 测试机修复被机主闸门 HOLD 的教训：全量路径会无条件 `mt_reset_k8s`；窄路径必须能只跑 `ensure-runner-images`。备选「新增独立子命令」会复制闭包逻辑，弃 | R-1 |

## 影响面

- `skills/and-machine-manage/`：`SKILL.md` 入参表登记 `--only` / `--plan`；`references/machine-standards.md` §4.1 增补「供给选择粒度」规则；`scripts/machine.sh` 转发两参数；`scripts/provision/provision.sh` 实现选择集；新增离线测试 `tests/capability-selection.test.sh`（假 `ssh` 桩，不连目标机）。
- `.opencode/skills/` 副本逐字同步（随包副本，一改两处）。
- 闸门判定输入同步收窄到选择集；缺省行为不变（整集供给）。
