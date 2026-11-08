# Design: admit-legacy-branches-and-migrate-dev-notes-layout

## Context

今日（2026-11-08）收口报告（`dev-notes/governance/20261108-120356.md`）之后的事实基线：

- master 引擎仍为月粒度批次（`.opencode/skills/_shared/dev_notes_layout.py` 的 `_ITER_RE = \d{4}\.\d{2}`），而 `feature/add-async-test-verbs` 携带 `adjust-iteration-batch-granularity` 的日粒度引擎实现（`\d{4}\.\d{2}\.\d{2}`），其迭代目录 `dev-notes/2026.11.07-add-async-test-verbs/` 被 master 引擎判为不合法 → 自引用拦截。
- 三个旧布局分支（`windows-nginx-frontdoor`、`align-machine-dashboard-catalog`、`align-deploy-data-lifecycle`）三件套仍在 `dev-notes/{proposals,requirements,test-plans}/<change>/`，缺新布局三件套，且 behind master 16-17 个提交，被门禁拦截。
- 今日合入的两个已归档迭代目录为月粒度命名（`2026.11-allow-verification-mutations`、`2026.11-restore-executor-quota-and-dash-idle-semantics`），引擎切日粒度后将成为不可解析的「隐形」目录；`adjust-iteration-batch-granularity` 设计中「月粒度采纳数为 0」的声明因此事实过期。
- `configure-monitor.sh` 存在双改：`align-machine-dashboard-catalog`（分支侧）与 `restore-executor-quota-and-dash-idle-semantics`（已进 master）。
- 引导可行性已实证：master 引擎对显式 `--iteration` 直接采用、不校验格式；实测命令返回 `allowed: true`（三件套 ok、G3 unit/e2e pass、任务 17/17、证据指纹匹配）；引擎 diff（2d6125a→分支，8 文件 51+/37-）全部为正则/文案/模板/测试，判定逻辑零改动；页脚批次行捕获（`RE_FOOTER_BATCH`→`m_batch`）无消费方，对 master 引擎完全惰性。

## Goals / Non-Goals

**Goals:**

- 4 个被拦分支全部准入 master：add-async 经引导门禁（Round 1），三分支经正常门禁（Round 2）。
- dev-notes 布局收敛到单一日粒度形态：三分支三件套迁入受理日命名的迭代目录，两个月粒度存量目录改名对齐。
- 引擎无新代码：日粒度实现完全来自 add-async 分支既有提交。
- 规范与现实零矛盾：过期声明修正、页脚补验留痕、证据重跑可追溯。

**Non-Goals:**

- 不修改任何引擎判定逻辑（日粒度实现原样合入，不重写）。
- 不迁移 master 自身 `dev-notes/` 的旧布局存量树（`requirements|proposals|test-plans/` 与迭代无关的存量）——属后续独立迭代。
- 不改迭代身份权威机制（页脚全 ref + fail-closed 判定原样）。
- 不引入「月为准 + 冲突时日段」的异质格式（`adjust-iteration-batch-granularity` 设计 D2 已否决，本 change 维持）。

