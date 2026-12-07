# Design

## Context

动机见 `proposal.md - Why`。现状与约束：

- **只建模成功路径**：A 表 `active-change` / `local-worktree` / `feature-branch` / `session` 的 `consumed_by` 全为 `merge`；B 表动作里 `delete` 是「经授权孤儿」的 discard 动作（`requires=audit`），前提是候选已进入治理报告，不适配「人当场决定不做」。
- **实测代价**：2026-11-20 F-96 废弃靠手工拼装——`aind-workitem-close` 关台账 + 手工 `rm -rf` change 目录（无 skill、无丢件清单）+ 树 `exempt-archaeological-iteration-from-triad-gate` 悬空无 owner；三份 change 定义 blob 永久不可达。
- **既有分工**：`aind-feature-discard` = 候选驱动（候选 [必须] 来自治理报告 / 分支台账，硬顺序在 `aind-env-tidy` 之后）；`aind-feature-admit` = 合并 / 归档主干；`aind-env-tidy` = 看管与候选批清单。三者都假定「迭代走成功路径或已成孤儿」。
- **计数面**：`mode-matrix.md` 是本仓 skill × mode 的唯一投影（28 行）；`skill-map.md` §3 目标态 28、§5 计数口径 28；`check_norms` 的 skill-count-consistency 在目录数 / 声明计数间对拍。

## Goals / Non-Goals

**Goals:**

- 给「在途迭代中途放弃」一个唯一入口：意图驱动、逐对象授权、丢件清单可复核、台账收口有交接。
- 让放弃成为生命周期的一等动作（B 表可见、phase 有 owner、A 表有边），不再借道三个机制。

**Non-Goals:**

- 不碰已合并载体（主回收归 `aind-feature-admit`；乙 / 丙档归 `aind-feature-discard`）。
- 不做「标记后继续开发」的暂停态（C 不承载意图，见 D3）。
- 不改 `aind-feature-discard` 的候选门禁（候选仍来自报告）。
- 不写台账（治理线单写者，关闭归 `aind-workitem-close`）。

## Decisions

**D1 新建 `aind-feature-abandon`，不扩 `aind-feature-discard` 的模式。**

两种驱动不可混：discard 是候选驱动（候选 [必须] 来自治理报告或分支台账，SKILL 明禁自主发现）；abandon 是意图驱动（人指名放弃在途迭代，不能要求先跑盘点）。塞进同一 skill 会让「候选来源」这条红线自相矛盾。

备选（否决）：扩 discard 增 `abandon` 模式——复用授权与复验机制，但门禁冲突不可解；且 discard 的入口硬顺序在 tidy 之后，与「当场放弃」不兼容。

**D2 B 表新动作 `abandon`，并新增 phase `abandon`（闭集 5→6）。**

在途迭代处于 qualify 阶段，但执行者不是 feature 会话而是 master 侧新 skill；沿用 `qualify` 会让 §五 的「phase owner」失真（qualify 的 owner 是 feature 会话、[禁止] 回收）。新增 phase 让 owner 与边界有落点。

代价：phase 闭集扩一项（checker `PHASES` + 契约 §三 导语 + §五 行）。判定：这是能力缺口的本体，值得付。

备选（否决）：挂到 `discard` phase——owner 行会被读成 discard skill 的动作，越权。

**D3 不新增 C 持久态 `abandoned`；C 记对象终态。**

C 的职责是状态与动作事实，不承载意图（§4.1 只推进 `state` / `last_action`；§4.3 只允许归档前活跃实例推进）。「已废弃」的可核对面 = 废弃报告（丢件清单 + 授权记录）+ 台账承接行关闭；change 目录消失、分支删除、会话归档后，对象本身即不再进入任何在途派生。

备选（否决）：新增 `state=abandoned`——会与 §4.3 冻结规则打架，且需要「标记 → 执行 → 终态」三段推进，收益只是多一个中间态。

