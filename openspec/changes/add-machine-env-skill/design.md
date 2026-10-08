# Design

> 重基说明：本 design 已按 **`AGENTS-deploy.md` v2.0**（change `deploy-target-local-git-supply` 于 2026-10-08 合入）重写，并落 **B 裁决**（环境初始化归 `and-machine`）。原 v1.x 口径的两入口 / `provision` 模型已作废。

## Context

见 `proposal.md - Why`。现状约束（已核实，**以 v2.0 为基点**）：

- **规范基点 = `AGENTS-deploy.md` v2.0**：划分轴为**操作类型**——**git 归 skill**（base clone / `fetch` / worktree 建删 / 清单）、**runtime 归入口**（`build` / `up` / ns / 镜像 tag / 就绪·冒烟 / `recycle`）。入口**在目标机本地执行**（迭代分支 worktree 内）；入口动词终集 = `build / up / check / smoke / recycle`；`provision` 退场；安全红线 v1.3 允许 skill 直驱目标机 **git**、仍禁**非 git 文件 / 容器 / 集群**。
- **v2.0 未分离的一处**：**环境初始化**（机器供给：runtime/registry/k8s/监控/buildkit/基础镜像）在 v2.0 被顺笔归入"runtime 归入口"（`§二`/`§六` + 安全红线 `§二`），但该 change 的 **design D1 并未把它列进 runtime**——故属**未裁**而非定论。本 change 落 **B**：把它划给 `and-machine`。
- 机器域实现两处：`myagent/deploy/env-prep + env-config` 与 `ops-tools/k8s`（前者是后者的 fork 修订版）。
- `#1 rename-seed-to-branch` 已在 **v2.0 上重放**（把手统一为"分支"）。
- skill 行为契约 spec 为指针式；`andops-cli` 契约以 `skills/` 为唯一权威、对全部 `and-*` 生成 command 并拷贝副本。

## Goals / Non-Goals

**Goals:**

- 把**机器供给（环境初始化）/ 修复 / 回收**提为**公共层专属**能力（一个 skill），回收**显式、用户输入驱动**。
- 在 v2.0 的 git/runtime 轴之上，明确**机器供给**这一段的归属与协调顺序。
- 让"机器清单与供给参数"有唯一声明落点（项目无关）。
- 支持 CLI 的"仅本仓 skill"。

**Non-Goals:**

- 不改 `myagent/deploy`（外仓，另 change）。
- 不设计生产部署、多机编排。
- 不在本 change 迁移 `ops-tools/k8s`（其去重记 Open Questions）。
- 不实现自动化回收；不改 v2.0 的 git/runtime 轴本身（只在 §二/§六/红线 §二 补机器供给一段）。

## Decisions

### D1 承载 = 公共层专属 skill（实现体）

机器域能力落一个 `and-*` skill（暂定名 `and-machine`），**脚本随 skill 目录**（`SKILL.md` 薄 ≤500 行；脚本为 L3 文件）。该 skill **仅 andops 安装/使用**，其他项目不可用。这使机器域有唯一物理家，且不与 v2.0 的"git 归 skill / runtime 归入口"冲突——本 skill 承担的是**第三段：机器供给与回收**。脚本**独立实现**（编写时**参考** `ops-tools/k8s` 与 `myagent/deploy/env-*`——二者仅为素材，非依赖，本 change 不处置它们）。

### D2 能力面（机器供给 / 修复 / 回收）

- **机器供给（环境初始化）**：runtime + registry → k8s 集群 → 集群验证 → 监控 → buildkit → age → 基础镜像 seed。
- **修复**：制品归位补齐 → 集群重建 → 自启保证（`kubelet enable`）→ 就绪判定。
- **回收**（显式）：集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收。

### D3 三段分工与协调顺序

```
目标机上的东西                              归谁                     来源
----------------------------------------   ----------------------   ---------------
git（base clone / fetch / worktree 建删）    项目侧 skill（三件套）     v2.0 已定
应用 runtime（build/up/ns/tag/check/smoke/
              recycle ns+tag）              项目入口 deploy/deploy.sh  v2.0 已定
机器供给（runtime/registry/k8s/监控/
          buildkit/基础镜像 = 环境初始化）    andops `and-machine`      ★本 change（B）
机器回收（集群重置/软拆/制品/脏机器/孤儿）      andops `and-machine`      ★本 change（B）
```

协调顺序：**机器就绪（本 skill，人工触发）→ 目标机 git worktree（项目侧 skill）→ 应用 runtime（入口）**。

项目侧**拿不到本 skill**（仅 andops）→ 机器未就绪 = **人工前置**：项目侧经 `check`（只读）见到未就绪**只报告、不自愈**。

### D4 项目侧收敛（对齐 v2.0）

入口动词 = `build / up / check / smoke / recycle`（v2.0 已定）；项目侧**不再承担机器供给/回收**。红线据此重述：**只读访问自由；git 写归项目侧 skill；应用 runtime 写归入口；机器供给/回收归 `and-machine`**。

### D5 机器配置 = 本项目 `.opencode/machines/`（各填各的），`deploy/envs/` 留业务

