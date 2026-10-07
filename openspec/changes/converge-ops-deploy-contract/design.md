# Design

## Context

见 `proposal.md - Why`。补当前事实（已核对本仓库与 myagent 侧）：

- **声明面现状**：`.opencode/andops.yaml` 声明 11 字段（`deploy.entry/clean`、`env.seed_source/default_env`、`test.{unit,integration,e2e}`、`skills.<name>.*`）。全仓 grep 消费方：仅 `deploy.entry`（`SKILL.md` 红线 + `deploy-contract` §一）与 `skills.and-tidy.idle_days`（`_shared/worktree_classify.py` 默认值注释）被引用；其余 9 字段无任何读者。
- **契约现状**：`skills/_shared/references/deploy-contract.md` §一 要求变更经 `deploy.entry`；§三 约定 `seed = 分支名`、`ns = <前缀>-<seed>`；§五 无入口时"停下报告"。
- **执行入口事实**（myagent，已核对）：`deploy/deploy.sh` 自带 `init`（prepare+configure 机器初始化）、`check`（四层达标判定，`--json`，非零退出）、脚本头 `@env: bash + ssh`；**无任何 clone / 仓库自举**；`build`/`up` 作用于目标机 `/root/myagent` 的既有 checkout（不拉分支）；镜像 tag = 全局 `appVersion`（`0.1.0`）+ `imagePullPolicy: IfNotPresent`。
- **目标机实况**：`/root/myagent` 非 git 仓库（旧快照）；但目标机可 ssh 到 gitee 读本仓（`git ls-remote` 成功）。即"入口自举"是可行但尚未实现的缺口。
- **仓库约定**：skill 行为正文在 `references/`，行为变更不产生 spec delta（先例 `restructure-closeout-skills`、`converge-ops-skill-contracts` 均 `skip_specs: true`）。

## Goals / Non-Goals

**Goals:**

- 声明面收敛为**唯一不可推断的项目事实**（活跃环境），消除 9 个死字段。
- skill 以**标准入口约定**获得部署能力，而非依赖逐项声明。
- 明确"未就绪"的**主动判定**与提示口径，杜绝含糊的"部署失败 / 未执行"。
- 摆正分支生命终点的**清理与审计职责**。

**Non-Goals:**

- **不改 myagent 的入口能力实现**（目标机自举 clone / per-seed 构建隔离 / revision tag）：属项目侧，另仓兑现；本 change 只定 skill 侧契约与提示。
- **不立"表达纪律"规则**（新增能力须以义务/不变量表达、禁止编号流程”——本次不进范围）。
- 不改 `and-release`（占位）、不改 CLI 生成逻辑、不动 `openspec/changes/archive/**`、`articles/**`、`dev-notes/**` 历史。
- 不改三 skill 的既有核心语义（入口门禁 / 门禁判定 / 合并 / 归档 / 三态停止纪律）。

## Decisions

**D1 声明面 = 单字段 `active`**

`.opencode/andops.yaml` 收敛为：

```yaml
# 项目声明面（AndOps）
# project 对收口/看管 skill 的唯一声明；其余能力由 skill 识别标准入口 deploy/deploy.sh 获得。
active: "<活跃测试节点名>"   # 入口 --env 的取值
```

- 删 `deploy.*`（入口改由 D2 的固定路径约定；`clean` 是入口动词，非声明）。
- 删 `env.seed_source`（seed=分支名已由 `deploy-contract` §三 固定）。
- 删 `env.default_env`（其唯一有效信息 = 活跃环境，即 `active`）。
- 删 `test.*`（测试分层走 `norms/AGENTS-test.md`；`integration/e2e` 是入口 `check/smoke`，非声明）。
- 删 `skills.*.profile`（无消费方，档位三级来源的"项目声明"层改为空）。
- 保留 `skills.and-tidy.idle_days` 的**能力**（可经项目覆盖），但不再作为默认示例字段——默认走 skill 默认。
- 备选：保留 `deploy.entry` 一行作兜底 → 否决（违反"声明面最小"目标，且与 D2 的固定路径重复）。

**D2 标准入口约定（识别 `deploy/`）**

- 路径固定 `deploy/deploy.sh`（团队标准，写入 `deploy-contract`）。
- skill 经入口 `--help` / `usage` 识别动词集（与 `case` 分派同文件，不漂移）；**README 不作能力契约**（人类 onboarding 用）。
- `[必须]` 入口提供一个**就绪读面**：动词 `check`，机器可读（`--json`），退出 0 = 就绪、非 0 = 未就绪。skill 以它作主动判定（D4）。
- 备选：读 `deploy/README.md` 散文 → 否决（README 从此成契约、须维护，且散文歧义大）；保留 `deploy.entry` 声明 → 否决（同 D1）。

**D3 git 级接口（skill ↔ 入口）**

