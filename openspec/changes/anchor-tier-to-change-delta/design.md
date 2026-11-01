# Design

## Context

合并门禁的档位判据目前只有一处实现：`skills/_shared/worktree_merge_check.py` 的 `has_code_tasks()`——扫描 `tasks.md` 任务行（`- [x]` / `- [ ]` 起头），行内出现「实现」即判档位 2。判据的**权威描述**在 `skills/and-feature-admit/references/integration-standards.md` §三；`norms/` 中零处提及「档位」——它是收口编排概念，不是团队规范。

实测（本仓 184 个已归档 change、2407 个任务行）：

| 指标 | 数值 | 含义 |
|------|------|------|
| 含「实现」的任务行 | 221 | 现判据下全部判档位 2 |
| 其中「剥引号后不命中」的行 | 9（4%） | 命中完全由**引用他处原文**造成 |
| 当前 change（`sweep-norm-topic-authority-residue`）命中行 | 4 / 18 | 全部为引用待修订的规范原文 |

对缺陷行的结构观察：`1.2 更新规范文档 …：propose 表行「三类任务…」改为「含「实现代码」任务的 change…」`——任务动作是「更新规范文档」，被匹配到的「实现」位于**格套引用的嵌套引号内层**。

## Goals / Non-Goals

**Goals：**

- 让档位判据的对象与它的判定目标对齐：档位回答的是「本次是否交付会改变运行时行为的产物」，因此判据应读**产物**，而非描述产物的自然语言
- 使纯文档 / 纯规范变更**天然**判档位 1，不再需要测试计划或显式豁免；同时消除「tasks.md 不能写『实现』二字」这条隐形写作文禁忌
- 判据结论可复核：报告里能看出这次档位是「按增量判的」还是「按关键词回退判的」

**Non-Goals：**

- 不改 `norms/AGENTS-openspec.md` §二的三类任务关键词归类规则——它服务 propose / apply 钩子（测试下限、文档任务），与门禁档位是不同消费者
- 不动档位 1 自身的判据集（任务完整性 / 文档差异或豁免 / config 一致性），也不改 G3 逐层对账逻辑
- 不追溯已归档 change 的既往档位判定
- 不引入「按代码目录白名单」或「按扩展名白名单识别语言」这类需要持续维护的清单

## Decisions

### D1 — 判据换锚：增量产物类型（扩展名判据）

档位由 change 增量判定：`git diff --name-only <base>...HEAD` 列出的文件，**扣除两类非产物路径**后**全部为 `.md`** → 档位 1；剩余存在任一非 `.md` 文件 → 档位 2。扣完为空 → 档位 1。

两类非产物路径（与「是否交付会改变运行时行为的产物」这一判定目标无关）：

| 路径 | 是什么 | 为什么不计入 |
|------|--------|--------------|
| `dev-notes/test-reports/**` | 测试证据（`summary.json` / `junit.xml` / `rc.txt`） | 门禁的**输入**，不是被测对象；与 `FINGERPRINT_EXCLUDES` 同源理由 |
| `openspec/changes/**` | change 台账（`.openspec.yaml` 等） | `openspec new change` 自动生成的编排元数据，不是运行时产物 |

排除不是可选项而是判据成立的前提：本仓 **184/184 个已归档 change 都含 `.openspec.yaml`**（实测），证据目录以 `.json` / `.xml` / `.txt` 为主。不排除则任何 change 都必然含非 `.md` 文件，判据恒为档位 2，换锚等于没做。

选 `.md` 作为唯一「文档产物」判据的理由：测试只断言运行时行为，`.md` 文件不可能改变运行时行为，这是本仓唯一**无须维护清单**就能成立的确定性分界。`norms/`、`docs/`、`dev-notes/`、`articles/`、`openspec/` 下的规范与文档全部落在 `.md`；`skills/**/SKILL.md`、`references/*.md`（本仓最大宗的变更类型）也落在 `.md`。

未采纳备选：

| 备选 | 结论 | 理由 |
|------|------|------|
| A 剥引用片段后匹配关键词 | 弃 | 实测不成立：嵌套引号下本案仍有 1 行命中；且会让 9 个已归档 change 翻为档位 1，其中含真实代码任务（如新增 `skills/and-release/SKILL.md`）。启发式判据无法靠调扫描窗口修准 |
| B 只匹配任务行首的动作段 | 弃 | 假阴：`更新 skills/_shared/x.py 的实现，使…` 动作是「更新」而对象是代码，会被判档位 1 |
| C 文档目录白名单（`norms/`、`docs/`…） | 弃 | 假阳：`skills/**/*.md` 不在白名单内，会把 skill 指引文本改动判为行为产物——而本仓最常改的就是这类文本 |
| D 显式类别标记（`- [x] [实现] …`） | 弃 | 需要改 norms §二与任务模板，且对历史 tasks.md 无效；作者仍需为「合规」而标注，代价转移到人力侧 |

