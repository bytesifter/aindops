# Design

## Context

现状（动机见 `proposal.md`）：`and-machine` 以**对象类型枚举 + 档位脚本 + 固定编排序列**实现，把「手段」写死。三处已观测到的漂移：`analyze/analyze.sh` 的探针与 `references/machine-standards.md` §七 不一致（git 域缺失、未归类静默归 app）；`orphans.sh` / `hygiene.sh` / `analyze.sh` 各写一遍域判定；`provision.sh` 与 `repair.sh` 同形且 prepare 段已不同步。

约束（外部权威，不改，只引用）：

- `./norms/AGENTS-skill.md` §四：**不变量 / 流程 / 手段** 三分；手段 [禁止] 写死，交 AI 依「目标 + 基础定义」决定并留痕；[禁止] 规则增生。
- `skills/_shared/references/base-definition.md` §二/§三：不变量（不可逆 / 产物必达 / 单一归属 / 决定留痕）；委托边界（触不可逆 / 红线 → 写死 + 交人；**可逆且可记账 → AI 自主决定手段**）。
- `skills/_shared/references/safety-redlines.md` §二：目标机写入分工（git 归 skill / runtime 归入口 / 机器供给归 and-machine）；跨域只读。
- `./norms/AGENTS-deploy.md` §五：目标机目录约定（`~/.andops/repos/<project>.git` 标为**机器域，机器退役时清**；`worktrees/<project>/<分支>` 为分支域）。

技术底座：skill 运行时是能 ssh 的 AI agent；`lib/common.sh` 的 `am_pipe_payload` 已有「目标侧前奏」通道（`baseline.env + netprep.lib.sh + teardown.lib.sh + 目标脚本`），是新增地板库的天然挂点。

## Goals / Non-Goals

**Goals:**

- 把「清什么 / 装什么、怎么清 / 怎么装」从枚举里解放出来交 AI；只写死**不变量**与**平台机制**。
- 消除三处判定/编排漂移：判定单一化（一套地板）、编排单一化（provision/repair 合并）。
- 让能力形态与 `base-definition.md` §三 对齐（可逆可记账 → AI 自主）；把 `skill` 从「工作流」变为「能力」。

**Non-Goals:**

- 不改项目侧 `deploy/` 与入口契约；不改 `AGENTS-deploy.md` 正文。
- 不在本 change 对 `101` 执行任何实际清理（运行期动作）。
- 不追求「AI 判断完全可复现」——以留痕 + 不变量属性测试替代。

## Decisions

### D1 · 形态：能力单元 + 观测 + 执行 + 不变量，判断交 AI

**选择**：skill = 【能力单元集】+【observe（只读）】+【act（写，受护栏）】+【不变量地板】+【判断指令（L2/L3）】。
**替代**：P1 保持档位枚举打补丁（治标，继续增生）；P2 让 analyze 产出候选清单、reclaim 消费清单（引入新的信任边界且有陈旧风险）。
**理由**：`base-definition.md` §三 明文把「可逆且可记账」的手段交给 AI；枚举违背 `AGENTS-skill.md` §四。

### D2 · act = 机制闭集 + 护栏（不是任意命令）

**选择**：机制为**平台稳定面**六类——`fs` / `service` / `package` / `runtime` / `cluster` / `git`；每机制下操作即平台动词（`rm` / `vacuum` / `rmi` / `prune` / `delete-ns` / `worktree-remove` …）。动作以**结构化三元组**（机制, 操作, 目标）表达，不解析 shell 串。
**替代**：任意 ssh 命令 + 事后路径校验（护栏只能"看路径"，对"跑什么"无结构约束）。
**理由**：**机制是闭集且稳定，对象类型才是开集**——把开集交 AI，把闭集写死。护栏因此可证。

### D3 · 六道护栏映射不变量

| 护栏 | 内容 | 守护不变量 |
|------|------|-----------|
| G1 单一归属 | 目标须机器域；命中应用 / git / 他人 → 拒绝 | base-def §二.3 |
| G2 可逆性 | 不可逆 → 拒绝并交人 | base-def §二.1 |
| G3 组件路由 | 目标是组件独占数据且机制=`fs` → 拒绝，改走组件机制 | 数据保全 |
| G4 确认 | 破坏性批量 → 人确认 | §显式驱动 |
| G5 入口 | 仅 andops；不下发跨域写指令 | safety-redlines §一/§二 |
| G6 留痕 | 无记录 → 动作失败 | base-def §二.4 |

### D4 · 保护集合由机器自证推导

