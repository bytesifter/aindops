# Design

## Context

动机见 `proposal.md - Why`。约束与事实：

- 三件套的**结构**唯一权威是 `skills/_shared/templates/dev-notes/` 三份模板；门禁 `docs_triad` 只判「三固定文件存在 + 骨架二级标题全在且非空 + `R-<n>` 互引」（`check_doc` 只报缺节 / 空节，**额外小节被容忍**）。
- 当前迭代目录只有 `README.md`；两条 change 已 apply 完成，但 `docs_triad` 会判 `missing`，qualify 前置门禁 fail-closed。
- 先例：`add-requirement-harvest-iteration` 与 `add-skill-classification-iteration` 就是以 change 承载迭代文档创建（纯文档、无实现任务）。
- `institute-iteration-doc-triad` 已裁决「产出时机不钉死」：门禁只判准出 / 准入时刻齐备；作者缺口归 D-01 / D-02。
- 本迭代改动面：`skills/_shared/**`（引擎 + 测试）、`skills/**/references/**`（标准文本）、`docs/technical/shared-engine.md`；**未触及** `deploy/` 与集群对象。

## Goals / Non-Goals

**Goals:**

- 三件套过 `docs_triad`（结构 + 互引），并与两条 change 的验收面一一对应。
- 分层表态反映**真实改动面**，not_needed 带可判定的“无对象”理由（不是省事）。
- 通过标准写成**入口口径**，使 qualify 的层证据有明确判据。

**Non-Goals:**

- 不实现「三件套自动起草」能力（延伸想法，独立 change，另 worktree）。
- 不改模板、不改 `docs_triad` / `iteration_binding` 判定。
- 不在本 change 里跑测试取证（归 qualify 轮）。

## Decisions

### D1 R 条目粒度：按「可验收行为」10 条，不按 change 拆

**选择**：R-1..R-5（数据面可信：解析统一 / 会话归属 / 三态输出 / 拒判矩阵 / 单一原因码）、R-6（报告与契约口径）、R-7..R-9（回收判据：判据① 例外 / 乙档可还原前置 / admit 交接）、R-10（演练判据）。

**理由**：需求条目要能被 test-plan 通过标准逐条覆盖；按 change 拆会得到「A 完成 / B 完成」这种不可验收的条目。

**备选**：一条 R 覆盖一条 change（否决：粒度过粗，映射不到层判据）。

### D2 优先级沿用台账分带，不重新打分

**选择**：F-69 / F-52 / F-28 / F-64 / F-38 对应的 R-1..R-4、R-7、R-8 记 P0；R-5 / R-6 / R-9 / R-10 记 P1；依据写「台账 F-xx 的 72–75 分档」。

**理由**：`norms/AGENTS-priority.md` 的分数是唯一排序依据；迭代内重打分会产生第二口径（纪律二禁止跨条目比较式打分）。

### D3 分层表态按改动面判：unit needed，systest / e2e not_needed

**选择**：

| 层 | 表态 | 理由（写进 test-plan） |
|---|---|---|
| unit | needed | 改动主体是 `_shared` 引擎 + 契约断言，单元用例是唯一能在执行机闭环的机械守卫（本轮实测 487 passed） |
| systest | not_needed | 零工作负载项目，无服务端行为变化；数据面引擎是本地纯函数（无 ns / Job 可切） |
| e2e | not_needed | 未触及 `deploy/` 与入口动词；B 的通道演练是只读判据 + 准入后 discard 执行，不是入口 e2e |

**理由**：与上一轮 `closeout-chain-hardening` 的判定同构（当时 e2e needed 是因为改了 `deploy.sh`）；本轮没有那个对象。

**备选**：三层全 needed（否决：systest / e2e 无被测对象，空跑只增加目标机负载）；全 not_needed（否决：引擎改动不能无单元证据）。

### D4 通过标准写入口口径，本地 pytest 不作层证据

**选择**：test-plan 的通过标准写 `test --layer unit`（`summary.json` + `report.md` 落 `test-reports/latest/unit/`），本地 `pytest` 只作开发自测；另列守卫命令与盘点自证。

**理由**：`closeout-orchestration.md` 规定三测试步一律经入口动词执行；把本地 pytest 写成证据会造出「层证据其实没跑」的假账。

### D5 延伸想法不混进 R 集合

**选择**：不在 `requirements.md` 里加非需求小节；「三件套自动起草」记在本 change 的 proposal / design，并交 master 侧登记 D 候选。

**理由**：需求清单是「本迭代要达成的行为」；把未来能力混进去会污染 R 集合与 test-plan 映射。登记仍走台账（单写者）。

**备选**：requirements 加「延伸想法」节（机制可行，但语义污染，否决）。

### D6 本 change 只写文档与声明

**选择**：只新建三件套 + 改 README 的 `**change 清单**`；不碰模板、门禁、代码。

**理由**：脚手架 change 的边界是“让门禁可过”；实现能力是另一个 change。

## Risks / Trade-offs

- [风险] 事后补计划会被读成「事后豁免」→ 缓解：表态按改动面（unit 必跑；systest / e2e 有“无被测对象”理由），且 test-plan 明写“若 qualify 发现实际需要某层，改计划并留痕，[禁止] 静默改 not_needed”。
- [风险] R 条目与两条 change 的对应关系漂移 → 缓解：test-plan 给 R ↔ 用例 / 守卫的映射，qualify 的语义对齐检查可复核。
- [风险] 加第三个 change 后声明漂移 → 缓解：同轮更新 README 清单，apply 后跑 `worktree_branch_changes` 复核三项一致。

## Migration Plan

1. apply 本 change：写三件套 + 改 README 声明。
2. 自检：导入 `worktree_merge_check.docs_triad` 对迭代目录做只读判定，三项 + `cross_refs` 全 `ok`。
3. 回滚：纯文档新增，`git revert` / 删文件即可；无代码或数据副作用。

## Open Questions

- 「三件套自动起草」登记时，是并入 D-01 / D-02 的说明，还是单列一条 D——交台账裁决（本 change 两种文本都已在 proposal 记录，不影响本轮交付）。
