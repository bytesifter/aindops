# Design

## Context

本 change 的动机与证据见 `proposal.md` 的 Why 段，本文只记当前状态与约束：

- **待验判据**：`norms/flow/AGENTS-deploy.md` §3.2 的 `--reclaim-stale` 放行条件 = 全部 Running pod 均为 Job pod 且 `now > startTime + activeDeadlineSeconds + deploy.reclaim_stale_grace_seconds`；离线用例（`deploy/tests/entry-contract.test.sh` 组 (21)，假 kubectl）已覆盖分类分支，真机 stale 放行未执行。
- **不可构造事实**：2026-11-26 在 `101` 上实测，kubelet 按 `activeDeadlineSeconds` 终止容器，不存在可观测的「超 deadline 仍 Running」pod；健康 Job 拒收（`healthy f61-healthy-ln92q within-deadline`）只覆盖拒收分支。
- **安全地板**：停 kubelet 属机器域写动作（`.dsh/machines/101.env` 的 `MACHINE_SCOPE_UNITS` 含 `kubelet`），在共享测试机上等于环境级破坏；改系统时间不在机器域 `act` 机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）内，且会波及 TLS / registry / 日志，恢复不可保证。收口 / 验证侧也无目标机非 git 写权（`norms/core/safety-redlines.md` §二）。
- **机器域现状**：能力单元集 = `scripts/provision/capabilities.tsv`，顺序由 `pre` 拓扑排序（`machine-standards.md` §4.1）；环境级破坏单元以第 4 列 `risk=env` 过 G7 两段式（§五.2）；过程型意图把 `pre` 写在步骤表里（§八.2）；机器声明面键集与缺省纪律见 §三。
- **共享机事实**：2026-11-26 读取的 `101` 与 2026-12-05 读取的 `.dsh/machines/active` 均为共享测试机（`OWNER_GATE=on`，声明自述「多项目租户同机」）；共享机上不存在「只影响样本」的窗口。
- **跨域边界**：目标机写操作按操作类型分域——机器供给归 `aind-machine-provision`、runtime / 应用对象归项目入口、git 归项目侧 skill；机器域 ↔ 项目域 [禁止] 传递写指令（`norms/flow/AGENTS-deploy.md` §二；`norms/core/safety-redlines.md` §二）。
- **声明面纪律**：change 工件的未来动作 [必须] 写机制、[禁止] 写死机器名；历史事实保留机器名与日期（`norms/flow/AGENTS-deploy.md` §九）。
- **装配面**：`.dsh/skills/aind-machine-provision/` 是 `skills/aind-machine-provision/` 的副本，改动经 `check_skill_copy_sync.py` 守卫。

## Goals / Non-Goals

**Goals:**

- 让 `--reclaim-stale` 的**真机**放行分支可达：在专用样本机上构造「超 deadline 仍 Running」的 pod，并由现有入口判据复验；不改变判据、开关与 fail-closed 缺省。
- 把样本构造收敛为**声明式、有界、可回退**的机器域能力：一台专用样本机 + 一个显式样本窗口，不依赖临时起意的共享机操作。
- 保持全量供给计划、`--only` 闭包、就绪判定与 G7 判据不变；样本能力不进入基线能力集。
- 不引入生产破坏面：仅开发 / 测试机器域，仅专用样本机，仅窗口期，不触碰应用制品，不向项目域传递写指令。

**Non-Goals:**

- 不建通用「混沌注入 / 故障注入」授权面；不为停 kubelet 申请安全地板豁免。
- 不改 `deploy/deploy.sh` 的 stale 判据、`--reclaim-stale` 开关或 `reclaim_stale_grace_seconds` 取值面。
- 不在共享测试机（含 2026-11-26 实测的 `101`）或当前 `active` 上执行样本窗口；不把本能力扩为生产手段。
- 不新增基线能力单元，不把样本窗口做成自动触发 / 定时巡检。
- 不以离线假 kubectl 用例或健康 Job 拒收替代真机 stale 放行证据。

