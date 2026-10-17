# Design

## Context

见 `proposal.md - Why`。补充已核对的现状（均取自本仓权威文件）：

- 命名规则现状：`norms/AGENTS-skill.md` §二 只有 `and-<name>` 一行，`<name>` 无约束。
- 标识**五处对齐**是本仓既有不变量（`restructure-closeout-skills` D1）：skill 目录名 = `SKILL.md` 的 `name` = openspec spec ID = command 名 = `.opencode/skills/` 副本目录名。
- 改名的既有先例：`rename-skills-and`（纯标识/路径重命名，`skip_specs: true`，spec 目录按文件移动、内容仅同步名字）。
- 存量引用量（已实测，排除 `openspec/changes/archive`、`dev-notes`、`articles`）：`and-machine` ≈ 40 文件、`and-readiness` ≈ 20 文件、收口五兄弟合计 ≈ 199 文件命中。
- 各 skill 自身声明的"作用对象 / 动作"（`ops-skills-manual.md` §一 + 各 `SKILL.md`）是选词的**唯一依据**。
- 语义约束：`AGENTS-deploy.md` §九「**机器 ≠ 环境**」（环境 = `deploy/envs/<env>`）；§四「`分支`」是统一身份词（`rename-seed-to-branch`）。
- 粒度事实：**一个 feature 分支可携带多个 change**（`and-qualify` 门禁"分支携带的 changes"、`and-admit` 门禁"多 change 分支逐个 change 判"）。

## Goals / Non-Goals

**Goals:**

- 把"名字 = 对象 + 动作"落成**一条可判定的规则**，使"看名字能猜出对象与动作"。
- 让 12 个 skill 全部**符号规则**（严三段、段序固定）。
- 一次把历史遗留（段序倒置 / 缺段 / 状态词）清零。

**Non-Goals:**

- 不改任何 skill 的**行为语义**（入口门禁 / 门禁判据 / 义务 / 停止纪律）。
- 不新增 skill、不拆分 skill（`and-machine` 的 4 动作 `provision|repair|observe|act` 保持为**入参**，不拆成 4 个 skill）。
- 不重构 `_shared/` 逻辑；只同步其文本引用。
- 不改 `openspec/changes/archive/**`、`articles/**` 历史。

## Decisions

**D1 规则 = `and-<对象>-<动作>`（严三段 · 两段必填 · 段序固定）**

段2 = **作用对象**（对谁做）；段3 = **动作**（做什么）。两段 [必须] 都在，段序不可倒置。
理由：审计族（`norm-audit` 等）本就是此形，规则只是把它显式化；两段必填换来**形状可预测**。
已否决的备选：**"段2 可省"**（生命周期族裸动词 `and-qualify`）——用户择严三段；**"动作可在前"**——与审计族既有形状冲突。

**D2 对象词取"技能真正作用的域"，不硬求一词**

| skill | 段2 对象 | 依据 |
|------|---------|------|
| `qualify` / `admit` / `discard` | `feature` | 作用于**一轮 feature（分支）** |
| `tidy` / `readiness` | `env` | tidy 自述"项目级**环境**收敛"；readiness 使项目/环境就位 |
| `release` | `version` | 管 master 版本 / tag |
| `machine` | `machine` | 机器域（`AGENTS-deploy.md` §二「机器供给归 `and-machine`」） |
| 审计族 4 个 | 不变 | 已是 `<被审物>-audit` |

**D3 为何 `feature` 而非 `change` / `iteration`**

- `change`：**粒度偏小**——技能作用于"分支"，而分支可携带**多个** change（见 Context）。`and-change-qualify` 名实不符。
- `iteration`：**行业词，但含义是"时间盒"**（Agile Alliance：iteration ≈ timebox，1–4 周，内含多个工作项），与"一个交付单元"粒度不符；且在代码语境有"循环一轮"歧义。
- `feature`：**粒度正合**（一轮 = 一分支 = 一个 feature），且 `ops-skills-manual.md` 本就把证据落点写作 `test-reports/<feature>/`。
- 已知代价：openspec 实体名仍是 `change`（glossary），故 **`feature` 与 `change` 长期并存**——二者是**不同粒度**（`feature ⊃ change`），非"两名一物"，接受。

**D4 `and-machine` 的段3 = `manage`**

