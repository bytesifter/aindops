# 规范面审计报告（align-declaration-surface · norm 面）

- 执行入口：`D:\code\andops\.agents\worktrees\align-declaration-surface`（分支 `feature/align-declaration-surface`）
- entry_fingerprint：branch=`feature/align-declaration-surface`；worktree=`D:\code\andops\.agents\worktrees\align-declaration-surface`；host=DSH Web GUI；session=`N/A（宿主不支持会话映射）`
- 审计时刻：2026-11-27
- 审计依据：根 `AGENTS.md` §六 元规则 + 各规范正文条款；确定性项由 `skills/_shared/tests/check_norms.py`（绝对路径运行）
- 只读：本次审计未修改任何规范 / skill / change 工件 / 代码

## 结论字段

**可复核 CRITICAL 数：0**

## 确定性脚本结果

- `check_norms.py <仓库根> --format json` → `rc=0`，`summary = {"errors": 0, "warnings": 11}`
- 11 条 warning 全部为 `norm-ref-direction`（§六.4 跨层承载引用，检查器自标 advisory、供 AI 复核），**与 master 基线同数**，本轮未新增

## 审计范围

| 文件 | 本轮改动 | 判定要点 |
|---|---|---|
| `norms/core/AGENTS-docs.md` | :130 布局条款删旧恒等式 + 身份改指针 | 与 §1.8 权威一致；引用形态 |
| `norms/agents-defaults.yaml` | :110 `layout.docs` 增 `reference/`；:142 / :143 `layout.dev_notes` 两处注释改声明制 | 默认值与规范枚举一致；注释不再教旧写法 |
| `norms/core/AGENTS-glossary.md` | :34「迭代」词条改写 | 指针式契约（不复述定义） |
| `norms/flow/AGENTS-test-flow.md` | :15 落点句旧恒等式改指针 | 与 §1.8 一致 |
| `skills/and-feature-qualify/references/verify-standards.md` | :40 新增第 14 门 BOM 守卫 | 可执行性；单源风险 |

覆盖项：引用可解析 / 主题单一权威 / 模态标记 / 元数据 / 语言政策 / 与上游（§1.8 声明制）一致性。

## findings

### CRITICAL

（无）

### WARNING

1. **元数据时点失真**：本轮改动三件规范文件**正文**，但页脚「最后更新」/「版本」未随动。
   - `norms/core/AGENTS-docs.md:161-162`：正文本轮改动（:130），页脚仍 `2026-11-23` / 版本 `3.11`
   - `norms/core/AGENTS-glossary.md:74-75`：正文本轮改动（:34），页脚仍 `2026-11-20` / 版本 `1.5`
   - `norms/flow/AGENTS-test-flow.md:118-119`：正文本轮改动（:15），页脚仍 `2026-11-25` / 版本 `1.0`
   - 依据：根 `AGENTS.md` §六.2「元数据标准」（末尾必备「最后更新」与「版本」，字段语义为末次更新时点）。字段**存在**（确定性项通过），但语义与实际改动不符。
2. **文件内引用不带章节锚**：`norms/core/AGENTS-docs.md:130` 新增「见本节「迭代身份权威（声明制）」」——未给 `§x.y` 锚点。
   - 依据：根 `AGENTS.md` §六.4「文件内小节引用用 `§x.y` 锚点；禁止只写「§章节名」」。该指针目标为同节（§1.8，标题见 `:116`）内的条目标题，形态为「本节 + 条目名」，不带锚点。

### SUGGESTION

1. **受管面清单两处维护**：`skills/and-feature-qualify/references/verify-standards.md:40` 在门禁正文内联了受管面目录清单，而实现常量在 `skills/_shared/tests/check_bom_free.py` 的 `MANAGED_DIRS`——两处若漂移会给出不一致的覆盖面。
   - 依据：根 `AGENTS.md` §六.7「主题单一权威」（建议门禁正文改为指针，只保留「受管面见脚本常量」一句）。
2. **glossary 迭代词条含定义成分**：`norms/core/AGENTS-glossary.md:34` 现表述「迭代 ⊃ change……与 worktree / 分支无绑定（多对多）」，与 §1.8 权威（`norms/core/AGENTS-docs.md:144`）同义。
   - 依据：`norms/core/AGENTS-glossary.md:3` 自述「每条只写术语 + 概念类型 + 一句话辨识 + 权威指针，**不复述定义正文**」（§六.7）。属「一句话辨识」还是「复述」需人工裁量。
3. **既有 advisory 未收敛（非本轮引入）**：11 条 `norm-ref-direction` 清单与 master 基线同数，涉及 `norms/core/AGENTS-test.md:15`、`norms/core/closeout-orchestration.md:16`、`norms/core/safety-redlines.md:50`、`norms/core/verification-pipeline.md:48`、`:54`、`:60`、`:64`、`:65`、`norms/flow/discard-standards.md:113`、`norms/flow/governance-standards.md:81`、`:127`。
   - 依据：根 `AGENTS.md` §六.4「跨层承载引用由规范一致性检查器清单化输出、供 AI 复核」。建议下一轮规范面改动时批量复核（单列不阻断本轮准出）。

## 与上游一致性复核

- §1.8（`AGENTS-docs.md:116` 起）为迭代身份唯一权威；本轮在 :130 / glossary:34 / test-flow:15 / defaults:142、:143 四处均改为指向它，未产生第二口径。
- `norms/` 与 `openspec/` 检索「worktree = 分支」零命中；`dev-notes/` 存量 3 处冻结审计报告按 §1.8「不回改」不动。
- 模态标记：新增文本使用 `[必须]` / `[禁止]`，无加粗承担模态；确定性检查器 0 命中。
- 语言政策：新增文本为简体中文 + 技术术语，无中英夹杂强调词；确定性检查器 0 命中。

## 未覆盖项

- 未做整仓全维度深挖（按收窄范围仅审上表 5 个文件）；① 归属与加载、③ 边界与重复、⑧ 时效性 仅就这 5 个文件判定，不含其他规范文件。
- `openspec/config.yaml`（项目 context，非规范正文）不在本报告范围。
- `.dsh/skills/` 镜像与源面一致性由 `check_skill_copy_sync.py` 覆盖，本报告不重复判定。
- 无新增外部事实断言，故未触发事实纪律复核。

**最后更新**：2026-11-27
**版本**：0.1
## 收口记录（审计后追加）

- WARNING 1 / 2 已于 c1f91133 收敛：三处规范页脚刷为 2026-11-27、版本 3.12 / 1.6 / 1.1；
`norms/core/AGENTS-docs.md:130` 的文件内引用改为「见 §1.8「迭代身份权威（声明制）」」。
- 本节由准出阶段追加，审计正文保留当时的判定事实（不回改）。
- 复跑 check_norms.py 仍 rc=0（errors=0 / warnings=11 既有 advisory）。