## Decisions

### D1 方案裁决：采用专用样本机，不采用混沌注入授权面

**选择**：方案 A「专用样本机（可停 kubelet）」。样本机是**同机无其他租户**的机器事实；窗口内停 kubelet 仍按环境级破坏过 G7，但影响面只落在样本机自身。

**否决方案 B「混沌注入授权面」**：

- 它会把「允许在共享机停 kubelet / 造故障」做成新的授权面，破坏面随机器数放大；授权只转移责任，不消除同机租户受影响的事实。
- 要实现真正的故障注入还需扩 `act` 机制闭集（时间 / 网络 / 进程级故障），与「[禁止] 未归类对象 / 标准未覆盖即停」的保守方向相反。
- 本需求只要一个真实 kubelet 的 deadline 行为样本；专用样本机已足够，B 没有收益。

**否决方案 C「共享机上逐次授权停 kubelet」**：F-61 的阻断点不是「没授权」，而是「共享机」；逐次授权会让每轮验证都可能惊动其他租户。

**否决方案 D「改系统时间」**：不在 `act` 机制闭集内；会波及 TLS、registry、日志与调度，恢复不可保证；即使专用机也不作为首选。

**备选边界**：若未来出现网络 / 进程级故障注入需求，应另立 change 单独过红线评审；本 change 不预留通用注入面。

### D2 能力单元：不插入基线集，以声明面开关 + 过程型意图表达

**选择**：

- **声明面**：`machines/<machine>.env` 增 `SAMPLE_MACHINE=on`（缺省 off / 缺键 = 非样本机）与 `SAMPLE_WINDOW_TTL_SECONDS`（`on` 时必填的整数，无脚本默认；缺键 / 越界即拒绝）。机器声明面只装机器事实，不装项目派生项。
- **过程型意图**：`machine-standards.md` §八.2 增 `stale-sample-window`，步骤与 `pre` 如下：

| 步骤 | 动作 | `pre` |
|------|------|-------|
| preflight | 只读核对：显式 `--machine` / `SAMPLE_MACHINE=on` / TTL / `OWNER_GATE=on` / 租户证据 / 自动回退可用 | 无（只读） |
| open-window | `act service stop kubelet` + 写状态文件 + 安排定时回退 + 留痕 | `ensure-k8s` 与 `ensure-kubelet-autostart` 已完成；preflight 通过；G7 回执已到 |
| stale-hold | 窗口保持；消费方在自己的 `ns` 内构造夹具并等 stale；机器域只读观测 | open-window |
| close-window | `act service start kubelet` + 清状态 + 只读 `check` 复验 | open-window（或已关闭）；幂等 |

- **拓扑插入点**：作为 `ensure-k8s` 与 `ensure-kubelet-autostart` 这两个既有单元的**下游消费者**，不向 `capabilities.tsv` 增加节点；`ensure-kubelet-autostart` 是崩溃 / 重启后的回退保证（开机自启），`ensure-k8s` 是 API server 与 kubelet 存在性的前置。
- **理由**：`capabilities.tsv` 是**基线收敛集**，每个单元必须能表达「已满足即 no-op」的稳态；样本窗口是**瞬时、交互、破坏性**的，不是稳态。把它塞进全量计划会让每轮 `provision` 都携带一个破坏候选；仅靠 `--only` 隔离不了缺省路径，靠声明开关 no-op 也会让计划里出现一个永远不执行的破坏单元，读者会误判能力已存在。
- **备选与否决**：
  - (a) 新增 `ensure-stale-sample` 单元（`pre=ensure-k8s`、`risk=env`）——否决：全量计划携带破坏步，且瞬时窗口与幂等语义冲突。
  - (b) 拆 `open` / `close` 两个单元——否决：`pre` 表达的是能力依赖，不表达运行态顺序；全量计划仍会携带破坏步。
  - (c) 另立 `capabilities.sample.tsv`，经 `AM_CAPABILITIES` 选择——否决：`AM_CAPABILITIES` 是测试覆盖口，不是用户面；第二份清单 = 第二权威，闸门 / 拓扑语义要再走一套。
  - (d) 在 `provision.sh` 增声明面过滤维度——否决：引擎扩展超出本 change 主题；若未来样本意图常态化，另立 change。

