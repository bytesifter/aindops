# 任务台账

- 定位：对内、常驻、活的**探讨 / 待办**台账——承载学习任务、探索产出、尚未到立项时机的构思；**不参与定级与派发**，不进准出 / 准入门禁。
- **判型**：本册收「还没到要交付」——学习 / 探索产出、方案未定 / 依赖未成立的构思；四册判型问序（T→F→M→D）与硬判据、边界先例见 `ledger-standards.md` §二（单源）。
- **单写者**：仅 master 侧台账 skill（register / close）直接更新；[禁止] 在 feature worktree 修改本文件。
- 状态闭集：开放表只 `待办` / `进行中`；终态移入「已完成 / 已转出（索引）」段——`已转(<change 或 M/D/F 编号>)` / `已完成(<依据>)` / `已拒绝(<理由>)`，依据非空。
- 编号 `T-xx` 稳定、不复用、不重排；重定类型走 `retype` 事件（编号保留、前缀改）。
- **关联**列可空；非空时写 M / D / F / T 编号（逗号分隔），[必须] 可解析；未登记候选以 `待登记:` 前缀书写。
- 本册**无评分列**：T 不参与定级（定级能力不适用），也不进 `dispatch-plan` 候选；排序 [推荐] 按登记时间倒序。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。

## 开放任务

| 编号 | 任务 | 关联 | 证据（短指针） | 状态 | 去向 |
|---|---|---|---|---|---|
| T-01 | 探讨：运行物交付形态——固定基础镜像（每栈一个，预热一次）+ 启动段拉运行物（锚定 commit + 校验），省去 buildkit 与逐分支镜像 tag。待裁缺口：① 运行物锚定与校验（证据代码指纹链不破）② 运行物仓储与寻址（本仓无通用制品库）③ 拉取失败的早失败语义。测试半已是此形态（runner Job 现编先例），本条实为生产半是否拉齐的裁决；若立项按 M2 改换形态判 M，拟并入 M-23 同场裁决（推翻 D-28「镜像编译保持不变」前提） | M-23, M-28 | deploy/README.md:42（runner Job 现编先例 = 测试半拉取形态）；skills/_shared/references/verification-pipeline.md:22（build = 构建生产镜像现状语义）；norms/flow/AGENTS-deploy.md §十（镜像清单与回收面）；用户口径（2026-12-09 会话）：「基础镜像固定，镜像启动区拉运行物，这样就不需要镜像编译工具了」；受理记因：accept 机械建议合并 D-08（同引 deploy/README.md:42），人否决——对象不同源（D-08 词表收敛 vs 本条交付形态探讨） | 待办 |  |
| T-12 | 跨缝执行手拼 `ssh` 引号脆弱（`find`/`for` 被上层 shell 先解析）（复议触发点：跨缝执行通道技术方案立项时） |  | 上一轮会话 23:19 实测 `syntax error near unexpected token` | 待办 |  |
| T-72 | 无主 feature 态脏工作含未入库 change 定义长期悬空：`dsh-bf4c3105-6c56` 4 件 = change `fix-contract-test-ns-leak` 全套未入库；`dsh-c51d59cd-9b35` 13 件 = 1 份分析报告 + 5 个 change 目录未入库；两者均无会话、分支已合并、checkout 归属混乱，而 feature 态固化归 `aind-feature-qualify`（环境看管无法固化）（复议触发点：固化归口仍未落地，下一触发点 = aind-feature-qualify 接入 feature 态固化流程时） |  | `git -C D:\code\andops\.agents\worktrees\dsh-bf4c3105-6c56 status --porcelain -uall`（4 件）；`git -C D:\code\andops\.agents\worktrees\dsh-c51d59cd-9b35 status --porcelain -uall`（13 件）；`dev-notes/governance/20261116-211500/report.md:65-67`（W3 / W4 行）；盘点 JSON：两棵 `merged_to_master=true`、无会话归属；查重：F-65（归档 change 的未完成门槛项）对象不同，台账无同族行；**2026-11-19 复议实测（`dev-notes/governance/20261119-124353/report.md`）**：W3 `34f9061c` 4 件逐件 `blob-reachable`（判据① 满足，可乙档）；W4 `1e4e5328` 13 件逐件 `unreachable`（不可还原，降逐对象授权，丢失清单已落报告） | 待办 |  |
| T-36 | 规范侧加载面体积治理与加载粒度裁决：norms 13 件共 1758 行（最大 AGENTS-deploy.md 232 行 / 47.2KB），触发层命中即整文件加载；行业实践有目录级嵌套 AGENTS.md 与 glob 条件加载；本体系中心辐射型（单根路由 + §六.1 单一权威 + checker 可判定）是权衡后形态，是否引入分段加载 / 就近放置需一次裁决；与 D-25 同向不同对象（D-25 管 skill 加载面，本条管规范加载面）（复议触发点：D-34 §六 注入档位裁决落地时——先定档位再裁加载粒度；裁决落定若引入分段加载 / 目录嵌套改换承载形态 → 升 M，保持中心辐射仅瘦身 → 回 D，编号保留） | D-34 | dev-notes/backlog.md:28（D-25 同向行——skill 侧加载面，本条补规范侧）；AGENTS.md:46-57（触发层整文件加载语义）；norms 体积实测（2026-11-24，本会话）：13 件 1758 行、AGENTS-deploy.md 232 行 47.2KB；行业对照：嵌套 AGENTS.md 分层路由（Addy Osmani，2026-02） | 待办 |  |



## 已完成 / 已转出（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|


**最后更新**：2026-12-10
**版本**：e640
