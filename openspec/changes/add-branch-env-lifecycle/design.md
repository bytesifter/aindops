# Design

## Context

See `proposal.md` - Why。现状（已核对 `andops` 与 `myagent`）：

- **ns 派生链**（`myagent/deploy/deploy.sh` `derive_ns()`）：`--ns` 显式 > `${NS_PREFIX}-<worktree>` > env 文件 `K8S_NS` > 环境名；`_worktree_token()` 取**执行机** `git rev-parse --show-toplevel` 的 basename，**非 git 环境输出空**。
- **执行位置**：`deploy.sh` 设计为「任意执行机 + ssh 到目标」，但实测集成运行**发生在 101**（`witty-orchid` 的 `test-reports/deploy-converge/integration-report.md` 记「运行位置 192.168.56.101」）→ 101 检出非 git 工作树 → seed 取不到 → `ns=k8s`。
- **skill 缺口**：`and-verify` Step 4 只「驱动项目部署入口」，无 ns/seed；`and-integrate` 不部署/不测试；`and-local-governance` 不清理集群 namespace。
- **项目侧 deferral**：`myagent` 的 `deploy-ns-prefix` Non-Goal 明写「不做 worktree→ns 的自动 skill 编排（**编排细节归 andops**）」，D3「skill 仍可直接传 `--ns`」。

## Goals / Non-Goals

**Goals:**

- ns 派生的两个输入各归其位：**seed（分支）由 skill 给、前缀由项目部署配置持有且由部署入口合成**。
- 打通「分支 ↔ 环境」生命周期的三段：feature 部署（and-verify）、master 集成验证（and-integrate）、环境回收（and-local-governance）。
- 保证部署在**非 worktree 执行机**（101/115）也能得到正确的 per-分支 namespace。

**Non-Goals:**

- 不改项目 `deploy/`（`deploy.sh` 的 seed 入参属 myagent 仓，另办）。
- 不改 ns 的集群内隔离模型（每 ns 全栈一份）。
- 不把 master 集成验证做成门禁（report-only）。
- 不改 `norms/`（团队约定写在 skill 内部标准 `references/`）。

## Decisions

### D1: ns = `<项目前缀>-<seed>`；seed 由 skill 给、前缀由部署入口合成

- **seed** = 当前分支名（剥 `feature/`）；skill 唯一持有（它在 worktree 里）。
- **前缀**（如 `NS_PREFIX`）属**项目部署配置**（`deploy/envs/<env>.local.env`，per-person，gitignored）；**由部署入口合成**。
- skill **不读、不管前缀**。

Alternatives: skill 读前缀、算全量 `--ns`（andops-only）——**否**，会把项目配置读进通用 skill，且"完整 ns 由 deploy 实现"的归属被破坏。

### D2: seed 必须由 skill 显式提供（不能靠部署入口本地派生）

部署实机在 101/115（非 git 工作树），`deploy.sh` 的本地 `worktree token` 取空 → 必须由 skill 把 seed 传下去。备选（让部署入口从执行机 git 取）——**否**，执行机无工作树。

### D3: `and-verify` 部署前派生 seed

Step 4 部署前：取当前分支名（剥 `feature/`）作为 seed，随部署入口驱动一并传入（传参形态由项目部署入口定义，见 Open Questions）。`dep` 显式 `git -C <worktree>`。

### D4: `and-integrate` 新增「master 集成验证」末步

流程由「门禁 → 合并 → 推送 → 归档 → M 链」扩为：

```
门禁 → 合并 → 推送 master → 归档 → M 链 → 【部署 master(seed=master) + 完整测试(unit+系统内+e2e) → 报告】
```

- **顺序**：因镜像**从推送的代码构建**，部署必在推送之后；集成验证置于收口**末步**。
- **完整测试** = unit + 系统内 + e2e（三层全跑）。
- 理由：master 一次并入多个 feature，**集成态**需独立验证（单 feature 的 and-verify 无法覆盖组合态）。

### D5: 集成验证非门禁（report-only）

失败**仅出报告**，由报告驱动**新迭代**，**不阻断收口、不自动回滚**。理由：收口（合并/归档/M 链）属「代码收口」，集成验证是「收口后证据」；失败修的是下一个迭代。

### D6: `and-local-governance` 清理对象 +环境（ns）

清理对象由 4 类（`change` 门控 / worktree / feature 分支 / 会话）**扩到 5 类**：退役 worktree / 清理分支时，顺带 `clean` 对应 `<前缀>-<分支>` namespace（`deploy... clean` 类入口）。理由：消除 per-分支 ns 泄漏；回收点跟 worktree 退役走。

### D7: 跨仓边界

`deploy/`（含 seed 入参、前缀合成）属**项目仓**（myagent），**不在本 change**；本 change 只改 `andops` 的三个 skill。二者以「团队约定：skill 传 seed、deploy 合成 ns」对接。

## Risks / Trade-offs

- **[先推后测 → master 带病上线]** → 集成验证失败不自动回滚（D5），由报告触发新迭代。Mitigation: 报告作为下一迭代输入；如需要，可后续加"回滚"能力（本 change 不做）。
- **[跨仓对接未落地]** → `deploy.sh` 未接受 seed 前，skill 传 seed 无效果。Mitigation: 跨仓配套项明确列出；实施顺序上 myagent 侧先就绪或用 `--ns` 过渡。
- **[master 集成验证成本高]**（三层全跑） → 每次收口都跑全量。Mitigation: 接受（集成态价值）；如成本过高，后续可降级为"系统内 + e2e"。
- **[skill 传参形态与项目入口耦合]** → 不同项目入口写法不同。Mitigation: 约定由"项目部署入口声明"，skill 侧只表达"传 seed"的意图。

## Migration Plan

本 change 产出规划 artifact（proposal / design / tasks），实现走后续 `/opsx-apply`：

1. `and-verify`：Step 4 增"派生 seed（分支，剥 feature/）并传入部署入口"。
2. `and-integrate`：新增"master 集成验证"末步（部署 + 完整测试 + 报告）。
3. `and-local-governance`：清理对象加"环境（ns）"。
4. 三个 skill 的 `references/` 同步规则；`and update` 重生成 `.opencode/`。

Rollback: 回滚三个 skill 的 SKILL/references；无数据迁移。

## Open Questions

- **seed 传参形态**（项目部署入口）：新增 `seed` 入参 / 复用某种约定（env 变量 / `--ns` 语义调整）——由 **myagent `deploy/` 侧**定，不影响本 change 的三 skill 结构与任务。
- **master 集成验证报告落点**：`dev-notes/test-reports/<master|change>/` 还是 `dev-notes/governance/`——实施期定。
