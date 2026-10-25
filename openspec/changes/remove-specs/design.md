# Design: remove-specs

## Context

见 proposal.md——Why 与 What Changes。本设计的输入是 2026-10-25 探索会话的三项实测与全部裁决：

- **实测 A**：OpenSpec 机械层在零 `specs/` 目录下正常（`validate --all` 通过、`list --specs` 返回空）。
- **实测 B**：spec 文件存在但缺 `## Requirements` 段 → `validate` 报 ERROR（schema 不允许空 spec）。
- **实测 C**：归档 change 中 293 个文件使用 `skip_specs`，delta→spec 写回机制在实践中已死亡；先例 change `2026-09-12-retire-norm-content-specs` 以 skip_specs 方式退役过 norm 内容 spec。

约束：`skip_specs: true` 仅适用于无 spec 级行为变化的 change（本 change 为纯退役 + 治理声明迁移，符合）；规范正文语言与模态纪律适用全仓规则。

## Goals / Non-Goals

**Goals:**

- specs 机制整体退出，openspec/ 收敛为纯变更工作台。
- 全部治理声明迁往唯一正典家：跨项目规则归 norms，项目放置规则归 config context，能力行为归 skills 随包文件，工具契约归 cli/README.md。
- 守卫面与宪法、norms 指针同 change 原子收敛，收口时全绿（validate + pytest + 守卫 + 引用面清零）。

**Non-Goals:**

- 不修改任何 skill 的行为与编排（`SKILL.md` / `references/` 除指针行外零改动）。
- 不新增任何守卫脚本（只删改既有脚本；引用白名单的守护走 and-norm-audit 语义维度，见决策 6）。
- 不处理「铸造厂/工厂」定位升格 roadmap（独立后续事项，与本 change 无依赖）。
- 不重构 OpenSpec 工作台本身（changes/archive 机制原样保留）。

## Decisions

### 1. 整体删除，不做空壳（实测 B 否决空壳方案）

「spec 无内容」无法落地：schema 拒绝零 Requirements 的 spec，墓碑已是最小形态且正是病灶。备选「保留每 skill 一份空壳 + 放宽 I3」被否——它保住的是 I1 的第五个面（spec 目录存在性），而该登记职能由 I1 的其余面 + skills/ 目录存在性已足够承接。

### 2. 删前归属核对是硬前置（防丢内容）

顺序不可倒置：先逐 spec 核对「承诺 ⊆ 所属体系」，缺口先补进所属体系，再删文件。探索期抽验：exec-env 的 POSIX_SHELL 契约已在 `base-definition.md`（冗余实锤）；qualify 的树指纹承诺在 `_shared/worktree_merge_check.py` 有承载。核对结果记录于任务清单勾选，风险兜底为 git 历史（spec 文件永久可回溯）。

### 3. 守卫四面化：I1 去 spec 面、I3/I5 整删

- I1 五面 → 四面：`skills/<s>/` = `SKILL.md` name = `.opencode/commands/<s>.md` = `.opencode/skills/<s>/`。
- I3（指针式声明强制）与 I5（对齐版本等值）随 specs 消失，整删而非改造。
- 版本锚单点化为 `SKILL.md` frontmatter `version`；接受「失去 spec↔skill 版本交叉校验」的损失——单锚 + 既有 `check_skill_copy_sync.py` 分发一致性校验已覆盖主要漂移面。
- `check_skill_residue.py` 删「悬空 spec」检查；`test_check_skill_contracts.py` 同步更新。

### 4. 本 change 自身走 skip_specs，spec 删除作为直接文件任务

delta 写回删空 spec 必撞实测 B；先例可行（实测 C）。任务里显式声明此机制，避免 apply 阶段误建 delta。

### 5. 总图落 config.yaml context（宪法 §六.8 Q1 正典家）

「内容→落点总图」是本项目放置规则 → Q1 指定 config context；设计理由视图由 `docs/architecture/application.md` 承载（已含 repo 分层图）。`AGENTS-skill.md` §六 落点表拆分：skill 产物形态行留下（跨项目通用），项目特有行迁出。探索期两次纠正的结论：AGENTS-* 语料一行项目私货都不沾。

### 6. norms→skills 引用白名单落 config context，语义守护

白名单（仅「分工指名」与「产物规则指针」两种合法引用）是当前项目语料编辑纪律 → config context，与总图同节。守护不走机械守卫（「复述」不可机器判定），按仓内「替代守护」模式：显式 `[禁止]` + 判定标准 + and-norm-audit 报告留痕。**待核对**：and-norm-audit 的规则抽取面是否覆盖 config.yaml context；若不覆盖，守护暂为缺口，在收口报告中记「守护缺口：引用白名单暂无审计维度」，留后续 change。

### 7. 作者集判据一句话进宪法 §六.8（甲案，已裁定）

「产物规则归属 = 作者集」是 norms 语料的准入元规则（细化 Q1 的「跨项目通用」），随语料分发、在任何项目成立，故属宪法而非项目配置。它同时为现存引用（AGENTS-docs.md → governance-standards §八）提供合法性判据。

### 8. 单 change 原子收口

