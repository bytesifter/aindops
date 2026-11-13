# Design: fix-contract-test-ns-leak

## Context

动因与证据链见 proposal.md。补充两条设计输入：

- 规范现状：`norms/AGENTS-deploy.md` §四（分支派生四对象同生共死）、§八（生命周期终点回收归属）、§三（recycle 两种形态）已完备；契约测试用 `contract-<xxx>-<epoch>` 假分支物化 ns，绕开了「并入主干」这一唯一回收触发点。同文件 (6i) 用例已有 `recycle` 先例（L897），(6d-a)/(6d-b) 缺失。
- 存量事实（2026-11-13 实测）：101 有 28 个 `andops-contract-*` ns 且仍在增长；115 为 0（历史 61 个已由治理轮次清完）。

## Goals / Non-Goals

**Goals**

- 规范层：测试用例的「现场恢复」成为成文义务（`AGENTS-test.md`），不再依赖实现者的自觉。
- 实现层：(6d-a)/(6d-b) 用例退出前回收自己物化的 ns；核查并覆盖 (6) e2e 用例的同款风险。
- 环境层：修复合入 master 后，一次性清掉 101 存量，使 contract ns 归零且不再增长。

**Non-Goals**

- 不改 `deploy.sh` 入口动词语义与 ns 派生规则（§四）——假分支名机制保留。
- 不处理静态检查 Job 挂载回落到 feature worktree 的行为（观测事实，不影响 (6d) 断言有效性；见 Open Questions）。
- 不含 115 开机慢修复（`systemd-networkd-wait-online` drop-in，机器域 service 修复，独立走 and-machine-manage）。
- 不引入契约测试的桩化/离线化改造（(6d) 依赖真集群是既定设计：桩只接管 kubectl 调用面）。

## Decisions

**D1 义务条款落点 = `norms/AGENTS-test.md` 测试过程节，措辞指针化。**
理由：现场恢复是**测试作者**的义务、属测试过程主题——按主题单一权威（AGENTS.md §六.7）落测试规范；回收的机制与判据已存在（`AGENTS-deploy.md` §三 recycle、§3.2 四步），条款只写义务一句并指过去，不复制回收语义（§六.10 引用化）。
备选：落 `AGENTS-deploy.md` §八——否，该章管清理归属与判据，塞测试义务会造成主题错位与双处维护。

**D2 实现修法 = 用例内逐个补 recycle，不做统一 teardown trap。**
理由：对齐 (6i) 既有先例，改动最小（2~3 行）；recycle 幂等（§三），重入无害。
备选：套件级 teardown trap（无论中断都回收本次创建的 contract-* ns）——更稳但引入新机制，记为后续可选强化，不进本 change。

**D3 (6) e2e 用例 = 实测驱动处置。**
今日 101 存量恰好 26→28 全为 iterd/iterm 对、无裸 `andops-contract-<epoch>`，历史台账亦无——疑似 (6) 未漏（e2e 内部清理或失败早退）。修复时真机跑一轮套件实测：有漏同款补一行，无漏在 tasks 里记核查结论，不改代码。

**D4 存量清扫时序 = 修复合入 master 之后。**
理由：`AGENTS-deploy.md` §四 L184——入口是被部署分支自带的版本，其它会话的旧版入口在根因修复可见前持续产新 ns；先清后修 = 边清边漏（11-12 回收 30 个、11-13 又长 28 个即实证）。
通道：入口显式指认形态 `recycle --env test --ns <ns> --branch <分支>`（§三，为存量/迁移回收而设），四态报告留痕，`contract-*` ns 无 PVC/负载（governance 历史实测），仅镜像 tag 判据按 §3.2 执行。

**D5 假分支命名不改。**
用例断言只依赖「该名字不在分支台账」这一事实，改名无收益、徒增 diff。

## Risks / Trade-offs

- [测试内 recycle 因集群不可达失败] → 与 (6i) 同款弱化写法（不阻断断言）；残留由 D4 存量清扫兜底，规范义务仍成立。
- [清扫窗口内旧版入口继续产新 ns] → 清扫执行前重新实测清单、逐个回收；执行时点与数量入台账，若仍有新增说明有会话未更新，转人工协调而非反复清扫。
- [规范条款与 §八 清理归属重复] → 条款一句话 + 指针（§六.10），不复制回收语义；`and-norm-audit` 可校验。
- [逐条 recycle 留痕量大（28 次）] → 入口 recycle 支持按分支派生批量（`--branch` 形态一次收一个假分支），28 次调用可脚本化，四态报告聚合。

## Migration Plan

1. 规范条款 + 测试实现（同一 change 分支）。
2. 真机验证：跑一轮 `entry-contract.test.sh`，断言套件 rc=0 且执行前后 101 上 contract-* ns 计数差为 0（(6) 用例核查结论一并产出）。
3. 经 and-feature-qualify / and-feature-admit 正常收口合入 master。
4. 存量清扫（101）：实测清单 → 逐分支 recycle → 四态报告归档（governance/analysis 收容，按 AGENTS-docs.md §1.8 批次规则）。
5. 回滚：规范与测试文件纯文本可 revert；清扫动作不可逆但仅触及已判无主的 `contract-*` ns 且四态留痕。

## Open Questions

- (6) e2e 是否真漏 `andops-contract-<epoch>`：D3 实测回答，不影响其余任务拆分。
