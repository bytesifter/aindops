# Proposal：重述产品定义并更名 AINDops

## Why

- **五环主语悬空**：charter 未声明五环（定义 / 实现 / 环境 / 发布 / 运营）的主语，读者只能猜——「运营环观测运行中的价值」被读成宿主产品的产品运营；2026-11-30 探索收敛的结论是：运营环对象恒 = 本产品（AINDops）在所有安装处的使用行为，宿主产品自身的线上运营不在范围。
- **定义句是内部词堆叠**：现行首屏「可判定的产研活动闭环系统」由四个内部判据词（可判定 / 产研活动 / 闭环 / 系统）堆叠而成，读者第一眼抓不到「这东西帮我干什么」（用户口径 2026-11-30：「洋不洋、土不土」）。
- **名字与词源打架**：AndOps 作为「AI Native for DevOps」的隐式缩写，展开式在仓内零书面记载且观感差（D-43 证据列）；D-14 已否 AI-native 作为组织原则，名字层面需要一个显式、诚实的承载。D-43（产品命名重裁）的三件裁决由本 change 一并落定。

## What Changes

- **定义句采纳**（首屏 / README / charter §一）：「AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。」「可判定 / 闭环」等内部判据词退回 charter 判据面，不进首屏。
- **五环主语钉死**：五环 = AINDops 自身的产品生命周期；其他产品**借用环能力**跑自己的迭代（定义 / 实现 / 环境 / 发布能力可借）；**运营环对象恒 = AINDops 在所有安装处的使用行为**（含 andops 仓自举这一份）；宿主产品自身的线上运营不在范围。loops §5（发布环）/ §6（运营环）按此重写。
- **产品更名 AndOps → AINDops**（**BREAKING**）：展开式 = **AI Native DevOps**（缩写显式化，与名字一一对应）；活跃面（README / docs / norms / skills 文本 / cli / deploy / templates / 根 AGENTS.md / openspec/config.yaml context）全量替换；**保留**命令 `and` 与 `and-*` skill 前缀（派生自命令词，不随产品名迁移）。
- **载体迁移与兼容**（**BREAKING**，带兼容窗口）：`@andops/cli` → `@aindops/cli`；`andops.yaml` → `aindops.yaml`；`ANDOPS_REPO` → `AINDOPS_REPO`；`~/.andops` → `~/.aindops`（守恒迁移）；旧名**读兼容一个版本窗口**（告警不阻断），写一律新名。
- **保留面（实现期细化）**：命令 `and` / `and-*` 前缀；协议 token（`<!-- andops:pointer -->`、`<!-- andops:snapshot`、`.andops-manifest.json`、`.andops-norms.json`）；`ANDOPS_*` 测试缝；目标机机制品（`/var/lib/andops`、`andops_buildkit_*`、`andops-` Job 句柄、Grafana `andops-*`、`~/.andops/worktrees|repos`）与测试面夹具。详见 design「实现期保留面裁决」。
- **与 D-14 的关系显式化**：AI Native 仅作名字词源（专名标签），不作组织原则；charter §二「AI 是环中的执行者，不是产品的组织原则」原句不动；定义句不含 AI-native 身份叙事。
- **D-43 随本 change 落定**：① 名字本体 = AINDops；② 展开式 = AI Native DevOps；③ 迁移面 = 本 change 迁移计划（命令与前缀保留为显式裁决）；关闭动作在 admit 归档阶段按台账规则执行。

## Capabilities

### New Capabilities

- `product-identity`: 产品身份与命名契约——产品名（AINDops）与展开式（AI Native DevOps）、首屏定义句、五环主语与运营环对象边界、载体命名面（包名 / 声明文件 / 环境变量 / 主目录）及旧名兼容窗口、历史面豁免。

### Modified Capabilities

<!-- 本仓不设主 specs（AGENTS.md §六.9），无既有 capability 需修改；本 change 仅新增 product-identity 增量。 -->

## Impact

- **规范与文档（活跃面）**：`docs/charter.md`（§一定位 / §二身份 / §三表 / §六语义边界 / §七现状）、`docs/architecture/system-model.md`（§2 / §3 / §4）、`docs/reference/loops.md`（§5 / §6）、`docs/reference/objects.md`、`docs/architecture/compatibility.md`（§7 版本线主语）、`docs/architecture/deployment.md`（§5）、`docs/` 其余活跃面与 `docs/README.md` 地图、根 `AGENTS.md`、`openspec/config.yaml` context、`README.md`。
- **实现**：`cli/`（包名、声明文件名与环境变量常量、路径常量、templates 生成面、测试）、`skills/`（SKILL.md 与 references 文本、frontmatter version 提升、副本同步）、`skills/_shared/references/` 契约文本与快照重生成、`deploy/` 文本、`norms/agents-defaults.yaml`。
- **兼容 / BREAKING**：声明文件名与环境变量改名属 BREAKING，以「旧名读兼容一版 + 写即新名 + stderr 告警」过渡；`~/.andops` → `~/.aindops` 迁移必须做守恒核对（文件数 + 字节数）并留痕。
- **不在范围**：命令 `and` 与 `and-*` skill 前缀改名；下游五个目标仓的自身装配面（各仓 follow-up：`and update` 后自查，本 change 仅出迁移指引段）；历史面文本（`dev-notes/`、`openspec/changes/archive/`、`articles/` 存量）；目标机历史 ns / 镜像残留（环境对象，治理线自理）。
- **下游影响**：目标项目升级依赖 `and update` 一次完成装配面刷新；窗口期内旧名装配面可被读取但会收到迁移告警。