### D3 红线：不申请豁免，用专用样本机 + 有界窗口作为替代判据

**选择**：

- **不豁免**：G7 / G4 / G6 与 `OWNER_GATE` 原样生效；停 kubelet 仍按环境级破坏出确认单（含后果声明与租户证据）并凭回执两段式放行，走**入口级 G7**（同 `scripts/reclaim/retire.sh` 的 `am_owner_gate` 形态，不进 `capabilities.tsv` 的 `risk` 列）；`--yes` 一段式不构成放行。
- **替代判据**（不是放宽，是把「共享机」这个事实条件换成「专用样本机」）：
  1. `SAMPLE_MACHINE=on`（机器声明面断言；[禁止] 共享测试机 / 生产机声明）。
  2. 显式 `--machine`：样本窗口 [禁止] 缺省取 `machines/active`（共享机常是 active）。
  3. `OWNER_GATE=on`：显式 off 的机器 [禁止] 开窗口（不回退 G2 / G4）。
  4. **租户证据**：非基线 `ns` = 全部 `ns` − 基线集合 − `--sample-ns`，[必须] 为空；`LOCAL_PATH_DIR` 最近占用 [必须] 为空；取证只读，失败即拒绝（不猜）。`--sample-ns` [必须] 在确认单逐字展示，且 [必须] 为被测分支派生的 `ns`（机主对照计划批准；[禁止] 用它隐藏其他租户）。
  5. `SAMPLE_WINDOW_TTL_SECONDS` 必填且有界；`systemd-run` 定时回退不可用即拒绝开窗；状态文件记录窗口字段，`close` 幂等清态。
  6. `ensure-kubelet-autostart` 作为 `pre`：会话中断 / 机器重启也能恢复 kubelet；窗口到期自动 `start kubelet`。
  7. 后果声明登记到 `lib/common.sh` 的 `am_env_consequence`（[禁止] 以「幂等」掩盖后果）；G6 留痕含机器、范围、receipt、前后 kubelet 状态。
  8. 生产边界：本 skill 本来就是开发 / 测试机域（`norms/flow/AGENTS-deploy.md` §一），样本窗口 [禁止] 进生产；不新增 `act` 机制、不改机制闭集。
- **理由**：停 kubelet 的危险性来自「同机还有别人」；专用样本机把这个前提消除后，G7 的确认单可以在证据为空时被人批准。这样既不降低红线强度，也不给共享机开后门。

### D4 跨域分工：机器只停 / 启 kubelet，项目只写自己的 `ns`

**选择**：

