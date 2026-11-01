# Design

## Context

现行 `norms/AGENTS-openspec.md` 已有两类既有结构可直接承载新规则：§三钩子表（每阶段的检查点行）与 §六 worktree 分治（静态门禁）。实测已确认执行层能力具备：OpenCode V2 提供 `worktree_create` / `session_move` 工具（本会话即以此完成过真实迁移）；`worktree_create` 产生 detached HEAD；worktree 之间只共享已提交历史。环境治理报告（dev-notes/governance，2026-10-28）显示孤儿 worktree 已是现实问题，规则必须带幂等键。

## Goals / Non-Goals

**Goals:**

- 把 §六静态门禁升级为可执行的三段式迁移动作，三个命令（propose / apply / update）共用统一判定
- 幂等：worktree 由 change 名派生、可复用，重复执行 propose 不增殖 worktree
- 与既有归档钩子（归档前 [必须] 在 master）形成生命周期闭环：propose 进 feature wt → apply/update 留在 feature wt → archive 回 master

**Non-Goals:**

- 不写 OpenCode 插件做程序化硬钩子（观察软门禁效果后再议）
- 不新设 worktree 生命周期出口（回收 / 看管 / 废弃仍归 and-feature-admit / and-env-tidy / and-feature-discard）
- 不改 /opsx-explore（探索可在任何 worktree，双方共识）
- 不改 OpenCode 工具或任何项目代码；本 change 唯一修订物是规范文本

## Decisions

1. **机制选钩子表加行，不选插件硬钩子**。三命令本身是 prompt 驱动的 skill，§三钩子表就是它们的原生执行层；体系宪法 §六.8 Q2 裁决框架下「违反代价中等 → openspec 钩子表」。备选（OpenCode 插件监听 prompt 前缀）强度更高但需写代码、随 @andops/cli 分发、边界情况多，列为后续观察项。
2. **propose 触发条件用统一表述（用户已裁决）**：「确保会话在 change 专属 worktree——已在则原地、存在不在则迁入、不存在则新建+迁入」。「在 master 时新建」是该表述的最常见情形（master 会话面前专属 wt 必然不存在），且消除了「坐在别的 change 的 wt 里 propose 新 change 导致产物落错位置」的漏洞。
3. **专属 worktree 绑定判定：目录名为主、分支名为辅**。主判定 `worktree 目录名 == change 名`（`worktree_create` 的 name 参数由规则指定传 change 名，零成本满足；且新建后 detached HEAD 瞬间分支尚不存在，分支匹配会漏判）；辅判定「worktree 挂 `feature/<change>` 分支」（`git worktree list` 可同时拿到路径与分支，两个判定信息同源）。备选的纯分支匹配因 detached HEAD 瞬间失效被否。
4. **apply/update 的拒绝理由用中性措辞**：「该 change 无存活 worktree（未创建或已被治理回收），先确认产物落点，再由 propose 重建环境」。不写「先由 propose 建立环境」作为唯一路径——换机器、治理回收都会打破「apply 前必然跑过 propose」的假设。
5. **分支兜底与产物落盘写进同一段动作**：迁入后 [必须] 确认脱离 detached HEAD（`git branch --show-current` 非空，否则 `git switch -c feature/<change>`）；propose 产物 [推荐] 落地即提交（worktree 间不共享未提交文件，不提交则换会话打开即「消失」）。
6. **规范文本位置**：判定与三段动作的规则正文放 §六（主题单一权威），§三钩子行只放触发时机 + 一句检查 + 依据指针（钩子表现有体例），不复述动作细节。

## Risks / Trade-offs

- [软门禁靠 agent 自觉，无程序化强制] → 钩子表是三命令 skill 的原生注入位，违反即流程跳步，显眼可审；预留插件硬钩子为后续升级路径
- [判定依赖 worktree 目录名与 change 名一致的命名纪律] → 命名由规则本身规定（`worktree_create` 传 change 名），纪律内生于流程；不合名 worktree 视为不匹配走新建分支，可被 and-env-tidy 看管回收
- [OpenCode 工具不可用的环境（纯 CLI / 非 opencode 宿主）无法执行 session_move] → 规范写降级：迁移动作无法完成时 [必须] 明示并改为人工确认落点，[禁止] 静默跳过检查继续执行
- [规范自身在本 change 实施 前/后 的过渡态不一致] → 本 change 的 apply 也按新钩子执行（自指吃狗粮）；修订与验证在同一个 feature worktree 内完成