`provision` / `repair` / `observe` / `act` 的伞词是"**管理**"；且 `and-machine/SKILL.md` 自述"机器域**治理**"、`AGENTS-glossary.md` 记"机器**供给与回收**"。
已否决：`-provision`（4 动作→1，名实不符）、`-govern`（与"看管"家族撞词）、拆 4 skill（架构级改动，非本 change）。
"管理"属泛词，但**全仓只用这一次**，因此不泛。

**D5 `and-readiness` → `and-env-ready`（对象 = env，非 project）**

用户选定"环境就位"。已知代价：`AGENTS-deploy.md` §九 中"环境"特指 `deploy/envs/<env>`，与 readiness 的"项目五面"范围不完全重合；且 `docs/roadmap.md` §六 的权威措辞是"**项目**就绪"。**接受该扩大解释**——tidy 与 readiness 同归"环境"域，二者互洽。

**D6 `and-validate-article` → `and-article-validate`（只修段序，不并入审计族）**

保留 `validate` 为**独立动作**（"多源独立评审 + 打分"），不并入 `-audit`。理由：本 change 只做**段序**修正，不动语义；`roadmap §六` 仍可把二者合称"审计 / 校验族"。

**D7 标识迁移 = 五处对齐 + 存量引用清零**

沿用 `rename-skills-and` / `restructure-closeout-skills` 做法：
1. `git mv` 改名（保 rename 识别）——`skills/<s>` 与 `openspec/specs/<s>` 同步。
2. 改各 `SKILL.md` frontmatter `name`。
3. 全量替换存量引用（含各 skill 自引用、`references/`、`scripts/`、`tests/`、跨 skill「反触发」互指、`_shared/` 文本）。
4. 重生成 `.opencode/`（`and update`）：`commands/`、`skills/` 副本、`.andops-manifest.json`。
5. 终检：`git grep` 旧名 = 0（排除历史区）；五处对齐；command 数 == skill 数。

**D8 `skip_specs: true`**

本 change = 规范（`norms/AGENTS-skill.md`）+ 标识改名；按 `AGENTS.md` §六.9 与 `rename-skills-and` 先例，不产生 spec delta。已写入 `.openspec.yaml`。

**D9 下游承接项文档**

`AGENTS-docs.md` §1.8 触发词「契约 / 破坏性变更影响下游项目」→ [必须] `dev-notes/requirements/align-skill-naming/README.md`（需求清单 + 优先级 + 判据摘要 + **下游承接项**）。它是**交付物**（首步产出），非规划产物。

## Risks / Trade-offs

- **[风险] 一次性改动面极大（≈250+ 文件命中），易漏** → 缓解：tasks 分阶段（先规则 → 再标识 → 再 CLI 重生成 → 终检）；旧名 grep = 0 作为收口判据。
- **[风险] 下游项目调用 `/and-qualify` 等失效（BREAKING）** → 缓解：`dev-notes/requirements/align-skill-naming/README.md` 列全 6 个可分发 skill 的改名与迁移指引；`and update` 刷副本。
- **[风险] `and-machine` 脚本 / 测试内自引用多（≈40 文件）且含行为，改漏即坏** → 缓解：改后跑 `skills/and-machine/tests/*`；`bash -n` 语法校验。
- **[取舍] `feature` 与 `change` 双名并存** → 接受（不同粒度，见 D3）；在 `AGENTS-glossary.md` 记一笔辨识。
- **[取舍] `env` 与 `deploy/envs` 撞车** → 接受（见 D5）；命名叙述中"环境"含义由上下文限定。
- **[取舍] 名字变长**（`and-openspec-upstream-audit` 已 4 token，`and-feature-qualify` 亦 4 token）→ 换取名实相符与形状可预测。

## Migration Plan

建议同一 change 内**分两阶段**执行，减少"新名旧内容"并存窗口：

1. **规则先行**：改 `norms/AGENTS-skill.md` §二。
2. **标识改名**：8 个 skill 五处对齐 + 存量引用替换。
3. **验证与收口**：`and update` 重生成 `.opencode/` → 终检（旧名 = 0 / 五处对齐 / 机器测试通过）→ 集成验证。
4. **回滚**：`git revert`（全部为标识与文本变更，无行为迁移风险）。

## Open Questions

- `norms/AGENTS-deploy.md` 中的措辞"**迭代分支**"是否随本 change 同步为"feature 分支"或"变更分支"（现无人用 `feature` 指称它）——**可延后**，不影响本 change 的改名与规则。