机器参数**项目无关**（`configure-runtime/k8s/monitor` 入参只有 `NODE_IP/REGISTRY/PROXY/网段/版本`，不含项目名），且**项目内部闭环、禁止跨仓依赖**（Q1）。故：

- **机器配置**落**本项目的** `.opencode/machines/<machine>.env`（非密参数）+ `<machine>.secrets.env.age`（age 密钥）。
- **业务配置**留 `deploy/envs/<env>.env`（保留）。
- 每个项目只填**自己闭环需要的那份**（同一台机器可在多处按"用途"各填一份）：andops 的 machines/ 用途 = **机器层面**（+ 未来自身测试）；非-andops 项目 = **业务自身**。
- **值迁移不在本 change**：把现有项目（如 myagent）的机器参数搬进其本项目 `.opencode/machines/` 属**项目侧动作**，本 change 不承接。

### D6 master 的派生对象常驻保留；回收用户输入驱动

`master` 无"并入主干"事件，其分支域对象默认**常驻保留**；本 skill 可回收（显式）。分支域 feature 对象仍按 v2.0 在合并时由**项目侧 skill** 拆 worktree、入口 `recycle` ns+tag。

### D7 孤儿回收口径 = 「无主」

`and-tidy` 收**有主**（分支仍在）的 feature 对象；本 skill 的孤儿回收收**无主**残留（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。直接覆盖 `101` 的历史遗漏。

### D8 机器域标准的落点

按 `AGENTS-skill.md §六`：skill 策略标准 → `skills/and-machine/references/machine-standards.md`。`AGENTS-deploy.md` 仅**指针 + 一段归属**（见 D11），不复述正文。

### D9 红线对齐

对齐 `safety-redlines.md` v1.3（git 破坏性归 skill、runtime 破坏性归入口），并**只补机器供给归属**（见 D11）；延续 C3/C4 诉求：写脚本需确认、临时物只放 worktree 下 `temp/`（已 gitignore）、优先复用既有能力。

### D10 回收四档 + 孤儿

`集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收` —— 正式命名在 apply 时对齐 `myagent` 既有动词语义。

### D11 环境初始化裁决 = 归 `and-machine`；规范 v2.0 → v2.1 补刀

**决策**：把**环境初始化**从入口 runtime 划出，归 `and-machine`。连带**最小面**修订：

- `norms/AGENTS-deploy.md §二 分工`：加"机器供给归 andops `and-machine`"；从"runtime 归入口"清单**删【环境初始化】**。
- `norms/AGENTS-deploy.md §六 基线`：同步去【环境初始化】（连同"其余…自动"一句）。
- `skills/_shared/references/safety-redlines.md §二`：删【环境初始化】、补"机器供给归 `and-machine`；[禁止] 三件套管机器供给"。
- 版本 `2.0 → 2.1`。

**理由**：环境初始化服务的是被多项目共享的机器，是**公共层**能力；且 v2.0 的 design D1 本就没把它列入 runtime（顺笔），纠偏成本最小。

**备选**：沿用 v2.0（环境初始化归入口）→ 否决（与"公共层"定位矛盾，且机器 skill 失去主体）。

### D12 「仅本仓」标记机制 = `SKILL.md` frontmatter（Q2）

`and-machine` 仅 andops 安装 / 使用。判定机制 = `SKILL.md` frontmatter 增键 `metadata.distribute: false`（缺省 `true` = 可分发）；CLI（`and init` / `and update`）读该键决定是否为该 skill 生成 command / 拷贝副本。理由：frontmatter 已是 skill 声明面（CLI 已在读 `description`），加一个键、CLI 读它，改动最小。**备选**：skill 目录放独立标记文件 → 否决（多一个文件约定，不如声明面自然）。

### D13 `.opencode/machines/` 作为标准声明面（CLI，Q1 连带）

`.opencode/machines/` 是**所有项目都有**的标准声明面。按 `andops-cli` 的「部署面准入」，它需要两条通道：`and init` **创建** + `and update` **backfill** + 写入 `.andops-manifest.json`。此为 CLI 面的新增工作（归本 change 的 CLI 组）。

### D14 「机器面 vs 项目面」判据 + 制品销毁口径（alpha）

**判据（三问）**——一个参数 / 清单该落**机器面**（`.opencode/machines/`）还是**项目面**（项目自身配置）：

- **Q1** 换一台机器，值变吗？变 → 机器面。
- **Q2** 换一个项目（同一台机器），值变吗？**变 → 项目面**。
- **Q3** 它是"机器基线"还是"项目派生"？派生 → 项目面。

**裁决（alpha）**：