§六.9 重写与文件删除分离会产生「宪法与现实矛盾」窗口；守卫与删除分离会使 CI 红。两者都必须与删除同 change。config context / norms 指针 / docs 行同批收口，保证 `git grep openspec/specs` 归零时可验证。

### 9. master 再同步与并行迭代增量再安置（2026-10-25 方向裁决：D1 不变）

本分支收口等待期间，并行迭代 `add-deploy-domain` 按旧规则完成 admit（其范围指令显式排除本分支），master 现含 14 份 spec（新增 deploy-domain +4 requirement、and-machine-manage +1）且宪法仍为旧 §六.9。`merge-tree` 实测冲突仅 2 处：`openspec/config.yaml`（content）与 `openspec/specs/and-machine-manage/spec.md`（modify/delete）；AGENTS.md 等文本可自动合并，但合并产物的语义以本 change 的 §六.9 为准收拢——删除不撤销。方向经人裁决确认：specs 退役照旧，master 增量按决策 5 的落点总图再安置。

再安置地图（5 条增量）：

| 增量 | 落点 | 依据 |
|---|---|---|
| deploy-domain R1 入口动词契约（含空镜像清单） | `deploy/README.md`（新建，入口自带契约文档） | 项目入口契约类比「工具契约归 cli/README」（决策 5 总图） |
| R2 unit 先于构建且自举 ns | 顺序语义 → `skills/_shared/references/verification-pipeline.md`；自举 ns → `deploy/README.md` | 该文件已在 master（§一 偏序 `unit < build` 即此语义） |
| R3 测试经共享 runner Job 执行 | 机制 → `deploy/README.md`；runner 预热 → `skills/and-machine-manage`（已覆盖，核对即可） | 同上 |
| R4 单元证据依赖目标机就绪 | `AGENTS-test` §3.2 / verification-pipeline 证据产出点（补指针核对） | 证据契约既有权威 |
| machine-manage +1 共享 runner 镜像供给 | `skills/and-machine-manage`（SKILL / machine-standards / scripts / tests 已覆盖） | D2 归属核对结论对存量内容成立，仅增量大 |

时序说明（2026-10-25 事实核查修正）：`verification-pipeline.md` 已在 master（`40c90e7` 产出、`96c881e` 更新），其 §一 偏序与 §四 证据产出点正是 R2 / R4 的指针落点——落点现成，extract 的 admit **不构成本组前置**。extract（quiet-knight，21/21，无 specs delta）修复 qualify / admit 的 build-before-unit 执行错误，属本 change 落地后的后继迭代，与本组合并面不冲突（其修剪 `AGENTS-test` §4.3，本 change 动的是 §4.1）。

## Risks / Trade-offs

- [删除后才发现某 spec 承诺无所属体系承载] → 任务①核对前置 + git 历史全量可回溯（spec 内容永不丢失，只是离开工作区）。
- [and-norm-audit 抽取面不含 config.yaml，白名单暂无机器/审计守护] → 收口报告显式记缺口；文本层仍有 §六.7 主题单一权威兜底。
- [外部链接指向 openspec/specs 路径（文章/分享）失效] → 低风险接受；路径语义改为 openspec/changes/archive/ 历史可查。
- [extract 与本分支的合并次序产生 AGENTS-test / standards 文本冲突] → 两轮改动分属不同章节（extract 修剪 §4.3 / §三，本 change 动 §4.1 与引用行），大概率自动合并；残余冲突由后合方 re-sync 时机械解决，无语义对撞。
- [未来 `openspec new change` 脚手架仍提示建 spec] → §六.9 明示「不建 spec」；and-upstream-audit 变更核对时拦截。
- [版本双锚消失后 skill version 漂移无人交叉校验] → 接受单锚；分发副本一致性由 check_skill_copy_sync.py 承接。

## Migration Plan

五阶段顺序（详见 tasks.md）：① 归属核对与缺口补齐 → ② 删 13 份 spec 目录 → ③ 守卫四面化 → ④ 宪法/norms/config/docs 联动 → ⑤ 全绿收口（grep 清零 + validate + pytest + 守卫）。回滚策略：单分支单串提交，`git revert` 即整体回退；阶段间提交粒度对齐五阶段，便于分层回退。

阶段⑥（2026-10-25 增补，决策 9）：master 再同步与增量再安置——合入 master → 解 config 冲突（保留总图 / 白名单 + 吸收 `deploy/` 行）→ 按再安置地图迁移 5 条 → 删净 2 份 spec → 全绿复核。代码树指纹变更，既有 unit 证据随 qualify 再同步流程刷新。

## Open Questions

- ~~and-norm-audit 抽取面是否覆盖 config.yaml context~~ **已核对（apply 阶段）**：其输入面为根 `AGENTS.md` 路由表 + `norms/` 语料（SKILL.md §义务「定位与输入」），**不含 config.yaml context** → 引用白名单暂无审计维度，记**守护缺口**；文本层由宪法 §六.7（主题单一权威）兜底。结论段随收口报告（and-feature-qualify 流程产物）正式落笔；如需机器/审计守护，留后续 change 为 and-norm-audit 增补 config context 抽取维度。
- ~~docs/technical/skill-system/ 各拆篇提及 specs 的具体行~~ **已清扫（apply 阶段）**：docs/ 全域 grep 清零（business/application/roadmap/shared-engine 四处已改）。
