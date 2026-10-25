# Design

## Context

前置 change `amend-norms-for-remote-execution` 拍定政策与规范口径后，andops 需要合法的远端测试载体。现状资产：101 机器面齐备（k8s 单节点、本地 registry、buildkit）、机器声明面（`.opencode/machines/101.env` + `active`）、skill 指针式 spec 纪律。现状缺口：无 `deploy/`；`.opencode/andops.yaml` `env: "skip"`；验证流水线契约与 `and-feature-qualify` 仍写"unit 本地先跑"；机器域无 runner 镜像供给。

## Goals / Non-Goals

**Goals:**

- andops 单测获得写权域内的合法远端载体，收口流程全链路走标准入口。
- 成为"零工作负载项目"的参考实现（空清单入口 + ns Job 测试），供 myagent 等仓对齐。
- 不为"skill 在目标机执行命令"新开任何规范口子。

**Non-Goals:**

- 不给 andops 引入工作负载或应用镜像。
- 不做随分支的测试镜像（政策：测试路径零镜像构建）。
- 不改 myagent（其 topology 改造在自己的仓做）。
- 不动 2N+1 义务结构与证据契约（`AGENTS-test.md` §1.1 / §3.2 原样适用）。

## Decisions

1. **入口形态 = 退化但合规（零工作负载）**：空生产清单 + 全动词实现。备选"无入口、skill ssh 裸跑"被否——集群 / ns 写归入口（写权域），无入口则 unit 无合法载体，除非给 skill 新开口子，代价更高；备选"机器面直跑（nerdctl 无 ns）"被用户否决——保持与 myagent 同构的 ns Job 编排与证据管线。
2. **unit 载体 = 共享 runner 镜像 + 挂载 worktree，零镜像构建**：代码不 COPY 进镜像（先测后建，无 per-rev 镜像）；Job 以 hostPath 挂载入口自身所在的目标机 worktree（只读）。单节点 k8s 下 hostPath 成立；多节点演进时换挂载方案（PVC / 调度亲和），spec 的挂载语义不变。
3. **runner 镜像归机器域（平台件，非应用制品）**：按栈分（python-runner / node-runner），含测试框架与 bash / ssh 客户端；应用不 `FROM` 它、不进任何项目镜像清单——不触"机器域不生产应用制品"红线。版本随机器供给走，不随分支。
4. **e2e = 部署域全动词演练**：零工作负载环境下，"环境承载的用户场景"即域生命周期本身（build → up → check → smoke → recycle 幂等重入，自闭环于本分支 ns），产出整项目一份证据。备选"e2e 记不适用"被否——2N+1 下限要求 e2e 一份，且演练正是本能力要验的行为。
5. **systest = 机器域 shell 套件经同载体**：套件本就 ssh 实机 + 声明面 env 注入（`agents-defaults` machine 段 + `.opencode/machines/101.env`），runner 镜像内置 ssh 客户端，Job 内注入后执行；收集方派生证据不变。
6. **unit 停止点后移显式化**：unit 从"不等待目标机"变为"目标机就绪后"。流水线契约 §一 unit 行与 §四 产出点同步改写；G0 就绪门覆盖扩展到 unit（前置目标机 / runner 就绪，不可达 → `not_executed` + 原因）。
7. **声明面翻转**：`.opencode/andops.yaml` `env: "skip"` → `"auto"`；`openspec/config.yaml` context 目录结构补 `deploy/`（归档一致性前置）。
8. **TDD 内环代价接受**：每任务往返 = push + 入口 test（无镜像构建，分钟级内）。更快的轻量迭代通道（ssh 直跑）本 change 不建，跑一段后按体感再议。

## Risks / Trade-offs

- [hostPath 绑定单节点拓扑] → 记录为已知限制；多节点演进只改载体实现，spec 挂载语义不变。
- [runner 镜像版本与套件依赖漂移] → 版本与路径取机器声明面 / defaults，纳入就绪判定；andops 套件依赖集小（pytest / pyyaml 级）且稳定。
- [Job 拉本地 registry 的信任配置] → 单节点 containerd 已按机器域本地化（`certs.d` 既有），镜像引用用 `<REGISTRY>/<规范路径>` 不变式。
- [e2e 演练误伤活跃环境] → 演练自闭环于本分支派生 ns，`recycle` 只回收本分支对象（幂等语义既有）。
- [两 change 合并窗口内 andops 收口停用] → 按序合并（norms → 本 change），窗口内不发起收口。

## Migration Plan

前置 `amend-norms-for-remote-execution` 合并 → 本 change 实现（机器域 runner 供给先行，入口与流程改写随后，声明面翻转收尾）→ myagent 仓 topology 改造。回滚：git revert；`.opencode/andops.yaml` 回 `skip` 即恢复旧口径（入口残留无害，按就绪三态处置）。

## Open Questions

- runner 镜像的具体 tag / 规范路径命名与默认值登记位置（机器声明面 vs `agents-defaults.yaml` machine 段）——实现期定，不阻塞 spec 与任务拆分。
- junit 产物回传通道（挂载内约定路径 vs 目标机一次性域拷出）——实现期定，收集方判定语义不变。