**选择**：`systemctl show '*' -p StateDirectory,DataDirectory,LogsDirectory` + 声明面 `baseline.env` + 运行时自省（`kubectl` ns/pv、`nerdctl` 镜像引用、`git` 分支存在性）合成**运行时保护集合**，取代人工维护的固定白名单/原语表。
**理由**：把「哪些目录是组件独占」从"人写在脚本注释里"变为"机器自己说了算"，**表消失、不变量还在**，且覆盖未来组件。

### D5 · 偏序 DAG 取代全序 workflow

**选择**：供给与回收表达为带前置条件的能力单元；AI 依前置条件拓扑排序。`provision.sh` / `repair.sh` **合并**；`configure-k8s-verify` 并入 `check`（谓词）。
**替代**：保留固定 5+6 序列（过度约束：监控与 k8s 本无依赖却被迫排队）。
**理由**：真依赖写成 `pre`（如 containerd 先于 k8s/buildkit、registry 先于 seed、DNS 先于下载），其余顺序交 AI。

### D6 · 系统日志对称化

**选择**：`journald` 容量上限由**供给期**写入（对标既有 buildkit GC 策略）；日志回收经 `journalctl --vacuum-*`（显式兜底）。边界：`/var/log/journal`、`syslog*`、`kern*`、`apt`、`dmesg` 属机器域；`/var/log/pods`、`/var/log/containers` 属**应用域**（只读交出）。
**理由**：与既有「buildkit GC 策略 + buildcache 档」形成**策略 / 兜底成对**原则；`101` 实测 journal 641M 无上限。

### D7 · `~/.andops/repos/<project>.git` 归属 —— 已裁决

**裁决（用户确认）**：**机器域，仅 `退役（decommission）` 触及**——合 `AGENTS-deploy.md` §五「机器域，机器退役时清」。`worktrees/*` 为**分支域**（有主 → 不碰；无主 → 孤儿处理）。
**冲突与收敛**：`machine-standards.md` §七.1 域函数原把 `~/.andops/repos|worktrees` 归 **git 域 → 只读**；本 change 以「机器域（仅退役清）」为准收敛该矛盾（跨仓契约 `AGENTS-deploy.md` 权限高于 skill 内部标准）。G1 判据据此落地：`repos` 仅在 `intent=decommission` 下放行，日常回收 / 孤儿不碰。

### D8 · 意图词汇取代档位语义

**选择**：`--tier` 的值降为**用户意图词汇**（用户说得出的话），其行为由 AI + act 兑现；选择型（purge / buildcache / hygiene / logs / orphans / cleanup-legacy）**溶解**进 AI 组合，过程型（reset-cluster / decommission）**降为带前置条件的意图**（顺序从前置条件表达，不再固化于脚本）。
**替代**：保留 7 档为"意图预设"但继续枚举其行为（档位枚举没死透）。
**理由**：动词闭、行为开（类比 git 动词）。

### D9 · 声明面升为护栏锚

**选择**：`baseline.env`（机器基线）与 `AGENTS-deploy.md` §五（目录约定）从"下载清单 / 说明"升为**护栏判定输入**；其准确性成为安全前提，需一并收口（schema 齐、禁项目派生项）。

## Risks / Trade-offs

- [AI 判断不可复现] → 以 **G6 留痕** 钉死"这次为什么这么判"；验收用**不变量属性测试**（无应用制品被删 / 无组件数据被 fs 删 / 无他人对象被碰 / 每步有留痕 / 不可逆未自动执行），而非示例序列。
- [供给侧交给 AI 规划，风险高于只转回收] → 依赖护栏（`pre`）+ 单元幂等 + `check` 合同 + 破坏性确认；且本 skill 仅面向**可弃测试机**。分阶段任务先在回收侧落地，供给侧后置。
- [护栏依赖声明面正确] → D9 收口；护栏对"未知"默认保守拒绝，而非放行。
- [一次大改] → `skills/` 为单源，`.opencode/skills/` 由 `and update` 再生；迁移以"先保 `check` 合同，再换观测/执行面"为序，回滚 = git revert（无外部状态迁移）。
- [术语/路径漂移的存量遗留]（如 `101` 的 `01/02/03-*.sh`）→ 观测按**来源线索**（文件头 / 引用）识别为未归类 → 停下交人，[禁止] 靠加宽通配符自动删（`AGENTS-skill.md` §四 禁规则增生）。

## Migration Plan