- skill 只传 `--env <active> --seed <当前分支>`（git 级身份：分支是共享、可移植的；worktree 路径是 agent 本机产物，不可移植）。
- "以该 ref 构建并部署"归入口；`[禁止]` skill 自行 clone / 初始化 / 搬运源码 / 诊断环境。
- 由此带出的**不变量**：部署前，`seed` 引用的 ref `[必须]` 在入口可达的来源上可得（入口若经 origin 取 ref，则隐含"该分支已推送"）——**不写为编号步骤**，由 AI 依现场满足。
- 备选：skill rsync worktree 源码 → 否决（把 agent 本机的 worktree 路径泄进远端，破坏入口"任意机器可驱动"的性质）。

**D4 ensure-ready = 主动就绪判定**

```
 驱动部署前，探入口就绪读面：deploy/deploy.sh check --env <active> --json
    ├─ 就绪       → 继续构建/部署
    └─ 未就绪     → 驱动入口 init（幂等安全）→ 再探
                     仍不就绪 / 入口不会自举 → 提示（记原因），环境层测试记「未执行」
```

- **破坏性动作门禁**：skill 只驱动入口的**幂等安全**动作（如当前 `init = prepare + configure`）；入口的破坏性动作（若自举含"替换非 git 目录"）`[必须]` 由入口**自身**门禁（如 `--yes`），skill 不替入口拍板。

**D5 未就绪三态（复用既有三态出口，不新增流程）**

| 态 | 条件 | skill 处置 |
|----|------|-----------|
| ① 未声明 | 无 `deploy/` 标准入口，或缺 `active` | 提示「如何声明 / 如何提供标准入口」；有运行时产物 → 阻塞，无产物 → 不适用 |
| ② 未就绪 | 入口就绪读面非零 | 驱动入口 `init`；仍不就绪 / 入口不会自举 → 提示 + 环境层测试记「未执行」 |
| ③ 无运行时 | 执行机缺 bash / ssh（入口前置） | 记账 + 提示「需在具备运行时的机器执行」；不是环境诊断 |

三者出口都落既有「执行 / 不适用 / 阻塞」，只补判定与提示文本。

**D6 清理归属摆正**

| 对象 | 现状 | 本 change 后 |
|------|------|-------------|
| 派生 ns 回收 | `and-admit` 主回收 + `and-tidy` 兜底 | 不变（仍主 `and-admit` / 兜底 `and-tidy`） |
| worktree 删除 | `and-tidy`（清理者） | `and-admit` 合并后删（分支生命终点）+ 核查 |
| 分支删除 | `and-tidy` | `and-admit` 合并后删 + 核查 |
| 事后核查 | 无 | `and-tidy` 审计「环境是否清理」（ns / worktree / 分支）+ **兜底删**（发现残留自行清理） |

- 属"能力可不唯一"整编：动作归 `and-admit`（生命终点），审计与兜底归 `and-tidy`。
- `and-tidy` 保留游离态固化、会话回收；其"清理者"角色降为"审计 + 兜底"。

**D7 副本与 CLI**

- `skills/**` ↔ `.opencode/skills/**` 双副本同步（历史踩过僵尸副本）。
- `andops-cli` 不改：CLI 只拷贝 `skills/`，声明面为项目侧文件。

**D8 spec 策略 = `skip_specs: true`**

- 沿用先例：skill 行为正文在 `references/`；本 change 不产生 spec delta。三份 skill spec 的"采用声明 + 指针"不动（其 Scope 措辞已足够通用；若后续发现失准，另起 change 同步 spec 文本）。

## Risks / Trade-offs

- **[风险] 声明面 BREAKING**：已有项目（如 myagent）若填了旧字段会失配 → 缓解：本 change 只改模板与契约；项目侧迁移另起（`active` 单字段，迁移成本极低）。
- **[风险] 固定路径耦合**：`deploy/deploy.sh` 是硬约定，不遵循的项目无处落脚 → 缓解：落 ①未声明态（提示），而非静默失败。
- **[风险] 就绪动词耦合**：要求入口实现 `check`，缺失则退化为"驱动失败→提示" → 缓解：`check` 为约定动词，缺它时 skill 仍可工作（提示而非硬崩）。
- **[风险] 自动 init 的破坏性**：若入口自举含破坏动作而被 skill 自动触发 → 缓解：D4 明确"破坏性动作由入口自身门禁，skill 不替入口拍板"。
- **[风险] 跨仓依赖未兑现**：myagent 未实现自举时，②的"自动 clone"退化为提示 → 缓解：接受；`deploy-contract` 记为项目侧义务。
- **[风险] 双副本漂移** → 缓解：tasks 含"逐行一致"终检。

## Migration Plan

- 声明面：`.opencode/andops.yaml` 删旧字段、改 `active`；myagent 等项目侧同步（另仓，非本 change）。
- 契约/skill：就地改写 `deploy-contract.md` + 三 `SKILL.md` + 三 `references/*-standards.md`；同步 `.opencode/skills/**` 副本。
- 回滚：`git revert`（纯文本改动，无数据迁移）。
- 顺序建议：先 `deploy-contract`（单一权威）→ 三个 skill 指针与义务 → 声明面 → 副本同步 → 终检。

## Open Questions

（无。myagent 侧入口自举的实现细节已归"非目标"，不影响本 change 的契约与任务划分。）