## Decisions

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 引导门禁 = master 引擎 + 显式 `--iteration 2026.11.07-add-async-test-verbs`；`--branch` 与 `--iteration` 同时给出，使报告 `plan_source` / `evidence_source` 明确记录迭代目录 | 实测 `allowed: true`；引擎 diff 纯解析面、判定逻辑零改动；门禁标准本就定义 `--iteration` 为输入键（调试/测试用），无需新机制 | A 分支引擎自证：模板骨架对比会用分支新模板，被准入方资产当裁判，且实测证明 master 模板即可判定，必要性归零。C 拆分支：拆提交、重做 qualify、破坏 18 个提交的证据链，其「治理纯度」优势被 B 的零自证抹平 |
| D1a | 页脚补验：显式路径跳过页脚分支自动确认，由 AI 人工核验页脚 `**分支**` 锚 = `feature/add-async-test-verbs`，核验动作与结论留痕收口报告 | 该分支页脚此前已核（分支/批次行正确）；人工补验属 AI 门禁层语义检查既有框架，不发明新机制 | 无（跳过不补验不可接受：身份锚 fail-closed 语义要求有人对齐） |
| D2 | 两轮 admit：Round 1 引导合并 add-async（引擎变日粒度）→ Round 2 三分支逐个 rebase + 迁移 + 重跑证据 + 正常门禁合并 | 三分支拦截根因是三件套缺失，迁移后正常门禁即可机器判定；引导面收敛到最小（仅 1 个对象）；一轮全引导会让三分支也走显式路径，人工补验面扩大 3 倍且掩盖迁移质量 | 一轮四对象全引导：省一次集成验证轮次，但引导面扩大、三件套迁移无机器判定兜底，否决 |
| D3 | 三件套迁移目录名 = 受理日命名（`YYYY.MM.DD-<feat_dir>`），日期 = 各 change proposal 首次提交日；权威语义 = `adjust-iteration-batch-granularity` 设计 D1「受理时刻快照，由人写入」 | 受理日已实测（git log 首次提交）：`2026.11.07-windows-nginx-frontdoor`（20:09）、`2026.11.08-align-machine-dashboard-catalog`（00:20）、`2026.11.08-align-deploy-data-lifecycle`（00:41）；迭代目录按分支建（同设计 D6），三分支各单 change 无歧义 | 统一 11.07：违背受理时刻语义（后两个 change 受理于 11-08）；按完成日回写：该设计已明确否决 |
| D4 | 月粒度存量改名迁移（修正投影）而非遗留声明：两目录改受理日命名（受理日 apply 时 git log 实测）+ 页脚批次行同步 + 测试计划留痕一句；并把归档 design「零存量」声明修正为「存量 2 个，已迁移」 | 受理日语义下月粒度前缀本就是投影错误，改名是修正而非改写历史；证据按指纹寻址不受目录名影响，零证据损失；保持「格式单一」哲学不破例 | 遗留声明：双形态永久共存，扫描工具须双正则否则漏检，与格式单一决策紧张；「零存量」声明将继续与现实矛盾 |
| D5 | `configure-monitor.sh` 语义复核为 Round 2 硬性检查项：同步 `align-machine-dashboard-catalog` 时人工比对该文件两侧改动语义，发现真实语义冲突即停下交人 | 与已进 master 的 `restore-executor-quota-and-dash-idle-semantics` 双改同一文件，机械合并可能掩盖语义冲突 | 仅依赖 git 自动合并：双改叠加处（执行器限额、观测兜底语义）静默错合风险不可接受 |
| D6 | 证据重跑策略：三分支既有证据指纹（如 align-machine-dashboard-catalog 708ee06）在 rebase 同步 master 后全部过期，按各自 test-plan 的分层表态重跑并落迭代目录 `test-reports/` | 同步改变被测基线（引擎、规范、模板全变），旧证据不再指向新代码；test-plan 表态是重跑范围的唯一权威 | 沿用旧指纹：证据与代码错位，违反门禁指纹匹配判据 |

执行纪律（全程约束）：宽松模式仅限 profile unit-only（只放宽集成验证证据强度）；合并门禁 G3 与安全红线永不放宽；[禁止] `--force` / `-D`；语义冲突必须停下交人。

## Risks / Trade-offs

- [显式 `--iteration` 旁路页脚自动确认，身份锚判定缺机器兜底] → D1a 人工核验 + 收口报告留痕；门禁其余判据（三件套、G3、静态检查、任务完备性、证据指纹）不受旁路影响
- [三分支 rebase 跨 16-17 个提交，master 侧含引擎、规范、归档大改，冲突面大] → 机械冲突（目录移动、导入路径）自动解；语义冲突按红线停人；rebase 前记录各分支原 HEAD 供回溯
- [`configure-monitor.sh` 双改静默错合] → D5 硬性复核，宁停不猜
- [月粒度目录改名后，已归档报告中的旧路径引用失效] → 证据寻址权威是指纹而非路径，报告为时点快照不改写；改名动作在测试计划留痕一句（`adjust-iteration-batch-granularity` 设计预写了此范式）
- [Round 2 证据重跑依赖目标机环境] → 与今日收口同口径：目标机 master worktree 先供给至当轮 T2 提交，再跑集成验证与分层证据
- [两轮 admit 的集成验证成本翻倍] → Round 1 按 unit-only 宽松档执行（本轮已授权）；Round 2 正常档，一次到位

## Migration Plan

两轮剧本（每轮独立完成 T1 收口提交 → T2 报告 → 推送 → master 集成验证）：

1. **Round 1（引导 admit add-async）**：引导门禁（D1 命令 + D1a 补验）→ `--no-ff` 合并 → 归档 `add-async-test-verbs` 与 `adjust-iteration-batch-granularity` → T1/T2 → 推送 → master 集成验证（确认日粒度引擎生效：`_ITER_RE` 匹配 `2026.11.07-*`）。
2. **Round 2（正常 admit ×3，逐分支）**：rebase 取齐 master → 三件套迁移到 D3 目录名 + 证据按 D6 重跑 → D5 复核 → 正常门禁 → 合并归档删分支 → T1/T2 → 推送 → master 集成验证。
3. **存量改名与声明修正（Round 2 后、最终收口前）**：实测两个月粒度目录受理日 → 改名 + 页脚批次行同步 + 测试计划留痕 → 修正归档 design「零存量」声明 → 并入当轮 T1 收口提交。

回滚：每轮合并均为 `--no-ff`，可 `git revert` 合并提交整体回退；目录改名用 `git mv` 可逆；两轮之间 master 始终处于自洽可发布态（Round 1 后引擎日粒度、存量月粒度目录短暂隐形，但均属已归档迭代，不影响在途工作）。

## Open Questions

- 两个月粒度目录（`2026.11-allow-verification-mutations`、`2026.11-restore-executor-quota-and-dash-idle-semantics`）的受理日：apply 时以 git log proposal 首次提交实测（方法已定，仅数值待测，不影响方案与任务分解）。