1. **冻结对外契约**：`check` 的就绪语义（exit 0 = 就绪）不变；机器配置声明面（`.opencode/machines/`）不变。
2. **回收侧先行**：引入地板库（挂 `am_pipe_payload` 前奏）→ `observe` → `act`；旧档位逐步由意图词汇 + act 承接，`orphans` 的 worktree 分支在 D7 确认后收敛。
3. **供给侧后置**：`provision`/`repair` 合并为能力集 + `pre`；`configure-k8s-verify` 并入 `check`。
4. **同步与验证**：`and update` 再生 `.opencode/skills/and-machine/**`；按 `./norms/AGENTS-test.md` 出测试计划与报告（属性测试为主）。
5. **回滚**：git revert 本次提交（无数据迁移）。

## Open Questions

- `journald` 容量上限的默认值与机器声明面键名（可先行给保守默认，随声明面收口微调）。
- 意图词汇的最终集合（哪些档位名保留为对外词汇，哪些仅作为 AI 内部概念）。

## 契约基线（不变输入）

以下为**不变输入**，本 change 的改动面**不含**之（供后续步骤对照；task 1.2）：

- **就绪读面**：`check` 退出 0 = 就绪、非 0 = 未就绪；`scripts/checks/check.sh` 的对外语义保持（内部可吸收原 `configure-k8s-verify` 的判定项）。
- **机器层声明面**：`.opencode/machines/active`（机器指针）与 `.opencode/machines/<machine>.env`（非密参数）schema 保持；密钥仍走 `.opencode/machines/<machine>.secrets.env.age`。
- **目标机目录约定**：`~/.andops/repos/<project>.git`（base clone）与 `~/.andops/worktrees/<project>/<分支>`（迭代分支 worktree），权威见 `./norms/AGENTS-deploy.md` §五。

## 改造面盘点（现有 → 目标形态）

覆盖 `skills/and-machine/**` 全部文件（task 1.3）。「改」= 内容重写；「保留」= 语义不变、可在内部微调；「停用」= 不再作为入口/不再写死行为；「新增」= 新文件。

| 现有文件 | 处置 | 目标形态 |
|---|---|---|
| `SKILL.md` | 改 | 义务/入参/反触发改为 观测 · 执行 · 地板 · 能力单元 |
| `references/machine-standards.md` | 改 | §七（域函数 / 白名单 / 原语表）退场 → 不变量地板 + observe 契约 + act 契约 + 判断指令；§一–§四保留 |
| `scripts/machine.sh` | 改 | 入口收敛为 `observe` / `act` / 意图（去档位分派） |
| `scripts/analyze/analyze.sh` | 改 | 观测（关系图证据；锚点含服务自证根）—— 迁入 `scripts/observe/` |
| `scripts/checks/check.sh` | 保留 | 就绪谓词；吸收原 `configure-k8s-verify` 判定 |
| `scripts/lib/common.sh` | 改 | `am_pipe_payload` 前置挂 `floor.lib.sh`；档位分发改意图 |
| `scripts/lib/baseline.env` | 改 | 升为护栏锚（保留下载 / seed 清单） |
| `scripts/lib/netprep.lib.sh` | 保留 | DNS 自愈；作为 `ensure-network` 前置 |
| `scripts/lib/ssh.sh` | 保留 | 目标机 ssh 原语 |
| `scripts/lib/teardown.lib.sh` | 改 | `mt_*` 原语并入 act / 能力单元 |
| `scripts/lib/floor.lib.sh` | **新增** | 六护栏判定 + 保护集合自证推导 |
| `scripts/observe/observe.sh` | **新增** | 观测 payload（由 `analyze.sh` 演化） |
| `scripts/act/act.sh` | **新增** | 结构化动作（机制, 操作, 目标）+ 护栏 |
| `scripts/provision/prepare-{runtime,k8s,helm,buildkit,monitor}.sh`（5） | 保留为能力单元 payload | `ensure-artifacts` 族 |
| `scripts/provision/configure-{runtime,k8s,helm,buildkit,monitor}.sh`（5） | 保留为能力单元 payload | `ensure-runtime/k8s/helm/buildkit/monitor`（各带 `pre`） |
| `scripts/provision/configure-k8s-verify.sh` | 停用 | 并入 `check`（谓词） |
| `scripts/provision/provision.sh` · `repair.sh` | 停用 | 合并为能力集 + 前置条件（`pre`）规划 |
| `scripts/reclaim/{purge,buildcache,hygiene,orphans,cleanup-legacy}.sh` | 停用 | 选择型：意图 + AI 组合 act |
| `scripts/reclaim/{reset-cluster,decommission}.sh` | 停用 | 过程型：带 `pre` 的意图 |
| （新增意图 `logs`） | **新增** | 日志回收（`journalctl --vacuum-*`） |

> 覆盖校验：上表涵盖 `skills/and-machine/**` 全部 30 个文件（`SKILL.md` 1 + `references/` 1 + `scripts/**` 28）。
