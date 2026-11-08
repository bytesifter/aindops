# Design

## Context

现状事实（2026-11-08 实测）：`dev-notes/` 顶层 14 个条目混三个维度——动作类目录（`analysis/` `governance/` `host/` `test-reports/`）、动作实例（6 个迭代目录）、史前化石（`proposals|requirements|test-plans/` 三树）。`governance/` 100 个平文件；`analysis/` 内 4 个旧子目录（各装 1 个文件）与 7 个平文件两代惯例并存；`test-reports/` 下 99 个执行单元目录（98 个为三件套制度前的回落证据，已无活跃消费者）。6 个迭代目录经 `worktree_merge_check.py` 实测 `docs_triad` 全 `ok`，页脚身份齐全。本地仅剩两个分支（`add-host-clean-skill` / `extract-verification-pipeline-contract`）均已完全并入 master，无在途迭代。

关键耦合点：迭代目录路径被四处独立解析——`worktree_merge_check.py`（门禁）、`deploy/deploy.sh`（入口证据落盘，`dev-notes/$(date +%Y.%m.%d)-${feat_dir}` 直接拼路径）、skill 文本（路径字面量）、报告模板（落盘路径）。迁移必须一次改齐，否则门禁与入口立即失联。

## Goals / Non-Goals

**Goals:**

- 顶层收敛为动作分类学：顶层 = 动作类，每类唯一生产者可判据化
- 纯文档迭代凭声明豁免三件套与测试计划，且豁免有主、误用可拦
- 存量一次迁完，master 无过渡态

**Non-Goals:**

- 不改三件套模板结构（形态声明在迭代 `README.md` 页脚，不进三件套）
- 不给 `governance/` 按生产者分二级目录（头部标识已可区分，见 D5）
- 不处理 `test-reports/` 下 98 个旧执行单元目录（已在类目录内，顶层整洁不受其影响）
- 不动「纯文档轻量通道」（免 worktree / 免 change 直提 master）——那是迭代受理仪式，另立 change

## Decisions

**D1 动作分类学总账**：顶层七条目——`feature/` `analysis/` `governance/` `host/` `test-reports/` `archive/` + `README.md`。每类绑定唯一生产者：feature（人建目录，qualify/admit 消费）、analysis（and-worktree-audit + 人工）、governance（and-env-tidy / and-feature-admit / and-feature-discard）、host（and-localenv-govern）、test-reports（入口 `test --layer`，仅非迭代执行单元）、archive（人，一次性迁移后封闭）。总账写入 `dev-notes/README.md`，规范 §1.8 持指针。备选「保持顶层平铺」被否：迭代目录随 admit 无限累积，顶层混乱是结构性的。

**D2 迭代目录基路径改 `dev-notes/feature/`**：`resolve_iteration` 扫描基路径一处改（`base = dirpath/"dev-notes"/"feature"`），`plan_text_of` / `_evidence_roots` / `docs_triad` 三处读点把 `dev-notes/<iteration>/` 拼接改为 `dev-notes/feature/<iteration>/`；`--iteration` 参数语义不变（仍是目录名，父目录前缀固定）。`deploy.sh` 的 `iter_dir()` 同步改。身份权威仍是页脚 `**分支**`，四态判定（ok / missing / ambiguous / mismatch）逻辑不动。备选「兼容双位置扫描」被否：无在途迭代，双读兼容是无收益的复杂度。

**D3 纯文档豁免 = 声明制 + 机械复核**：

```
迭代 README 页脚：**形态**：纯文档

未声明        -> 从严：三件套照旧（fail-closed 不破，与 test-stances「未表态 = 未豁免」同构）
已声明        -> worktree_merge_check.py 复核本轮 diff ⊆ 白名单
                 白名单 = docs/ · articles/ · dev-notes/（路径前缀匹配）
                 声明与实际不符 -> 阻断（豁免撤销，给出违例路径）
                 复核通过     -> docs_triad 整体判 exempt（新取值，非 ok 非 missing）
                                 G3 判 not_applicable（一等结局，非 missing）
                                 qualify / admit 报告留痕声明与复核结果
```