- **机器面只装 Q2-不变项**：`CARRIER / HOST / SSH_USER / REGISTRY / REGISTRY_REPO / K8S_VERSION / HELM_VERSION / BUILD_HOST / PROXY_ENABLE / PROXY / MONITOR`（已落 `101.env`）+ 机器落点 `CACHE_DIR` / `REGISTRY_DATA_DIR`。
- **`APP_IMAGE_PREFIX`（如 `myagent-`）[禁止] 进机器面**：它是项目派生的（参考实现里硬编码在 `purge`）；进机器面既错层，又引入跨仓耦合（andops 声明别的项目的镜像名）。
- **制品销毁 = 机器自证（回基线）**：清二进制缓存 + 清 registry 中**不在机器基线清单**的镜像；**不需要任何应用前缀**。这是参考实现"保留 seeded 镜像"规则的**推广**（把 `myagent-*` 这个项目字面量换成机器自己的基线判据）。
  **口径 = 命名空间首段**（如 `library` / `calico` / `ingress-nginx`）：判据与声明同粒度，使"registry 文件系统一级目录"与"`nerdctl` 镜像名"两侧推导一致（否则会出现"文件系统半边对、rmi 半边错"的粒度错配，误删基线镜像）。
- **应用镜像的清理归项目自身**（项目知道自己的镜像名），不属本 skill。

**连带强制结论（gamma）**：机器基线清单（二进制 / 集群镜像 / **基础镜像**）**必须**落机器面（`skills/and-machine/scripts/lib/baseline.env`，随 skill 走）。理由：本 skill **仅 andops 安装** → 非-andops 项目**无法**把"我的基础镜像清单"传进来，故基线只能由机器主人（andops）自定。**代价**：项目新增基础镜像 → 需改 andops 的基线清单（一处维护耦合，由"仅本仓"约束导出）。

### D15 prepare = 备料（best-effort），configure = 硬要求（首验暴露）

5.1 首验实测：101 的外网**下不动**制品（github release 资产直连 000；加速器 gh-proxy ~13–60KB/s），
但机器**本身已具备**（二进制全装 / `/srv/registry` blobs 3.0G / manifests 已缓存）。若 prepare 对每个制品
"下载失败即停"，一台**已供给 / 待修的机器**就永远无法再走一遍供给。

**契约**：

- **prepare = 备料**（best-effort，只增不清）：逐制品 → ① 已缓存 → 跳过；② **机器已具备**（`bl_satisfied`：
  对应二进制 / 目录在机上）→ 免下载；③ 否则下载，**失败只记警告、不阻断**。段收尾只报"缓存 n/total"，不 die。
- **configure = 硬要求**：从缓存取货缺件即 `die`（明确报"制品缓存缺少 X"）→ 缺件变成**可定位错误**，
  而不是在 prepare 段模糊失败。
- 实现：`lib/baseline.env` 的 `bl_satisfied`；`am_dl` 加断点续传（`-C -`）+ 低速护栏（<20KB/s 持续 30s 中止）。
- **理由**：供给目标是"机器就绪"（5.1 验收：节点 Ready / 默认 StorageClass / registry 可达 / 重启自恢复），
  这些**不依赖缓存齐全**；缓存补齐是渐进目标，不该阻断供给。

## Risks / Trade-offs

- **[范围纪律]** 规范 / skill / CLI **全在 andops**；myagent 侧实现瘦身是**另一仓的另一 change**，不在本 change。
- **[规范二次 BREAKING]** v2.0→v2.1 在一天内第二次改动 → 缓解：只动 §二/§六 + 红线 §二 三处。
- **[红线是共享块]** 改 `safety-redlines.md` 波及三件套 → 必须三件套回归。
- **[机器就绪=人工前置]** 项目侧不能自愈机器 → §七 三态需承认"机器未就绪只报告"。
- **[skill 体量]** 携带 ~2500 行机器脚本 → 保持 `SKILL.md` 薄、脚本为独立文件（L3）。
- **[101 存量]** 现处 `decommission` 软拆态 + 残留 → 首验含一次修复 + 清理。

## Migration Plan

1. 前置：`#1`（已在 v2.0 重放）+ v2.0 已合入。
2. 本 change：规范补刀（v2.0→v2.1）+ 新 skill（脚本/标准）+ CLI 不分发 + 声明面。
3. 外仓 `myagent` 的调整（去机器写 / 留检测 / envs 拆分 / 路径迁移）**不在本 change**——本 change 只交付 **andops 侧**（规范 / skill / CLI）；myagent 侧属另一仓的另一 change。
4. 验收：对 `101` 执行修复 + 清理，产出证据。
5. 回滚：纯文本 + skill/CLI 变更可 revert；`101` 侧回收不可逆，回滚以"再供给"实现。

## Open Questions

- **skill 最终名**：本 change 用 `and-machine` 为暂定（决定 spec 路径与 CLI）。
- **`check` 拆分的具体形态**（机器层只读判定留项目 or 两侧共享读面）。倾向：**双读**（项目侧最小只读 + skill 权威只读）——因"仅本仓"使项目无法引用本 skill 的读面。
- **master 常驻部署的 `ns` 形态**。
- **`CACHE_DIR` 的共享性**：同一机器被多项目共享时，制品缓存是"每项目一份"还是"机器共享一份"？倾向共享（k8s 二进制 / 基础镜像同源）；牵动 101 上既有 `/var/cache/myagent-prep` 的迁移（属外仓另 change）。
