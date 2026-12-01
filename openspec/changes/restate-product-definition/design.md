# Design：重述产品定义并更名 AINDops

## Context

探索结论（2026-11-29 / 11-30 会话）已收敛产品定义四问与运营环归属，动机与范围见 proposal.md。实现前需要定夺的技术面：名字与 D-14 裁决的调和、载体迁移面闭集、兼容窗口形态、主目录守恒迁移、历史面豁免与守卫方式。

现状约束：
- 本仓不设主 specs（`AGENTS.md` §六.9），capability 增量只存在于 change 内（先例：`rework-installs-registry` 的 `specs/andops-cli/`）。
- 规范与契约快照双份（`norms/core/` ↔ `skills/_shared/references/` 同名快照），改 norms 后必须重生成快照（`check_core_snapshot.py` 守卫）。
- skill 文本改动必须提升 frontmatter `version` 并跑 `local_copy_sync`（F-123 之后版本格式已合法化，`normalize-skill-version-anchor` 已归档）。
- 历史面冻结纪律：`dev-notes/`、`openspec/changes/archive/`、已发布 `articles/` 不回改（既有裁决风格：一次性成本接受，历史不重写）。

## Goals / Non-Goals

**Goals:**

- 产品身份一处可判定：名字、展开式、定义句、五环主语、运营环对象在权威层（charter / system-model / loops）各归其位，投影层同步。
- 更名一次到位且可回退：载体新名落全部写路径，旧名保读兼容一个版本窗口。
- 活跃面零旧名残留，且有静态守卫防回流。

**Non-Goals:**

- 不改命令 `and` 与 `and-*` skill 前缀（决策 D4）。
- 不迁移下游五个目标仓的装配面（各仓 follow-up，本 change 只出指引）。
- 不改 charter §二 的产品身份判据（AI 是执行者——本 change 只加主语与命名事实，不重开 D-14）。
- 不做历史面（dev-notes / archive / articles）文本替换。
- 不动目标机历史派生残留（ns / 镜像 tag 中的 `andops-feature-*` 命名，环境对象归治理线）。

## Decisions

### D1 名字 = AINDops，展开式 = AI Native DevOps；与 D-14 的调和

名字承载「AI Native」仅作**词源标签（专名）**，不作组织原则——charter §二「AI 是环中的执行者，不是产品的组织原则」原句不动；定义句不含 AI-native 身份叙事。备选与否决：
- 保留 AndOps 仅改定义句——否（用户 2026-11-30 已裁：隐式缩写观感差，选 AINDops）。
- 全大写 `AINDOPS` 作正文名——否（可读性差；全大写仅用于环境变量前缀）。
- 改命令 `and` → `aind`——否（见 D4）。

书写规范：正文名 `AINDops`（用户裁定拼写）；机器面（路径 / 包 / 标识）`aindops`；环境变量前缀 `AINDOPS_`。

### D2 定义句采纳与判据词退位

首屏句：「AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。」「可判定 / 闭环」保留在 charter 判据面（§五 闭环红线等），不进首屏。备选短标语「研发流程，装进项目就能跑」作为 README 标语位可选启用（实现期可调，不影响 spec）。

### D3 五环主语与运营环对象（权威层落点）

- charter §一定位 / §二身份：补主语句与双身份（平台身份 = 能力可借用；产品身份 = 自举）。
- system-model §3 五环表「运营」行：对象 / 负责改为使用运营；§4 接口行核（运营 → 定义已是「事故、反馈、使用证据」，维持不动）。
- loops §5 发布环：目的 = AINDops 版本发布（发布能力未来可被其他产品借用发自己的版本）；loops §6 运营环：按八项判据重写（对象 = 安装实例 / 使用行为 / 使用成本 / 使用事故 / 使用反馈；终态 = 反馈登记 + 事故有结论）。
- charter §六语义边界加「产品」行；§七现状行改「模板已定义；使用运营未建」。

### D4 迁移面闭集与保留面

迁移（活跃面 + 载体）：

| 旧 | 新 |
|---|---|
| `AndOps`（正文名） | `AINDops` |
| `andops`（路径 / 标识） | `aindops` |
| `ANDOPS_REPO` 等环境变量前缀 | `AINDOPS_` |
| `andops.yaml` | `aindops.yaml` |
| `~/.andops` | `~/.aindops` |
| `@andops/cli` | `@aindops/cli` |

保留（显式裁决，非遗漏）：命令 `and`、`and-*` skill 前缀、`feat_dir` 等派生命名。理由：命令词与产品名解耦后仍自洽（`and` 同时是「人机与」的自然词）；改名会波及五仓全部动词引用与肌肉记忆，收益为零。备选 `and` → `aind`——否：破坏命令面与既有文档动词引用，迁移成本大而语义增益为零。

### D5 兼容窗口：读旧写新一版 + 告警

迁移版本对旧声明文件名 / 旧环境变量 / 旧主目录**读兼容**并输出一次性 stderr 迁移告警；**所有写路径一律新名**。备选「双写双读永久」——否：永久复杂度换一次性成本，违背仓内既有裁决风格（先例：installs registry v1→v2 双版本读取仅作迁移过渡）。主目录迁移用守恒核对（文件数 + 字节数）留痕，核对不通过保留旧目录回退读兼容——对齐 `safety-redlines` 的可还原性判据。

### D6 历史面豁免清单（守卫白名单）

