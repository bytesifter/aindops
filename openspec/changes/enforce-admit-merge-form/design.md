# Design：enforce-admit-merge-form

## Context

- 合并动作在 master worktree 本地执行：`git -C <master> merge feature/<分支> --no-ff --no-edit`（`integration-standards.md:60`）。`--no-ff` 是**义务文本**，没有任何机械步骤在合并后核对「HEAD 是不是合并提交、父母是谁」。
- 门禁 `worktree_merge_check.judge()` 的职责是「合并前在 feature worktree 判内容」（计划表态 / 证据 / 三件套 / 迭代绑定），输入是被合并分支的树与证据——它看不到「合并动作是否产生合并提交」，也不该为此去读 master 历史。
- 报告的合并结果列是 AI 自述：`已合并(--no-ff)`（`integration-report.md:31`），与 git 事实之间没有校验面。
- F-05 的现场形态是「先入主干、后补流程」：master 已被快进，门禁因按 HEAD 评估而 `carried []` 空跑，最终没有合并提交、没有归档、没有收口报告。`closeout-chain-gaps` 1.x 已修「门禁按 `--ref` 评估」，但「合并形态」仍是空白。
- 归档资格在合并后复判（标准 §五），但复判依据是「分支是否已合并 master」（祖先判定），**不判形态**——绕过者可以用祖先关系换一张归档「补票」。
- 已有 git 事实面可判：`git rev-list --parents -n 1 HEAD` 取父母、`git merge-base --is-ancestor` 判祖先、`git log --merges --format=%H %P` 找历史合并提交。全部只读。
- 本 change `skip_specs: true`；不改入口动词与证据契约，只收紧准入编排。

## Goals / Non-Goals

**Goals：**

- 每次 `--no-ff` 合并后，能用一条只读命令回答「形态对不对」，并把事实记进收口报告。
- 「已入主干但没有对应合并提交」在**合并前**与**归档前**都能被识别为 `bypassed`，不许静默进入归档。
- 判定只有一份实现，可离线复跑；AI 自述不再是唯一证据。

**Non-Goals：**

- 不重写 master 历史（历史已发生的绕过只报告，不回改）。
- 不做 git hook / pre-receive 服务端拦截：本仓是本地合并，hook 不入库且不可版本化，拦不住绕过者；本 change 守的是「流程内的合并必须留形态」。
- 不把形态判定塞进 `judge()`：门禁是合并前内容判定，形态是合并动作的产物事实，混合会让 `judge` 需要 master 历史输入。
- 不自动 `reset --hard` 恢复；回滚是破坏性动作，只交人。

## Decisions

### D1 独立判定器，而不是扩门禁引擎

新增 `skills/_shared/worktree_merge_form.py`。否决「扩 `worktree_merge_check.py`」：两者输入目录、时机、语义都不同（feature worktree / 合并前 / 内容 vs master worktree / 合并后 / 形态），且 `judge()` 的 `reverify` 输出契约已被收口 skill 消费，扩字段会牵动消费面。新模块只做三件 git 只读事实，测试独立。

### D2 两模式、六状态、三退出码

```text
precheck（不带 --before）：
  feature 不是 HEAD 祖先        -> pending          （正常，可合并）
  是祖先 + 历史有「第二父 = feature」的合并提交 -> already_merged （形态 ok，返回 merge_sha）
  是祖先 + 找不到该合并提交     -> bypassed         （绕过 / FF，必须停）

postmerge（带 --before）：
  HEAD 非合并提交              -> invalid(head-not-merge)
  HEAD^1 != before             -> invalid(parent-mismatch：主干被并发移动)
  HEAD^2 != feature            -> invalid(parent-mismatch：合错对象)
  全过                          -> ok               （返回 merge_sha = HEAD）

不可判（非 git / ref 缺失 / 命令失败） -> undecidable
```

退出码：`0` = pending / already_merged / ok；`1` = bypassed / invalid；`2` = undecidable。消费方 [必须] 把 `1` 与 `2` 都当「停」，[禁止] 把 `2` 当通过。

**否决**「只用 `git merge-base --is-ancestor` 判已合并」：祖先关系分不清「真 --no-ff」与「FF / 单提交」——F-05 的现场恰好两者都是祖先。

### D3 调用顺序写进标准 §四