- **夹具归消费方**（项目域）：由验证驱动在自己的分支派生 `ns` 内按 `norms/core/safety-redlines.md` §二「测试验证类受控变更动作」的五门槛创建一次性 Job——① 依据在先：动作与判定口径预先记载于 tasks / test-plan；② 目标锚定：对象限当前被测分支派生的 `ns`，动作前只读探针确认归属；③ 自愈可逆：夹具是 Job 控制器管理的 pod、一次性可弃、由 `recycle` 回收，[禁止] 触碰 PVC / 宿主数据 / release 级对象；④ 探针取证：动作前后只读探针入证据；⑤ 执行留痕：命令、时间戳与依据指针入报告。夹具是**一次性样本对象**，`ns` 名经 `--sample-ns` 传给机器窗口，仅用于租户证据的扣除项。
- **窗口归机器域**：只执行 `service:stop kubelet` / `service:start kubelet`，不创建 workload、不写应用对象、不删应用制品；窗口期不向项目域发写指令，项目域也不指挥机器域停 kubelet。
- **回收路径**：消费方在窗口内跑 `deploy/deploy.sh recycle --ns <sample-ns> --branch <branch> --reclaim-stale`，守卫读到真实 stale pod 后放行；`kubectl delete ns --wait=true` 在 kubelet 停止期间会阻塞，由窗口 TTL 到点自动启回 kubelet 后完成，`recycle` 复核 `ns` 消失并报「已回收」。
- **样本语义**：该样本验证的是守卫读取的 **API 可见状态**（Running + 超 deadline），不是 kubelet 内部 kill 时序；这正与 `--reclaim-stale` 判据的输入一致，不得把离线假 kubectl 的结论冒充真机结论。
- **夹具镜像**：使用样本专用、可丢弃、可重建的镜像，[禁止] 使用共享 runner 镜像 / 应用镜像；若入口 `recycle` 连带回收该 tag，按样本对象处理，不视为机器域选择性删除应用制品。
- **两轮验收**：健康夹具拒收与 stale 夹具放行必须在**两个窗口**内分别执行（kubelet 停止期间无法可靠移除健康 pod，且健康 pod 的 deadline 也会随时间过期）。

### D5 验收判据

**离线（无目标机，`tests/sample-window.test.sh` + 假 ssh / 假 kubectl）**：

- 声明缺键 / `off`、未显式 `--machine`、`OWNER_GATE=off`、TTL 缺键 / 越界、租户证据非空、定时回退不可用、`--sample-ns` 缺失 → 一律 rc=4，**零写流量**，不出确认单。
- 合法 preflight 首次 `open` → rc=3，出确认单（含机器 / 范围 / 后果 / 租户证据 / 回执码），**零写流量**；带 `--owner-confirm` 二次 `open` → 停 kubelet + 状态文件 + 定时回退 + G6 留痕。
- `close` → 启回 kubelet + 清状态 + 只读 `check`；`close` 重入 → rc=0 且无副作用；`status` 只读。
- 既有 `provision-dag.test.sh` / `capability-selection.test.sh` 全绿（`capabilities.tsv` 零改动）。

**真机（专用样本机，机器名是运行时输入；两轮）**：

- 轮 A（拒收）：健康夹具 Running（未超 deadline）→ `recycle --reclaim-stale` 输出「不应删」与 `within-deadline`；`close` 后 `check` 绿。
- 轮 B（放行）：stale 夹具 Running 且 `now > startTime + deadline + grace` → `recycle --reclaim-stale` 输出「stale 判定通过」并逐 pod 输出 `stale <name> <overdue>`；`ns` 删除经 TTL 回退完成，复核 `ns` 不存在、kubelet `active`、状态文件已清、`check` 绿。
- 证据：receipt、窗口状态、kubelet 前后态、`kubectl get pods -o json` 片段、`recycle` 输出、`check` 结果，全部入迭代 test-report；未执行 / 不可达按实际状态记 `not_executed`，[禁止] 以离线证据冒充真机证据。

**机械面**：`check_norms.py .` rc=0；`check_skill_contracts.py` rc=0；`check_skill_copy_sync.py` rc=0；改动脚本 `bash -n` 通过；`openspec validate stale-sample-machine-capability` 通过。

### D6 机主裁决：本轮样本窗口在 115（2026-12-06）

- **裁决**：D-47 完整迁移完成后，在目标机 `10.126.126.1`（115）执行样本窗口；115 的机器声明仍为共享测试机，本轮由机主显式指定为样本机。
- **条件**：窗口前冻结其他项目入口与 Job；G7 确认单逐项核对「非基线 ns 为空」、`LOCAL_PATH_DIR` 无近期占用；`SAMPLE_MACHINE=on` 仅在窗口期声明，`close` 后撤销回 off；任何租户证据不为空 → 拒绝开窗，[禁止] 用机主授权掩盖租户影响。
- **偏离**：D1 的「专用样本机（同机无其他租户）」默认在本轮以「机主指定 + 窗口隔离」替代；G7、有界 TTL、自动回退与租户证据不豁免。
- **依据**：用户 2026-12-06 指令「迁移完成，再10.126.126.1做」。

