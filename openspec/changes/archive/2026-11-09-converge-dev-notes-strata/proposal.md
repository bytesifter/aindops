# Proposal: converge-dev-notes-strata

## Why

上期 change `converge-dev-notes-action-taxonomy` 落地了 dev-notes 动作分类学，但只约束了**活面**（新产物按新规范落位）：存量地层仍散置在分类学之外——`dev-notes/archive/` 三树 103 个目录（历史迭代的迭代层文档）、根 `test-reports/` 下 98 个证据目录与 `master/` 92 次集成验证留档。同时档案袋证据带 `latest/` 指针层（与「证据平铺」决策冲突）、`test-reports/master/` 作为 master 集成验证证据落点与 governance 档案袋语义分裂。本期做地层考古收敛：探索期已验证归位可行性——master 第一父链 94 个 merge 迭代对 201 个归组键精确认领 181 个（零冲突），98 个证据目录全部可考（97 名字匹配 + 1 内容考古），三树 103/103 名字可归组。

## What Changes

- **规范先行**（唯一权威源，约束所有项目）：
  - `norms/AGENTS-docs.md` §1.8 顶层分类学：**[BREAKING]** 删 `archive/` 条目（分类学回到七条目减一）；`test-reports/` 语义缩编为「回落收容」（契约沙箱 / 违规直跑 / 散装手动验证等非迭代执行单元）；`dev-notes/README.md` 总账新增无主文档处置规则一行（优先考古归位，真无主开 change 定去处）
  - `norms/AGENTS-test.md` §3.2 证据落点：master 集成验证证据落点从 `test-reports/master/` 改为 `governance/<ts>/evidence/`（随 admit 档案袋）
  - `norms/agents-defaults.yaml` layout.dev_notes 同步（去 archive、去 master 语义、补历史迭代目录形态）
- **迭代身份还原**（考古迁移主体）：按 master 第一父链 merge（94 个迭代）还原历史迭代目录 `dev-notes/feature/<日期>-<feat_dir>/`——README 身份锚（声明「考古还原，非当期产物」）+ 三树该迭代文档（保留当时形态）+ `test-reports/` 证据重聚；181 个键机器认领 + 20 个未认领键逐个人工考古；空迭代（13 个无 dev-notes 产物的）不回填
- **证据归位**：97 个证据目录按名字精确匹配归入对应迭代；`add-host-clean-skill` 沿内容考古归入 `rekey-test-evidence-and-retire-tier` 迭代；`test-reports/master/` 92 次 runs 按「时间戳窗口 + 报告内层证据计数交叉验证」逐个对齐 `governance/<ts>/evidence/runs/`
- **档案袋证据平铺**：`deploy/deploy.sh` 的 `evidence_emit` 输出去掉 `latest/` 指针层（`governance/<ts>/evidence/<层>/...` 直接平铺）；G3 引擎 `worktree_merge_check.py` 双路径扫描逻辑核对（预期零改动，验证确认）
- **skill 文本同步**：`and-feature-admit` integration-standards.md（§master 集成验证证据落点）、`and-feature-qualify` verify-standards.md 等按新证据落点修订；`docs/user-guide/ops-skills-manual.md` 机器域「首验证据落 dev-notes/test-reports/」孤儿声明修正
- **andops deploy 参考实现**：`evidence_root()` / `EV_ROOT` 适配档案袋平铺证据（其他项目 deploy/ 不在本 change——体系分发不含 deploy/，规范改版附一段存量项目迁移指引）
- **漏网点同步**：`openspec/config.yaml` context 的 dev-notes 描述更新为新布局；`dev-notes/archive/` 目录拆除

## Capabilities

### New Capabilities

（无——本 change 为规范内容变更 + 文档迁移，走 skip_specs）

### Modified Capabilities

（无——本仓 openspec 不设 specs，规范内容变更 [必须] 走 skip_specs，见 `norms/AGENTS-openspec.md` §一）

## Impact

- **norms/**：AGENTS-docs.md（§1.8）、AGENTS-test.md（§3.2）、agents-defaults.yaml（layout.dev_notes）——下游项目经 `and update` 继承
- **skills/**：and-feature-admit / and-feature-qualify 的 references 文本；`skills/_shared/worktree_merge_check.py` 仅核对预期零改动（`FINGERPRINT_EXCLUDES` 已罩住全部地层）
- **deploy/deploy.sh**：`evidence_emit` / `evidence_root()` / `EV_ROOT` 适配；deploy/tests 契约测试须全绿
- **dev-notes/**：存量地层纯搬移（archive 三树 103 目录、根证据 98 目录、master 92 runs），不改动文件内容（快照纪律：互引路径不回改）
- **docs/user-guide/ops-skills-manual.md**、**openspec/config.yaml**：漏网点同步
- **验证面**：`skills/_shared/tests/` 全量 pytest、deploy 契约测试、G3 七分支 iteration_status 抽查
