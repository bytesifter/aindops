# Design

## Context

现状与约束（动机见 `proposal.md` — Why，此处不复述）：

- 根 `AGENTS.md` 现为 6 行"目标项目指针式"文档；待恢复版本在 `ca18e43^`，126 行体系索引，末次更新 `2026-10-08` / 版本 `4.7`。
- `cli/src/opencode.ts` 对 `AGENTS.md` 有**双重护栏**：「源仓库跳过：源仓库已有权威 AGENTS.md，不生成指向自己的指针（不 throw、不覆盖）」+「目标 `AGENTS.md` 已存在则拒写」。故当前 6 行版本**不是工具产物**，是人工替换——不存在"工具会再次覆盖"的回退风险。
- `check_norms.py` 的 `norm-layer-membership` 以根 AGENTS.md §二 为**唯一权威源**做双向比对（§二 声明 ↔ `norms/AGENTS-*.md` 实际集），故恢复结果必须与 `norms/` **现状**一致。
- `ca18e43` 是**混合提交**：除根 `AGENTS.md` 外，还包含 `openspec/changes/align-machine-image-reclaim-guard/` 产物，而该 change 已在飞（`clever-planet` worktree 已落 `feature/align-machine-image-reclaim-guard`）。
- `ca18e43^` 的 §二 声明 12 个 `AGENTS-*.md`，与当前 `norms/` 实际集**逐项一致**（`agents-defaults.yaml` 不入该表）。

## Goals / Non-Goals

**Goals:**

- 根 `AGENTS.md` 重新成为规范体系索引与层归属/加载条件的唯一权威源。
- `check_norms.py` errors 由 28 → 0，收口单元闸门（`pytest skills/_shared/tests`）由红转绿。

**Non-Goals:**

- 不增删 §二 的层成员（不新增/退役任何 `norms/AGENTS-*.md`）。
- 不修订任何规范正文（含 openspec 契约 §六、glossary、`config.yaml` 悬空指针——各自另开 change）。
- 不回退 `ca18e43` 的其他文件（尤其 `openspec/changes/align-machine-image-reclaim-guard/`）。
- 不引入新的检查项或检查器。

## Decisions

**D1 用定向文件恢复，而非 `git revert ca18e43`。**

- 理由：`ca18e43` 是混合提交，整提交回退会连带删除**在飞**的 change 产物，影响面失控。
- 做法：`git checkout ca18e43^ -- AGENTS.md`（等价写回亦可）。
- 备选（否决）：`git revert ca18e43` —— 影响面失控；重写一份新索引 —— 无必要且引入新的失联风险。

**D2 按 `ca18e43^` 全文恢复，不做精简。**

- 理由：CLI 自身声明「源仓库已有权威 AGENTS.md」，即**源仓库**本文件就应是权威索引而非指针；§二 的"唯一权威源"地位也不允许把层归属清单挪到别处。
- 备选（否决）：保留指针式 + 另建 norms 侧索引 —— 转移"唯一权威源"，与 `AGENTS.md` §三（项目根 `AGENTS.md` 与权威源指向）及 CLI 护栏相左。

**D3 不递增 `版本` / `最后更新`。**

- 理由：恢复后的字节内容即 `2026-10-08` / `4.7` 的原文，规则内容**未发生修订**；递增会让版本号声称一次不存在的规范修订（§六.6 事实纪律）。
- 备选（见 `AGENTS.md` §六.2）：若团队把"最后更新"读作"本文件末次被触碰"，则应递增。两种读法本仓均无明文裁决，**此处取前者**；评审如倾后者，属一处可翻的决策，不影响其余设计。
- 注：§六.2 只要求字段存在、格式合规、不重复；本决策不涉及合规性。

**D4 恢复前先做确定性预验证。**

- 做法：临时树 `git archive ca18e43^ AGENTS.md norms skills docs` → 对临时根跑 `check_norms.py`。
- 目的：排除"恢复到 8 天前全文，而 `norms/` 之后仍有演进"导致的**新**锚失联。
- 实测结果：**errors=0**（恢复前为 28）。

## Risks / Trade-offs

- [恢复到旧全文可能引入新的锚失联] → D4 预验证已排除（临时树 errors=0，`norm-layer-membership` 双向一致）。
- [误回退整个 `ca18e43`] → D1 定向恢复；任务中明确"只动 `AGENTS.md`"，并以 `git status` 单文件变更作为检查点。
- [恢复后 §二 与 `norms/` 不一致] → `norm-layer-membership` 即验收判据，绿即一致。
- ["精简索引"或许是有意为之] → 本设计的判断依据为提交信息 `temp` + CLI 双重护栏；若与团队真实意图相左，**应停下改走"重写索引"路线**，不在本 change 内自行调和。
- [本 change 无行为 spec，验收全靠既有检查器] → 属预期：`skip_specs` 是 §六.9 对规范内容变更的规定路径，确定性证据由 `check_norms` / `openspec validate` 承担。

**回滚**：单文件恢复，回滚 = 对本 change 的提交执行 `git revert`（无部署、无数据迁移）。
