# Design

## Context

见 `proposal.md - Why`。现状事实（`norms/AGENTS-deploy.md`）：

- §四（第 53 行）：`ns = <前缀>-<分支>`；前缀**属项目部署配置**、由入口合成；`[禁止]` 消费方拼接 `ns`（消费方只传 `分支`）。
- §九（第 106–112 行）：归属判据**按消费者** 4 档（机器域 skill / 仅入口 / 双方 / 密钥）＋个人项修饰；示例（第 111 行）为 `NS_PREFIX`。
- §10.1（第 134–142 行）：`deploy/project.yaml` 的位置 / 键 / 消费者，**自带一套归属表述**。
- 相关既有面（本仓）：`.opencode/exec-env.local.env` 的 `POSIX_SHELL`（per-person、gitignored、不入库；依据 `openspec/specs/exec-env`）；`.opencode/machines/<machine>.local.env`（`.gitignore` 忽略该模式，`.opencode/machines/101.env` 注释声明「per-person 覆盖走 `<machine>.local.env`」）。
- 检查器：`skills/_shared/tests/check_norms.py`（元规则的机器可判定部分守护者，含 `norm-metadata` / `norm-anchor-resolves` / `norm-bold-modal` 等）。

## Goals / Non-Goals

**Goals（设计层边界，不复述 proposal 范围）：**

- 判据与示例**同时成立**：示例必须能被判据判出（**判据为准，示例服从判据**）。
- 归属表述**单一权威**：§九 拥有「配置归属」，§10.1 只拥有「文件形态」。

**Non-Goals：**

- 不改 `deploy/project.yaml` 的**键集**（新增 ns 前缀键属消费方 myagent 的 change）。
- 不引入新的声明面；不动 §一 / §二 / §三 / §五 / §六 / §七 / §八，以及 §十（除 §10.1 收敛外）。
- 不改 `skills/**` 的**正文**（它是单一权威源）；本变更只**同步镜像** `.opencode/skills/**`。

## Decisions

### D1 判据维度：由「按消费者」扩为「env 相关性 + 消费者」两维

**决策**：§九 判据主分类改两维——第一刀 **env 相关性**（env 无关的项目级、非密常量 → `deploy/project.yaml`）；第二刀**消费者**（仅机器域 skill → `machines/<machine>.env`；仅应用入口 → `envs/<env>.env`；双方 → 两侧各自定义）。密钥与个人项为**修饰**（随所在面进 `*.secrets.env.age` / `*.local.env`），不构成独立主类。

**理由**：现判据单维无法表达 `namespace` 这类键（env 无关 ＋ 双方消费），于是它既被判据误判、又被 §10.1 孤悬在 §十 之下。

**备选**：① 保持单维、只把 `project.yaml` 追加成一档 → **否决**：它与「仅入口消费 → `envs/<env>.env`」落在同一维上，`namespace` 双方消费、加档即制造新的重叠。② 把 `project.yaml` 归入「双方都出现」档 → **否决**：那一档的语义是「同键名两侧各自定义」，与「一处声明、全员读」相反。

### D2 §10.1 只留文件形态，归属指针到 §九

**决策**：§10.1 保留位置 / 名 / 格式 / 首键 / 消费者；其**归属**表述改为指针「归 §九 判据」。

**理由**：体系 §六.7（主题单一权威）——归属只有一处正文。

**备选**：让 §九 反向指针 §10.1 → **否决**：§九 的标题本就是「声明面与配置归属」，它是该主题的既有权威。

### D3 个人项示例改用 `POSIX_SHELL`

**决策**：§九 第 111 行示例由 `NS_PREFIX` 改为 `POSIX_SHELL`（`.opencode/exec-env.local.env`），并列 `<machine>.local.env` 的 per-person 覆盖。

**理由**：二者都是**真实、在库、有据**的 per-person 面（`openspec/specs/exec-env`；`.gitignore`；`machines/101.env` 注释）；且它们合法的原因恰好把判别线带出来。