豁免：`dev-notes/**`、`openspec/changes/archive/**`、`articles/**`、`node_modules/**`、`cli/package-lock.json`（生成物）、`cli/dist/**`（构建产物）、`.dsh/` 镜像（重生成）、`.agents/worktrees/**`（兄弟树）。守卫已落 `skills/_shared/tests/test_product_name_residue.py`（unit 层；扫产品面散文与载体声明，测试面 / 历史面 / 目标机制品除外）。

### D7 规范 / 契约 / skill 的连带纪律

- `norms/core/` 契约文本改后**重生成** `_shared/references/` 同名快照（`check_core_snapshot` 守）。
- `skills/**` 文本改动逐 SKILL 提升 frontmatter `version`（合法 `x.y` 修订号）并跑副本同步（`check_skill_copy_sync`）。
- `agents-defaults.yaml`、`openspec/config.yaml` context、根 `AGENTS.md`（版本提 4.17 + 最后更新）同步。
- 本仓自用装配面 `.dsh/andops.yaml` → `aindops.yaml`（含 `skills.and-env-tidy.idle_days`、`and-localenv.deny_list` 中 `~/.aindops\evidence` 路径更新）随任务迁移。

### 实现期保留面裁决（D6 展开）

实现中发现以下面若随名迁移会破坏既有协议或在途对象，裁决**保留旧名**（不阻断更名，但需在评审中可见）：

- **协议 token**：`<!-- andops:pointer -->`（AGENTS.md 指针）、`<!-- andops:snapshot ... -->`（契约快照头）、`.andops-manifest.json`（安装清单）、`.andops-norms.json`（退役台账指针）。改名会打断既有装配面识别、快照校验与漂移检测。
- **测试缝环境变量**：`deploy.sh` / 契约测试的 `ANDOPS_*`（`ANDOPS_ALLOW_DIRTY` / `ANDOPS_HOME` / `ANDOPS_JOB_WAIT_BUDGET` / `ANDOPS_SUITE_WORKERS` 等）。这是测试协议，不是用户面；用户面 `ANDOPS_REPO` / `ANDOPS_HOME` 已迁 `AINDOPS_*` 并保读兼容。
- **目标机机制品**：`/var/lib/andops`、`/usr/local/lib/andops`、`/etc/andops`、`/root/andops-*`、`andops_buildkit_executor_*` 指标、`andops-` Job 句柄、`andops-ns-owner` 注解、Grafana `andops-*` uid / `AndOps ·` 标题、`andops/runner-go` 镜像名、`~/.andops/worktrees|repos`（101/115 有在途树）。改名会失明在途对象与既有监控。
- **测试面夹具**：`skills/**/tests/**`、`cli/test/**`、`deploy/tests/**` 保留旧名夹具（兼容用例与历史路径样例），守卫不扫测试面。
- **历史面**：`dev-notes/`、`openspec/changes/archive/`、`articles/` 不回改（既有裁决风格：历史不重写）。

后续如需统一目标机机制品，另立目标机迁移 change（不在本 change）。

## Risks / Trade-offs

- [下游仓窗口期新旧装配面共存] → 读兼容 + 告警指引 `and update` 一次升级；窗口仅一个版本，不永久双读。
- [文本 sweep 误伤测试夹具与证据引用（期望字符串含旧名）] → 夹具随 sweep 同批改；守卫白名单显式固化；`cli npm test` 与检查器全量回归兜底。
- [`~/.aindops` 迁移中断致证据指针断链] → 守恒核对不通过即回退读兼容，原始件不丢（raw manifest sha256 可校验）。
- [项目 namespace 由 `andops` 改 `aindops`] → 目标机下一次部署创建新 ns 前缀（`aindops-<branch>`），既有 `andops-*` ns 成为环境残留；残留交 `and-env-tidy` / `and-feature-discard` 回收，不在本 change 执行（避免在途对象误删）。
- [名字再引「AI native」叙事被读成翻案 D-14] → proposal / design / charter 三处显式声明「专名词源 ≠ 组织原则」，charter §二原句不动；后续审计（norm-audit）可按此复核。
- [npm `@aindops/cli` 首发与 `@andops/cli` 并存期安装口径混乱] → README 安装命令立即切新包名；旧包标 deprecated（发布动作属发布环，本 change 只改仓内声明与文档）。

## Migration Plan

按阶段提交，每阶段独立验收（先例：`norm-tier-and-authority` D9）：

1. **阶段 A 权威层**：charter / system-model / loops 定义与主语重述；docs 活跃面名字替换；README。
2. **阶段 B CLI 与声明面**：包名、常量、templates、兼容读 + 告警；`cli npm test` 全绿。
3. **阶段 C 主目录与本仓自用面**：`~/.aindops` 守恒迁移；`.dsh` 装配面改名。
4. **阶段 D 守卫与收口**：活跃面残留守卫；检查器全量；D-43 关闭（admit 归档阶段按台账规则执行）。

回滚策略：按 change 整体回退（既有裁决：不做半程回滚）；阶段 C 迁移失败按 D5 回退读兼容，不阻断回滚。

## Open Questions

- README 标语位是否启用短标语（D2 备选）——实现期可调，不影响 spec 与任务拆分。
- `@aindops/cli` 的 npm 发布时点（发布环未建，属 D-03 域）——本 change 只保证仓内声明一致，发布动作不在验收内。
