# Design

## Context

见 `proposal.md - Why`。补设计所需的现状与约束（已核对本仓 `D:/code/andops` 与 `D:\code\myagent`）：

- **本仓拓扑**：本仓即团队源（`origin: bytesifter/andops.git`）。`norms/AGENTS-*.md` 为团队规范，**不随分发拷贝**；项目 `AGENTS.md` 以**机器本地绝对路径指针**指向 `D:/code/andops/AGENTS.md`（myagent 即如此）。CLI（`cli/src/opencode.ts`）只部署 `skills/**` 副本到项目 `.opencode/skills/`。故：`skills/**` **随 skill 旅行**，`norms/**` **不旅行**、靠指针取。
- **契约现状**：`skills/_shared/references/deploy-contract.md`（v2.0）落在"skill 之间共享契约"槽，但内容约束"项目如何实现 `deploy/`"（跨项目），归属错位；且 §一 与 `safety-redlines.md` §二 重复。
- **入口事实（myagent `deploy/`）**：无任何 git 操作；`REPO_DIR_ON_TARGET=/root/myagent` 固定且假设"已存在"；`up` 执行 `cd ${REPO_DIR_ON_TARGET} && helm ...`；`build-images.sh` 镜像 tag = `Chart.appVersion`；`clean` 仅回收 ns（已支持 `--seed` 派生 ns）；`check --json` 已是就绪读面；`init`/`configure`/`check` 脚本经 `ssh_pipe` 从**执行机**推送（不依赖目标机有仓）；README 明写"任意机器持有本目录即可作用于任意目标机"。
- **目标机实况**：115 / 101 的 `/root/myagent` 均**非 git 仓库**（快照）；靠 `*.tar.gz`/`*.tgz` 搬运 + 去 CRLF；入口版本两机不一；`~/.ssh` 各一把 `id_rsa`、无 `config`。
- **既有风格**：现行 `deploy-contract` / `safety-redlines` 只写 `[必须]`/`[禁止]` 义务与不变量 + 三态，不含编号步骤（`converge-ops-deploy-contract` 亦明确"不立编号流程"）。

## Goals / Non-Goals

**Goals:**

- 定义**开发/测试机部署接口规范**（`norms/AGENTS-deploy.md`），使任何项目实现该接口即被收口三件套驱动；`myagent` 为参照实现。
- 把 skill ↔ 部署入口的边界收口为**单一权威、可执行**的一处（域划分 + 术语消歧 + 必须动词/读面 + 跨边不变量）。
- 让"目标机代码 = 由 seed 唯一决定的 git 工作树"成为规范，使"人只放密钥"、其余经入口自动成立。

**Non-Goals:**

- **不实现**任何项目的 `deploy/`（myagent 为参照实现，另仓）。
- **不覆盖生产部署**（发布/审批/回滚/生产密钥归发布能力）。
- **不改 CLI 分发面**（norms 靠 `AGENTS.md` 指针取，不新增拷贝）。
- 不改 `.opencode/andops.yaml` 声明面；不修 `openspec/specs/and-*` 既有漂移；不改 `and-release`（占位）。

## Decisions

### D1 部署规范落 `norms/`，为跨项目单一权威

将 `deploy-contract.md` 整体上提为 **`norms/AGENTS-deploy.md`**：它约束"项目如何实现 `deploy/`"，属**团队规范**（§六.8 Q1：跨项目通用 → 规范），非"skill 之间共享契约"。

**备选**：留在 `skills/_shared/references/`（现状）→ 否决（归属错位；且与 `safety-redlines` 重复）；**备选**：按主题拆"规范=能力面 / 契约=消费面"→ 否决（用户选整体上提，减少一处权威分裂）。

### D2 规范范围 = 仅开发/测试机部署

规范 `[必须]` 显式声明范围：**仅适用于开发/测试机器的部署**。生产部署（发布、审批、回滚、生产密钥、HA）**不在**规范范围。由此，"目标机可弃 / per-分支 ns / 激进 recycle / 测试机 `~/.ssh` 放密钥 / rev tag 必须可观测"等取舍获得统一解释。

### D3 分发靠指针，不改 CLI

规范位于 `norms/`（不随分发拷贝）；skills 经既有团队规范引用路径引用它，运行时由项目 `AGENTS.md` 指针（→ `D:/code/andops/AGENTS.md` → norms）取。**理由**：与既有 `AGENTS-test`/`AGENTS-docs` 引用一致，最小改动。**已知边界**：机器上无可达的团队规范副本时取不到，记为该规范的已知前提（不因此扩 CLI）。

### D4 只写义务/不变量 + 三态（沿用既有风格）

规范正文只含 `[必须]`/`[禁止]` 义务与不变量 + 三态出口，**不写编号步骤**。与现行 `deploy-contract`/`safety-redlines` 及先例（"不立编号流程"）一致。

### D5 消费者措辞通用化

规范内不点名具体 skill：以"收口 skill（生命周期终点）主回收 / 看管 skill 审计 + 兜底""驱动入口的消费方"等**通用措辞**表述消费者义务，避免规范绑死具体 skill 名。

### D6 边界以"域"划（正文入规范，单权威）

```
本地域（skill）:  本地 git（提交/合并/推送）、档位/门禁、冲突判定、报告、编排、选 env+seed
目标域（入口）:   目标机/集群的一切写（git 供给·工作树·init·build·up·recycle）+ 就绪/清单两读面
共享:            env 名 · seed（分支名，原样传）
跨边不变量:      skill 推送 → 入口才能 fetch（先推后拉）
```