```text
1 before=$(git rev-parse HEAD) ; feature=$(git rev-parse feature/<分支>)
2 python ../_shared/worktree_merge_form.py --dir . --feature "$feature"
    pending        -> 继续合并
    already_merged -> 不重复合并；按「已合并(形态 ok)」进入归档，记 merge_sha
    bypassed       -> 停（不合并、不归档、不发布），报告祖先事实
3 git merge --no-ff --no-edit feature/<分支>
    冲突 -> 停（既有纪律）；解决后 [必须] 重新记录 before 再合并
4 python ../_shared/worktree_merge_form.py --dir . --feature "$feature" --before "$before"
    ok        -> 记 merge_sha
    invalid   -> 停（不回收派生对象、不归档、不收口、不发布），报告 head / 两父 / reason
    undecidable -> 同样停
```

`before` 与 `feature` 是 SHA，不用分支名：分支在合并后会被删，SHA 才是可复核事实。恢复（回到 `before` 重做 `--no-ff`）[必须] 经人确认后执行。

### D4 归档前历史判定（标准 §五）

对任何以「已合并」身份进入归档的对象（本轮合并或运行前已合并），归档前跑一次 precheck 的历史分支：`bypassed` → 不归档、不发布，报告「有祖先关系、无合并提交」。这是 F-05「先入主干、后补流程」的直接拦截点；`already_merged` 才允许归档，`merge_sha` 记入报告。

### D5 报告只记事实，不新增证据文件

`integration-report.md` 的合并结果列改为：

- `已合并(--no-ff, <merge_sha>，形态 ok)`
- `形态异常(<reason>)`（对应 bypassed / invalid）
- `未合并 / 冲突停` 保持原样

判定器不落盘 JSON：它是**可复跑事实**（`git rev-parse` 三件），把 SHA 写进报告即可；新增证据文件会引入第二份需要保鲜的产物。填写规则同步说明「形态结论必须来自判定器输出，[禁止] 手填」。

### D6 测试矩阵（pytest，临时 git 仓）

| 用例 | 构造 | 期望 |
|---|---|---|
| no-ff | 主干与分支分叉 → `merge --no-ff` | postmerge `ok`，`merge_sha = HEAD` |
| ff | `merge --ff-only` | precheck `bypassed`；postmerge `invalid(head-not-merge)` |
| 线性历史（rebase 后 FF） | rebase feature 到 master 后 `ff` | `bypassed`；`invalid(head-not-merge)` |
| 第二父错 | 合另一条分支 | postmerge `invalid(parent-mismatch)` |
| before 被移动 | 记录 before 后主干又提交，再合并 | postmerge `invalid(parent-mismatch)` |
| 历史 ok | 先 `--no-ff` 合并，再以 precheck 复判 | `already_merged` + 正确 merge_sha |
| 历史 FF | 只 FF，再复判 | `bypassed` |
| 不可判 | 非 git 目录 / ref 缺失 | 退出 2，不静默通过 |

### D7 停止清单加一条，`SKILL.md` 只动远处一行

`SKILL.md` 第 52 行的 `--no-ff` 义务不动（避开与在飞 `close-async-evidence` 的相邻行改动）；只在停止清单（第 69 行附近）补「合并形态异常（HEAD 非 --no-ff 合并提交 / 已入主干无合并提交）」。行为细节全在 `references/integration-standards.md` §四 / §五，符合「标准唯一权威」分工。

## Risks / Trade-offs

- [历史绕过无法回改] → 只报告 + 阻断后续归档；不回写历史，接受「已发生的一次留疤」。
- [误报：分支在合并后又被提交] → `feature` SHA 取门禁时刻的尖端；若分支已前移，precheck 找不到对应合并提交会报 `bypassed`——安全方向误报，交人复核。
- [合并冲突后人工 commit 的形态] → 父母关系仍应正确（`merge` 冲突解决后 `commit` 仍是两父）；判定不变。解决后重新记录 `before` 是防「abort 后主干前移」。
- [恢复动作破坏性] → 判定器只报事实；`reset --hard` 由人确认，且报告保留 before / head 供还原。
- [与在飞 change 的文本邻接] → `SKILL.md` 停止清单与 `docs/roadmap.md` §7.1 F-05 行可能单行冲突；按并集解，不改语义。
- [判定器未被真实 admit 触发] → 本轮以 pytest 临时仓自证；下一轮真实 admit 才会实际走 D3 流程，报告中记「首次实跑」。
