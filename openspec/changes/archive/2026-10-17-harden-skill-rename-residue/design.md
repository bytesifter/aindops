# Design

## Context

动机与问题见 `proposal.md` 的 Why；此处只记影响方案的现状与约束。

- **CLI 现状**：skill 是否存在，唯一由 `cli/src/opencode.ts` 的 `listSourceSkills` 判定——判据是「目录 + `and-` 前缀」。该判据被四处派生消费：部署清单、command 生成、副本拷贝、反向清理。
- **既有 spec 内部矛盾**：`openspec/specs/andops-cli/spec.md` 的「opencode command 部署」需求写"无 `SKILL.md` 的目录 SHALL NOT 生成 command"，而「CLI skill 注册清单与现行 skill 集合一致」需求把集合定义为"`and-*` 子目录集合"——两者对"无 `SKILL.md` 的 `and-*` 目录"给出相反结论。CLI 实现跟了后者。
- **残留的两类可见性不同**：skill 幽灵是被 `.gitignore` 忽略的产物，只存在于长期 worktree；spec 幽灵是 tracked 文件，处处存在。二者都躲得过 feature worktree 的验收。
- **既有门禁的盲区**：`check_skill_copy_sync.py`（副本同步）只收集 `is_file()` 且跳过 `__pycache__`，对空壳两侧都是空集；R3 的 `git grep` 只搜 tracked 文件内容，且改名 change 的排除列表未含 `openspec/specs/`（当时恰好干净）。
- **既有门禁的落点惯例**：仓库级检查器放 `skills/_shared/tests/`（`check_norms.py` 即此例，供 `and-norm-audit` 与收口套件按绝对路径调用）。

## Goals / Non-Goals

**Goals:**

- 为 "skill 存在" 定义**唯一、可测**的谓词，并让 CLI 的四处派生共用它。
- 消除 `andops-cli` spec 的内部矛盾，使"无 `SKILL.md` 的 `and-*` 目录"有唯一结论。
- 让 **andops 自身门禁**能抓到两类残留，而非依赖下游客报红。
- 使下游 `and update` 能**自愈**已感染的幽灵项。

**Non-Goals:**

- 不改任何 skill 的行为语义、执行入口、门禁、义务、停止纪律。
- 不改部署面语义（命名空间、可分发 / 仅本仓、确认门禁、幂等更新不变）。
- 不处理历史 records：`openspec/changes/archive/**`、`dev-notes/**` 一律不改。
- 不为幽灵 spec 引入"能力退役"的新机制（走清场，见 D5）。

## Decisions

### D1: 存在谓词收敛到 `listSourceSkills` 单点

判据改为「`fs` 目录 + `and-` 前缀 + **含 `SKILL.md`**」，只改一处，四处派生受益。

- **理由**：`listSourceSkills` 已是"单一权威"注释所指；`_shared` 走独立分支（`copySkills` 显式追加、`pruneStale` 单列），不受影响；`and-version-release` 有 `SKILL.md`，不受影响。
- **备选（否决）**：
  - 只在 `pruneStale` 加"空壳探测"——只治下游，源侧的 manifest 污染与空 command 依旧。
  - 回退到手工 registry 清单——放弃 10-06 确立的"目录派生单一权威"，且重回清单漂移老问题。

### D2: 谓词判据取"存在 `SKILL.md` 文件"，而非解析 frontmatter

- **理由**：与既有 spec 措辞一致（"无 `SKILL.md` 的目录"）；`SKILL.md` 是 skill 声明的既有载体；判据便宜、无解析失败面。
- **备选（缓）**：进一步要求 frontmatter `name` 与目录名一致（更强）——会引入对 frontmatter 格式的严格依赖，留作未来单独评估。

### D3: 两个 fail-open 默认值由 D1 **结构性关闭**，不单独改语义

`readSkillDistributable`（读不到 `SKILL.md` → `true`）与 `readSkillDescription`（读不到 → `""`）都只在 `listSourceSkills` 的输出上被调用；D1 之后，进入集合的目录必有 `SKILL.md`，这两条 fail-open 路径对 `and-*` 不可达。

- **理由**：避免为"关闭已不可达的路径"引入 spec 变更；本 change 的 spec 面保持最小。
- **残留（进 Open Questions）**："有 `SKILL.md` 但缺 `description`" 仍会产出空 description command——属另一条更小的洞，不在本次范围。

### D4: 门禁探针用"结构不变式"，不写死旧名清单

新增仓库级只读探针，检查两条**与旧名无关**的不变式：

- **I1 空壳 skill**：`skills/` 与 `.opencode/skills/` 下每个 `and-*` 目录必须含 `SKILL.md`（`_shared` 豁免）。
- **I2 悬空 spec**：`openspec/specs/` 下每个 `and-*` 能力目录，必须存在对应的 `skills/<id>/SKILL.md`（非 `and-*` 的能力如 `andops-cli` / `exec-env` 豁免）。