边界正文**只在规范一处维护**；`safety-redlines.md` 保留 skill 红线口径并以指针引用规范，删除与 §一 重复的强制正文。

### D7 术语消歧（强制）

```
"本地工作树"   = 会话工作树（skill 管；回收归收口 skill 合并删除 / 看管 skill 兜底）
"目标机工作树" = 目标机上由入口 provision 建出的 git worktree（入口管；回收经 recycle）
```

凡出现"工作树/worktree"的规范与 skill 正文 `[必须]` 带限定语，否则回收会被误读。

### D8 入口动作面：`provision` / `recycle` 为 `[必须]`

- `provision --env E --seed B`：确保 git → 确保基础 clone/fetch → `git worktree add` 到 seed 工作树；幂等。
- `recycle --env E --seed B`：回收该 seed 的目标机工作树 + ns（含镜像）；幂等（主 + 兜底常态重入）。

`bootstrap` 不单列，并入 `provision` 幂等前置。**备选**：skill 直连目标机做 git → 否决（破坏"只认入口"）。

### D9 两读面

- 就绪读面 `check --json`（已有）：`[必须]` 含 reason `credentials-missing`。
- 清单读面（新）：`[必须]` `--json` 枚举"已供给 seed → { 目标机工作树, ns, 镜像 tag }"，供看管 skill 求差得孤儿。命名/形态由实现自定，规范只要求"机器可读 + 枚举 seed 派生对象"。

### D10 目标机目录约定（入口拥有）

```
~/.andops/repos/<project>.git          基础 clone（bare mirror；机器域，机器退役时清）
~/.andops/worktrees/<project>/<seed>   每 seed 一个工作树（seed 域，recycle 时清）
```

入口 `[必须]` 使工作树路径为 seed 的**纯函数**（`recycle --seed` 可定位）；目录名由入口拥有，消费方 `[禁止]` 读取或拼接。

### D11 seed 派生三对象同生共死

`seed` → { 目标机工作树, ns, 镜像 tag }；生命周期随 seed：收口 skill（合并该分支）主回收，看管 skill 审计 + 兜底。

### D12 镜像 tag = rev

tag 由静态 `appVersion` 改为 rev（如 `<seed>-<短 sha>`），并贯通 `up` 的 helm set / chart image tag / 跳过构建判据。否则供给是空操作（同 tag + `IfNotPresent` 掩盖）。

### D13 目标机基线 = 人做两件事

```
人（每台新机一次）: ① origin 有该仓且可克隆   ② ~/.ssh 放该机该有的密钥
其余经入口自动
```

凭据是 bootstrap 信任根，是"人工尽可能没有"的唯一剩余人工；缺它落三态记账提示，不阻断闭环。

### D14 入口从执行机（agent 机）驱动

入口在持有项目仓的 agent 机上执行，经 ssh 作用于目标机。由此自举递归不存在、入口版本恒等于所部署分支（消除入口身份漂移）。**备选**：入口在目标机本地执行 → 否决（递归无解，退回 tarball）。

### D15 先推后拉（顺序）

工作树以分支为身份 → 目标机 fetch 需分支已在 origin。故收口 skill 顺序：固化 → 同步主干 → 冲突 → **推送** → ensure-ready → provision/build/up → 测试 → 报告 → **再次推送**。接受两次 push。

### D16 测试归属 = 驱动入口

集成 / e2e 测试表达为**驱动入口动词**（如 `check`/`smoke`），不在 skill 内自跑环境测试；skill 只负责编排、档位、报告落盘。

### D17 登记（单一权威）

新增规范 `[必须]` 登记：`AGENTS.md` §二 路由表（触发层：开发/修改项目 `deploy/` 或运行收口-看管 skill 时加载）；`norms/AGENTS-skill.md` §六 落点表加"项目接口规范 → `norms/AGENTS-*.md`"；`norms/AGENTS-glossary.md` 加术语。

## Risks / Trade-offs

- **[规范取不到]** norms 不旅行，机器上无可达团队规范时消费方读不到 → 缓解：记为该规范已知前提；与既有 `AGENTS-test` 同命运；不为此扩 CLI（如后续需要，单独立项）。
- **[跨仓未兑现]** 参照实现未实现 `provision`/`recycle`/清单前，规范先立 → 缓解：规范记为入口义务；未就绪落三态记账；本 change 不含实现。
- **[BREAKING]** `REPO_DIR_ON_TARGET` 与镜像 tag 变更 → 缓解：列为参照实现迁移项。
- **[契约正文迁移遗漏引用]** → 缓解：全仓 grep `deploy-contract` 清查 + 副本同步检查。
- **[规范-实现无版本绑定]** → 缓解：规范先冻接口；长期可加清单读面字段校验（本次不做）。
- **[术语歧义]** → 缓解：D7 强制限定语 + grep 复查。

## Migration Plan

1. 登记（路由/落点/术语）→ 建 `norms/AGENTS-deploy.md` → 删 `skills/_shared/references/deploy-contract.md` → 改全部引用 → 改 `safety-redlines.md` → 三 skill 行为 → 副本同步 → 文档/需求。
2. 外仓：myagent 按规范实现（先其 `docs/technical/` 技术方案，再其自身 change）。
3. 回滚：本仓纯文本改动，`git revert`；无数据迁移。

## Open Questions

- **镜像回收粒度**：`recycle` 是否清镜像 tag，还是在制品销毁层统一清（可延后）。
- **master seed 常驻性**：`provision(master)` 的目标机工作树常驻还是每轮重置（可延后）。
- **测试动词命名**：复用 `check`/`smoke` 还是引入独立 `test` 动词（实现细节，可延后）。
