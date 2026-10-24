# Design

## Context

本 change 动四个 skill 的行为标准与机器域脚本，跨「看管 / 废弃 / 机器域」三个能力面；判主依赖项目侧既有事实（ns 归属标注），不改入口契约。动机与事故链见 proposal.md - Why，行为契约见各 specs delta。

现行关键事实（本会话走查核实）：

- 机器域守卫 `fl_owner_ns`（`skills/and-machine-manage/scripts/lib/floor.lib.sh` L139-166）以 `fl_live_ns` = 全量 `kubectl get ns` 判「活动 = 有主」，「无主孤儿」分支仅测试桩可达（`tests/floor.test.sh` L104）。
- `act.sh` 机制闭集 `MECH_OPS[cluster]="delete-ns reset"`，`delete-ns` 执行 `kubectl delete ns`（L110）。
- `governance-standards.md` §四 对 ns 只做「按已知分支核对」，无集群侧枚举；`AGENTS-deploy.md` §七 已有三态（未声明 / 未就绪 / 无运行时）但只覆盖**动词**执行，不覆盖**对账义务**本身的观测状态。
- 入口契约 `recycle --env <活跃环境> --ns <ns> --branch <分支>` 显式指认形态已在 `norms/AGENTS-deploy.md` §三（10-24 归档 change `add-derivation-migration-duty` 补入），myagent `deploy/deploy.sh` 已实现并以 `<项目>-ns-owner` 标注写归属（见该 change design.md）。

## Goals / Non-Goals

**Goals:**

- 「谁拥有这个 ns」谓词获得唯一宿主：tidy 侧只读对账（annotation × 分支台账），机器域彻底退出判主。
- 残留的发现（tidy 报告菜单）与回收（discard 逐对象授权 + 入口执行）复用现有「报告 = 菜单」管线，不新增 skill、不新增授权机制。
- 盲跑显性化：观测不可达是一等状态，报告读者可区分「干净」与「没看到」。

**Non-Goals:**

- 不改 `norms/` 正文（`AGENTS-deploy.md` §二.2 / §八 已是正确权威，本次是 skill 内部对齐）。
- 不做入口只读面 `ns list --json`（P2 增强，未来另立项）。
- 不做 `recycle` 后置断言条款（对账循环即兜底）。
- 不解决「项目下线」两形态（仓在退役 / 仓删）；机器 `decommission` 语义为机器退役，非项目下线；仓删形态的残留为已知有界现状，接受。

## Decisions

**D1. 判主 = annotation 优先、前缀兜底，方向恒为 cluster → 台账**

派生 branch→ns 不可逆（规则变更后旧名字无法由台账推出，10-22 事故的物理原因），对账必须从集群侧枚举反向对台账。annotation `<项目>-ns-owner` 是入口部署时写下的归属事实，前缀（`deploy/project.yaml` 首键合成）只兜底早于标注机制的存量。备选「纯前缀过滤」被否：前缀本身变更时残留会漏；备选「入口读面」被降级为非目标：最小形态只读 kubectl 已满足，红线「只读直连可」覆盖，无需契约变更。

判主矩阵（四行，写进 governance-standards 新节）：

| annotation 指向分支 | 台账 | merged | 判定 |
|---|---|---|---|
| 活着 | 在 | 未合并 | 有主（迭代在飞）→ 保留 |
| 活着 | 在 | 已合并 | 派生残留 → 入菜单 |
| 消亡 | 无 | - | 派生残留（孤儿）→ 入菜单 |
| （无标注且前缀不匹配） | - | - | 未归类 → 保守保留 + 报告标注 |

「空不空」不进判据；pod / PVC / helm release 只进丢失清单。

**D2. 机器域对 ns 恒拒，而非修谓词**

`fl_owner_ns` 收敛为「ns 非机器域 → 拒」并删 `cluster:delete-ns` op，而不是把谓词修成「锚点集判定」。理由：① 修谓词 = 给机器域造「替项目判主」的能力，恰好违反写权域表；② 「存在 = 有主」虽逻辑不可达但**方向保守**（从不错删），恒拒保留该保守性且更简单；③ 非选择性清空（reset / decommission）不判主，与选择性删除禁令正交，机器域集群生命周期能力不受损。备选「修谓词 + 锚点」被否：复杂度高且把 G4 `--yes` 变成项目 ns 删除的第二执行通道，制造规范缝。

**D3. discard 红线收窄为「载体 / 残留」二分**

已合并对象的 git 载体（分支 / worktree）仍禁——该红线保护已收敛迭代，不动；派生残留单独放行，理由：残留无人拥有（三条门放行的对象），删除原语是入口幂等 + 归属断言 + fail-closed（比 `-D` 安全一档），且 discard 的逐对象授权 + 丢失清单交互正是「含 PVC 数据的 ns」所需的谨慎度。备选「tidy 自收自放（prune 式）」被否：tidy 停止纪律以「少用阻断」为设计目标，批量人工确认应发生在破坏性半边。候选走**新稳定小节** `## 派生残留（无主）`，原 `## 候选对象（未合并）` 契约一字不动（discard 双候选来源，各自消费）。

**D4. 「未观测」挂在义务上，不挂在动词上**

`AGENTS-deploy.md` §七 三态管动词执行，不新增规范条款；governance-standards 的对账义务自带观测状态机：入口未声明 / `check` 非零 / 无运行时 → `未观测（原因）` 进报告要点。机器不可达、报告仍绿的结构性盲区由此消除。

**D5. recycle 失败语义沿用「记账 + 继续」**

tidy/discard 驱动 `recycle --ns --branch` 失败 → 记原因继续（与现行 `recycle` 纪律一致），残留留待下一轮对账循环。不加阻断。

## Risks / Trade-offs

- [annotation 缺失的旧存量判主靠前缀推断，标注缺失 + 前缀也不匹配时漏报] → 未归类保守保留 + 报告标注；一次性清点可在 myagent 侧 change 完成（其历史事故 ns 已知）。
- [discard 误删含数据 ns] → 三重门：丢失清单强制列 PVC / helm release / pod、逐对象人工授权、删前复验实时状态；执行原语本身 fail-closed（归属断言不符即拒）。
- [收掉 `cluster:delete-ns` 为 BREAKING，若有外部调用方依赖] → 本 op 生产逻辑不可达（从未成功删过任何 ns），无真实调用面；`.opencode` 部署副本同 change 同步。
- [tidy 每轮多一次目标机只读访问] → 单条 `kubectl get ns -o json`，成本可忽略；`env: skip` 项目直接不适用，不受影响。
- [对账报告节与既有「应用制品 / 缓存占用」节语义相邻易混] → 模板中注明分工：后者管 registry 占用（画像驱动），前者管 ns 归属（台账驱动）。

## Migration Plan

随 skill 常规分发（`.opencode/skills/**` 同步 + `check_skill_copy_sync.py`）。无存量数据迁移：首轮 tidy 运行即自然发现既有残留并入菜单，由人按 discard 流程处置。回滚 = revert 本 change（机器域 op 恢复不影响任何存量状态）。

## Open Questions

（无——P2 读面、项目下线、后置断言均已在 Non-Goals 显式排除，不影响 specs / approach / tasks。）
