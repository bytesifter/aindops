# Proposal

## Why

`类型属于 mode，不属于 skill`（及其变体「类型与环属于 mode，不属于 skill」）是本仓 2.x 时期的设计措辞：2026-11-13 `define-andops-2x` design §D2 的原义是「**类型 = 6 档权限**，且类型属于 mode 而非 skill」。次日 `30f0ff15`（W7）把「类型」重定义为 `{流程, 能力}`，句子被原样保留——于是它同时携带两个不同的「类型」含义，并把一个**标注约定**写成了**事实命题**（"不属于"）。

三个后果：① 一句话在三处文档重复、又印进 17 份 `SKILL.md` 抬头，属「同一主题多权威」；② 它已被当作 D-06「所有 skill 单 mode 化」的拒绝理由，而「类型住在 mode 里」推不出「skill 不能只有一个 mode」，属非蕴涵；③ 无外部出处（公开检索无对应表述），它只是本仓自己对 D2 的转写，无法被引用复核。

## What Changes

- **删除**三处文档的否定句：`docs/technical/mode-system.md` §2 标题、`docs/reference/mode-matrix.md` 读法 bullet、`docs/architecture/system-model.md` 结构说明尾句；
- **改写** 17 份 `skills/*/SKILL.md` 的「模式」抬头与 `skills/_shared/references/mode-schema.md` §三 模板：`**模式**（\`profile\` / \`action\` 选择）：`；
- **改写** `norms/AGENTS-skill.md` 的禁则为「[禁止] 给 skill 赋**单一**类型标签（流程类 / 能力类 / 入口层）」——保留可机械执行的禁则，去掉「把 skill 当作类型」的表述；
- **保留**「skill = 一组 mode 的包」这一肯定句（它是 D2 的有效部分，解释 mode 表为何在 mode 层）；
- **同步** 2 处 checker 夹具与 `.dsh/skills` 镜像副本。

## Capabilities

### New Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。本 change 只改措辞，无 spec 级行为变化。）

### Modified Capabilities

（无。）

## Impact

- `docs/technical/mode-system.md`、`docs/reference/mode-matrix.md`、`docs/architecture/system-model.md`；
- `norms/AGENTS-skill.md`（禁则改写）；
- `skills/*/SKILL.md` ×17、`skills/_shared/references/mode-schema.md`；
- `skills/_shared/tests/test_check_skill_contracts.py`（夹具 ×2）；
- `.dsh/skills/` 镜像（`local_copy_sync.py` 同步）；
- 上游：`dev-notes/backlog.md` D-06 行的拒绝理由表述（措辞与本案同源，交 master 侧台账单写者复评，不在本 change 任务内）；
- 出处证据：`00a0753e`（引入）、`openspec/changes/archive/2026-11-13-define-andops-2x/design.md` §D2（原义）、`30f0ff15`（语义漂移点）。
