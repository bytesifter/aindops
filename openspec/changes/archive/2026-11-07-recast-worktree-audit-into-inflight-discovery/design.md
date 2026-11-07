# Design: recast-worktree-audit-into-inflight-discovery

## Context

`and-worktree-audit` 现行判定（audit-standards v0.3）以处置分类学组织：A-D 价值档 + E1-E4 对账。2026-11-06 首轮正式运行（`dev-notes/analysis/20261106-worktree-audit-full-run.md`）实证两个结构性缺陷：①「在途」从未成为报告头条问题，价值榜混装在途工作与未清理残留（冒牌在途：master 注册簿记残留、自述已被取代草稿）；②L2 机械核销与 L3 定档之间存在「证据悬崖」——存疑现场以原始计数（61 处 mismatch、在途合并态）整包甩给人类，而这些疑点经数条只读命令即可定谳（quiet-knight 的 4 个「master 无此 blob」实为死路径改名残影，10 行改动；add-host-clean-skill 的未竟合并完成与否均不改变分支落后 master 的事实）。设计评审进一步实证**载体覆盖缺口**：在途 change 以三种形态栖身（现场承载 / 分支承载无现场 / master 登记未开工），site 行制看板只照见 1.5/3——自指实例：本 change 自身即 C 形态（master 登记未开工），在任何可想象输出中均不出现。

数据面约束：L0-L2 管线与共享采集引擎（`_shared/worktree_inventory.py`）不动；活跃度所需原始数据（会话 `time_updated`、分支 committerdate）已被采集，仅未成型字段。skill 分层约束：判定标准唯一权威在 `references/audit-standards.md`，`SKILL.md` 只持编排与指针（norms/AGENTS-skill.md 写死/交 AI 边界）。

## Goals / Non-Goals

**Goals:**

- 报告头条直接回答「什么还在途」：在途看板三行语义（已完成待落地 / 实施中 / 探讨中），可空——「零在途」即一行结论。
- 在途判定机械化：未完成 × 活跃，活跃含 14 天判死线，判据全部可由 L0-L2 字段 + 会话面推得并留证据指针。
- 待人工确认区收缩到「真未知」：新增 L2.5 只读预消化层，mismatch 四分类后仅真未知上送。
- C 档（自述被取代）移出价值榜，归处置侧——现场自证不在途。

**Non-Goals:**

- 不改处置执行归属：回收 / 固化 / 废弃仍全部交接 and-env-tidy / and-feature-discard，本 skill 保持只读。
- 不动 `_shared` 采集引擎主体、L0-L2 机械判据（E1-E4 保留在对账块，仍是 tidy 输入）；唯一例外为 B 形态分支侧 tasks 可选键（见 inventory 扩展 Decision）。
- 不做轮次间 diff（上轮报告对比）——记录为后续增强候选，不入本 change。
- 不处理 and-feature-admit 注册残留线头——见 Open Questions。

## Decisions

1. **在途 := 未完成 × 活跃，活跃线 = 14 天**。
   未完成四信号（全机械）：change `not-reconciled` / `ahead_master > 0` 且非自死声明 / dirty ∧ mirror `not-mirror` 且非残影 / 领先提交全落 docs-dev-notes 且结论未落能力。活跃 = `max(目录内会话 time_updated 最大值, 分支 committerdate)` 距盘点 ≤ 14 天。
   备选：7 天（更干净但误伤慢工）；不设时间线（死活交人——quiet-knight 实证这会持续产生伪待确认）；分信号设线（复杂化，两时间源可对齐）。选 14 天：覆盖一个常规迭代周期，且是政策旋钮（写 audit-standards，可调）。

2. **看板行键 = change，载体 = 属性列；生命周期三行保留为分组维度**。每行 = change 名 | 进度 done/total | 载体形态 | 会话亲缘 | 活跃 | 值得？ | 可以？ | 建议下一步。载体形态三分全部入榜：现场承载 / 分支承载无现场 / master 登记未开工。分组沿用生命周期三行语义：已完成待落地（ahead>0 ∧ change 全勾 ∧ 活跃）/ 实施中（not-reconciled ∨ 真实未提交）∧ 活跃 / 探讨中（docs 领先 ∧ 活跃），可空——「零在途」即一行结论。超 14 天 → 「疑似弃坑」标注后落处置侧（人可救回：任一时间源刷新即回板）。
   备选：保留 A-D 仅重排报告（不解决冒牌在途混装）；site 行制（载体覆盖 1.5/3——B/C 形态从看板消失，「零在途」对二者是假阴性；正式轮自指实例：本 change 自身即 C 形态）。
3. **值得 / 可以双轴独立判定，2×2 叠加在生命周期分组行上**。值得？= 目标仍成立且未被取代（复用陷阱 2 机制：自述取代 / 口径被 master 覆盖检测，命中即否）；可以？= 无合并冲突、阻塞解除、非滞后镜像（复用 A 档判据 3/4 与 L2.5 预消化结论）。矩阵导出处置语义：值得且可以 = 推进（继续开发 / 跑收口）；值得不可以 = 先修可行（解冲突 / 等阻塞）；可以不值得 = 裁决（落处置侧，承接原 C 档语义）；双否 = 弃坑候选（疑似弃坑侧）。
   备选：单轴档位（两问互相污染——「易合并但已被取代」与「值得但 master 漂移过远」无法同时表达）。
