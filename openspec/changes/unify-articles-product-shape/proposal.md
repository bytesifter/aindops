# Proposal

## Why

五个同级项目的 `articles/` 产物形态三套并存：无编号（andops 的 `testing-lead-*`）、`00-` 数字序（myagent）、`a01-` 系列（myllm-example）、描述名（ops-tools / opencode-plan-mate）；部分项目还违反 §3.1 的连贯正文结构（元信息块 / 引言总结章 / 背景游离章）。团队层 `AGENTS-article.md` 只规定写作规划与文章质量，**不规定产物命名与系列组织**；项目自持的写作规划又无法互相约束，跨项目一致性没有承载点，`and-article-validate` 也抽不出命名判据（D-42，49/P2）。

用户口径（2026-11-27）：各项目 articles 个事都不一样，待判是模板问题还是规范问题。**结论 = 规范问题**：跨项目的一致性只能由团队层规范承载，项目模板无法跨项目生效。

## What Changes

- **§2 写作规划规范下新增 2.2「articles 产物形态」**，把「产物形态」从项目自持提升为团队层不变量：
  - 系列文章文件名 [必须] 为 `NN-<kebab 主题>.md`（`00` 或 `01` 起，项目内连续；`README.md` 可作系列索引）；
  - 单篇文章 [必须] 为 `<kebab 主题>.md`；
  - 同文多版 [必须] 为 `<kebab 主题>-vN.md`（`N ≥ 2`）；
  - 系列 [必须] 在写作规划「文章清单」里维护**篇号 ↔ 篇名 ↔ 文件名**索引，编号连续；[禁止] 用描述名假装系列篇号。
- **违规处置（裁决二选一留痕）**：存量不改文——避免破坏已发布链接与跨篇引用；项目层声明**存量豁免清单 + 复议触发点**（项目未建 `norms/project/` 时落 `articles/README.md`），新文 [必须] 合规；[禁止] 无声明豁免。本仓落 `articles/README.md`。
- **校验接线**：`and-article-validate` 增 `filename_pattern` 机械规则（`NN-` 系列形态 / `-vN` 版次形态）+ `mode=llm` 系列完整性（篇号连续、索引与篇名一致）；§4.2 检查清单增「产物形态」一行。
- **五项目只读复校**：产出状态矩阵（命名形态 / 结构违规 / 豁免建议），作为存量处置 follow-up 的输入；本仓不改他仓文章。

## Capabilities

无——规范条款修订，不改变产品行为；`.openspec.yaml` 已设 `skip_specs: true`。

## Impact

- **规范**：`norms/team/AGENTS-article.md` §2.2 / §4.2 / 页脚。
- **校验器**：`skills/and-article-validate/` 规则重抽取（`filename_pattern` + `mode=llm`）。
- **跨仓**：五项目 `articles/` 只读复校（台账证据 2026-11-27 实测），处置按项目层豁免 / 改文 follow-up；本仓存量 `testing-lead-*` 与 `shape-vN` 列入豁免清单。