**备选**：删掉个人项档 → **否决**：个人项是活的面，删档会使 §九 与 `.opencode/*.local.env` 的现实脱节（跨主题）。

### D4 判别线：落点必须与消费者所在机一致

**决策**：§九 补一句——**个人项 [必须] 落在「消费者为执行机」的面；[禁止] 借目标机文件面交付个人值**；目标机上的差异只能来自**入库声明**或**调用参数**。

**理由**：这是 `POSIX_SHELL`（合法）与 `NS_PREFIX`（非法）的**唯一区分点**，也是 §四 前缀落错面的根因；一般化之后，§四 的「可达性」成为其特例，而非一条独立规则。

**备选**：只在 §四 补「`ns` 派生输入必须目标机可达」（窄补） → **否决**：窄补只堵一个键，同类错放会复发——判据的权威处是 §九。

### D5 前缀形态 = 可多段

**决策**：§四 明确前缀**由项目声明合成、可多段**。

**理由**：下游 myagent 的 `ns` 需要三段（项目身份 ＋ 前缀 ＋ 分支归一），而 §四 现写两段；不明确形态，"前缀"的解释权会落到各实现手里。

**备选**：坚持「单一 token」 → **否决**：会把项目身份逼成"前缀的一部分"，无法与 §九 / §10.1 的项目身份对齐。

### D6 副本漂移的处置：并入本 change，源为单一权威

**决策**：6 处 `skills/` ↔ `.opencode/skills/` 不一致**并入本 change** 修正；方向严格为 **`skills/` → `.opencode/skills/`**（源为单一权威，见 `cli/src/registry.ts`「skill 集合单一权威：AndOps 仓库 `skills/` 目录」）；`.opencode/skills/` 侧的独有行须先判为**过时残留**才可覆盖。

**理由**：镜像落后使**安装到项目的 skill 行为陈旧**，属实质缺陷；且它拦收口门禁（`check_skill_copy_sync.py`）。

**备选**：另立 change（我原建议） → **用户否决**，决定并入；代价是 change 主题由"配置归属"扩向"副本单一权威"（见 Risks）。

**代价（接受）**：本 change 主题纯度下降；已在 `proposal.md` / 本节显式记录并入来源与用户决定，供 review 与必要时再拆分。

## Risks / Trade-offs

- [判据扩维后与既有引用点不一致（如各 skill 里的配置面清单）] → 本 change 不改 skill 正文；落地后跑 `check_norms.py` 并 grep 复核 §九 / §10.1 的引用点，残留登记为后续 change 的输入。
- [A3 换例依赖 `exec-env` 语义] → 只**引用** `openspec/specs/exec-env`、不复述；换例不改变该 spec。
- [A4 与 myagent 三段式公式的时序] → 两仓 change 的归档顺序须显式协调；本 change 落地前，myagent 的公式与 §四 处于漂移态（已记入 proposal 关联）。
- [机器域默认值同属「归属」主题却被列为非目标] → 在 proposal 显式记非目标，避免下一轮审计重复识别为遗漏。
- [主题纯度：本 change 由「配置归属」扩入「副本单一权威」] → 已在 `proposal.md` 与 D6 显式记录并入来源与用户决定；若 review 判定必须拆分，可按 `tasks.md` 第 7 组整组迁出（任务自带验证，迁移成本低）。

## Migration Plan

1. 改 §九：判据改两维 ＋ 个人项换例 ＋ 判别线。
2. 改 §10.1：归属表述改指针。
3. 改 §四：前缀形态 ＋ 可达性。
4. 更新 `AGENTS-deploy.md` 元数据（最后更新 / 版本，成对无重复行）。
5. 以 `skills/` 为源同步 `.opencode/skills/` 的 6 处既有漂移，并重跑验收面（见 `tasks.md` 第 7 组）。
6. 回滚：`git revert`；无数据迁移（纯规范文本）。

## Open Questions

（无——判据扩维、指针方向、示例来源、判别线、前缀形态、副本漂移处置六项均已裁决；机器域默认值集中化已列为非目标，不在本 change 内待决。）