- **理由**：I2 用"spec 无对应 skill"这一关系即捕获 `and-qualify` / `and-readiness`，**无需维护任何旧名清单**，且对未来任何改名残留同样有效。经核对，当前 `and-*` 能力 spec 除两个幽灵外均有对应 skill（`and-version-release` 无 spec，是"skill→spec"方向，不受 I2 约束）。
- **落点**：`skills/_shared/tests/`（沿用既有仓库级检查器惯例），并同步 `.opencode/skills/_shared/tests/` 副本。
- **备选（否决）**：塞进 `check_skill_copy_sync.py`——语义是"副本同步"，混入"残留探测"会让它名不副实。

### D5: 幽灵 spec 走清场，不用 REMOVED delta

直接删除 `openspec/specs/and-qualify/` 与 `and-readiness/` 目录。

- **理由**：其行为要求已由 `and-feature-qualify/references/verify-standards.md` 与 `and-env-ready/references/readiness-standards.md` 完整承载（调查已逐条比对）；幽灵 spec 从不是"被采用的能力"，是改名 bug 的产物，用 REMOVED delta 会把"清场"误表达为"行为变更"。项目先例：10-06 cleanup 直接删影子文档、仅用 delta 修真实需求。
- **待验证**（进 tasks）：删目录后 `openspec list --specs` 与 `openspec validate` 的行为（只读复核）。

### D6: 流程条款落 `norms/AGENTS-skill.md`

- **理由**：该文件是 skill 命名与开发纪律的权威（§二 命名规则即在此）。
- **内容要点**：① 改名 / 移动 skill 后，旧名终检须在 **merge（及携带 change 归档）之后**复跑——残留只在长期 worktree / 归档后出现；② 引用被改名对象的**在飞 change** 须在合并前同步改名，或其携带的 spec delta 目标一并收敛，否则归档时按旧名写回。

## Risks / Trade-offs

- **[删除幽灵 spec 可能丢失未被 skill `references/` 覆盖的要求]** → 已在调查中逐条比对（机器底座只读转述面 → `readiness-standards.md`；一致性核对 → `verify-standards.md`）；tasks 增加"退役前逐条比对"复检作为硬门禁。
- **[在飞 change 引用旧名]** → `openspec/changes/align-machine-image-reclaim-guard/design.md` 引用 `and-readiness`。它在"在飞 change"而非归档记录，D6 的流程条款覆盖其处置；实现阶段须同步修正该引用（或确认其无 spec delta 依赖）。
- **[CLI 判据收紧可能静默忽略某些合法的无 `SKILL.md` 目录]** → 全仓扫描确认 `skills/` 下 `and-*` 目录均含 `SKILL.md`；探针 I1 持续守护。
- **[下游 `and update` 会实际删除文件]** → 只删 `and-*` 命名空间内、且源侧不存在的项；命名空间外一律不碰（既有不变式不变）。
- **[禁用 records 导致在飞 change 的旧名引用长期存在]** → 属"有意豁免"；由 D6 流程条款在**合并前**处置，不留到归档后。

## Migration Plan

顺序（依赖驱动）：

1. **L1 清场**（源仓）：删两个 skill 空壳 + 两个幽灵 spec（删前逐条比对 requirements 已被 skill 承载）。
2. **L2 CLI**：改 `listSourceSkills` 判据 → `npm run build` 重建 `cli/dist`（src 与 dist 同步提交）。
3. **重生成**：源仓跑 `and update`，确认 `.andops-manifest.json` 与 `.opencode/commands/` 不含旧名。
4. **L3 门禁**：新增探针（I1/I2）+ 同步副本。
5. **L4 规范**：补 `norms/AGENTS-skill.md` 改名纪律。
6. **下游验证**：`mynewapi` 跑 `and update`，确认幽灵 command / 副本被 prune、`and-env-ready` **S0 转绿**；复跑 R3（`git grep` 旧名 = 0）。

Rollback：CLI 判据可还原（恢复 `listSourceSkills` 的过滤）；清场删除物由 git 恢复（skill 幽灵为被忽略文件，无需恢复）。

## Open Questions

- **有 `SKILL.md` 但缺 `description` frontmatter** 时是否应"拒绝生成 command 并报警"（本 change 只关闭"无 `SKILL.md`"这条 fail-open）。可后续单独评估，不影响本 change 的 specs 与任务分解。
- openspec 1.14 `archive` 对"某能力全部 requirements 被 REMOVED"的行为（本 change 不用 REMOVED，故不阻塞；若未来需要正式的"能力退役"机制再评估）。