### D2 — 判据权威留在 skill 内部标准，不动 norms

`norms/` 中无「档位」概念，档位判据的权威唯一在 `integration-standards.md` §三。本变更只改写该节表述并**显式记明两个消费者的分工**：任务三类分类（关键词）服务 propose / apply 钩子（面向人可读、容忍模糊）；门禁档位只看增量事实（面向机械判定、不容许模糊）。这样读者不会把「§二说关键词归类」与「§三说按增量判档位」读成规则冲突。

### D3 — 增量基准与失败降级

- 基准取 `git merge-base <base> HEAD`；`base` 由 `--base` 参数给出，默认 `master`，本地无 `master` 时退 `origin/master`
- 基准不可得（非 git 仓库、无共同祖先、ref 均缺失）→ **回退到关键词判据**，`tier_basis: task_keywords`
- 降级方向选「回到现状」而非「一律档位 2 / 档位 1」：现状是已验证可运行的行为，回退后判据退化但结论可预测，也不会在异常环境下把本该要证据的 change 放过

### D4 — 输出契约只增不改

`judge()` 输出新增 `tier_basis`（`delta` / `task_keywords`）与 `tier_trigger_files`（档位 2 时列出触发它的非 `.md` 文件，档位 1 为空数组），其余字段（`allowed` / `tier` / `reasons` / `per_layer` / `task_completeness`）保持不变。理由：档位换锚后「为什么判档位 1」必须可复核，收口报告骨架要能直接引用该字段留痕；而既有消费方（`and-feature-admit` 报告、`and-feature-qualify` 前置门禁）读的是既有字段，只增不改即无兼容成本。

### D5 — 判定对象的边界写法：先分类、再计数

实现上拆成两步而非一个复合判断：先产出「增量文件清单」，再判定清单中是否全部 `.md`。这样 `tier_basis` 与新增字段 `tier_trigger_files` 可以直接列出**触发档位 2 的文件**（如 `deploy/project.yaml`），把「为什么不是档位 1」变成可读事实，而不是一句结论。

`reasons` 保持「阻断原因」语义不变：`allowed` 由 `len(reasons) == 0` 判定，把说明性信息放进 `reasons` 会让**每一个**含非 `.md` 增量的 change 都被判门禁不通过——即判据换锚后反而拦死所有真代码 change。诊断信息走独立字段。

## Risks / Trade-offs

- [纯 `.md` 增量但确有行为影响——`SKILL.md` 编排剧变、`.md` 内嵌可执行片段] → 门禁只闸「测试证据」，不闸正确性；这类变更的正确性由准出侧 AI 判定（`and-feature-qualify` 的 change↔代码一致性核对）与审计能力承担，不在 G3 职能内
- [排除路径会漏判藏在其中的产物（如有人把 `.sh` 放进 `openspec/changes/**`）] → 这两类路径的语义已由规范固定（证据目录 / change 台账），放入可执行产物属违规用法；排除范围以**路径前缀**而非扩展名维护，两处、不随语言增长
- [非 `.md` 声明面改动（如 `deploy/project.yaml` 的 `test_units`）仍判档位 2，可能要求实际不存在的证据] → 保守方向：失败表现为「要求补证据 / 走显式豁免」，而非静默漏测；`not_needed` 通道仍可用
- [增量基准取错（feature 侧本地 `master` 落后于远端）导致误判档位 1] → `tier_basis` 与触发文件清单留痕可复核；且准出要求 feature 与主干同步，基准落后属流程异常，已由准出前置判定覆盖
- [非 git 环境] → 回退关键词，行为等同现状，不新增失败面
- [判据口径分叉（norms §二 vs skill §三）被误读为冲突] → D2 在标准内显式写明分工；本变更的 tasks 亦含一条「分工记述」验证任务

## Migration Plan

- 单次提交即生效，无数据 / 接口迁移；回滚 = revert 该提交（恢复关键词判据），档位结论回到现状
- 生效后对 `sweep-norm-topic-authority-residue` 的真实增量复算一次，期望档位由 2 变 1（该 change 的增量扣除台账与证据后全为 `norms/**.md` + `dev-notes/analysis/*.md`），作为换锚的实跑自证；该复算只读，不改该 change 任何产物

## Open Questions

- 无阻塞性开放问题。基准 ref 的默认值与参数名属实现细节，apply 时按调用方（`and-feature-admit` 工作流）习惯定名即可。
