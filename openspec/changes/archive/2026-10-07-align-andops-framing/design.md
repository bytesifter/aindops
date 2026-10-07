# Design

## Context

见 `proposal.md - Why`。补充当前事实（已核对本仓库）：

- 错位标签「运维 / DevOps」在**活跃文档**中出现于 **9 处**，全部是**称谓**（对 skill 的称谓、对产品的称谓），不是行为。
- **合法用法**（不动）：`docs/process-vision.md` 中「运维」作为软件生命周期**环节/阶段**（§三/§四/§六）；`articles/**` 已发文章里的「运维」（岗位/环节）。
- 各 skill 的 `SKILL.md` `description` **均不含「运维」**，本 change 不涉及 L1 文本。
- `deploy-contract.md` 在 `skills/` 与 `.opencode/skills/` **双份存在**（历史僵尸副本风险）。

## Goals / Non-Goals

**Goals:**

- 把这组 skill（and-verify / and-integrate / and-dev-governance）的称谓统一为「**收口与看管**」。
- 产品品牌口径从 DevOps 调整为产研；`AndOps` 保留，`A·N·D` = **AI Native Dev**。
- 统一 CLI 品牌字符串（`cli/package.json`、`cli/src/index.ts`；`cli/dist/index.js` 由构建再生）与 `openspec/config.yaml` 上下文口径。
- 保持 `deploy-contract.md` 双副本一致。

**Non-Goals:**

- 不改 skill 行为 / spec / 命令 / CLI 逻辑。
- 不改各 skill 的 L1 `description`（属另一议题）。
- 不改生命周期意义的「运维」、已发文章、归档 change、历史迭代需求。
- 不重命名 skill 目录 / 命令 / 包名（`and-*` 前缀、`@andops/cli` 保留）。
- 不改 `cli/src/index.ts` 的逻辑（仅字符串）；`cli/dist/index.js` 不手改，由 `npm run build` 再生。

## Decisions

**D1 口径（G1）＝「收口与看管」。** 依据：and-verify / and-integrate = 把分支收口进主干（收口）；and-dev-governance = 环境看管（看管）。旧词「三件套」口语化，一并退场。
备选：`交付收口链`（偏交付，盖不住 governance）、`研发交付三件套`（保留旧词）。

**D2 品牌口径（G2）：`AndOps` 名保留；释义由「AI Native for DevOps」改为「AI Native Dev」，中文描述用「AI 原生产研工具」；缩写 `A·N·D` 不变。**
理由：最小连锁——包名 `@andops/cli`、`and-` 前缀、`A·N·D` 均可保留。

**D3 保留区（明确不动）：** process-vision §三/§四/§六 的「运维」＝生命周期环节；`articles/**`；`openspec/changes/archive/**`；`dev-notes/requirements/restructure-ops-skills/**`（历史迭代需求，保留原貌）。

**D4 副本同步：** `skills/_shared/references/deploy-contract.md` 改动后同步 `.opencode/skills/_shared/references/deploy-contract.md`（或经 `and update`），两份文本一致。

**D5 逐处替换表（唯一权威，apply 依此执行）：**

| # | 位置 | 现文（片段） | 新文（片段） |
|---|------|--------------|--------------|
| 1 | `README.md:1` | `# AndOps — AI Native for DevOps` | `# AndOps — AI 原生产研工具` |
| 2 | `README.md:3` | `AndOps = AI Native for DevOps（A·N·D）` | `AndOps = AI Native Dev（A·N·D，AI 原生产研工具）` |
| 3 | `README.md:12` | `ops-skills-manual.md 运维三件套操作手册` | `ops-skills-manual.md 收口与看管 skill 操作手册` |
| 4 | `cli/README.md:3` | `AndOps（AI Native for DevOps）的安装器` | `AndOps（AI 原生产研工具）的安装器` |
| 5 | `docs/process-vision.md:1` | `# AI-native DevOps 愿景` | `# AI 原生产研愿景` |
| 6 | `docs/process-vision.md:15` | `**AI-native DevOps 愿景（团队级，本文件）**` | `**AI 原生产研愿景（团队级，本文件）**` |
| 7 | `docs/process-vision.md:85` | `运维三件套（and-verify / and-integrate / and-dev-governance）` | `收口与看管（and-verify / and-integrate / and-dev-governance）` |
| 8 | `docs/ops-skills-manual.md:1` | `# AndOps 运维三件套操作手册` | `# 收口与看管 skill 操作手册` |
| 9 | `AGENTS.md:54` | `运维 skill 私有执行标准不列入规范体系路由表` | `收口与看管 skill 私有执行标准不列入规范体系路由表` |
| 10 | `skills/_shared/references/deploy-contract.md:3` | `and-* 运维类 skill` | `and-* 收口与看管 skill` |
| 11 | `skills/_shared/references/deploy-contract.md:7` | `运维变更类动作——集群部署 / 应用部署 / 应用升级` | `集群变更类动作——集群部署 / 应用部署 / 应用升级` |
| 12 | `.opencode/skills/_shared/references/deploy-contract.md:3,7` | 同 #10 / #11 | 同 #10 / #11（同步副本） |
| 13 | `cli/package.json:4` | `"AndOps — AI Native for DevOps 自举安装器：…"` | `"AndOps — AI 原生产研工具 自举安装器：…"` |
| 14 | `cli/src/index.ts:17` | usage 横幅 `AndOps — AI Native for DevOps 自举安装器` | `AndOps — AI 原生产研工具 自举安装器` |
| 15 | `cli/dist/index.js:8` | 同 #14（构建产物） | 同 #14；由 `npm run build`（`tsc`）再生，**不手改** |
| 16 | `openspec/config.yaml:7` | `skills/   技能定义（and-* 审计与运维 skill）` | `skills/   技能定义（and-* 审计与收口看管 skill）` |

> 其余「运维」（process-vision §三/§四/§六 的生命周期环节）一律**不动**。

## Risks / Trade-offs

- **[风险] 保留区仍含「运维」字样，检索会命中历史** → 缓解：保留区与归档在报告中显式说明；不改历史是刻意取舍。
- **[风险] `deploy-contract.md` 双副本不同步再成僵尸副本** → 缓解：tasks 含同步步骤 + 文本一致性校验。
- **[风险] 只改 tagline、保留 `and-`/`@andops`，可能观感"名与义不配"** → 缓解：README 明确 `A·N·D = AI Native Dev` 的新配义。
- **[风险] 手改 `cli/dist/index.js` 与源码不一致** → 缓解：dist 由 `npm run build` 再生，不手改；改后核对 dist 与 src 字符串一致。
- **[取舍] 不改 `restructure-ops-skills` 历史需求文档** → 该文档仍含「运维类」字样；接受（历史记录不重写）。

## Migration Plan

- 纯文案替换，无需迁移；回滚即 `git revert` 本次提交。
- `.opencode/skills/` 副本可用 `and update` 同步，或手工同步（apply 时二选一）。

## Open Questions

（无。）