**D4 A 表给 `active-change` / `local-worktree` / `feature-branch` 补 `abandon（经授权）` 边。**

`close_disposition` 现只写 merge / archive / reclaim，放弃是第四条真实出口；不补边则 B 动作与 A 表语义不闭合。

会话行不补 abandon：会话的关闭动作仍是 `archive` / `delete`（子会话随父 `cascade`），abandon 只是触发者。

**D5 授权形态 = 逐对象（禁批量）+ 进入即展示丢件清单 + `dry_run` 预览。**

与 discard 甲档同构：远端删除不可回滚、未入库内容才是有价值的丢件。批量授权在此不适用（对象少但代价高）。

**D6 台账收口仍归 `aind-workitem-close`。**

abandon 报告产出「承接行处置单」（编号 / 承接三段 / 建议终态），由治理线单写者执行关闭；本 skill 不写台账。

**D7 文档计数与反触发同步。**

`skill-map.md` §2.2 补「3 开发 → 放弃（abandon）」路径、§3 实现环增行、目标态 28→29、§5 计数文本同步；`mode-matrix.md` 头行 28→29 并增行；`qualify` / `admit` / `discard` 的反触发行指向新 skill。

## Risks / Trade-offs

- [与 discard 边界] 已合并载体、已合并派生残留仍归 admit / discard；abandon 只碰「未合并且在途」。报告与 skill 边界段 [必须] 明写，否则两 skill 会互相接单。
- [与 admit 边界] 已进入合并门禁的迭代放弃 → 先由人撤出门禁（本 skill [禁止] 碰 master 已合并对象）；报告记「已进入门禁」并停。
- [计数联动] `mode-matrix` 与目录数由 `check_norms` 对拍；漏改一处即红。任务把三处（头行 / 矩阵行 / skill-map 计数）列为同组。
- [丢件不可逆] 逐对象授权 + 丢件清单 + `dry_run` 三重；报告 [必须] 列「删除后不可还原的件」。
- [新 skill 维护面] `references/abandon-standards.md` 只收本 skill 私有规则（对象清单 / 授权 / 丢件清单 / 边界 / 报告 / 停止），不复制 norms 正文。
- [manifest 滞后] 宿主 `.aindops-manifest.json` 的 skills 列表由 master 侧 `aind update` 刷新；本树只做 `.dsh/skills` 镜像，报告记「manifest 待刷新」。

## Migration Plan

1. 契约：phase enum + `abandon` 行（§三）、B 表动作、A 表三条边、§五 行、§六 不变量 → 跑 `check_lifecycle_object_list`（phase 闭集与动作闭包）。
2. 新 skill：`skills/aind-feature-abandon/SKILL.md`（frontmatter `name/version/description/metadata` + mode 行 + 入口 / 入参 / 安全红线 / 义务 / 停止 / 标准驱动 / 反触发 / 协作边界）+ `references/abandon-standards.md`。
3. 文档：`skill-map.md` / `mode-matrix.md` 计数与行；三份既有 skill 反触发段。
4. 副本：`local_copy_sync.py` 镜像 `.dsh/skills`；manifest 记待刷新。
5. 守卫：`check_skill_contracts`（frontmatter / mode / 章结构 / mode-matrix 一致性）、`check_norms`（计数对拍）、`check_skill_copy_sync`、`check_core_snapshot`、`check_lifecycle_object_list`（仅存量 1 条基线）。

回滚：全部为契约 / skill 文本与文档；回滚 = `git revert` + 重跑守卫；新 skill 目录整体删除即回到 28。

## Open Questions

- 新 skill 的 `references/` 是否需要独立 `abandon-standards.md`（vs 全部写进 SKILL.md）：按 `AGENTS-skill.md` 的 references 定位（操作面 + 私有标准随包）判，倾向独立标准，实施时定。
- 是否需要在 `docs/reference/objects.md` 的对象表补「迭代放弃」一行：该文件维护对象语义索引，若已有「实现环对象」小节则同步；实施时按实际结构判。