备选「纯自动检测（diff ⊆ 白名单即豁免）」被否：「diff 无代码」可能是忘提交代码，静默豁免 = 带洞合并；声明制把这个判定变成显式人的断言，机械面只做一致性复核。语义面（AI 对照 tasks 判断「说要改 cli/ 但 diff 没有」）保留在 qualify/admit 留痕环节。

**D4 史前三树进 `archive/` 而非 `feature/`**：`split_iter_dir` 只认 `<YYYY.MM.DD>-<feat_dir>` 前缀，三树目录名无批次不会被误读，塞进 `feature/` 技术上安全——但会打破「`feature/` 下见名即迭代」的人读不变量，例外是下一个混乱的种子。故三树连根平移 `dev-notes/archive/`（保持 requirements/proposals/test-plans 兄弟结构），树间互引的仓库根绝对风格路径随迁移失真，按既有「时间点快照不回改」原则吸收（先例：测试报告 D7），`archive/` 内留一行说明。§1.8 存量边界段同步改口径。

**D5 治理与分析子目录化的定位语义**：治理报告落 `governance/<YYYYmmdd-HHMMSS>/report.md`，分析报告落 `analysis/<YYYYMMDD>-<主题>/report.md`；「取时间戳最新」定位语义等价改为「取目录名最新」。`FINGERPRINT_EXCLUDES` 由逐路径（`dev-notes/test-plans/` 等）改为 `dev-notes/archive/` 整体排除，governance / test-reports 目录级排除不变。存量子目录内部文件名不强改（快照不回改），仅新动作落 `report.md`。三类治理报告（tidy / admit / discard）仍混居一级，靠报告头部标识区分（discard-standards 已有防误用条款）。

**D6 原子生效**：规范、引擎、入口、skill 文本、模板、文档与迁移全部在本 change 的 feature 分支完成，一次 `--no-ff` 合并入 master——master 上不存在「新门禁 + 旧布局」或「新布局 + 旧门禁」的中间态。回滚策略 = 整体 revert 合并提交，dev-notes 目录结构与门禁语义同步回退。

**D7 迁移执行方式**：全部用 `git mv`（保留 rename 历史）；顺序上迁移放在代码与规范改动全部提交之后、集成验证之前执行，保证契约测试跑在最终布局上。

## Risks / Trade-offs

- [声明与实际不符的绕过尝试（改代码却声明纯文档）] → 机械复核 diff ⊆ 白名单是判据性拦截，AI 语义留痕二次核对；残余风险（声明人主观误判）与三件套「补一篇薄文档」成本低的天平一致
- [忘提交代码被误判纯文档] → AI 层对照 openspec tasks 与 diff 的语义核对留痕；机械面无法完全杜绝，接受为声明制的固有残余风险
- [迁移后活跃面断链] → 合并前全仓检索旧路径清零（对齐 restructure-dev-notes-by-iteration task 7.2 口径：`norms/ skills/ deploy/ docs/` 出现 0 次，存量树与归档 change 除外）
- [入口反查失败窗口] → 无在途迭代 + 同分支原子合并，窗口为空；entry-contract 契约测试在最终布局上全绿作准
- [100 平文件迁移的 git 历史噪音] → `git mv` 保留 rename 记录，日志可追溯；一次性成本
- [exempt 被报告模板消费方误读为 ok] → qualify-report / integration-report 取值枚举同步扩展，门禁判定行显式区分

## Migration Plan

1. 规范三处 + 引擎两脚本 + 测试先改先绿（判据权威先行）
2. 入口 `deploy.sh` + `entry-contract.test.sh` 同步，契约测试绿
3. 六个 skill 文本 + 四份模板改落点与取值
4. `dev-notes/README.md` 重写 + `docs/` 引用面同步
5. 存量迁移：`git mv` 六迭代目录 → `feature/`，三树 → `archive/`，analysis / governance 平文件 → 各自子目录
6. 全量验证：单元测试 + 入口契约测试 + 全仓旧路径检索清零
7. 走 and-feature-qualify / and-feature-admit 常规准出准入（本迭代改了 deploy.sh 与引擎脚本，属代码迭代，按现行全三件套执行）

## Open Questions

- 无。