4. **载体形态 × 信号取源映射**。活跃：现场承载 = max(目录内会话 `time_updated` 最大值, 分支 committerdate)；分支承载无现场 = committerdate（会话亲缘标「无」）；master 登记未开工 = `openspec/changes/<name>/` 在 master 的最后提交时间，未提交登记视为新生 → 活跃（与活跃信号不可得的保守方向同构：宁可误报在看板侧，不静默判死）。进度：现场型与 master 登记型读各自目录（既有路径已覆盖）；分支型从分支读（inventory 扩展的 git-show 可选键）。
   备选：登记型沿用文件 mtime（被 checkout 等操作重置，不可靠）。

5. **L2.5 证据预消化为只读机械层**：mismatch 四分类——冲突标记文件（含 UU 状态）/ 过期副本（内容可追至 master 既有 blob 或已归档 change）/ 死路径残影（所在目录 master 不存在，多为改名前旧 skill 名）/ 真未知（兜底）。仅真未知进待人工确认区；残影类仍附证据指针供覆核。
   依据：存疑纪律禁止拍板、不禁止挖掘；分类实现全部机械可判（状态字段 + 冲突标记探测 + 路径存在性 + blob 比对）。备选：维持原样甩计数（今晚证伪——产出不可消费）。

6. **报告三块结构**：在途看板 → 非在途残留对账（E1-E4 机械判据 + L2.5 结论 + 处置去向指针）→ 待人工确认（真未知）。价值榜与对账的分界从「档位」改为「在途性」；E 判据、证据指针、时效记因、提交义务（§八）全部保留。

7. **inventory 扩展取最小面**：新增可选键 `last_activity`（载体感知挂点——per-site / per-branch / per-change，取源见载体映射 Decision）与 `stale_days`；新增分支侧 tasks 读取路径 `git show <branch>:openspec/changes/<name>/tasks.md`（B 形态进度列数据源）。向后兼容，`None` = 不可得按存疑处理。备选：skill 层现场计算（tidy 侧无法复用、契约漂移）；一次加更多字段（过度采集）；B 形态进度标「不可得」（引擎零改动，但看板对 B 的回答退化为「有个分支在」，弃——选 git-show）。

8. **活跃信号不可得的保守方向**：会话面缺失时（如 2026-11-06 正式轮首跑的 `session_source=cli-failed`）活跃记「不可得」，现场按「未完成但活跃未知」入待人工确认区——宁可误报在看板侧，不静默判死（base-definition 价值序：安全 > 可追溯 > 效率 > 便捷）。

9. **14 天线的落点**：写 `audit-standards.md`（skill 随包行为参数，单一能力产出）；不入 `norms/agents-defaults.yaml`（该 yaml 收跨能力可迭代默认值；若未来出现第二个消费方再上提）。备选：直接进 defaults（过度前置）。

## Risks / Trade-offs

- [14 天线误伤慢节奏探讨现场] → 疑似弃坑仅降侧不销毁，救回路径零成本（任一时间源刷新即回板）；线值可调且有版本记录。
- [L2.5 分类误判真工作为残影] → 分类只决定「谁需要看」，不触发任何处置动作；真未知保守兜底；残影判定附 blob / 路径证据指针供人工覆核；只读红线不变。
- [零在途常态下看板常空，skill 感知价值退化为残留清单生成器] → 接受：这就是复诊工具的定位语义；轮次间 diff 留作后续增强候选。
- [报告结构变化，人的阅读习惯迁移] → 三块顺序固定且头条语义单一句法（「N 个在途现场…」），对比旧四块仅减不增；E 消费方（tidy）输入字段语义不变。
- [实现落在共享脚本 `_shared/worktree_inventory.py`，波及 tidy 侧] → 新键与分支侧 tasks 读取路径均为可选、向后兼容；tidy 的 classify-contract 动作语义零改动；既有守卫测试跑通为准出条件。
- [同 site 多 change 导致看板行数膨胀] → 行按 change 立目、按载体分组折叠，站点信息为属性列不重复渲染；行数随 change 数而非 site 数增长，量级不变。
- [同名 change 双份出现（现场副本与 master 登记并存）] → reconcile 核销已兜住滞后副本语义；行内标注进度来源（worktree 目录 / master 目录 / 分支读取），不并组、不静默去重。

## Migration Plan

- 实现场地 = master worktree 直接实施（2026-11-07 用户裁决，不迁 feature worktree；`pin-host-baseline-and-gate-provision` 先例同径）：change 目录与实施提交显式路径落 master（[禁止] `git add -A` 裹挟残留）；准出门禁 = 守卫套件全绿（`_shared` 守卫测试 + `check_norms.py` + `check_skill_contracts.py` + `check_skill_copy_sync.py`）+ 分层测试证据入 `dev-notes/test-reports/<change>/`；完成后 `openspec archive` 归档。原 feature worktree → qualify → admit 流程本 change 不走（qualify 执行入口为非 master worktree，场地不匹配）。
- audit-standards 版本 0.3 → 0.4（版本记录注明判据换代：A-D → 在途三行）；SKILL.md 执行流程插 L2.5 步、报告口径指针同步。
- 无数据迁移；报告落盘路径与命名惯例不变（`dev-notes/analysis/<YYYYMMDD>-worktree-audit-<主题>.md`）。
- 回滚：git revert 即可——判定纯软件层，无持久状态。

## Open Questions

- and-feature-admit 收口是否应带走注册残留（2026-11-06 master B 档根因）：倾向不并入本 change，留 admit 自身迭代；若并入则 tasks 加一条核验项。
- 轮次间 diff（上轮报告进出场对比）：倾向另立 change；若用户要求并入，tasks 增一段只读对比实现。