## Risks / Trade-offs

- [Risk] **破坏面**：停 kubelet 会冻结该机全部集群工作负载；若机器被误声明为样本机，影响同机其他租户。→ Mitigation：声明面是机主断言 + G7 确认单逐项租户证据 + `OWNER_GATE=on` + 显式 `--machine`；残留风险（休眠租户未产生 `ns` 证据）由机主在确认单上裁决，不靠自动推断。
- [Risk] **成本**：需要一台专用样本机；两轮窗口各数分钟，验收一次性成本高。→ Mitigation：复用闲置 / 待退役测试机；只在真机验收费窗口；不把样本能力并入日常供给；不改变共享机成本。
- [Risk] **窗口遗留**：会话中断 / 脚本异常导致 kubelet 长期停止。→ Mitigation：`systemd-run` 定时回退（不可用则拒绝开窗）+ `ensure-kubelet-autostart` 的 `pre` + 状态文件 + `status` 可查 + 重启自恢复；`close` 幂等。
- [Risk] **`ns` 删除阻塞**：kubelet 停止期间 `recycle` 的 `delete ns --wait=true` 会等待。→ Mitigation：TTL 必须覆盖「夹具 deadline + grace + 守卫与删除发起」；窗口到点自动启回 kubelet 使删除收敛；TTL 不足时由操作者 `close` 并记因。
- [Risk] **夹具镜像造成平台件误回收**：入口 `recycle` 可能把夹具引用的镜像 tag 当候选。→ Mitigation：夹具只用样本专用、可丢弃镜像；[禁止] 使用共享 runner / 应用镜像；发现平台件被回收时按机器域 `ensure-runner-images` 幂等重供给并留痕。
- [Risk] **样本语义误读**：把「API 状态 stale」当成 kubelet 真实 kill 行为。→ Mitigation：D4 明确样本只验证守卫的输入状态；真机证据必须含 `kubectl get pods -o json` 的 Running + overdue 片段，不用推断替代。
- [Risk] **跨域漂移**：`AGENTS-deploy.md` 与 `machine-standards.md` 各写一套窗口规则。→ Mitigation：机器域规则唯一权威在 `machine-standards.md` §4.17 / §八.2；`AGENTS-deploy.md` 只写消费方边界与指针，[禁止] 复述。
- [Risk] **`.dsh` 镜像漂移**：只改 `skills/` 未同步副本。→ Mitigation：`check_skill_copy_sync.py` 守卫 + `local_copy_sync.py` 同步。

## Migration Plan

- **无数据迁移**：新增两个机器声明键是增量；未声明的机器按「非样本机」处理（fail-closed）；本 change 不指定具体样本机，不改 `machines/active`，共享机（含 2026-11-26 实测的 `101` 与当前 `active`）现状不变。
- **部署顺序**：`machine-standards.md`（规则）→ `SKILL.md`（入口 / 义务）→ `scripts`（`machine.sh sample` / `sample.sh` / 后果声明）→ `tests` → `.dsh` 镜像同步 → `AGENTS-deploy.md`（消费方边界）→ 真机两轮验收。
- **兼容性**：`capabilities.tsv` 零改动，`provision --plan` / `--only` 输出不变；`check` 判定项不变；`deploy/deploy.sh` 零改动；既有机器域测试与部署契约测试零回归。
- **回滚**：`git revert` 合并提交；若回滚时窗口仍开，先 `sample close`（或等 TTL）确认 kubelet `active`、状态文件已清；无残留对象、无数据损失。

## Open Questions

（无——方案、声明形态、`pre` 插入点、红线判据与验收均在 D1–D5 定档；具体样本机与夹具镜像是运行时输入，[禁止] 写死在 change 工件中。）
