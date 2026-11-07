# Proposal: recast-worktree-audit-into-inflight-discovery

## Why

`and-worktree-audit` 首轮正式运行（2026-11-06，`dev-notes/analysis/20261106-worktree-audit-full-run.md`）暴露输出价值缺陷：报告以处置分类学（A-D 档位 + E1-E4 对账）组织，头条是档位计数而非发现——项目真正要问的「**什么还在途**」从未被直接回答（当晚诚实答案是「零在途」，却被埋在 16 条对账与 2 条待确认之下）。价值榜被两个冒牌在途占据：master 注册簿记残留（B 档）与自述已被取代的草稿（C 档）。两条待人工确认（quiet-knight 61 处不等、add-host-clean-skill 卡死合并）经约 5 分钟只读核查即可定谳为可安全废弃，但 skill 止步于机械核销，把原始计数甩给人类。审计的感知产出 ≈ 项目剩余混乱度：刚清扫完的仓库里，它看起来「什么都没有」。设计评审进一步实证**载体覆盖缺口**：在途 change 以三种形态栖身（现场承载 / 分支承载无现场 / master 登记未开工），site 行制看板只照见 1.5/3，「零在途」头条对后两种形态是假阴性（自指实例：本 change 自身在 master 登记未开工，于任何可想象输出中均不出现）。

## What Changes

- **判定核心重构**：在途 = 未完成 × 活跃。未完成四信号（change 未收口 `not-reconciled` / 未合并领先提交且非自死声明 / 未提交真实工作 dirty ∧ not-mirror 且非残影 / 探讨型 docs 领先提交）；活跃 = 载体对应活动信号（现场型会话 `time_updated` / 分支型 committerdate / master 登记型 change 目录最后提交时间，未提交视为新生）距盘点 ≤ **14 天**（政策线，可调）；超线降「疑似弃坑」进处置侧。
- **价值榜语义分家**：在途看板（已完成待落地 / 实施中 / 探讨中；可空，「零在途」即头条）⫫ 非在途残留对账；C 档（自述被取代）移出价值榜，落处置侧。
- **看板行粒度改为 change 行**：看板单位从「现场」改为「会话产生的 openspec change」——每行 = change 名 | 执行进度 done/total | 载体形态 | 会话亲缘 + 活跃 | 值得？ | 可以？ | 建议下一步；现场（worktree）降级为载体属性列，生命周期三行保留为分组维度。
- **载体形态三分入榜**：change 的三种栖身形态全部可见——[A] 现场承载（worktree + 分支 + 会话）/ [B] 分支承载无现场（worktree 已删、分支未并）/ [C] master 登记未开工（`openspec/changes/` 有登记、未开工）；site 行制下 B/C 从看板消失（覆盖 1.5/3）。
- **值得 / 可以双轴显式分离**：值得？（目标仍成立、未被取代）与可以？（无冲突、阻塞解除、非滞后镜像）独立判定，2×2 叠加在生命周期分组行上——值得且可以 = 推进、值得不可以 = 先修可行、可以不值得 = 裁决（落处置侧）、双否 = 弃坑候选。
- **B 形态分支侧进度读取**：`worktree_inventory.py` 新增分支侧 tasks 读取路径（`git show <branch>:openspec/changes/<name>/tasks.md`，向后兼容可选键），分支无现场形态的执行进度机械可得；本 change 唯一动共享采集引擎的点。
- **新增 L2.5 证据预消化（只读层）**：mismatch 机械分类（冲突标记 / 过期副本 / 死路径残影 / 真未知），仅「真未知」进待人工确认区；仍不拍板，处置动作仍归 tidy / discard。
- **报告结构重构**（audit-standards §七）：四块改三块——在途看板 → 非在途残留对账（含预消化结论）→ 待人工确认（真未知）。
- **inventory 小扩展**：最近活跃时间提为价值字段且**载体感知**——现场型 per-site（目录内会话 `time_updated` 最大值 + 分支 committerdate 取 max）/ 分支型 per-branch（committerdate）/ master 登记型 per-change（`openspec/changes/<name>/` master 最后提交时间）；数据已采集，仅未成型字段（B 形态 tasks 读取为唯一新增采集路径）。
- **不变项**：L0-L2 采集管线主体（唯一新增：B 形态分支侧 tasks 可选键）、只读红线、证据留痕义务、与 and-env-tidy / and-feature-discard 的动作分离。

## Capabilities

> 本仓 openspec 不设 specs（AGENTS.md §六.9：能力行为归 `skills/` 随包文件），已设 `skip_specs: true`。

### New Capabilities

- 无（本仓禁止重建能力 spec 目录）。

### Modified Capabilities

- 无（同上；skill 行为变化落 `audit-standards.md` 与 `SKILL.md`，不落 openspec specs）。

## Impact

- `skills/and-worktree-audit/references/audit-standards.md`：判定标准唯一权威——§三档位重构（change 行看板 + 载体三分 + 值得/可以双轴 + 14 天线 + C 档迁移）、§五合成口径增活跃信号与载体取源映射、§七报告口径重构。
- `skills/and-worktree-audit/SKILL.md`：四层流水线插入 L2.5；报告口径指针更新；版本记录。
- `.opencode/skills/and-worktree-audit/`：装配面同步副本。
- `skills/_shared/worktree_inventory.py` + `references/inventory-contract.md`：载体感知最近活跃价值字段 + 分支侧 tasks 读取路径（均为向后兼容可选键）。
- 不动：`_shared` 采集引擎其余部分；and-env-tidy / and-feature-discard 的处置语义；openspec 工作台结构。
- 未决（不阻塞本 change，记录待议）：and-feature-admit 收口是否应带走注册残留（2026-11-06 正式轮 master B 档的根因）——留 admit 自身迭代或后续 change。
