# Design

## Context

上期 change 已落地动作分类学（活面），存量地层散置现状与探索期考古硬数据见 proposal.md Why。本仓 openspec 不设 specs、规范内容变更走 skip_specs（`norms/AGENTS-openspec.md` §一）。探索期已用机械化考古验证归位可行性，本设计把这些结论固化为可执行的决策。

关键考古数据（只读验证已完成）：

- master 第一父链 merge = **94 个迭代**（`Merge branch 'master' into feature/x` 同步噪音已排除）
- 对 201 个归组键（三树 103 + 根证据 98）做逐 merge `git diff --name-only --diff-filter=A` 认领：**181 键精确认领、零冲突**，分属 81 个迭代（13 个迭代无 dev-notes 产物）
- 证据目录 `add-host-clean-skill` 实为迭代名（merge `1490c3d`，分支 `feature/add-host-clean-skill`，携带 4+ change），内容点名 `rekey-test-evidence-and-retire-tier`
- 20 个未认领键多为 ff 合并时代 / 迭代内后补文档，名字均精确匹配 openspec 归档 change

## Goals / Non-Goals

**Goals:**

- 全部存量地层归位到动作分类学内；`dev-notes/archive/` 概念消灭
- 历史迭代身份还原：`dev-notes/feature/` 成为唯一迭代平面，历史与未来迭代同构
- 证据随动作归位：master 集成验证证据进 governance 档案袋，`test-reports/master/` 概念消灭
- 规范 → 引擎核对 → 入口 → skill 文本 → 考古迁移，一次原子生效

**Non-Goals:**

- 其他项目 `deploy/` 改造（体系分发不含 deploy/，规范附一段迁移指引，用户自理）
- 任何存量文件**内容**改写（快照纪律：互引路径不回改）
- G3 引擎功能增强（仅核对零改动预期）
- 无 dev-notes 产物的 13 个历史迭代回填空目录

## Decisions

### D1 档案袋证据平铺（去 latest/ 指针层）

`deploy.sh` 的 `evidence_emit` 直接输出 `governance/<ts>/evidence/<层>/...`，不建 `latest/` 指针层。理由：门禁与 `admit` 报告按时间戳档案袋寻址，指针层是多余间接；平铺后「档案袋 = 一次收口的完整证据快照」语义更直。备选（保留指针层）被否——收益仅为路径短一节，代价是双层语义。适配点：`evidence_root()`（:311-321）、`EV_ROOT`（:334/:336/:398）。

### D2 master 集成验证证据 → `governance/<ts>/evidence/`

集成验证跑在 master 上下文，唯一合身是 admit 档案袋（用户裁决：「集成验证要么在 feature 里面，要么在 governance 里面」）。`test-reports/master/` 概念消灭，§141 集成验证证据落点同步改写。

### D3 `test-reports/` 缩编为回落收容

保留收容所语义，仅收三类非迭代执行单元：契约沙箱、违规直跑、散装手动验证。「证据不丢」+「批次只能人建」双重约束下收容所是结构必然；与 D2 合并后 master/ 地层消失。

### D4 归位单位 = 迭代（git 拓扑还原）

历史存量按迭代重组，而非按 change 散件归位（用户裁决）。理由：

- openspec 归档 change 目录零触碰——比「三树进归档 change 的 legacy/ 子目录」方案更严格贴合 openspec 内容模型（change 目录 = 加工过程 artifacts，本仓不塞证据）
- 证据与文档重聚：`add-host-clean-skill` 型多 change 迭代不被肢解
- 形态统一：所有迭代（历史与未来）同构于 `dev-notes/feature/<日期>-<feat_dir>/`

备选（按 change 归位：三树 → openspec 归档 legacy/，证据 → 伪迭代目录）被否——伪迭代与真迭代双轨，正是本期要消灭的分裂形态。

### D5 G3 引擎零改动（核对确认制）

`worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES = ("test-reports", "governance", "archive")` 已罩住全部地层；迭代内证据 ∪ 根 test-reports 的双路径并集在新形态下语义自然成立。实施时以全量契约测试 + 七分支 iteration_status 抽查确认，不预设改动。

### D6 archive/ 条目删除 + 无主文档处置规则兜底（A+B 融合裁决）

分类学删 `archive/` 行；`dev-notes/README.md` 总账新增一行处置规则：**无主文档优先考古归位，真无主开 change 定去处**——不开常设收容目录，但处置路径有明文。

### D7 历史迭代目录形态（不造假三件套）

- 命名 `<merge日期>-<feat_dir>/`，feat_dir 取分支名（`feature/add-host-clean-skill` → `add-host-clean-skill`）
- README 身份锚：声明「考古还原，非当期产物」+ 原分支全 ref + merge 哈希 + 认领键清单；三件套不造（多 change 迭代的历史文档不合并成单数三件套）
- 三树文档保留当时形态，落迭代目录内 `legacy/<树名>/<change名>/`；证据落 `test-reports/`（平铺 `<单位>/<层>` 原样搬入）
- 互引路径失效在 README 归位声明注明（快照纪律不回改）

### D8 考古方法机械化 + 人工兜底

- 迁移工具：探索期 iter-map 脚本（逐 merge diff 认领）扩为迁移执行脚本（生成「源 → 目标」映射清单 + 执行 git mv + 前后目录计数守恒核对）；一次性使用，不入库（脚本内容留 tasks 留痕）
- 20 未认领键：三源法（A 提交定位 + 提交信息 change 名 + 名字精确匹配 openspec 归档）逐个考古；仍无解的按 D6 处置规则登记
- 92 次 master runs：按「时间戳窗口 + admit 报告内层证据计数交叉验证」逐个对齐 `governance/<ts>/evidence/runs/`；对不上的按 D3 回落收容登记

### D9 纯搬移纪律

迁移全部 `git mv`，不改文件内容；搬移前后做三层数守恒核对（文件数 / 字节数 / git status 净清单）。

## Risks / Trade-offs

- [20 未认领键个别考古无解] → 三源法后仍无解的：证据类进 `test-reports/` 回落收容并登记，文档类原位保留登记待考；README 处置规则已兜底
- [92 runs 部分对不上] → 对不上的按 D3 收容 + governance 侧注记，不强行归位
- [规范改版下游继承时差] → 经 `and update` 分发；deploy 迁移指引一段话随规范，其他项目用户自理
- [搬移量大（约 200 目录 + 92 runs）] → D8 脚本化 + D9 守恒核对；规范改版与考古迁移分提交，可独立回滚
- [ff 时代迭代边界精度损失] → README 身份锚声明还原方法与近似性，不冒充精确边界

## Migration Plan

1. 规范先行（AGENTS-docs / AGENTS-test / agents-defaults.yaml）+ dev-notes/README.md 处置规则
2. 引擎核对（G3 零改动确认）→ deploy.sh 证据平铺适配 → skill 文本同步（admit / qualify / ops-skills-manual）
3. 考古迁移（脚本生成映射 → 人工复核 20 未认领键与 92 runs → 批量 git mv → 守恒核对）
4. 漏网点（config.yaml context、archive/ 目录拆除）
5. 全量验证（pytest + deploy 契约测试 + 旧路径残留检索 + 七分支抽查）

回滚：分阶段提交，git revert 可独立回滚考古迁移与规范改版。

## Open Questions

（无——迁移脚本形态与对不上者的处置已分别在 D8、Risks 定为 tasks 层细节，不影响方法与任务分解）
