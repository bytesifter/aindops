# and-worktree-audit 价值盘点标准（skill 内部唯一权威）

本文件是 `and-worktree-audit` 的判定标准唯一权威：价值定义、四档判据、非价值对账清单、主要内容合成口径、只读红线。运行时 [必须] 依本文件判定，[禁止] 发明标准外档位。

> 引用基准：AndOps 仓库根。判定依据的事实基础：`openspec/changes/add-worktree-audit-skill/proposal.md`「Why」四个陷阱 + 2026-11-06 手工盘点校准集（7 个在盘现场 + 10 条幽灵注册记录，现场名随判据标注）。运行时裁决依 `../../_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）。

## 一、价值定义（唯一口径）

**有价值 = 未完成 + 未收口 + 探讨型产出，且未被 master 取代。**

- 「未收口」而非「未完成」：已完成未合并的现场（任务全勾、证据齐全）往往是最该先跑的——校准集锚点 `add-runner-go-image`（proposal 陷阱 1）。
- 「未被 master 取代」：未合并不等于有价值，被取代的留档现场价值只是一次人工裁决——锚点 `feature/rebind-andops-115-draft`（陷阱 2）。
- 档位是**处置分类**，[禁止] 引入严重度 / 优先级分级（对齐 `../and-norm-audit/` 纪律）。

## 二、判定流水线

```
L0 采集（脚本，_shared/worktree_inventory.py 扩展字段）
L1 状态排除（机械，判据见 §四 E 清单）
L2 master 归档核销（机械，双判据，见 §四 E4 与独立模块）
L3 价值分级与主要内容合成（AI，判据见 §三 / §五）
```

- L1/L2 优先于 L3：机械可判的排除 [必须] 先行，[禁止] 以 AI 语义覆盖机械结论。
- 存疑纪律：任一判据拿不准 → 入报告「待人工确认区」，[禁止] 静默归类（base-definition 价值序：安全 > 可追溯 > 效率 > 便捷，默认保守）。

## 三、价值档位判据（A-D）

### A 可直接推进

- 判据 [必须] 同时满足：
  1. 分支未合并 master（领先提交 > 0）；
  2. 现场携带的 change 全部 `complete`（或无 change 但存在功能类领先提交）；
  3. 无未解决合并冲突（`in_merge=false`）；未提交内容若存在，经 §四 E4 判定不属滞后镜像；
  4. 已知阻塞已在 master 侧解除（修复类提交已并入 master 或本分支）。
- 下一步：and-feature-qualify 复验 → and-feature-admit。
- 校准集锚点：`add-runner-go-image`（worktree `add-runner-go-image`：领先 7 提交、4 个 change 全完成、此前集成失败缺陷经 `extract-verification-pipeline-contract` 修复并入）。

### B 实质未完成

- 判据 [必须] 同时满足：
  1. 未合并 master 或存在未提交工作；
  2. 经 L2 核销后仍有 change 任务缺口，或未提交内容与 master blob 不等（真实工作）；
  3. 不满足 A 档（缺口 / 冲突 / 阻塞未解除任一存在）。
- 下一步：继续开发或人工裁决方向。
- 反例锚点：`upgrade-buildkit-and-realign-gc-policy` 与 `add-owner-gate-for-environment-destructive-ops` 在 worktree 的「未完成」状态被 L2 核销作废（陷阱 3），[禁止] 据滞后副本判 B。

### C 待裁决档

- 判据（AI 语义层）：领先提交或未提交内容经核实为「已被取代的留档」——提交信息 / 文档自述被取代，或其口径已被 master 现行声明覆盖。
- 下一步：人工裁决（保留归档 or and-feature-discard 受控废弃）。
- 校准集锚点：`feature/rebind-andops-115-draft` 提交 `c8dd097` 自述「已被 feature/rebind-andops-machine-115 正式声明取代；留档待人工裁决」（陷阱 2）。

### D 探讨·决策残留

- 判据：现场产出为方案 / 规范探讨 / 裁决结论（领先提交全部落在 `dev-notes/` / `docs/` / openspec 簿记类路径，或无领先提交而关联会话为纯探讨且近期活跃），且结论尚未落为能力或正式决定。
- 下一步：确认采纳（捕获为 change / 落规范）或落档归档。
- 校准集锚点：`audit-qualify-admit-materials`（qualify/admit 材料三方案 docs 现场）、`clever-comet`（主机清理探讨会话，无代码产出）。

## 四、非价值对账清单判据（E1-E4）

E 清单不进价值榜，仅进报告对账节并指向 `../and-env-tidy/`（回收 / 清理执行一律归 tidy，本 skill 只盘点）。

| 编号 | 判据（机械可判） | 校准集锚点 |
|------|------|------|
| E1 | `merged_to_master ∧ ¬dirty ∧ ¬in_merge`（代码终端态） | `rebind-andops-machine-115`（已并入 + 干净） |
| E2 | detached HEAD 且 HEAD 为 master 可达提交且无未提交内容 | `stellar-meadow` @ `21f26f3`（落后一天的收口证据提交） |
| E3 | 注册表幽灵（OpenCode worktree 记录在、git 无）；无会话孤儿（git worktree 在、会话记录无；或双孤儿） | `swift-cabin`（双孤儿）；`add-host-clean-skill` / `stellar-meadow`（无会话孤儿） |
| E4 | dirty 但未提交内容逐文件等于 master blob，或现场 change 经 L2 核销为「master 归档已完成」 | `upgrade-buildkit-and-realign-gc-policy`（worktree 0/23 vs 归档 23/23）；`add-owner-gate-for-environment-destructive-ops`（12/13 vs 13/13） |

- E 判定与价值档冲突时（如 E4 现场同时像 B）：[必须] 入待人工确认区，[禁止] 双档并立。
- E3 的处置对账语义（空壳 / 被引用 / 非空）[必须] 指针引用 `../and-env-tidy/references/governance-standards.md` 对账判据，[禁止] 复述其正文。

## 五、主要内容合成口径（三层信号）

1. **主信号一**：领先提交主题（`git log master..<branch> --oneline`，AI 归并为主题句）。
2. **主信号二**：现场携带 change 的 proposal「Why / What」摘要（读 worktree 内 `openspec/changes/<name>/proposal.md`）。
3. **参考信号**：会话标题——[禁止] 直接当主要内容（校准集反例：`add-runner-go-image` 现场会话标题「and-machine-manage 修复任务」，与现场实际不符，陷阱 4）。

- 输出 1-3 句「该现场在做什么」；[禁止] 空泛套话（如「进行中」）。
- [禁止] 读取会话消息正文（成本高且非必要；会话元数据一律走 inventory 的 opencode API 契约）。
- 无领先提交且无 change 的现场：以会话标题 + 会话元数据（最后活动时间）合成，并标注「信号弱」。

## 六、只读红线（替代守护：无动作路径可卡 → 显式禁止 + 报告留痕）

- [禁止] 修改任何现场状态：不 commit / 不 merge / 不删对象 / 不切换他人 worktree / 不写目标机。
- [禁止] 直连 opencode SQLite（`opencode.db`）取数——会话与 worktree 元数据 [必须] 经 `_shared/worktree_inventory.py` 的 API 契约（契约见 `../../_shared/references/inventory-contract.md`）。
- 每条判定 [必须] 附证据指针（文件路径 / 提交号 / API 字段），报告留痕供人工覆核；拿不准入待人工确认区，[禁止] 臆断。
- 全部取数 git 命令 [必须] 显式 `git -C <目录>` 锁定，[禁止] 依赖进程当前目录（inventory-contract 执行入口约束）。

## 七、报告口径

报告四块结构（顺序固定），[必须] 可由 L0-L2 脚本 JSON + L3 推理直接组装，无需额外脚本取数（L3 读 worktree 内 `openspec/changes/<name>/proposal.md` 属合成输入，不属取数）。

### 1. 一行结论

- 格式：`<N> 个在盘现场，<M> 个有价值（A <a> / B <b> / C <c> / D <d>），E 对账 <x> 条，待人工确认 <y> 条`。
- 尾随记因行 [必须] 含：盘点时刻、master tip 指纹（`git -C <入口> rev-parse master` 输出短哈希）、数据来源记因（`project_id_source` / `session_source` / `changes_source`，原样引用）。

### 2. 价值榜（表）

| 列 | 来源 |
|------|------|
| 现场 | `git_worktrees[].directory`（master 行标注「执行入口」；detached 标注 `@<head 前 7 位>`） |
| 会话标题 | `sessions[].title`（经 `worktree_to_session` 关联；无会话 → `（无会话）`；多会话取最近活跃 + 条数） |
| 主要内容 | §五三层合成，1-3 句 |
| 档位 | §三判据（A/B/C/D） |
| 建议下一步 | 档位 → 处置映射：A → `and-feature-qualify` 复验后 `and-feature-admit`；B → 继续开发或人工裁决；C → 人工裁决（保留 or `and-feature-discard`）；D → 采纳落档 or 归档 |
| 证据指针 | 机械字段引用（`ahead_master` / `merged_to_master` / `changes_tasks` 勾选比分 / reconcile 与 mirror verdict / E 判据命中项），[禁止] 无指针的档位 |

### 3. E 对账清单（表）

| 列 | 来源 |
|------|------|
| 编号 | E1 / E2 / E3 / E4 |
| 现场 | 目录名（E3 幽灵记录为 OpenCode 记录目录） |
| 判据命中 | E1 `merged ∧ ¬dirty ∧ ¬in_merge`；E2 detached；E3 `orphan_records` / `orphans`；E4 reconcile `reconciled` 或 mirror `mirror` |
| 处置去向 | 只交接不执行：E1/E3 → `and-env-tidy`（对账处置）；E4 → `and-env-tidy` / `and-feature-discard`（经人工确认）；E2 → `and-feature-qualify`（游离态固化）或 tidy |

### 4. 待人工确认区（表）

| 列 | 来源 |
|------|------|
| 对象 | 任一 `undecidable` 现场 / 判据冲突（E 与价值档并立）/ 双档并立 / 弱信号现场（§五） |
| 存疑点 | 脚本 reason 原文或 AI 判据冲突描述 |
| 双方证据 | 冲突两面的机械字段引用 |
| 建议问法 | 人可原样发问决策的一句话，[禁止] 空泛（如「怎么办」） |

### 纪律

- 档位是**处置分类**，[禁止] 引入严重度 / 优先级表达（[禁止] 出现「高风险 / P0 / 优先处理」类排序词）；同一报告内 [禁止] 两套分级体系并立。
- 主要内容 [禁止] 空泛套话（「进行中」「待定」）；[禁止] 单独以会话标题充当主要内容。
- E 清单条目 [禁止] 给执行动作，只给去向 skill；交接建议 [禁止] 代为执行。
- 报告 [禁止] 引入标准外档位 / 标准外 E 编号（发明档位 = 违反 §一）。

## 八、报告提交义务

（2026-11-06 定稿；家族惯例核对结论与裁决依据如下。）

- **家族惯例对照**：
  - 纯审计 skill（`../and-norm-audit/` / `../and-implementation-audit/`）：报告仅对话内输出，无落盘与提交义务——结论由人即时消费。
  - 治理 / 废弃 skill（`../and-env-tidy/references/governance-standards.md` §八 / `../and-feature-discard/references/discard-standards.md` §六）：报告 [必须] 落盘并显式路径提交推送——其报告是对账基线与后续动作的输入，[必须] 可追溯。
  - 本 skill 介于两者之间：盘点只读，但报告是破坏性处置（tidy / discard）的**判定上游**，证据指针（提交号 / verdict / E 命中）[必须] 可追溯 → 按治理家族口径承担提交义务。
- **落盘**：报告 [必须] 落盘至执行入口侧 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-<主题>.md`（§七四块结构），文件名带日期前缀（对齐该目录既有惯例）。
- **提交**：[必须] 产物必达（`../../_shared/references/base-definition.md` §二.2）——运行末以**显式路径**提交本轮报告（`git -C <master worktree> add dev-notes/analysis/<报告文件>` → commit → HEAD 领先 `origin/master` 时 push）；[禁止] `git add -A`；提交 / 推送失败 → 记账（报告已在盘上），不阻断盘点链收尾（对齐 tidy §八机制）。
- **与只读红线的边界**：红线约束**被盘对象**（被审计现场的状态）；本 skill 自身报告在执行入口侧的落盘与提交属产物必达，不属现场状态变更。admit 的收口提交专权指主干**结构变更**（合并 / 归档 / 收口结构提交），治理报告提交不在此列（tidy 同型先例）。

## 版本记录

- 2026-11-06：初版骨架（价值定义 / 四档判据 / E 清单 / 合成口径 / 只读红线；报告口径与提交义务占位待定稿）
- 2026-11-06：§七 报告口径定稿（四块结构 + 列级来源映射 + 处置分类纪律；报告可由 L0-L2 JSON + L3 推理直接组装）
- 2026-11-06：§八 定稿（报告提交义务：落盘 + 显式路径提交推送、失败记账不阻断；家族惯例对照——纯审计无义务 / 治理家族有义务，本 skill 依「判定上游需可追溯」取后者；红线边界裁定：红线约束被盘对象，自身产物提交属产物必达）

**最后更新**：2026-11-06
**版本**：0.3
**相关文件**：`../../_shared/references/inventory-contract.md`（采集契约）、`../../_shared/references/classify-contract.md`（tidy 处置判定，本 skill 不复用其动作语义）、`../../_shared/references/base-definition.md`（运行时裁决基础）、`../and-env-tidy/references/governance-standards.md`（E3 对账判据指针）
