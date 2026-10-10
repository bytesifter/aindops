# Proposal

## Why

收口 / 看管 skill 被写成了逐步流程：几乎每条边界都用 `[必须]` / `[禁止]` 写死。一旦出现边缘情况（如上一轮产出的治理报告残渣落在 master 工作区），只能再追加一条规则去堵，形成**规则增生**——本期症状即由此而来：

- `and-tidy` / `and-discard` 产出的治理报告**没有提交主人**，落在 master 工作区后成为「非本次运行产物」；
- `and-admit` 收口时按 §六「非本次产物 → 停下问人」，于是**每一轮都被询问**同一类残渣；
- 若调用者不授权纳入，这些报告又**永远进不了 master**——证据丢失风险。

根因不在某一条规则，而在**缺一层共享原则**：skill 只写了「怎么做」，没写「什么不可变、什么可交给 AI 按目标裁量」。本变更加入这层基础定义，并用它把「报告归属」这一处写死的手段重新交还给 AI / 产出者。

## What Changes

- **新增共享「基础定义」**（随 skill 分发，供所有 skill 运行时遵守）：价值序（安全 > 可追溯/正确 > 效率）+ 不变量清单 + 委托边界（触不可逆 → 写死并交人；可逆可记账 → AI 裁量并留痕）。现有 `safety-redlines.md` 成为其**安全地板**一节。
- **规范层新增判据**（`norms/AGENTS-skill.md` §四 改造）：skill `[必须]` 区分**不变量 / 流程 / 手段**——不变量写死并配确定性校验；流程在顺序关乎安全时写步骤；**手段 `[禁止]` 写死**，交 AI 依目标与基础定义决定；`[禁止]` 为单个边缘情况追加条款（规则增生）。
- **不变量改写**（**BREAKING**，语义）：`and-admit` 由「唯一写主干的 skill」收敛为「唯一**合并 / 归档 / 收口主干结构**的 skill」；证据类产物改由**产出者各自提交并推送**（显式路径，不碰他人产物）。
- **`and-tidy` / `and-discard` 新增义务**：运行末**提交并推送本轮自己产出的治理报告**。
- **`and-admit` 收口顺序修正**：集成验证（`§九`）证据在推送之后产出，需补**第二段证据提交**，使本轮证据本轮入库。
- 同步 `openspec/specs/and-admit` 采用声明、`.opencode/` 镜像与 `docs/ops-skills-manual.md`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-admit`: 采用声明由「唯一写主干」改为**分层**——合并 / 归档 / 收口主干结构唯一归 `and-admit`，证据类产物由产出者各自提交；收口提交相关要求随之对齐。

## Impact

- **规范**：`norms/AGENTS-skill.md`（§四 改造为「不变量 / 流程 / 手段」判据）。
- **共享契约**：`skills/_shared/references/`（新增基础定义；`safety-redlines.md` 归入其安全地板）。
- **skill 行为正文**：`skills/and-admit/references/integration-standards.md`、`skills/and-tidy/references/governance-standards.md`、`skills/and-discard/references/discard-standards.md`、`skills/and-qualify/references/verify-standards.md`。
- **采用声明**：`openspec/specs/and-admit/spec.md`。
- **镜像与文档**：`.opencode/skills/**`（受 `check_skill_copy_sync.py` 守护）、`.opencode/commands/and-admit.md`、`docs/ops-skills-manual.md`。
- **无代码 / 运行时依赖变更**（纯文本契约与规范变更）。
